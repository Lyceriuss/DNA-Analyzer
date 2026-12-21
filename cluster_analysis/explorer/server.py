"""The local server behind `explorer serve`: the site's files, plus a small API for adding a person.

Only on 127.0.0.1, and every API call must come from the page itself: the Host header must be this machine and POSTs
carry an X-GX header, which a page on another site can't send without a CORS preflight this server never answers.

    GET  /api/status            {"enabled": true, "runs": [...], "typical": {stage: seconds}, "busy": id or null,
                                 "profiles": every id taken, "shown": the people the built page lists}
    POST /api/upload?name=F     the file's bytes -> {"token", "info": pipeline.inspect(...)}
    POST /api/start             {"token", "id", "sex"} -> starts cluster_analysis.pipeline add in the background
    POST /api/resume            {"id"}: a failed or stopped run carries on from the stage it reached
    POST /api/cancel            {"id"}: stops the run (and Beagle under it)
    POST /api/dismiss           {"id"}: hides a finished run (the person stays)
    POST /api/abandon           {"id"}: stops an unfinished run if it runs and removes the person with all it made
    POST /api/samples           adds the sample family (cluster_analysis/samples.json), one after another

First run and results files:
    GET  /api/setup             {"knowledge": installed release or null, "source", "job": download progress,
                                 "profiles": people whose run finished, "shown": people the built page lists}

The page is locked to its first-run screen (fr.js) while "shown" is 0: until a person's run has finished and the
site has been rebuilt with them, there is nothing to show but the welcome and the run's progress.
    POST /api/setup/knowledge   installs the knowledge bundle (data/knowledge/*.zip or DNA_KNOWLEDGE_URL) in the background
    GET  /api/results?id=P      P's results file, as a download (explorer/results.py)
    POST /api/results/import[?as=ID]   a results file's bytes -> {"id"}; the datasets are then rebuilt

The Ask tab's research agent (cluster_analysis/agent), one question at a time:
    GET  /api/agent/status      {"key", "backend": "api" | "claude-code" | null, "index", "model", "effort", "running", "answers"}
    POST /api/agent/provider    {"provider", "key"?, "model"?, "small_model"?, "base_url"?}: the model Ask runs on
                                (agent/models.py); a key is saved encrypted and never sent back
    POST /api/agent/models      {"provider", "key"?, "base_url"?}: the provider's own model list
    POST /api/agent/forget      {"provider"}: deletes that provider's saved key
    POST /api/agent/key         {"key", "remember"}: the Anthropic API key, in memory or (remember) in data/output/agent,
                                encrypted (agent/keystore.py); no endpoint returns it, status says only whether one is set
    POST /api/agent/ask         {"question", "lang"} -> {"job"}: runs the agent in the background
    GET  /api/agent/events?job=J&after=N   {"events", "next", "done", "answer"}
    POST /api/agent/stop        {"job"}
    POST /api/agent/settings    {"share_results"}: whether interpreted results go to the model, the inverse of Restricted mode (agent/settings.py)
    GET  /api/agent/answer?id=A the saved answer (no personal data)
    GET  /api/agent/report?session=ID[&turn=N]  the conversation (or one turn) as a PDF (agent/report.py)
    GET  /api/agent/fill?id=A&person=P     the answer read for that person, on this machine

The app's life and the person's data:
    POST /api/ping, /api/bye    {"page"}: an open window checks in, or closes (Lifetime: the app stops by itself when
                                no window is open and nothing is working, with DNA_AUTOSTOP=1)
    POST /api/quit              stops runs in progress (Resume carries them on) and the server; a downloaded app
                                update installs as it stops (AutoUpdate)
    POST /api/delete            {"id"}: deletes one person and everything about them (pipeline.remove)
    GET  /api/profile/scoring?id=P   {"scoring": "calls" | "second", "lite", "job"}: P's trait scoring and its last change
    POST /api/profile/scoring  {"id", "scoring"}: turns the second tier of imputed calls on or off for P's trait scores
                                (pipeline set_scoring: rescored in the background)
    GET  /api/fertility/report?id=P   {"built", "size", "check", "job", "refused", "busy"}: P's fertility report PDF
    GET  /api/fertility/report.pdf?id=P   the PDF, opened in the browser (data/output/.../profiles/P/reports/)
    POST /api/fertility/report  {"id"}: builds P's report in the background (cluster_analysis/fertility/report), one at a time
    GET  /api/updates           what is installed, what the signed feed offers, the update job and the automatic
                                updates' state (cluster_analysis/updates.py, AutoUpdate)
    POST /api/updates           {"action": "check" | "install" | "rollback" | "recompute", "kind"}: one at a time, in the background
    POST /api/delete-all        {"confirm": "delete everything"}: every person, the Ask folder with the saved key,
                                and the lookups keyed by what someone asked (pipeline.remove_all)
"""
import datetime
import functools
import http.server
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.parse

from cluster_analysis import pipeline

ROOT = pipeline.ROOT
UPLOADS = os.path.join(pipeline.STATE_DIR, "uploads")
MAX_BYTES = 300 * 1024 * 1024


SITE = None   # the folder served (make), whose data/profiles.json is what the page lists


def _samples():
    """The sample family for the page: whether it can be added, and with or without imputation."""
    fam = pipeline.samples()
    return {"available": fam.get("available", False), "name": fam.get("name"),
            "people": [{k: p.get(k) for k in ("id", "role", "added")} for p in fam.get("people", [])],
            "imputation": not pipeline.imputation_problems()} if fam.get("people") else {"available": False}


def busy():
    return next((r["id"] for r in pipeline.status()["runs"] if r["state"] == "running"), None)


def shown():
    """The people the built page lists: its data/profiles.json, which explorer export fills with the finished people
    only (cluster_analysis/profiles.load) and the imported ones."""
    try:
        with open(os.path.join(SITE, "data", "profiles.json"), encoding="utf-8") as f:
            return [p["id"] for p in json.load(f)]
    except (OSError, ValueError, TypeError, KeyError):
        return []


