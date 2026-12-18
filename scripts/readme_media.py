"""The README's clips: the explorer used by a scripted pointer in headless Chrome, saved as animated WebP in docs/media/.

    python scripts/readme_media.py --url http://127.0.0.1:8010 [CLIP ...]     # every clip, or the ones named
    python scripts/readme_media.py --list
    python scripts/readme_media.py --figures                                   # docs/media/src/*.html -> <name>-dark.png, <name>-light.png

Only ever record from an install that holds the sample family alone (the 1000 Genomes CEU trio: XX_NA12892,
XY_NA12891, XX_NA12878, public samples; CLAUDE.md): the page shows every profile's name in its switcher. The
script refuses a server with any other profile. Chrome runs headless (no window, nothing of the screen is
captured); the frames come from the DevTools screencast. Needs websocket-client and Pillow.
"""
import argparse
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import websocket
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "docs", "media")
TRIO = {"XX_NA12892", "XY_NA12891", "XX_NA12878"}
W, H = 1280, 800        # the page's size; the clip is scaled to SCALE of it
SCALE = 0.875
FPS = 12


class Chrome:
    def __init__(self, port=9341):
        from cluster_analysis.explorer import __main__ as ex
        chrome = next(c for c in ex.CHROME if os.path.exists(c) or not os.path.isabs(c))
        self.proc = subprocess.Popen([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--remote-debugging-port={port}",
                                      f"--user-data-dir={tempfile.mkdtemp()}", f"--window-size={W},{H}", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
                break
            except OSError:
                time.sleep(0.2)
        page = next(t for t in targets if t["type"] == "page")
        self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True)
        self.n, self.results, self.frames, self.lock = 0, {}, [], threading.Lock()
        threading.Thread(target=self._read, daemon=True).start()
        self.call("Page.enable")
        self.call("Emulation.setDeviceMetricsOverride", {"width": W, "height": H, "deviceScaleFactor": 1, "mobile": False})

    def _read(self):
        while True:
            try:
                m = json.loads(self.ws.recv())
            except Exception:   # noqa: BLE001  (the socket closed)
                return
            if m.get("method") == "Page.screencastFrame":
                p = m["params"]
                with self.lock:
                    self.frames.append((p["metadata"]["timestamp"], p["data"]))
                self.send("Page.screencastFrameAck", {"sessionId": p["sessionId"]})
            elif "id" in m:
                self.results[m["id"]] = m

    def send(self, method, params=None):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params or {}}))
        return self.n

    def call(self, method, params=None, timeout=60):
        i, t0 = self.send(method, params), time.time()
        while i not in self.results and time.time() - t0 < timeout:
            time.sleep(0.02)
        return self.results.pop(i, {}).get("result", {})

    def js(self, code):
        r = self.call("Runtime.evaluate", {"expression": code, "returnByValue": True, "awaitPromise": True})
        if r.get("exceptionDetails"):
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", r["exceptionDetails"]))
        return r.get("result", {}).get("value")

    def close(self):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()


# The pointer and the moves, in the page. M.find(selector, text) is the first visible element that matches.
# Kept out of every clip: an earlier run's "ready" chip, and this computer's processor, memory and disk
PRIVACY = r"""
(() => {
  const st = document.createElement('style');
  st.textContent = `.gx-add-chip-ok, .gx-add-chip-bad { display: none !important; }
    .gx-add-machine > :not(.gx-add-mhead), .gx-add-mhead .gx-note, .gx-blur { filter: blur(6px); }`;
  document.head.appendChild(st);
  const mark = () => document.querySelectorAll('p.gx-add-detail').forEach(p => {
    if (/threads and .* GB of memory/.test(p.textContent)) p.classList.add('gx-blur');
  });
  new MutationObserver(mark).observe(document.body, {childList: true, subtree: true});
  mark();
})();
"""

