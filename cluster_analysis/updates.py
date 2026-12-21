"""Updates: a signed feed that names the newest app and data packs, and the packs' install, switch and rollback.

    python -m cluster_analysis.updates status            # what is installed, and what the feed offers
    python -m cluster_analysis.updates install KIND      # download, verify and switch to the feed's pack
    python -m cluster_analysis.updates rollback KIND     # back to the pack the last install replaced

The feed (docs/architecture/updates.md) is feed.json next to feed.json.sig, an Ed25519 signature over feed.json's
exact bytes, made by scripts/release.py with a private key kept off the repository. The app holds only the public key
(cluster_analysis/update_key.pub) and trusts a feed only when the signature checks; every file it then downloads must
match the sha256 the feed gives for it, and every file in a pack the sha256 its own pack.json gives. So a copy of the
feed on any mirror is as good as the original, and a changed byte anywhere is refused.

Kinds:
  app          a new installer. On Windows it is downloaded and checked in the background and runs silently when the
               app closes (automatic updates, below); elsewhere the page says "Version X is out" and links to it.
  knowledge    the knowledge bundle (cluster_analysis/knowledge.py): its lookups are added to the cache.
  imputation   the imputation pack: data/reference/imputation/pack, replaced as a whole.
  references   the analysis references under data/reference (genome/references.json, tiers impute and analyse).
  panel        the full 1000 Genomes high-coverage panel imputation runs on (bref3, its site list, the European PGS
               reference): data/panel/1kGP_high_coverage_GRCh38 (genome/panel_root.py). About 5.1 GB in 5 parts, each
               under GitHub's 2 GB per file, 14 GB unpacked.

A files pack (imputation, references, panel) is a zip holding pack.json ({kind, version, root, files: {path: sha256}}) and
those files. It is unpacked beside the target, every file checked, and only then switched in: each file it replaces
is moved to data/packs/<kind>/previous/, and the record (data/packs/installed.json) lists what was added, so a
rollback puts the old files back and removes the new ones. A failed or stopped install leaves the old files in place.
A pack too large for one file (the panel) comes as parts: the feed lists each part's url, size and sha256, each part
is a zip with its own pack.json for the files it holds, and the parts are downloaded and unpacked one at a time (each
zip removed once its files are checked), then switched in together. A stopped install resumes at the first part not
yet unpacked.

Asking for the feed sends nothing but the request itself. Without DNA_UPDATE_URL (set by the installer build) nothing
is asked.
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.request
import zipfile

from cluster_analysis import version

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PACKS = os.path.join(DATA, "packs")
RECORD = os.path.join(PACKS, "installed.json")
PUBLIC_KEY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "update_key.pub")
FORMAT = 1
FILE_PACKS = {"imputation": "data/reference/imputation/pack", "references": "data/reference",
              "panel": "data/panel/1kGP_high_coverage_GRCh38"}
KINDS = ("app", "knowledge", *FILE_PACKS)
STALE = {"imputation": ["imputation", "analysis"], "panel": ["imputation", "analysis"], "references": ["analysis"],
         "knowledge": ["analysis"]}


class UpdateError(Exception):
    pass


# --- the feed ---------------------------------------------------------------------------------------------------

def public_key(path=None):
    """The Ed25519 key the feed must be signed with, or None when this build has none."""
    from cryptography.hazmat.primitives import serialization
    try:
        with open(path or PUBLIC_KEY, "rb") as f:
            return serialization.load_pem_public_key(f.read())
    except (OSError, ValueError):
        return None


def verify(body, sig_b64, key=None):
    """The feed parsed, if sig_b64 is a valid signature over body's bytes; UpdateError otherwise."""
    from cryptography.exceptions import InvalidSignature
    key = key or public_key()
    if key is None:
        raise UpdateError("this build has no update key, so it can't check a feed")
    try:
        key.verify(base64.b64decode(sig_b64.strip()), body)
    except (InvalidSignature, ValueError) as e:
        raise UpdateError("the update feed's signature does not check: it is not ours or it was changed") from e
    feed = json.loads(body)
    if feed.get("format") != FORMAT:
        raise UpdateError(f"feed format {feed.get('format')}, this app reads {FORMAT}: update the app first")
    return feed