def finished():
    from cluster_analysis import profiles
    return [p["id"] for p in profiles.load()]


class Setup:
    """First run: the knowledge bundle (cluster_analysis/knowledge.py), from a file the installer placed in
    data/knowledge/ or from DNA_KNOWLEDGE_URL, installed in a background thread with its progress."""
    LOCAL = os.path.join(ROOT, "data", "knowledge")
    job = {"state": "idle", "done": 0, "total": 0, "error": None}
    lock = threading.Lock()

    @classmethod
    def source(cls):
        from cluster_analysis import knowledge
        return knowledge.included(cls.LOCAL) or os.environ.get("DNA_KNOWLEDGE_URL") or None

    update = None
    asked = False

    @classmethod
    def check_update(cls):
        """Once per start, in the background: the update feed (DNA_UPDATE_URL), if the app has one."""
        from cluster_analysis import version
        try:
            cls.update = version.check()
        except Exception:
            cls.update = None

    @classmethod
    def status(cls):
        from cluster_analysis import knowledge, version
        if not cls.asked:
            cls.asked = True
            threading.Thread(target=cls.check_update, daemon=True).start()
        k = knowledge.installed()
        src = cls.source()
        return {"knowledge": k and {x: k.get(x) for x in ("version", "installed", "added")},
                "source": src and ("download" if re.match(r"^https?://", src) else "included"),
                "job": dict(cls.job), "profiles": len(finished()), "shown": len(shown()), "version": version.VERSION,
                "update": cls.update if cls.update and cls.update.get("newer") else None, "samples": _samples(),
                "auto": AutoUpdate.summary()}

    @classmethod
    def start(cls):
        from cluster_analysis import knowledge
        src = cls.source()
        if not src:
            raise ValueError("No knowledge bundle to install: none was included and DNA_KNOWLEDGE_URL isn't set.")
        with cls.lock:
            if cls.job["state"] == "running":
                return
            cls.job.update(state="running", done=0, total=0, error=None)

        def progress(done, total):
            cls.job.update(done=done, total=total)

        def work():
            try:
                knowledge.install(src, expect_sha256=os.environ.get("DNA_KNOWLEDGE_SHA256"), progress=progress)
                cls.job["state"] = "done"
            except Exception as e:
                cls.job.update(state="failed", error=f"{type(e).__name__}: {e}")
        threading.Thread(target=work, daemon=True).start()


class Updates:
    """Data packs from the signed update feed (cluster_analysis/updates.py): the feed asked once per start, then an
    install, rollback or recompute run one at a time in a background thread, with its log."""
    job = {"state": "idle", "what": None, "log": [], "error": None}
    feed = None
    feed_error = None
    asked = False
    lock = threading.Lock()

    @classmethod
    def refresh(cls):
        from cluster_analysis import updates
        try:
            cls.feed, cls.feed_error = updates.fetch_feed(), None
        except Exception as e:
            cls.feed, cls.feed_error = None, f"{type(e).__name__}: {e}"

    @classmethod
    def status(cls):
        from cluster_analysis import updates
        if not cls.asked:
            cls.asked = True
            threading.Thread(target=cls.refresh, daemon=True).start()
        return {**updates.status(cls.feed), "feed_error": cls.feed_error, "job": dict(cls.job, log=cls.job["log"][-20:]),
                "auto": AutoUpdate.summary()}

    @classmethod
    def start(cls, what, kind=None, wait=False):
        """One action in the background (wait=False, the page's buttons) or in the caller's thread (AutoUpdate), with
        the same job the page shows. Returns True when it ran and succeeded (wait=True)."""
        from cluster_analysis import updates
        if what not in ("install", "rollback", "recompute", "check", "download app"):
            raise ValueError("Unknown update action.")
        if what in ("install", "rollback") and kind not in updates.KINDS:
            raise ValueError("Unknown pack.")
        if what in ("install", "rollback", "recompute") and busy():
            raise ValueError("A person is being added; try again when that is done.")
        with cls.lock:
            if cls.job["state"] == "running":
                raise ValueError("An update is already running.")
            cls.job.update(state="running", what=f"{what} {kind or ''}".strip(), log=[], error=None)
        log = cls.job["log"].append

        def work():
            try:
                if what == "check":
                    cls.refresh()
                elif what == "install":
                    updates.install(kind, feed=cls.feed, log=log)
                elif what == "rollback":
                    updates.rollback(kind, log=log)
                elif what == "download app":
                    def progress(done, total):
                        if total:
                            cls.job["log"][-1:] = [f"{done / 1e9:.2f} of {total / 1e9:.2f} GB"]
                    log("downloading")
                    updates.fetch_installer(cls.feed, progress=progress, log=log)
                else:
                    for cmd in updates.recompute_commands():
                        log(" ".join(cmd[2:]))
                        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                        if r.returncode != 0:
                            raise RuntimeError((r.stdout + r.stderr).strip().splitlines()[-1:] or ["failed"])
                    updates.recomputed()
                    log("All results were made again on the installed data.")
                cls.job["state"] = "done"
                return True
            except Exception as e:
                cls.job.update(state="failed", error=f"{e}")
                return False
        if wait:
            return work()
        threading.Thread(target=work, daemon=True).start()
        return None