HELPERS = r"""
window.M = (() => {
  const vis = (e) => !!(e.offsetParent || e.getClientRects().length) && getComputedStyle(e).visibility !== 'hidden';
  const find = (sel, re) => [...document.querySelectorAll(sel)].find((e) => vis(e) && (!re || new RegExp(re).test(e.textContent.trim())));
  const need = (sel, re) => { const e = find(sel, re); if (!e) throw new Error('not found: ' + sel + ' ' + (re || '')); return e; };
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const ease = (k) => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
  let px = innerWidth * .62, py = innerHeight * .55;
  const cur = document.createElement('div');
  cur.innerHTML = '<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l15 9-7 1.5L8.5 20z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
  Object.assign(cur.style, {position: 'fixed', left: 0, top: 0, zIndex: 2147483647, pointerEvents: 'none', transform: `translate(${px}px,${py}px)`, filter: 'drop-shadow(0 2px 3px rgba(0,0,0,.5))'});
  document.body.appendChild(cur);
  const glide = (x, y, ms) => new Promise((done) => {
    const x0 = px, y0 = py, t0 = performance.now();
    const f = (t) => { const k = ease(Math.min(1, (t - t0) / ms)); px = x0 + (x - x0) * k; py = y0 + (y - y0) * k;
      cur.style.transform = `translate(${px - 4}px,${py - 2}px)`; k < 1 ? requestAnimationFrame(f) : done(); };
    requestAnimationFrame(f);
  });
  const ripple = () => { const r = document.createElement('div');
    Object.assign(r.style, {position: 'fixed', left: px - 18 + 'px', top: py - 18 + 'px', width: '36px', height: '36px', borderRadius: '50%',
      border: '2px solid rgba(255,255,255,.85)', zIndex: 2147483646, pointerEvents: 'none', transition: 'transform .45s, opacity .45s'});
    document.body.appendChild(r); requestAnimationFrame(() => { r.style.transform = 'scale(1.6)'; r.style.opacity = '0'; }); setTimeout(() => r.remove(), 500); };
  const scrollY = (y1, ms) => new Promise((done) => {
    const y0 = scrollY_(), t0 = performance.now(); y1 = Math.max(0, Math.min(y1, document.documentElement.scrollHeight - innerHeight));
    const f = (t) => { const k = ease(Math.min(1, (t - t0) / ms)); scrollTo(0, y0 + (y1 - y0) * k); k < 1 ? requestAnimationFrame(f) : done(); };
    requestAnimationFrame(f);
  });
  const scrollY_ = () => window.scrollY;
  return {
    find, need, wait,
    // Scroll so the element's top sits at `at` px from the top of the window
    async show(sel, re, at = 90, ms = 1400) { const e = need(sel, re); await scrollY(e.getBoundingClientRect().top + scrollY_() - at, ms); },
    async by(dy, ms = 1400) { await scrollY(scrollY_() + dy, ms); },
    async top(ms = 900) { await scrollY(0, ms); },
    async point(sel, re, ms = 700) { const b = need(sel, re).getBoundingClientRect(); await glide(b.left + Math.min(b.width / 2, 60), b.top + b.height / 2, ms); },
    async click(sel, re, ms = 700) { await this.point(sel, re, ms); await wait(150); ripple(); const e = need(sel, re); e.click ? e.click() : e.dispatchEvent(new MouseEvent('click', {bubbles: true})); },
    async type(sel, text, per = 70) { const e = need(sel); e.focus(); for (const ch of text) { e.value += ch; e.dispatchEvent(new Event('input', {bubbles: true})); await wait(per); } },
    async choose(sel, value) { const e = need(sel); e.value = value; e.dispatchEvent(new Event('change', {bubbles: true})); },
    away() { glide(innerWidth - 40, innerHeight - 40, 600); },
  };
})();
"""


def tab(name):
    return [f"await M.click('[data-tab={name}]'); await M.wait(1800);"]


def profile(pid):
    return [f"await M.click('button', '^{pid}$'); await M.wait(1800);"]