def _get(url, timeout=30):
    if url.startswith("file:") or os.path.exists(url):
        path = url[5:] if url.startswith("file:") else url
        with open(path.lstrip("/") if re.match(r"^/[A-Za-z]:", path) else path, "rb") as f:
            return f.read()
    req = urllib.request.Request(url, headers={"User-Agent": f"{version.NAME}/{version.VERSION}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def feed_url():
    return os.environ.get("DNA_UPDATE_URL") or None


def fetch_feed(url=None, key=None):
    """The verified feed, or None without a feed URL."""
    url = url or feed_url()
    if not url:
        return None
    body = _get(url)
    sig = _get(url + ".sig").decode("ascii")
    return verify(body, sig, key)


def _join(base, url):
    """A pack's url, relative to the feed's own location unless absolute."""
    if re.match(r"^(https?|file):", url) or os.path.isabs(url):
        return url
    if re.match(r"^https?:", base):
        return base.rsplit("/", 1)[0] + "/" + url
    return os.path.join(os.path.dirname(base), url) if base else url


# --- what is installed ------------------------------------------------------------------------------------------

def record():
    try:
        with open(RECORD, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _save_record(rec):
    os.makedirs(PACKS, exist_ok=True)
    with open(RECORD + ".part", "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    os.replace(RECORD + ".part", RECORD)


def _pack_json(kind):
    try:
        with open(os.path.join(ROOT, FILE_PACKS[kind], "pack.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def installed_version(kind):
    """The version in place. For a files pack its own pack.json says it, not the record: an app installer may have put
    its bundled pack back since the last feed install."""
    if kind == "app":
        return version.VERSION
    if kind == "knowledge":
        from cluster_analysis import knowledge
        k = knowledge.installed()
        return k and k.get("version")
    man = _pack_json(kind)
    if man:
        return man.get("version") or man.get("built")   # build_pack.py's first pack has only its build date
    r = record().get(kind)
    return r and r["version"]


def _newer(a, b):
    """Whether version a is newer than b (dotted numbers or dates; None is oldest)."""
    if not a:
        return False
    if not b:
        return True
    return version._key(a.replace("-", ".")) > version._key(b.replace("-", "."))


def status(feed=None):
    """Per kind: installed version, the feed's, whether it is newer and installable by this app, and the stale steps
    the last install left for the people already added."""
    rec = record()
    out = {"feed": bool(feed_url()), "key": public_key() is not None, "kinds": {}, "stale": rec.get("_stale", [])}
    for kind in KINDS:
        have = installed_version(kind)
        offer = (feed or {}).get("app" if kind == "app" else "packs", {})
        offer = offer if kind == "app" else offer.get(kind)
        r = rec.get(kind) or {}
        row = {"installed": have, "previous": r.get("previous") if r.get("version") == have else None}
        if offer:
            row.update(offered=offer.get("version"), notes=offer.get("notes"), size=offer.get("size"),
                       newer=_newer(offer.get("version"), have),
                       fits=not offer.get("min_app") or not _newer(offer["min_app"], version.VERSION))
        out["kinds"][kind] = row
    return out


# --- install, switch, roll back ---------------------------------------------------------------------------------

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url, dest, want_sha, progress=None):
    """url to dest, resumed if a partial file is there, then checked against the feed's sha256."""
    if os.path.exists(dest) and sha256(dest) == want_sha:
        return dest
    if url.startswith("file:") or os.path.exists(url):
        src = url[5:] if url.startswith("file:") else url
        shutil.copyfile(src.lstrip("/") if re.match(r"^/[A-Za-z]:", src) else src, dest)
    else:
        from cluster_analysis import knowledge
        knowledge.fetch(url, dest, progress)
    if sha256(dest) != want_sha:
        os.remove(dest)
        raise UpdateError(f"{os.path.basename(dest)}: the download does not match the feed's checksum; try again")
    return dest


def _safe(name):
    """A pack member's path, refused when it could land outside its folder."""
    n = name.replace("\\", "/")
    if n.startswith("/") or re.match(r"^[A-Za-z]:", n) or ".." in n.split("/") or not n.strip("/"):
        raise UpdateError(f"pack member {name!r} is not a plain relative path")
    return n


def unpack(zpath, kind, stage):
    """The pack's manifest, its files unpacked under stage and each checked against it."""
    with zipfile.ZipFile(zpath) as z:
        man = json.loads(z.read("pack.json"))
        if man.get("kind") != kind or man.get("format", 1) != FORMAT:
            raise UpdateError(f"{os.path.basename(zpath)} is a {man.get('kind')} pack (format {man.get('format', 1)}), not {kind}")
        names = set(z.namelist()) - {"pack.json"}
        listed = {_safe(p) for p in man["files"]}
        if names != listed:
            raise UpdateError(f"{os.path.basename(zpath)}: its files and its pack.json disagree")
        for rel in sorted(listed):
            dest = os.path.join(stage, *rel.split("/"))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(rel) as r, open(dest, "wb") as w:
                shutil.copyfileobj(r, w, 1 << 20)
            if sha256(dest) != man["files"][rel]:
                raise UpdateError(f"{rel}: does not match the pack's checksum")
    return man


def switch(kind, stage, man):
    """Moves the staged files into place; each one replaced goes to data/packs/<kind>/previous/. Returns the record."""
    target = os.path.join(ROOT, FILE_PACKS[kind])
    prev_dir = os.path.join(PACKS, kind, "previous")
    if os.path.isdir(prev_dir):
        shutil.rmtree(prev_dir)
    os.makedirs(prev_dir)
    replaced, added = [], []
    rels = sorted(man["files"]) + ["pack.json"]
    with open(os.path.join(stage, "pack.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1)
    try:
        for rel in rels:
            dst = os.path.join(target, *rel.split("/"))
            if os.path.exists(dst):
                keep = os.path.join(prev_dir, *rel.split("/"))
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                os.replace(dst, keep)
                replaced.append(rel)
            else:
                added.append(rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.replace(os.path.join(stage, *rel.split("/")), dst)
    except OSError:
        _restore(target, prev_dir, replaced, [r for r in added if os.path.exists(os.path.join(target, *r.split("/")))])
        raise
    return {"replaced": replaced, "added": added}


def _restore(target, prev_dir, replaced, added):
    for rel in added:
        p = os.path.join(target, *rel.split("/"))
        if os.path.exists(p):
            os.remove(p)
    for rel in replaced:
        dst = os.path.join(target, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.replace(os.path.join(prev_dir, *rel.split("/")), dst)


def install(kind, feed=None, url=None, progress=None, log=print):
    """Downloads the feed's pack of this kind, checks it, switches to it. Returns its version."""
    if kind not in KINDS or kind == "app":
        raise UpdateError(f"{kind}: install the app with its installer")
    url = url or feed_url()
    feed = feed or fetch_feed(url)
    if not feed:
        raise UpdateError("no update feed is set (DNA_UPDATE_URL)")
    offer = feed.get("packs", {}).get(kind)
    if not offer:
        raise UpdateError(f"the feed offers no {kind} pack")
    if offer.get("min_app") and _newer(offer["min_app"], version.VERSION):
        raise UpdateError(f"{kind} {offer['version']} needs app {offer['min_app']} or newer; update the app first")
    work = os.path.join(PACKS, kind)
    os.makedirs(work, exist_ok=True)
    if offer.get("parts"):
        stage, man = _parts(kind, offer, url or "", work, progress, log)
        old = installed_version(kind)
        moved = switch(kind, stage, man)
        shutil.rmtree(stage, ignore_errors=True)
        new = {"version": man["version"], "previous": old, **moved}
        rec = record()
        new["installed"] = datetime.datetime.now().isoformat(timespec="seconds")
        rec[kind] = new
        rec["_stale"] = sorted(set(rec.get("_stale", [])) | set(STALE.get(kind, [])))
        _save_record(rec)
        log(f"{kind} {new['version']} installed" + (f" (was {new['previous']})" if new.get("previous") else ""))
        return new["version"]
    zpath = download(_join(url or "", offer["url"]), os.path.join(work, f"{kind}-{offer['version']}.zip"), offer["sha256"], progress)
    log(f"{kind} {offer['version']}: downloaded and checked")
    if kind == "knowledge":
        from cluster_analysis import knowledge
        prev = installed_version(kind)
        knowledge.install(zpath, expect_sha256=offer["sha256"], progress=progress)
        os.remove(zpath)
        new = {"version": offer["version"], "previous": prev}
    else:
        stage = os.path.join(work, "stage")
        if os.path.isdir(stage):
            shutil.rmtree(stage)
        man = unpack(zpath, kind, stage)
        if man.get("version") != offer["version"]:
            raise UpdateError(f"the pack says version {man.get('version')}, the feed {offer['version']}")
        old = installed_version(kind)
        moved = switch(kind, stage, man)
        shutil.rmtree(stage, ignore_errors=True)
        new = {"version": man["version"], "previous": old, **moved}
        os.remove(zpath)
    rec = record()
    new["installed"] = datetime.datetime.now().isoformat(timespec="seconds")
    rec[kind] = new
    rec["_stale"] = sorted(set(rec.get("_stale", [])) | set(STALE.get(kind, [])))
    _save_record(rec)
    log(f"{kind} {new['version']} installed" + (f" (was {new['previous']})" if new.get("previous") else ""))
    return new["version"]


def _parts(kind, offer, url, work, progress, log):
    """A pack in parts, downloaded and unpacked into one stage, part by part. Returns the stage and the merged
    manifest. A part already unpacked for this version (recorded in stage/parts.json) is not fetched again."""
    stage = os.path.join(work, "stage")
    done_path = os.path.join(stage, "parts.json")
    try:
        with open(done_path, encoding="utf-8") as f:
            done = json.load(f)
        if done.get("version") != offer["version"]:
            raise ValueError
    except (OSError, ValueError):
        shutil.rmtree(stage, ignore_errors=True)
        done = {"version": offer["version"], "parts": {}}
    os.makedirs(stage, exist_ok=True)
    left = [p for p in offer["parts"] if p["sha256"] not in done["parts"]]
    need = sum(p.get("unpacked", p["size"]) for p in left) + max((p["size"] for p in left), default=0) + 2 ** 30
    free = shutil.disk_usage(work).free
    if free < need:
        raise UpdateError(f"{kind}: needs {need / 1e9:.1f} GB free on {os.path.splitdrive(work)[0] or work}, "
                          f"{free / 1e9:.1f} GB is")
    n = len(offer["parts"])
    files = {}
    for i, part in enumerate(offer["parts"], 1):
        if part["sha256"] in done["parts"]:
            files.update(done["parts"][part["sha256"]])
            continue
        log(f"{kind} {offer['version']}: downloading part {i} of {n} ({part['size'] / 1e9:.1f} GB)")
        zpath = download(_join(url, part["url"]), os.path.join(work, f"{kind}-{offer['version']}.part{i}.zip"),
                         part["sha256"], progress)
        man = unpack(zpath, kind, stage)
        if man.get("version") != offer["version"]:
            raise UpdateError(f"part {i}: the pack says version {man.get('version')}, the feed {offer['version']}")
        if set(man["files"]) & set(files):
            raise UpdateError(f"part {i} repeats files of another part")
        os.remove(zpath)
        files.update(man["files"])
        done["parts"][part["sha256"]] = man["files"]
        with open(done_path + ".part", "w", encoding="utf-8") as f:
            json.dump(done, f)
        os.replace(done_path + ".part", done_path)
        log(f"{kind} {offer['version']}: part {i} of {n} checked and unpacked")
    os.remove(done_path)
    return stage, {"format": FORMAT, "kind": kind, "version": offer["version"],
                   "built": datetime.date.today().isoformat(), "files": files}


def rollback(kind, log=print):
    """Back to the files the last install of this kind replaced."""
    if kind not in FILE_PACKS:
        raise UpdateError(f"{kind}: no rollback (the knowledge bundle only adds lookups; the app has its installer)")
    rec = record()
    r = rec.get(kind)
    prev_dir = os.path.join(PACKS, kind, "previous")
    if not r or not os.path.isdir(prev_dir):
        raise UpdateError(f"nothing to roll back for {kind}")
    if installed_version(kind) != r["version"]:
        raise UpdateError(f"{kind}: the files in place are {installed_version(kind)}, not the {r['version']} the last "
                          "update installed (an app installer replaced them), so there is nothing of it to roll back")
    _restore(os.path.join(ROOT, FILE_PACKS[kind]), prev_dir, r.get("replaced", []), r.get("added", []))
    shutil.rmtree(prev_dir, ignore_errors=True)
    if r.get("previous"):
        rec[kind] = {"version": r["previous"], "previous": None, "installed": datetime.datetime.now().isoformat(timespec="seconds"),
                     "rolled_back_from": r["version"]}
    else:
        rec.pop(kind)
    rec["_stale"] = sorted(set(rec.get("_stale", [])) | set(STALE.get(kind, [])))
    _save_record(rec)
    log(f"{kind}: back to {r.get('previous') or 'the files before ' + r['version']}")
    return r.get("previous")


def recompute_commands(stale=None):
    """The commands that make the people's results again on the installed data: a new imputation pack re-imputes
    everyone added with imputation (lite people have none), then every analysis step runs and the site is rebuilt."""
    from cluster_analysis import profiles
    stale = record().get("_stale", []) if stale is None else stale
    py = [sys.executable, "-m"]
    cmds = []
    if "imputation" in stale:
        cmds += [py + ["genome.impute", p["dna"]] for p in profiles.load() if p.get("dna") and not p.get("lite") and not p.get("imported")]
    if stale:
        cmds += [py + ["cluster_analysis.profiles", "run"], py + ["cluster_analysis.pipeline", "rebuild"]]
    return cmds


def recomputed():
    """The people's results were made again on the current data: the stale mark goes."""
    rec = record()
    if rec.pop("_stale", None) is not None:
        _save_record(rec)


# --- automatic updates ------------------------------------------------------------------------------------------
# The server (explorer/server.py AutoUpdate) asks the feed shortly after it starts and every few hours, installs the
# data packs this plan names as soon as nothing else is working, recomputes, and downloads a newer app's installer,
# which runs when the app closes (a running server holds the program's files).

AUTO_KINDS = ("knowledge", "references", "imputation", "panel")
WINDOWS = os.name == "nt"   # only the Windows installer puts itself in


def app_dir():
    return os.path.join(PACKS, "app")


def installing_marker():
    """data/packs/app/installing.json: written when an installer is started, read by the launcher (an app started
    while the installer runs would hold the files it replaces) and by the server's next start (did it work?)."""
    return os.path.join(app_dir(), "installing.json")


def auto_enabled():
    """On in a copy with a feed (the installer build sets DNA_UPDATE_URL) unless DNA_AUTO_UPDATE=0."""
    return bool(feed_url()) and os.environ.get("DNA_AUTO_UPDATE", "1") != "0"


def auto_plan(feed):
    """The packs to install now, in order: newer than the files in place and fit for this app. The panel is optional
    (a 14 GB download the person chose), so it is updated only where one is installed."""
    kinds = status(feed)["kinds"]
    plan = []
    for kind in AUTO_KINDS:
        r = kinds.get(kind) or {}
        if kind == "panel" and not r.get("installed"):
            continue
        if r.get("newer") and r.get("fits"):
            plan.append(kind)
    return plan


def app_offer(feed):
    """The feed's newer app for this system, {version, url, size, sha256}, or None. Only Windows installs itself: the
    Linux tarball is unpacked by hand."""
    app = (feed or {}).get("app") or {}
    f = app.get("windows") if WINDOWS else None
    if not f or not f.get("url") or not f.get("sha256") or not _newer(app.get("version"), version.VERSION):
        return None
    return {"version": app["version"], "url": f["url"], "size": f.get("size"), "sha256": f["sha256"]}


def installer_path(offer):
    return os.path.join(app_dir(), f"{version.NAME}-{offer['version']}-setup.exe")


def fetch_installer(feed, url=None, progress=None, log=print):
    """Downloads the newer app's installer into data/packs/app/ (resumed if interrupted) and checks it against the
    signed feed's sha256. Older installers there are removed. Returns its path, or None when there is no newer app."""
    offer = app_offer(feed)
    if not offer:
        return None
    os.makedirs(app_dir(), exist_ok=True)
    dest = installer_path(offer)
    for name in os.listdir(app_dir()):
        p = os.path.join(app_dir(), name)
        if name.endswith("-setup.exe") and p != dest:
            os.remove(p)
    download(_join(url or feed_url() or "", offer["url"]), dest, offer["sha256"], progress)
    log(f"app {offer['version']}: installer downloaded and checked")
    return dest


def ready_installer(feed):
    """The downloaded installer for the feed's newer app, checked again (a file on disk can change), or None."""
    offer = app_offer(feed)
    if not offer:
        return None
    path = installer_path(offer)
    return path if os.path.exists(path) and sha256(path) == offer["sha256"] else None


def failed_installs(ver):
    """How many times the installer for ver was started without the app coming back as ver."""
    try:
        with open(os.path.join(app_dir(), "attempts.json"), encoding="utf-8") as f:
            return json.load(f).get(ver, 0)
    except (OSError, ValueError):
        return 0


def run_installer(path, ver, logs):
    """Starts the installer silently and returns at once; the caller then stops the server. The installer's first step
    stops the server with `launch.py --stop`, which ends the server's whole process tree, so the installer is started
    through `cmd /c start`: its parent is cmd, which exits at once, and the installer is in no tree of the server's."""
    os.makedirs(logs, exist_ok=True)
    attempts = os.path.join(app_dir(), "attempts.json")
    try:
        with open(attempts, encoding="utf-8") as f:
            seen = json.load(f)
    except (OSError, ValueError):
        seen = {}
    seen[ver] = seen.get(ver, 0) + 1
    with open(attempts, "w", encoding="utf-8") as f:
        json.dump(seen, f)
    with open(installing_marker(), "w", encoding="utf-8") as f:
        json.dump({"version": ver, "from": version.VERSION, "installer": path,
                   "started": datetime.datetime.now().isoformat(timespec="seconds")}, f)
    import subprocess
    args = [path, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", "/LOG=" + os.path.join(logs, "update.log")]
    subprocess.Popen(["cmd", "/c", "start", "", *args], cwd=app_dir(), stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, creationflags=0x08000000)


def after_install():
    """At the server's start: the outcome of an installer started before it, or None. The marker goes, and so does
    the installer once the app is that version (a failed one stays, and is retried at most twice)."""
    try:
        with open(installing_marker(), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    os.remove(installing_marker())
    ok = not _newer(m.get("version"), version.VERSION)
    if ok:
        for name in os.listdir(app_dir()):
            if name.endswith("-setup.exe") or name == "attempts.json":
                os.remove(os.path.join(app_dir(), name))
    return {"version": m.get("version"), "from": m.get("from"), "ok": ok}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["status", "install", "rollback"])
    ap.add_argument("kind", nargs="?", choices=KINDS)
    a = ap.parse_args()
    try:
        if a.cmd == "status":
            feed = fetch_feed()
            print(json.dumps(status(feed), indent=1))
        elif a.cmd == "install":
            install(a.kind)
        else:
            rollback(a.kind)
    except UpdateError as e:
        sys.exit(f"❌ {e}")


if __name__ == "__main__":
    main()