class AutoUpdate:
    """Updates without a click (the user, 2026-12-21), in a copy with a feed (updates.auto_enabled): the feed is
    asked FIRST seconds after the start and then every EVERY seconds. Newer data packs install as soon as nothing is
    working (no person being added, no question researched, no other update), the panel only where one is installed;
    the people's results are then made again (Recompute), once per set of updates (a recompute that failed waits for
    the next install). A newer app's installer is downloaded and checked, then run silently when the app closes, by
    itself or by Quit: a running server holds the program's files. An installer that fails twice for a version is not
    started again for it; the page then offers the download link instead."""
    FIRST = 120
    EVERY = 6 * 3600
    RETRY = 600          # something was working: look again in ten minutes
    state = {"last": None, "error": None, "installer": None, "after": None}
    recompute_failed = None

    @classmethod
    def start(cls):
        from cluster_analysis import updates
        cls.state["after"] = updates.after_install()
        if not updates.auto_enabled():
            return
        import time

        def loop():
            time.sleep(cls.FIRST)
            while True:
                try:
                    wait = cls.tick()
                except Exception as e:   # never the end of the loop
                    cls.state["error"], wait = f"{type(e).__name__}: {e}", cls.EVERY
                time.sleep(wait)
        threading.Thread(target=loop, daemon=True, name="autoupdate").start()

    @classmethod
    def tick(cls):
        """One round; returns the seconds until the next."""
        from cluster_analysis import updates
        Updates.refresh()
        cls.state["last"] = datetime.datetime.now().isoformat(timespec="seconds")
        cls.state["error"] = Updates.feed_error
        if not Updates.feed:
            return cls.EVERY
        def run(what, kind=None):
            # None: something else started first (a person being added, a click in the page); try again soon
            try:
                return Updates.start(what, kind, wait=True)
            except ValueError:
                return None
        for kind in updates.auto_plan(Updates.feed):
            if Lifetime.working():
                return cls.RETRY
            ok = run("install", kind)
            if ok is None:
                return cls.RETRY
            if not ok:
                cls.state["error"] = Updates.job.get("error")
                return cls.EVERY
            cls.recompute_failed = None
        stale = tuple(updates.record().get("_stale", []))
        if stale and stale != cls.recompute_failed:
            if Lifetime.working():
                return cls.RETRY
            ok = run("recompute")
            if ok is None:
                return cls.RETRY
            if not ok:
                cls.recompute_failed = stale
                cls.state["error"] = Updates.job.get("error")
        offer = updates.app_offer(Updates.feed)
        if offer and updates.failed_installs(offer["version"]) < 2:
            if not updates.ready_installer(Updates.feed):
                if Lifetime.working():
                    return cls.RETRY
                ok = run("download app")
                if ok is None:
                    return cls.RETRY
                if not ok:
                    cls.state["error"] = Updates.job.get("error")
                    return cls.EVERY
            cls.state["installer"] = offer["version"]
        return cls.EVERY

    @classmethod
    def install_on_exit(cls):
        """Called as the app stops: starts the downloaded installer, if there is one and it still checks."""
        from cluster_analysis import updates
        if os.name != "nt" or not cls.state.get("installer") or not Updates.feed:
            return False
        path = updates.ready_installer(Updates.feed)
        if not path:
            return False
        updates.run_installer(path, cls.state["installer"], os.path.join(ROOT, "data", "logs"))
        print(f"Installing version {cls.state['installer']} as the app stops.", flush=True)
        return True

    @classmethod
    def summary(cls):
        """For the page: an installer ready for the next close, a download running, the last start's outcome."""
        from cluster_analysis import updates
        j = Updates.job
        return {"auto": updates.auto_enabled(), "ready": cls.state.get("installer") if os.name == "nt" else None,
                "downloading": j.get("what") == "download app" and j.get("state") == "running",
                "after": cls.state.get("after"), "error": cls.state.get("error"), "last": cls.state.get("last")}