# Each clip: where it starts and the moves, as JavaScript run in order; a number is a pause in seconds.
CLIPS = {
    "intro": {
        "about": "The Introduction: what the app reads, imputation, the results, step by step",
        "start": ["home"],
        "moves": [2.5, "await M.show('h3', '^What is imputation', 140, 1600);", 3.5, "await M.top(900);", 0.6]
                 + [x for i in (1, 2, 3, 4, 5) for x in ("await M.point('select.in-jump', null, 500);",
                                                          f"await M.choose('select.in-jump', '{i}');", 3.2)],
    },
    "clusters": {
        "about": "Clusters: a health theme, the stages of a cell's life, the risk per cancer",
        "start": ["clusters"],
        "moves": [2.0, "await M.show('h2', '^Life of a cell', 70, 1500);", 1.2,
                  "await M.click('*', '^Copying and dividing\\\\s*\\\\d+$');", 3.0,
                  "await M.show('h3', 'genetic risk per cancer', 70, 1500);", 1.0,
                  "await M.click('button.nt-tile', '^Colorectal cancer');", 1.5,
                  "await M.by(420, 1500);", 3.0],
    },
    "medicines": {
        "about": "Medicines: the drug genes, then one medicine with its guidelines and studies",
        "start": ["medicines"],
        "moves": [1.5, "await M.show('h2, h3', '^Drug genes', 70, 1300);", 2.5,
                  "await M.show('h2, h3', '^Medicines$', 70, 1300);", 0.6,
                  "await M.click('input.md-search');", "await M.type('input.md-search', 'simvastatin');", 2.0,
                  "await M.by(330, 1400);", 3.5],
    },
    "pathway": {
        "about": "Gene pathway: where a gene's protein acts in its chain of reactions, and the person's variant in it",
        "start": ["lifecycle"],
        "moves": [2.0, "await M.show('h3', '^For ABCB1 in', 60, 1400);", 3.0,
                  "await M.show('h2', '^Pathway$', 60, 1500);", 2.5,
                  "await M.click('button.lc-role', '^Atorvastatin');", 3.0,
                  "await M.by(500, 1500);", 3.0],
    },
    "biomarkers": {
        "about": "Biomarkers: the person's place on each trait, Top or Bottom N%, from one large study each",
        "start": ["biomarkers"],
        "moves": [1.5, "await M.by(1500, 2200);", 1.5, "await M.by(900, 1800);", 1.0,
                  "await M.click('summary', '^See the genes');", 2.5, "await M.by(350, 1200);", 2.5],
    },
    "fertility": {
        "about": "Fertility: the estimates, which follow the answers given; the report",
        "start": ["fertility"],
        "moves": [1.5, "await M.show('h2, h3', 'at a glance', 60, 1300);", 2.5,
                  "await M.show('h2, h3', '^About ', 60, 1300);", 0.5,
                  "await M.click('input', null);", "await M.type('input', '35', 160);", "document.activeElement.dispatchEvent(new Event('change', {bubbles: true}));", 1.0,
                  "await M.show('h2, h3', 'at a glance', 60, 1300);", 3.0,
                  "await M.show('h2, h3', '^Period pain', 60, 1500);", 3.0],
    },
    "inheritance": {
        "about": "Inheritance: a child of the trio's parents, trait by trait, and what each parent passes on",
        "start": ["inheritance"],
        "moves": [2.5, "await M.by(1300, 2000);", 1.5, "await M.by(900, 1600);", 1.0,
                  "await M.click('summary', '^See the genes and the possible');", 2.5, "await M.by(400, 1300);", 3.0],
    },
    "ask": {
        "about": "Ask: the introduction's recorded NA12878 conversation, replayed (no model is called)",
        "start": ["home"],
        "moves": [1.5, "await M.point('select.in-jump', null, 500);", "await M.choose('select.in-jump', '5');", 2.5,
                  "await M.show('button', '^Ask it and watch it work', 160, 1200);", 1.2,
                  "await M.click('button', '^Ask it and watch it work');", 26.0,
                  "await M.by(500, 1800);", 5.0],
    },
    "profiles": {
        "about": "One page per person: the same tab for the mother, the father and the daughter",
        "start": ["biomarkers"],
        "moves": [1.0, "await M.by(1500, 1500);", 1.0] + profile("XY_NA12891") + [2.0] + profile("XX_NA12878") + [2.5],
    },
}


def record(c, name, spec, base):
    c.call("Page.navigate", {"url": base + "/"})
    time.sleep(8)
    c.js(HELPERS)
    c.js(PRIVACY)
    c.js(f"document.querySelector('[data-tab={spec['start'][0]}]').click(); scrollTo(0, 0);")
    time.sleep(3)
    with c.lock:
        c.frames.clear()
    c.call("Page.startScreencast", {"format": "jpeg", "quality": 90, "everyNthFrame": 1})
    for m in spec["moves"]:
        if isinstance(m, (int, float)):
            time.sleep(m)
        else:
            c.js(f"(async () => {{ {m} }})()")
    time.sleep(0.6)
    c.call("Page.stopScreencast")
    time.sleep(0.4)
    with c.lock:
        frames = list(c.frames)
    return encode(frames, os.path.join(OUT, name + ".webp"))


def encode(frames, path):
    """The screencast's frames at their own timing, merged down to FPS, scaled and saved as a looping WebP."""
    step = 1000 / FPS
    imgs, durs, last = [], [], None
    for i, (ts, data) in enumerate(frames):
        nxt = frames[i + 1][0] if i + 1 < len(frames) else ts + 1.5
        d = (nxt - ts) * 1000
        if imgs and durs[-1] < step:   # too soon after the last frame kept: add its time to that one
            durs[-1] += d
            continue
        im = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
        imgs.append(im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS))
        durs.append(d)
    durs = [max(20, round(d)) for d in durs]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=durs, loop=0, quality=72, method=6)
    return len(imgs), sum(durs) / 1000, os.path.getsize(path)


def figures():
    """Each docs/media/src/<name>.html at 2x, in GitHub's dark and light themes (the page reads #light)."""
    c = Chrome()
    try:
        for f in sorted(os.listdir(os.path.join(OUT, "src"))):
            if not f.endswith(".html"):
                continue
            url = "file:///" + os.path.join(OUT, "src", f).replace(os.sep, "/")
            for theme in ("dark", "light"):
                c.call("Emulation.setDeviceMetricsOverride", {"width": 1600, "height": 900, "deviceScaleFactor": 2, "mobile": False})
                c.call("Page.navigate", {"url": url + "#" + theme})
                c.call("Page.reload")   # a new hash alone doesn't load the page again
                time.sleep(1.5)
                h = c.js("document.body.scrollHeight")
                c.call("Emulation.setDeviceMetricsOverride", {"width": 1600, "height": h, "deviceScaleFactor": 2, "mobile": False})
                time.sleep(0.5)
                out = os.path.join(OUT, f"{f[:-5]}-{theme}.png")
                with open(out, "wb") as fh:
                    fh.write(base64.b64decode(c.call("Page.captureScreenshot", {"format": "png"})["data"]))
                print(out, os.path.getsize(out) // 1024, "KB")
    finally:
        c.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="*")
    ap.add_argument("--url", default="http://127.0.0.1:8010")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--figures", action="store_true", help="render the figures in docs/media/src")
    a = ap.parse_args()
    if a.figures:
        return figures()
    if a.list:
        for k, v in CLIPS.items():
            print(f"{k:12} {v['about']}")
        return
    status = json.load(urllib.request.urlopen(a.url + "/api/status"))
    shown = set(status.get("shown") or []) | set(status.get("profiles") or []) | {r["id"] for r in status.get("runs") or []}
    if shown - TRIO - {r + "_demo" for r in TRIO}:
        sys.exit(f"{a.url} has profiles beyond the sample family ({', '.join(sorted(shown - TRIO))}): record from an install with the trio alone")
    c = Chrome()
    try:
        for name in a.clips or CLIPS:
            n, secs, size = record(c, name, CLIPS[name], a.url.rstrip("/"))
            print(f"{name}: {n} frames, {secs:.1f} s, {size / 1e6:.1f} MB")
    finally:
        c.close()


if __name__ == "__main__":
    main()