class Agent:
    """The research agent's runs in this server process: the key, the running job and its events."""
    key = None
    jobs = {}       # job id -> {"events": [...], "done", "answer", "stop"}
    running = None
    lock = threading.Lock()

    @classmethod
    def status(cls):
        from cluster_analysis.agent import answer, index, run
        b = run.backend() or ("api" if cls.key else None)
        from cluster_analysis.agent import models, settings
        st = settings.get()
        provs = [{"id": "claude-code", "label": "Claude Code", "how": "login", "ready": bool(run.claude_cli()), "company": "Anthropic"},
                 {"id": "anthropic", "label": "Anthropic (Claude)", "how": "key", "ready": bool(cls.key or run.api_key()), "company": "Anthropic"}]
        provs += [{"id": k, "label": v["label"], "how": "key", "ready": bool(models.api_key(k)) or (k == "custom" and bool(st.get("base_url"))),
                   "company": v["company"]} for k, v in models.PROVIDERS.items()]
        return {"key": bool(cls.key or run.api_key()), "backend": b, "index": os.path.exists(index.PATH),
                "model": run.MODEL if b == "api" and cls.key and not run.api_key() else run.model_label(),
                "company": run.company(), "providers": provs, "provider": st.get("provider"),
                # Questions still being answered, and ones finished in the last hour: a window that was closed,
                # reloaded or opened later attaches to them (ask.js) instead of losing the answer
                "active": [{"job": j, "person": x["person"], "question": x["question"], "session": x.get("session"),
                            "done": x["done"], "started": x["started"]}
                           for j, x in list(cls.jobs.items()) if x.get("kind") == "converse"
                           and (not x["done"] or time.time() - x["started"] < 3600)],
                "effort": run.EFFORT, "running": cls.running, "answers": answer.listing(), "settings": __import__("cluster_analysis.agent.settings", fromlist=["get"]).get(),
                "pairs": __import__("cluster_analysis.agent.pair", fromlist=["pairs"]).pairs()}

    @classmethod
    def ask(cls, question, lang):
        from cluster_analysis.agent import run
        with cls.lock:
            if cls.running:
                raise RuntimeError("A question is being researched; one at a time.")
            job = secrets.token_hex(6)
            state = {"events": [], "done": False, "answer": None, "stop": False}
            cls.jobs[job], cls.running = state, job

        def emit(ev):
            evs = state["events"]
            # Thinking and text arrive in small pieces: kept as one event per stretch
            if ev["type"] in ("thinking", "text") and evs and evs[-1]["type"] == ev["type"] and not evs[-1].get("_sent"):
                evs[-1]["text"] += ev["text"]
            else:
                evs.append(ev)

        def work():
            try:
                state["answer"] = run.ask(question, lang, key=cls.key, emit=emit, stop=lambda: state["stop"])
            finally:
                state["done"] = True
                cls.running = None
        threading.Thread(target=work, daemon=True).start()
        return job

    @classmethod
    def quick(cls, question, person):
        """The quick answer (agent/quick.py, no model) as a job: its steps light up the sources in the tab."""
        from cluster_analysis.agent import quick
        job = secrets.token_hex(6)
        state = {"events": [], "done": False, "answer": None, "quick": None, "stop": False}
        cls.jobs[job] = state

        def work():
            try:
                res = quick.run(question, person, emit=state["events"].append)
                state["quick"] = res  # shown at once; the written summary follows
                write(res)
            except Exception as e:
                state["events"].append({"type": "error", "message": f"{type(e).__name__}: {e}"})
            finally:
                state["done"] = True

        def write(res):
            """The summary in words (agent/interpret.py): the cluster's findings read once by a small model, for
            everyone; the person's readings picked here."""
            from cluster_analysis.agent import categories, interpret, run
            themes = sorted({c["theme"] for c in res["cards"] if c["provider"] == "findings" and c.get("findings")})
            doms, conds = categories.domains_of(res["cards"])
            if not themes and not doms and not conds:
                return
            from cluster_analysis.agent import cost
            usage = cost.new()
            add = lambda u: cost.add(usage, u)
            if run.backend():
                # Whole domains and clusters, never the person's selection: the choice stays on this machine
                for th in themes:
                    usage = add(interpret.cluster(th, emit=state["events"].append))
                for d in sorted(doms):
                    usage = add(categories.ensure(d, emit=state["events"].append))
                for cname in sorted(conds):
                    usage = add(categories.ensure(universe=categories.conditions(cname), emit=state["events"].append))
            # The person's own categories, most notable first (a usual result only when little else stands out)
            order = {"differs": 0, "high": 0, "low": 1, "raised": 1, "lowered": 2, "typical": 3}
            picked = []
            for c in sorted(res["cards"], key=lambda c: order.get(c["level"], 4)):
                k = categories.key_of(c, person)
                x = categories.cached(k) if k else None
                if not x or (c["level"] == "typical" and len(picked) >= 3):
                    continue
                picked.append({"gene": c["title"], "reading": x["reading"], "takeaway": x["takeaway"], "url": None,
                               "link": (c.get("links") or [None])[0], "title": c["title"], "type": c["provider"], "year": ""})
                if len(picked) >= 5:
                    break
            found = interpret.summary(res, person)
            res["written"] = (found + picked) if themes else (picked + found)
            res["written_tokens"] = usage
            res["written_model"] = interpret.MODEL_API if run.backend() == "api" else f"Claude Code ({interpret.MODEL_CC})"
        threading.Thread(target=work, daemon=True).start()
        return job

    @classmethod
    def converse(cls, question, person, session_id=None, pair=None):
        """An Ask conversation turn (agent/converse.py) as a job; its result is the saved turn."""
        from cluster_analysis.agent import converse
        job = secrets.token_hex(6)
        # Who asked what, so any window can find a running question again (status: "active") and follow it
        state = {"events": [], "done": False, "answer": None, "quick": None, "stop": False, "turn": None,
                 "kind": "converse", "person": person, "question": question, "session": session_id, "started": time.time()}
        cls.jobs[job] = state

        def work():
            try:
                s, turn = converse.ask(question, person, session_id, emit=state["events"].append, stop=lambda: state["stop"], pair=pair)
                state["turn"] = {"session": s.id, "index": len(s.turns) - 1, **turn}
                state["session"] = s.id
            except Exception as e:
                state["events"].append({"type": "error", "message": f"{type(e).__name__}: {e}"})
            finally:
                state["done"] = True
        threading.Thread(target=work, daemon=True).start()
        return job

    @classmethod
    def events(cls, job, after):
        state = cls.jobs.get(job)
        if not state:
            raise KeyError(job)
        evs = state["events"][after:]
        for e in evs:
            e["_sent"] = True
        n = after + len(evs)
        return {"events": [{k: v for k, v in e.items() if k != "_sent"} for e in evs], "next": n,
                "done": state["done"] and n >= len(state["events"]), "answer": state["answer"],
                "quick": state.get("quick"), "turn": state.get("turn") if state["done"] else None}


class FertilityReport:
    """The fertility report PDF of a profile already loaded (cluster_analysis/fertility/report): built on request in
    the background, one at a time, by the same command "Add a person" runs; the job's last lines are its progress."""
    job = {"state": "idle", "id": None, "log": [], "error": None, "started": None, "ended": None}
    lock = threading.Lock()

    @classmethod
    def status(cls, pid):
        from cluster_analysis.fertility import report
        folder = report.reports_dir(pid)
        pdf = os.path.join(folder, report.PDF)
        check = None
        try:
            with open(os.path.join(folder, report.CHECK), encoding="utf-8") as f:
                c = json.load(f)
            check = {"found": c["stats"].get("found"), "derived": c["stats"].get("derived"),
                     "problems": len(c.get("problems") or [])}
        except (OSError, ValueError, KeyError):
            pass
        st = os.stat(pdf) if os.path.exists(pdf) else None
        job = dict(cls.job) if cls.job.get("id") == pid else None
        return {"id": pid, "refused": report.refuse(pid), "built": st and int(st.st_mtime), "size": st and st.st_size,
                "check": check, "job": job, "busy": cls.job["state"] == "running" and cls.job.get("id") != pid}

    @classmethod
    def start(cls, pid):
        from cluster_analysis.fertility import report
        why = report.refuse(pid)
        if why:
            raise ValueError(f"{pid}: {why}.")
        with cls.lock:
            if cls.job["state"] == "running":
                raise RuntimeError(f"The report of {cls.job['id']} is being written; try again when it is done.")
            cls.job = {"state": "running", "id": pid, "log": [], "error": None, "started": int(time.time()), "ended": None}
        job = cls.job

        def work():
            try:
                p = subprocess.Popen([sys.executable, "-m", "cluster_analysis.fertility.report", pid], cwd=ROOT,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                     errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                for line in p.stdout:
                    if line.strip():
                        job["log"] = (job["log"] + [line.rstrip()])[-40:]
                code = p.wait()
                if code:
                    last = [x for x in job["log"] if x.strip()]
                    job["error"] = last[-1] if last else f"The build stopped (exit {code})."
                    job["state"] = "failed"
                else:
                    job["state"] = "done"
            except Exception as e:  # noqa: BLE001
                job.update(state="failed", error=f"{type(e).__name__}: {e}")
            job["ended"] = int(time.time())
        threading.Thread(target=work, daemon=True).start()


class Lifetime:
    """When the app stops by itself (DNA_AUTOSTOP=1, set by the desktop launcher; never for `explorer serve` run by
    hand). Each open window checks in every 20 s (POST /api/ping) and says goodbye when it closes (/api/bye), so a
    closed window counts at once. One that stopped checking in without a goodbye (minimised for a game, which browsers
    slow or freeze, or a crashed browser) still counts as open for SEEN seconds: a minimised window keeps its app. The
    app stops when no window is open, no request has come for IDLE seconds, and nothing is working: no person being
    added, no question being researched, no research data being installed. Quit (POST /api/quit) stops it at once,
    and stops a run in progress (Resume carries it on later)."""
    IDLE = 120
    SEEN = 1800
    pages = {}          # page id -> last check-in (time.time())
    last = None         # the last request of any kind
    server = None
    lock = threading.Lock()

    @classmethod
    def touch(cls, page=None, bye=False):
        import time
        with cls.lock:
            cls.last = time.time()
            if page:
                if bye:
                    cls.pages.pop(page, None)
                else:
                    cls.pages[page] = cls.last

    @classmethod
    def working(cls):
        return bool(busy() or Agent.running or Setup.job.get("state") == "running"
                    or Updates.job.get("state") == "running" or FertilityReport.job.get("state") == "running"
                    or any(not j.get("done") for j in list(Agent.jobs.values())))

    @classmethod
    def idle(cls, now):
        with cls.lock:
            open_pages = [p for p, t in cls.pages.items() if now - t < cls.SEEN]
            return not open_pages and (cls.last is None or now - cls.last > cls.IDLE)

    @classmethod
    def watch(cls, srv):
        """The watchdog thread (DNA_AUTOSTOP=1 only)."""
        import time
        cls.server, cls.last = srv, time.time()

        def loop():
            while True:
                time.sleep(15)
                if cls.idle(time.time()) and not cls.working():
                    print("No window open and nothing working: stopping.", flush=True)
                    AutoUpdate.install_on_exit()
                    srv.shutdown()
                    return
        threading.Thread(target=loop, daemon=True, name="autostop").start()

    @classmethod
    def quit(cls):
        """Stops every run in progress (marked stopped, so Resume carries it on), then the server."""
        for r in pipeline.status()["runs"]:
            if r.get("state") == "running" and r.get("pid"):
                kill_tree(r["pid"])
                run = pipeline.Run(r["id"])
                run.s.update(state="cancelled", ended=pipeline.now())
                for st in run.s["stages"]:
                    if st["state"] == "running":
                        st["state"] = "pending"
                run.save()
        for j in list(Agent.jobs.values()):
            j["stop"] = True
        srv = cls.server

        def stop():
            AutoUpdate.install_on_exit()   # checks the 1.9 GB installer again: seconds, after Quit has answered
            if srv:
                srv.shutdown()
        threading.Thread(target=stop, daemon=True).start()


def spawn(args):
    """The pipeline in its own process group, so it outlives a page reload and can be stopped as a whole."""
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    subprocess.Popen([sys.executable, "-m", "cluster_analysis.pipeline", *args], cwd=ROOT, env=env, creationflags=flags,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=os.name != "nt")


def kill_tree(pid):
    import psutil
    try:
        p = psutil.Process(pid)
    except psutil.NoSuchProcess:
        return
    for c in p.children(recursive=True) + [p]:
        try:
            c.kill()
        except psutil.NoSuchProcess:
            pass


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    # --- helpers
    def _local(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        # DNA_ALLOW_HOSTS: addresses of this machine another device may use (a VPN address for a demo, with
        # DNA_BIND_HOST set to it); everyone who can reach that address can then see every person's results
        extra = [h.strip() for h in os.environ.get("DNA_ALLOW_HOSTS", "").split(",") if h.strip()]
        return host in ("127.0.0.1", "localhost", *extra)

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BYTES:
            raise ValueError("The file is larger than a raw DNA file can be (300 MB).")
        return self.rfile.read(n)

    # --- routes
    def end_headers(self):
        # The datasets change when a person is added: the page must not keep stale copies
        if self.path.startswith("/datasets/") or self.path.endswith(".json"):
            self.send_header("Cache-Control", "no-store")
        # The page holds all the code: the browser asks for it again on every load (a 304 when it hasn't changed),
        # so a rebuilt page shows without a hard reload
        elif self.path.split("?")[0] in ("/", "/index.html") or self.path.split("?")[0].endswith((".html", ".js", ".css")):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _agent_get(self, url):
        from cluster_analysis.agent import answer
        q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        try:
            if url.path == "/api/agent/status":
                return self._json(200, Agent.status())
            if url.path == "/api/agent/events":
                return self._json(200, Agent.events(q.get("job", ""), int(q.get("after") or 0)))
            if url.path == "/api/agent/answer":
                return self._json(200, answer.load(q.get("id", "")))
            if url.path == "/api/agent/report":
                # The conversation, or one turn, as a structured PDF (agent/report.py), downloaded by the person
                from cluster_analysis.agent import report
                sid, turn = q.get("session", ""), q.get("turn")
                if not re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{6}", sid) or (turn is not None and not str(turn).isdigit()):
                    return self._json(400, {"error": "No such conversation."})
                body = report.build(sid, None if turn is None else int(turn))
                name = report.filename(sid, None if turn is None else int(turn))
                self.send_response(200)
                self.send_header("Content-Type", "application/pdf")
                self.send_header("Content-Disposition", f'attachment; filename="{name}"')
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return None
            if url.path == "/api/agent/session":
                from cluster_analysis.agent import session as sess
                s = sess.Session.load(q.get("id", ""))
                from cluster_analysis.agent import converse
                for t in s.turns:  # answers saved before the calls and the headline existed
                    try:
                        if any(x.get("source") != "score" and "calls" not in x for x in t.get("written") or []):
                            converse.attach_calls(s.person, t["written"], t.get("answer"))
                        if "hero" not in t:
                            t["hero"] = converse.genotype_hero(s.person, t.get("question"), t.get("answer"), t.get("written"))
                    except Exception:
                        pass
                return self._json(200, {"id": s.id, "person": s.person, "turns": s.turns})
            if url.path == "/api/agent/sessions":
                from cluster_analysis.agent import session as sess
                return self._json(200, {"sessions": sess.listing()})
            if url.path == "/api/agent/fill":
                return self._json(200, answer.fill(q.get("id", ""), q.get("person", "")))
        except (KeyError, FileNotFoundError):
            return self._json(404, {"error": "Not found."})
        except (ValueError, SystemExit) as e:
            return self._json(400, {"error": str(e)})
        return self._json(404, {"error": "unknown"})

    def _agent_post(self, path, req):
        from cluster_analysis.agent import run
        if path == "/api/agent/key":
            key = str(req.get("key") or "").strip()
            if not re.fullmatch(r"sk-ant-[A-Za-z0-9_\-]{20,}", key):
                return self._json(400, {"error": "That doesn't look like an Anthropic API key (sk-ant-…)."})
            Agent.key = key
            if req.get("remember"):
                run.save_api_key(key)   # encrypted at rest (agent/keystore.py); never sent back to the page
            return self._json(200, {"ok": True})
        if path == "/api/agent/provider":
            # The model Ask runs on: which provider, its key (saved encrypted, never sent back), the models picked
            from cluster_analysis.agent import models, settings
            pid = req.get("provider")
            if pid not in ("anthropic", "claude-code", *models.PROVIDERS):
                return self._json(400, {"error": "Unknown provider."})
            base = str(req.get("base_url") or "").strip()
            if pid == "custom" and base and not re.fullmatch(r"https?://[^\s]{3,290}", base):
                return self._json(400, {"error": "The base URL must start with http:// or https://."})
            key = str(req.get("key") or "").strip()
            if key and pid in models.PROVIDERS:
                if not re.fullmatch(r"[\x21-\x7e]{8,400}", key):
                    return self._json(400, {"error": "That doesn't look like an API key."})
                models.save_key(pid, key)
            kw = {"provider": pid}
            for k in ("model", "small_model"):
                if k in req:
                    v = str(req.get(k) or "").strip()
                    if v and not re.fullmatch(r"[A-Za-z0-9._:/@\-]{1,200}", v):
                        return self._json(400, {"error": "That model name has characters a model id doesn't use."})
                    kw[k] = v or None
            if pid == "custom" and "base_url" in req:
                kw["base_url"] = base or None
            settings.set(**kw)
            return self._json(200, Agent.status())
        if path == "/api/agent/models":
            from cluster_analysis.agent import models
            pid = req.get("provider")
            if pid not in models.PROVIDERS:
                return self._json(400, {"error": "Unknown provider."})
            base = str(req.get("base_url") or "").strip() or None
            if base and not re.fullmatch(r"https?://[^\s]{3,290}", base):
                return self._json(400, {"error": "The base URL must start with http:// or https://."})
            try:
                return self._json(200, {"models": models.list_models(pid, key=str(req.get("key") or "").strip() or None, base=base)})
            except Exception as e:
                return self._json(400, {"error": str(e)[:300]})
        if path == "/api/agent/forget":
            from cluster_analysis.agent import models
            if req.get("provider") in models.PROVIDERS:
                models.forget_key(req["provider"])
            return self._json(200, Agent.status())
        if path == "/api/agent/settings":
            from cluster_analysis.agent import settings
            return self._json(200, settings.set(share_results=req.get("share_results", False)))
        if path == "/api/agent/converse":
            question = str(req.get("question") or "").strip()
            if not 2 <= len(question) <= 2000:
                return self._json(400, {"error": "Ask a question of up to 2,000 characters."})
            person = str(req.get("person") or "")
            if not re.fullmatch(r"[A-Za-z0-9_\-]{1,32}", person):
                return self._json(400, {"error": "Choose a profile."})
            if not run.backend():
                return self._json(400, {"error": "Ask needs an AI model connected: an API key (Anthropic, OpenAI, Google Gemini, …) or Claude Code logged in."})
            sid = req.get("session") or None
            # The two profiles a child question is about (Ask's picker): one XX and one XY, checked in agent/pair.py
            pr = req.get("pair") if isinstance(req.get("pair"), dict) else {}
            pair = {k: str(pr.get(k) or "") for k in ("xx", "xy")}
            if not all(re.fullmatch(r"[A-Za-z0-9_\-]{1,32}", v) for v in pair.values()):
                pair = None
            return self._json(200, {"job": Agent.converse(question, person, sid, pair)})
        if path == "/api/agent/quick":
            question = str(req.get("question") or "").strip()
            if not 3 <= len(question) <= 2000:
                return self._json(400, {"error": "Ask a question of up to 2,000 characters."})
            person = str(req.get("person") or "")
            if not re.fullmatch(r"[A-Za-z0-9_\-]{1,32}", person):
                return self._json(400, {"error": "Choose a profile."})
            return self._json(200, {"job": Agent.quick(question, person)})
        if path == "/api/agent/ask":
            question = str(req.get("question") or "").strip()
            if not 3 <= len(question) <= 2000:
                return self._json(400, {"error": "Ask a question of up to 2,000 characters."})
            if not (Agent.key or run.backend()):
                return self._json(400, {"error": "Connect an API key, or install Claude Code and log in."})
            try:
                return self._json(200, {"job": Agent.ask(question, req.get("lang") if req.get("lang") in run.LANGS else "en")})
            except RuntimeError as e:
                return self._json(409, {"error": str(e)})
        if path == "/api/agent/stop":
            state = Agent.jobs.get(str(req.get("job")))
            if state:
                state["stop"] = True
            return self._json(200, {"ok": True})
        return self._json(404, {"error": "unknown"})

    def do_GET(self):
        Lifetime.touch()
        url = urllib.parse.urlparse(self.path)
        if url.path.startswith("/api/agent/"):
            if not self._local():
                return self._json(403, {"error": "local only"})
            return self._agent_get(url)
        if url.path == "/api/profile/scoring":
            if not self._local():
                return self._json(403, {"error": "local only"})
            pid = urllib.parse.parse_qs(url.query).get("id", [""])[0]
            if not pipeline.ID_RE.match(pid):
                return self._json(400, {"error": "no such person"})
            from cluster_analysis.inheritance import predict
            from cluster_analysis import profiles
            p = next((x for x in profiles.load() if x["id"] == pid), {})
            try:
                with open(os.path.join(pipeline.STATE_DIR, f"scoring-{pid}.json"), encoding="utf-8") as f:
                    job = json.load(f)
            except (OSError, ValueError):
                job = None
            return self._json(200, {"id": pid, "scoring": predict.scoring_of(p), "lite": bool(p.get("lite")), "job": job})
        if url.path in ("/api/fertility/report", "/api/fertility/report.pdf"):
            # The report's state, or the PDF itself (inline: the browser opens it in a tab). GET, so a link can open it;
            # the Host check keeps other sites out
            if not self._local():
                return self._json(403, {"error": "local only"})
            pid = urllib.parse.parse_qs(url.query).get("id", [""])[0]
            if not pipeline.ID_RE.match(pid):
                return self._json(400, {"error": "no such person"})
            if url.path == "/api/fertility/report":
                return self._json(200, FertilityReport.status(pid))
            from cluster_analysis.fertility import report
            path = os.path.join(report.reports_dir(pid), report.PDF)
            if report.refuse(pid) or not os.path.exists(path):
                return self._json(404, {"error": "No report yet."})
            data = open(path, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", f'inline; filename="fertility_report_{pid}.pdf"')
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return
        if url.path == "/api/updates":
            if not self._local():
                return self._json(403, {"error": "local only"})
            return self._json(200, Updates.status())
        if url.path == "/api/setup":
            if not self._local():
                return self._json(403, {"error": "local only"})
            return self._json(200, Setup.status())
        if url.path == "/api/results":
            # One person's results file, as a download (explorer/results.py). GET, so a link can save it; the Host
            # check keeps other sites out, and a cross-site link could only make the browser save it, never read it
            if not self._local():
                return self._json(403, {"error": "local only"})
            from cluster_analysis.explorer import results
            pid = urllib.parse.parse_qs(url.query).get("id", [""])[0]
            if not pipeline.ID_RE.match(pid):
                return self._json(400, {"error": "no such person"})
            path = os.path.join(UPLOADS, f"{pid}{results.SUFFIX}")
            os.makedirs(UPLOADS, exist_ok=True)
            try:
                results.export(pid, path)
            except SystemExit as e:
                return self._json(404, {"error": str(e)})
            data = open(path, "rb").read()
            os.remove(path)
            self.send_response(200)
            self.send_header("Content-Type", "application/gzip")
            self.send_header("Content-Disposition", f'attachment; filename="{pid}{results.SUFFIX}"')
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path.split("?")[0] == "/api/status":
            if not self._local():
                return self._json(403, {"error": "local only"})
            st = pipeline.status()
            for r in st["runs"]:
                r.pop("src", None)
            return self._json(200, {"enabled": True, **st, "busy": busy(), "profiles": [p["id"] for p in pipeline.profiles()],
                                    "shown": shown(), "samples": _samples()})
        return super().do_GET()

    def do_POST(self):
        Lifetime.touch()
        url = urllib.parse.urlparse(self.path)
        if not url.path.startswith("/api/") or not self._local() or self.headers.get("X-GX") != "1":
            return self._json(403, {"error": "not allowed"})
        try:
            if url.path == "/api/upload":
                name = urllib.parse.parse_qs(url.query).get("name", ["dna.csv"])[0]
                name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(name))[:80] or "dna.csv"
                data = self._body()
                if not data:
                    return self._json(400, {"error": "The file is empty."})
                token = secrets.token_hex(8)
                folder = os.path.join(UPLOADS, token)
                os.makedirs(folder, exist_ok=True)
                path = os.path.join(folder, name)
                open(path, "wb").write(data)
                try:
                    info = pipeline.inspect(path)
                except Exception as e:  # not a DNA file at all
                    return self._json(200, {"token": token, "info": {"file": name, "problems": [f"The file couldn't be read as a DNA file ({e})."]}})
                return self._json(200, {"token": token, "info": info})
            if url.path == "/api/results/import":
                from cluster_analysis.explorer import results
                data = self._body()
                folder = os.path.join(UPLOADS, secrets.token_hex(8))
                os.makedirs(folder, exist_ok=True)
                path = os.path.join(folder, "results.gz")
                open(path, "wb").write(data)
                try:
                    as_id = urllib.parse.parse_qs(url.query).get("as", [None])[0]
                    try:
                        pid = results.import_(path, as_id, {p["id"] for p in pipeline.profiles()})
                    except (OSError, EOFError, json.JSONDecodeError):
                        raise ValueError("This isn't a results file.")
                finally:
                    import shutil
                    shutil.rmtree(folder, ignore_errors=True)
                if busy():
                    return self._json(200, {"id": pid, "rebuild": False})
                spawn(["rebuild"])
                return self._json(200, {"id": pid, "rebuild": True})
            req = json.loads(self._body() or b"{}")
            if url.path in ("/api/ping", "/api/bye"):
                Lifetime.touch(str(req.get("page") or "")[:40] or None, bye=url.path == "/api/bye")
                return self._json(200, {"ok": True, "autostop": os.environ.get("DNA_AUTOSTOP") == "1",
                                        "working": Lifetime.working()})
            if url.path == "/api/quit":
                Lifetime.quit()
                return self._json(200, {"ok": True})
            if url.path == "/api/delete":
                pid = str(req.get("id") or "")
                if not pipeline.ID_RE.match(pid):
                    return self._json(400, {"error": "No such person."})
                out = pipeline.remove(pid)
                if out["rebuild"] and not busy():
                    spawn(["rebuild"])
                return self._json(200, out)
            if url.path == "/api/delete-all":
                if req.get("confirm") != "delete everything":
                    return self._json(400, {"error": "Not confirmed."})
                out = pipeline.remove_all()
                spawn(["rebuild"])
                return self._json(200, out)
            if url.path == "/api/profile/scoring":
                pid, scoring = str(req.get("id") or ""), str(req.get("scoring") or "")
                if not pipeline.ID_RE.match(pid) or scoring not in ("calls", "second"):
                    return self._json(400, {"error": "Unknown person or setting."})
                if busy():
                    return self._json(409, {"error": "A person is being added; try again when that is done."})
                spawn(["scoring", "--id", pid, "--scoring", scoring])
                return self._json(200, {"ok": True})
            if url.path == "/api/updates":
                try:
                    Updates.start(str(req.get("action") or ""), req.get("kind"))
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                return self._json(200, Updates.status())
            if url.path == "/api/fertility/report":
                pid = str(req.get("id") or "")
                if not pipeline.ID_RE.match(pid):
                    return self._json(400, {"error": "No such person."})
                if busy():
                    return self._json(409, {"error": "A person is being added; try again when that is done."})
                try:
                    FertilityReport.start(pid)
                except ValueError as e:
                    return self._json(400, {"error": str(e)})
                except RuntimeError as e:
                    return self._json(409, {"error": str(e)})
                return self._json(200, FertilityReport.status(pid))
            if url.path == "/api/setup/knowledge":
                Setup.start()
                return self._json(200, Setup.status())
            if url.path.startswith("/api/agent/"):
                return self._agent_post(url.path, req)
            if url.path in ("/api/samples", "/api/start", "/api/resume") and Updates.job.get("state") == "running":
                return self._json(409, {"error": "Updates are being installed; try again in a few minutes."})
            if url.path == "/api/samples":
                if busy():
                    return self._json(409, {"error": f"{busy()} is being added; one person at a time."})
                if not pipeline.samples()["available"]:
                    return self._json(400, {"error": "The sample family isn't included in this copy, or is added already."})
                spawn(["samples"])
                return self._json(200, {"ok": True})
            pid = str(req.get("id") or "")
            if url.path == "/api/start":
                folder = os.path.join(UPLOADS, re.sub(r"[^0-9a-f]", "", str(req.get("token"))))
                files = os.listdir(folder) if os.path.isdir(folder) else []
                if not files:
                    return self._json(400, {"error": "The uploaded file is gone; choose it again."})
                if not pipeline.ID_RE.match(pid):
                    return self._json(400, {"error": "A name can have letters, digits, _ and -, up to 32 characters."})
                if pid in {p["id"] for p in pipeline.profiles()}:
                    return self._json(400, {"error": f"There is already a profile named {pid}."})
                if busy():
                    return self._json(409, {"error": f"{busy()} is being added; one person at a time."})
                args = ["add", os.path.join(folder, files[0]), "--id", pid]
                if req.get("sex") in ("female", "male"):
                    args += ["--sex", req["sex"]]
                if req.get("lite"):
                    args += ["--lite"]
                spawn(args)
                return self._json(200, {"ok": True})
            run = pipeline.Run(pid).s if pipeline.ID_RE.match(pid) else None
            if not run:
                return self._json(404, {"error": "No such run."})
            if url.path == "/api/resume":
                if busy():
                    return self._json(409, {"error": f"{busy()} is being added; one person at a time."})
                reg = next((p for p in pipeline.profiles() if p["id"] == pid), None)
                src = os.path.join(ROOT, reg["dna"]) if reg else run.get("src")
                if not src or not os.path.exists(src):
                    return self._json(400, {"error": "The file isn't there any more; start again with the file."})
                spawn(["add", src, "--id", pid] + (["--sex", run["sex"]] if run.get("sex") else [])
                      + (["--lite"] if run.get("lite") else []))
                return self._json(200, {"ok": True})
            if url.path == "/api/cancel":
                if run.get("pid"):
                    kill_tree(run["pid"])
                r = pipeline.Run(pid)
                r.s.update(state="cancelled", ended=pipeline.now())
                for st in r.s["stages"]:
                    if st["state"] == "running":
                        st["state"] = "pending"
                r.save()
                return self._json(200, {"ok": True})
            if url.path == "/api/dismiss":
                if run.get("state") != "done":
                    return self._json(409, {"error": "Only a finished run is dismissed; an unfinished one is abandoned."})
                os.remove(pipeline.Run(pid).path)
                return self._json(200, {"ok": True})
            if url.path == "/api/abandon":
                if run.get("state") == "done":
                    return self._json(409, {"error": f"{pid} was added in full."})
                if run.get("state") == "running" and run.get("pid"):
                    kill_tree(run["pid"])
                    r = pipeline.Run(pid)
                    r.s.update(state="cancelled", ended=pipeline.now())
                    r.save()
                out = pipeline.abandon(pid)
                if out["rebuild"]:
                    spawn(["rebuild"])
                return self._json(200, out)
            return self._json(404, {"error": "unknown"})
        except ValueError as e:
            return self._json(400, {"error": str(e)})
        except Exception as e:
            return self._json(500, {"error": f"{type(e).__name__}: {e}"})


def make(directory, port):
    global SITE
    SITE = directory
    handler = functools.partial(Handler, directory=directory)
    # 127.0.0.1 only: the datasets hold genotypes. Inside a container the server must listen on its own network
    # (DNA_BIND_HOST=0.0.0.0), and the container publishes the port on the host's 127.0.0.1 only (compose.yaml)
    srv = http.server.ThreadingHTTPServer((os.environ.get("DNA_BIND_HOST", "127.0.0.1"), port), handler)
    Lifetime.server = srv
    if os.environ.get("DNA_AUTOSTOP") == "1":
        Lifetime.watch(srv)
    AutoUpdate.start()
    return srv
