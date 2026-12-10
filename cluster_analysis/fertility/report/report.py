"""The personal fertility report: a PDF per female profile, built from the fertility module's datasets.

    python -m cluster_analysis.fertility.report XX_1 [XX_NA12892 ...] [--age 34]
      -> data/output/cluster_analysis_GRCh38/profiles/<id>/reports/fertility_report.pdf
    ("Add a person", cluster_analysis/pipeline.py, runs it for each new female profile)

The general text of each chapter is a section of the notes (text/*.md) or written here, each statement cited; the
personal parts are computed from the profile's fertility datasets (the module's outputs), with the same estimates as
the Fertility tab (estimates.py). Which paper a citation means is a choice (citations.json); the records come from
PubMed through the lookup cache (pubmed.py). Before the PDF is written the whole text goes through
cluster_analysis/agent/language.py (no clinical advice), and every PMID cited must resolve to a record. Endometriosis
is chapter 7 (endometriosis.py). The PDF holds the person's results: it is written only into the profile's reports/
folder (data/output is git-ignored). How the whole process works: report_fertility.md.
"""
import argparse
import glob
import html
import json
import math
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
if not __package__:
    sys.path.insert(0, ROOT)
from cluster_analysis.fertility.report import charts as bp, estimates as E, pubmed, verify  # noqa: E402
from cluster_analysis.fertility.report import PROFILES, PDF, CHECK, refuse, reports_dir  # noqa: E402,F401

ab = bp.ab
from reportlab.graphics.shapes import Circle, Drawing, Group, Line, Polygon, PolyLine, Rect, String  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase.pdfmetrics import stringWidth  # noqa: E402
from reportlab.platypus import (CondPageBreak, KeepTogether, NextPageTemplate, PageBreak, Paragraph, Spacer,  # noqa: E402
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402

from cluster_analysis import version  # noqa: E402
from cluster_analysis.agent import language  # noqa: E402

S, CW, INK, MUTED, BLUE, LINE, PALE = ab.S, ab.CW, ab.INK, ab.MUTED, ab.BLUE, ab.LINE, ab.PALE
HER = bp.WARM
HER_PALE = colors.HexColor("#f6dfd5")
POP = BLUE
POP_PALE = colors.HexColor("#dfe4f8")
GREY = colors.HexColor("#9aa0b4")
GRID = bp.GRID
TEXT = os.path.join(HERE, "text")
NOTES = {"cycle": os.path.join(TEXT, "cycle_and_age.md"), "gen": os.path.join(TEXT, "genetics.md"),
         "extra": os.path.join(TEXT, "extra.md"), "story": os.path.join(TEXT, "cycle_story.md"),
         "out": os.path.join(TEXT, "outside.md"), "sex": os.path.join(TEXT, "sex.md")}
_t = bp._t


# --- the person's data ------------------------------------------------------------------------------------------------

def J(s, d=None):
    if s is None or s == "":
        return d
    if not isinstance(s, str):
        return s
    try:
        return json.loads(s)
    except ValueError:
        return d


def exact_pct(z):
    return 100 * E.phi(z)


def band(pct, more, less):
    """The user's rule: "Top N%" or "Bottom N%" from the exact percentile, with the trait's direction."""
    if pct >= 50:
        return f"Top {you(max(1, round(100 - pct)))}% · {more}"
    return f"Bottom {you(max(1, round(pct)))}% · {less}"


def impact_level(pct):
    return "high" if pct >= 8 else "modest" if pct >= 3 else "little"


class Person:
    def __init__(self, pid, age=None):
        self.id = pid
        self.age = age
        self.dir = os.path.join(PROFILES, pid)
        self.out = reports_dir(pid)   # what the report writes: the PDFs and their number checks
        L = lambda n: json.load(open(os.path.join(self.dir, n + ".json"), encoding="utf-8"))
        self.L = L
        meta = {t["id"]: t for t in json.load(open(os.path.join(ROOT, "cluster_analysis", "fertility", "scores.json"), encoding="utf-8"))["tests"]}
        self.scores = []
        for t in L("fer_tests"):
            m = J(t["markers"], [])[0]
            s = m.get("score") or {}
            tm = meta[t["id"]]
            sel = tm["selected"]
            r2 = sel.get("r2") if sel.get("kind") == "pgs" else (sel.get("impact") or {}).get("pct", 0) / 100
            imp = (sel.get("impact") or {}).get("pct") or 0
            pub = sel.get("publication") or {}
            row = {"id": t["id"], "name": tm["name"], "more": tm["words"]["more"], "less": tm["words"]["less"],
                   "higher": m.get("higher"), "z": s.get("z"), "used": s.get("used"), "variants": s.get("variants"),
                   "top": s.get("top") or [], "r2": r2, "impact": imp, "level": impact_level(imp), "track": tm["track"],
                   "study": f"{pub.get('author', '')} {pub.get('year', '')}".strip(), "pmid": str(pub.get("pmid") or "")}
            if row["z"] is not None:
                row["pct"] = exact_pct(row["z"])
                row["band"] = band(row["pct"], row["more"], row["less"])
            self.scores.append(row)
        self.score = {s["id"]: s for s in self.scores}
        # the user's rule (2026-12-07): a score whose GWAS impact is under 3% is not shown anywhere
        # the first period is a past, self-known event: its score feeds the menopause estimate but is not shown
        self.scores = [s for s in self.scores if s["impact"] >= 3 and s["id"] != "menarche"]
        self.shown = {s["id"] for s in self.scores}
        self.variants = L("fer_variants")
        self.var = {v["rsid"]: v for v in self.variants}
        self.read = {r["rsid"]: r for r in json.load(open(os.path.join(TEXT, "readability.json"), encoding="utf-8"))}
        self.impact = L("fd_impact")
        self.meno_rows = L("fer_meno")
        self.cyc_rows = L("fer_cycle")
        self.outside = L("fer_outside")
        self.frame = L("fer_frame")
        self.me = {r["trait"]: r for r in L("fer_meno_person")}
        self.me.update({r["trait"]: r for r in L("fer_cycle_person")})
        self.P = E.parts(self.meno_rows)
        self.meno = E.menopause(self.P, self.me)
        self.pop, self.est = self.meno[0], self.meno[-1]
        C = self.P["conception"]
        self.chance = E.Chance(C)
        self.st_pop = E.sterile(C)
        self.st_me = E.sterile(C, self.pop["cdf"], self.est["cdf"])
        self.pain = E.pain(self.cyc_rows, self.me, self.me.get("menarche"))
        self.what_if = self._what_if()

    # one variant: genotype, copies of the alt allele, how often each genotype occurs in Europeans
    def geno(self, rsid):
        v, r = self.var.get(rsid), self.read.get(rsid)
        if not v or not r or not v.get("genotype"):
            return None
        gt = v["genotype"]
        alt = r["alt"]
        n = gt.count(alt) if len(alt) == 1 else None
        f = r["eur_af"]
        freqs = {0: (1 - f) ** 2, 1: 2 * f * (1 - f), 2: f * f}
        return {"gt": gt, "alt": alt, "ref": r["ref"], "n": n, "freq": freqs.get(n), "freqs": freqs, "af": f,
                "read": v.get("read_text"), "r2": r.get("r2"), "tier": r.get("tier")}

    def baby(self, age, months, mine=True, ratio=1.0):
        return self.chance(age, months, self.st_me if mine else self.st_pop, ratio)

    def _what_if(self):
        """The studies' outside factors applied to her DNA estimate: what each moves, as on the tab when a box is
        answered. Not a reading of her life: the report has no answers."""
        f = self.P["factors"]
        out = []
        base = self.est
        for k, key, label in (("smoking", "current_20", "Smoking 20 or more a day (Zhu 2018)"),
                              ("smoking", "former", "Former smoker (Zhu 2018)"),
                              ("bmi", "obese", "BMI 30 or more (Zhu 2018)"),
                              ("bmi", "under", "BMI under 18.5 (Zhu 2018)"),
                              ("parity", "0", "No children (Mishra 2017)"),
                              ("parity", "2", "Two or more children (Mishra 2017)")):
            if k in f and key in f[k]["categories"]:
                st = E.menopause(self.P, self.me, {k: key})[-1]
                out.append({"label": label, "median": st["median"] - base["median"], "b40": st["b40"], "b45": st["b45"]})
        return out


# --- charts -------------------------------------------------------------------------------------------------------------

def legend(d, x, y, items, size=7.2):
    for name, col, kind in items:
        if kind == "none":
            _t(d, x, y + 0.5, name, size, "start", MUTED)
            x += stringWidth(name, "Body", size) + 20
            continue
        if kind == "dot":
            d.add(Circle(x + 4, y + 3, 3.4, fillColor=col, strokeColor=colors.white, strokeWidth=0.6))
        elif kind == "line":
            d.add(Line(x, y + 3, x + 12, y + 3, strokeColor=col, strokeWidth=1.8))
        else:
            d.add(Rect(x, y, 9, 7, fillColor=col, strokeColor=None))
        _t(d, x + 15, y + 0.5, name, size, "start", INK)
        x += stringWidth(name, "Body", size) + 30
    return x


def score_strip(p, width=CW):
    """Every score on one percentile axis: the ends in words, her mark in the warm colour."""
    rows = [s for s in p.scores if s.get("pct") is not None]
    rows.sort(key=lambda s: -abs(s["pct"] - 50))
    rh = 26
    h = len(rows) * rh + 44
    d = Drawing(width, h)
    x0, x1 = 50 * mm, width - 56 * mm
    sx = lambda v: x0 + (x1 - x0) * v / 100
    top = h - 20
    for v in (0, 25, 50, 75, 100):
        d.add(Line(sx(v), 18, sx(v), top + 2, strokeColor=GRID if v != 50 else GREY, strokeWidth=0.6 if v != 50 else 0.9,
                   strokeDashArray=None if v != 50 else [2, 2]))
    _t(d, sx(50), 8, "average", 6.8, "middle")
    for i, s in enumerate(rows):
        y = top - (i + 1) * rh + 9
        _t(d, x0 - 8, y + 4, s["name"], 7.8, "end", INK, "Semi")
        _t(d, x0 - 8, y - 5, f"GWAS impact {s['level']}", 6.4, "end")
        d.add(Rect(x0, y + 1, x1 - x0, 6, fillColor=PALE, strokeColor=None))
        _t(d, x0 + 2, y - 7, s["less"], 6.4, "start")
        _t(d, x1 - 2, y - 7, s["more"], 6.4, "end")
        d.add(Circle(sx(s["pct"]), y + 4, 4.4, fillColor=HER, strokeColor=colors.white, strokeWidth=1))
        b, w = s["band"].split(" · ")
        _t(d, x1 + 6, y + 3.5, b, 7.8, "start", HER, "Semi")
        _t(d, x1 + 6, y - 5, w, 6.8, "start", INK)
    legend(d, x1 + 6, 4, [("You", HER, "dot")])
    return d


def window_map(p, width=CW):
    """Her first period score against her menopause score: where the reproductive window starts and ends."""
    mz = p.score["menopause"]["z"]
    nz = p.score["menarche"]["z"]
    side = 170
    d = Drawing(width, side + 74)
    ox, oy = (width - side) / 2 - 20 * mm, 40
    lim = 3.4
    sx = lambda z: ox + side * (z + lim) / (2 * lim)
    sy = lambda z: oy + side * (z + lim) / (2 * lim)
    d.add(Rect(ox, oy, side, side, fillColor=colors.HexColor("#fbfbfe"), strokeColor=LINE))
    # the corners' names outside the box
    quad = {(-1, 1): ("Early start, late end:", "the longest window"), (1, 1): ("Late start,", "late end"),
            (-1, -1): ("Early start,", "early end"), (1, -1): ("Late start, early end:", "the shortest window")}
    for (qx, qy), lines in quad.items():
        for k, ln in enumerate(lines):
            x = ox if qx < 0 else ox + side
            y = (oy + side + 13 - k * 8.5) if qy > 0 else (oy - 9 - k * 8.5)
            _t(d, x, y, ln, 6.4, "start" if qx < 0 else "end", GREY)
    d.add(Line(sx(0), oy, sx(0), oy + side, strokeColor=GRID, strokeWidth=0.6))
    d.add(Line(ox, sy(0), ox + side, sy(0), strokeColor=GRID, strokeWidth=0.6))
    cx, cy = sx(max(-lim + 0.15, min(lim - 0.15, nz))), sy(max(-lim + 0.15, min(lim - 0.15, mz)))
    d.add(Circle(cx, cy, 5, fillColor=HER, strokeColor=colors.white, strokeWidth=1.2))
    _t(d, cx + (8 if nz < 1.5 else -8), cy - 3, "You", 8, "start" if nz < 1.5 else "end", HER, "Semi")
    _t(d, ox + side / 2, oy - 34, "first period score:  earlier  ←  →  later", 7.2, "middle", INK)
    g = Group(String(0, 0, "menopause score:  earlier  ←  →  later", fontName="Body", fontSize=7.2, fillColor=INK, textAnchor="middle"))
    g.transform = (0, 1, -1, 0, ox - 10, oy + side / 2)
    d.add(g)
    tx = ox + side + 16
    _t(d, tx, oy + side - 6, "First period", 7.4, "start", INK, "Semi")
    _t(d, tx, oy + side - 16, p.score["menarche"]["band"], 7.4, "start", HER)
    _t(d, tx, oy + side - 32, "Menopause", 7.4, "start", INK, "Semi")
    _t(d, tx, oy + side - 42, p.score["menopause"]["band"], 7.4, "start", HER)
    return d


def dots100(pairs, width=CW):
    """Grids of 100 women: [(label, share, colour)]."""
    n = len(pairs)
    cell = 9.2
    gw = cell * 10
    d = Drawing(width, gw + 34)
    gap = (width - n * gw) / (n + 1)
    for k, (lab, share, col, *mine) in enumerate(pairs):
        x0 = gap + k * (gw + gap)
        on = round(share * 100)
        for i in range(100):
            cx = x0 + (i % 10) * cell + cell / 2
            cy = 26 + (9 - i // 10) * cell + cell / 2
            d.add(Circle(cx, cy, cell * 0.36, fillColor=col if i < on else colors.HexColor("#e4e6ee"), strokeColor=None))
        _t(d, x0 + gw / 2, 12, lab, 7.4, "middle", INK, "Semi")
        val = f"{share * 100:.1f}"
        _t(d, x0 + gw / 2, 2, f"{you(val) if mine and mine[0] else val} in 100", 7.2, "middle", col, "Semi")
    return d


def waterfall(steps, unit, fmt, width=CW, lo=None, hi=None):
    """steps: [(label, value, kind)], kind pop | dna | what-if: the first a bar, the rest the change it makes."""
    rh = 18
    h = len(steps) * rh + 30
    d = Drawing(width, h)
    x0, x1 = 70 * mm, width - 30 * mm
    vals = [v for _, v, _ in steps]
    lo = min(vals) if lo is None else lo
    hi = max(vals) if hi is None else hi
    pad = (hi - lo) * 0.15 or 1
    lo, hi = lo - pad, hi + pad
    sx = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    for t in _ticks(lo, hi):
        _t(d, sx(t), 2, you(f"{t:g}{unit}"), 6.6, "middle")
        d.add(Line(sx(t), 12, sx(t), h - 14, strokeColor=GRID, strokeWidth=0.4))
    prev = None
    for i, (lab, v, kind) in enumerate(steps):
        y = h - 18 - (i + 1) * rh + 6
        _t(d, x0 - 8, y + 2, lab if kind == "pop" else you(lab), 7.4, "end", INK)
        col = POP if kind == "pop" else HER if kind == "dna" else GREY
        if prev is None:
            d.add(Circle(sx(v), y + 5, 3.6, fillColor=col, strokeColor=None))
        else:
            a, b = sorted((prev, v))
            d.add(Rect(sx(a), y + 1, max(1.2, sx(b) - sx(a)), 8, fillColor=col, strokeColor=None))
            d.add(Line(sx(prev), y + 13, sx(prev), y + 9, strokeColor=GREY, strokeWidth=0.5))
        txt = fmt(v) + ("" if prev is None else f"  ({sign(v - prev)}{fmt(abs(v - prev)).strip()})")
        _t(d, max(sx(v), sx(prev) if prev is not None else 0) + 6, y + 2, txt if kind == "pop" else you(txt), 7.2, "start", INK, "Semi")
        prev = v
    return d


def sign(x):
    return "+" if x >= 0 else "−"


def _ticks(lo, hi, n=5):
    span = hi - lo
    step = 10 ** math.floor(math.log10(span / n))
    for m in (1, 2, 2.5, 5, 10):
        if span / (step * m) <= n:
            step *= m
            break
    a = math.ceil(lo / step) * step
    out = []
    while a <= hi + 1e-9:
        out.append(round(a, 6))
        a += step
    return out


def area_chart(series, xlab, ylab, xa, xb, ya, yb, width=CW, h=160, xticks=None, yticks=None, yfmt=None, marks=(),
               shade=None, logy=False, key=None):
    """Lines (and filled areas): series = [(pts, colour, width, dash, fill)]."""
    d = Drawing(width, h)
    x0, x1, y0, y1 = 46, width - 14, 28, h - 16
    sx = lambda v: x0 + (x1 - x0) * (v - xa) / (xb - xa)
    if logy:
        sy = lambda v: y0 + (y1 - y0) * (math.log10(max(v, ya)) - math.log10(ya)) / (math.log10(yb) - math.log10(ya))
    else:
        sy = lambda v: y0 + (y1 - y0) * (min(max(v, ya), yb) - ya) / (yb - ya)
    for t in yticks or []:
        d.add(Line(x0, sy(t), x1, sy(t), strokeColor=GRID, strokeWidth=0.6))
        _t(d, x0 - 5, sy(t) - 2.5, yfmt(t) if yfmt else f"{t:g}", 6.8, "end")
    for t in xticks or []:
        _t(d, sx(t), y0 - 11, f"{t:g}", 6.8, "middle")
        d.add(Line(sx(t), y0, sx(t), y0 - 3, strokeColor=GREY, strokeWidth=0.5))
    if shade:
        a, b, col = shade
        d.add(Rect(sx(a), y0, sx(b) - sx(a), y1 - y0, fillColor=col, strokeColor=None))
    _t(d, (x0 + x1) / 2, 3, xlab, 7, "middle")
    g = Group(String(0, 0, ylab, fontName="Body", fontSize=7, fillColor=MUTED, textAnchor="middle"))
    g.transform = (0, 1, -1, 0, 9, (y0 + y1) / 2)
    d.add(g)
    for pts, col, w, dash, fill in series:
        pts = [(x, y) for x, y in pts if xa <= x <= xb]
        if fill:
            d.add(Polygon([sx(pts[0][0]), y0] + [c for x, y in pts for c in (sx(x), sy(y))] + [sx(pts[-1][0]), y0],
                          fillColor=fill, strokeColor=None))
        d.add(PolyLine([c for x, y in pts for c in (sx(x), sy(y))], strokeColor=col, strokeWidth=w,
                       strokeDashArray=dash))
    for m in marks:
        mx, my, text, col = m[:4]
        side = m[4] if len(m) > 4 else ("left" if sx(mx) > x1 - 110 else "right")
        d.add(Circle(sx(mx), sy(my), 3, fillColor=col, strokeColor=colors.white, strokeWidth=0.8))
        tw = stringWidth(text, "Semi", 7.2)
        tx = sx(mx) - 6 - tw if side == "left" else sx(mx) + 6
        d.add(Rect(tx - 1.5, sy(my) + 2, tw + 3, 9.5, fillColor=colors.Color(1, 1, 1, 0.85), strokeColor=None))
        _t(d, tx, sy(my) + 4, text, 7.2, "start", INK, "Semi")
    d.add(Line(x0, y0, x1, y0, strokeColor=GREY, strokeWidth=0.6))
    if key:
        legend(d, x0 + 6, h - 10, key)
    return d


def genotype_bars(p, rsid, labels, width=CW):
    """How often each genotype occurs in Europeans, hers marked."""
    g = p.geno(rsid)
    if not g or g["n"] is None:
        return None
    d = Drawing(width, 46)
    x0, x1 = 44 * mm, width - 4
    _t(d, 0, 26, labels.get("title", rsid), 7.8, "start", INK, "Semi")
    cx = x0
    for n in (0, 1, 2):
        f = g["freqs"][n]
        w = max(2, (x1 - x0) * f)
        mine = n == g["n"]
        d.add(Rect(cx, 22, w, 14, fillColor=HER if mine else POP_PALE, strokeColor=colors.white, strokeWidth=0.8))
        if w > 30:
            _t(d, cx + w / 2, 26, f"{f * 100:.0f}%", 7.2, "middle", colors.white if mine else INK, "Semi")
        cx += w
    # the genotypes named on one line under the bar, in the bar's order, so a thin slice never hides its name
    lx = x0
    for n in (0, 1, 2):
        mine = n == g["n"]
        lab = f"{labels.get(n, f'{n} copies of ' + g['alt'])} {g['freqs'][n] * 100:.1f}%" + (" (you)" if mine else "")
        _t(d, lx, 9, lab, 7, "start", HER if mine else MUTED, "Semi" if mine else "Body")
        lx += stringWidth(lab, "Semi" if mine else "Body", 7) + 16
    return d


def cycle_genes(p, width=CW):
    """The cycle at its measured mean lengths with, under each phase, the genes her variants change there."""
    sec = {r["section"]: r for r in p.impact}
    phases = [("Period", 0, 5, ["menstruation"]), ("Follicular phase", 5, 16.9, ["follicle", "steroids"]),
              ("Ovulation", 15.4, 18.4, ["ovulation"]), ("Luteal phase and implantation", 16.9, 29.3, ["luteal", "endometrium"])]
    rows_needed = 0
    for ids, span in ((["menstruation"], 5), (["follicle", "steroids", "ovulation"], 11.9), (["luteal", "endometrium"], 12.4)):
        n = len({g["gene"] for sid in ids if sec.get(sid) for g in J(sec[sid]["genes"], []) if g["items"]})
        perrow = max(1, int(((width - 12) * span / 29.3 - 6) // 46))
        rows_needed = max(rows_needed, min(5, math.ceil(n / perrow)))
    h = 70 + rows_needed * 15
    d = Drawing(width, h)
    x0, x1 = 6, width - 6
    sx = lambda day: x0 + (x1 - x0) * day / 29.3
    y = h - 46
    cols = [colors.HexColor("#e9b3a1"), PALE, colors.HexColor("#f2c9bb"), POP_PALE]
    for (name, a, b, _), c in zip(phases, cols):
        if name == "Ovulation":
            continue
        d.add(Rect(sx(a), y, sx(b) - sx(a), 22, fillColor=c, strokeColor=colors.white, strokeWidth=1))
        _t(d, (sx(a) + sx(b)) / 2, y + 8, name, 7.6, "middle", INK, "Semi")
    d.add(Line(sx(16.9), y - 6, sx(16.9), y + 30, strokeColor=HER, strokeWidth=1.4))
    _t(d, sx(16.9), y + 33, "Ovulation", 7.2, "middle", HER, "Semi")
    for day in (0, 5, 10, 15, 20, 25, 29.3):
        _t(d, sx(day), y + 26, f"{day:g}", 6.4, "middle")
    # gene columns
    cols_x = [(sx(0) + 2, sx(5) - 2), (sx(5) + 2, sx(16.9) - 4), (sx(16.9) + 4, sx(29.3) - 2)]
    groups = [["menstruation"], ["follicle", "steroids", "ovulation"], ["luteal", "endometrium"]]
    for (a, b), ids in zip(cols_x, groups):
        genes = []
        for sid in ids:
            r = sec.get(sid)
            if not r:
                continue
            for g in J(r["genes"], []):
                if g["items"] and g["gene"] not in [x[0] for x in genes]:
                    best = g.get("best") or "C"
                    carries = any((i.get("copies") or 0) > 0 for i in g["items"])
                    genes.append((g["gene"], best, carries))
        genes.sort(key=lambda x: (x[1], not x[2]))
        yy = y - 16
        perrow = max(1, int((b - a) // 46))
        for k, (gname, best, carries) in enumerate(genes[:perrow * 5]):
            cx = a + (k % perrow) * 46
            cy = yy - (k // perrow) * 15
            col = HER if (best == "A" and carries) else HER_PALE if carries else colors.HexColor("#eceef4")
            d.add(Rect(cx, cy, 43, 11, fillColor=col, strokeColor=None))
            _t(d, cx + 21.5, cy + 2.8, gname, 6.6, "middle", colors.white if col == HER else INK, "Semi")
    legend(d, x0, 4, [("Measured form you carry (grade A)", HER, "box"), ("You carry a linked variant (grade B)", HER_PALE, "box"),
                       ("Read, no effect allele", colors.HexColor("#eceef4"), "box")])
    return d


def flow(steps, width=CW, col=GREY):
    """A horizontal chain of boxes: [(title, line under)]."""
    n = len(steps)
    gap = 10
    bw = (width - gap * (n - 1)) / n
    d = Drawing(width, 62)
    for i, (title, sub) in enumerate(steps):
        x = i * (bw + gap)
        d.add(Rect(x, 22, bw, 30, fillColor=PALE, strokeColor=LINE, strokeWidth=0.6, rx=4, ry=4))
        _t(d, x + bw / 2, 39, title, 7.6, "middle", INK, "Semi")
        for k, ln in enumerate(sub.split("\n")):
            _t(d, x + bw / 2, 13 - k * 8.5, ln, 6.4, "middle", MUTED)
        if i < n - 1:
            ax = x + bw + 1
            d.add(Line(ax, 37, ax + gap - 2, 37, strokeColor=col, strokeWidth=1))
            d.add(Polygon([ax + gap - 2, 37, ax + gap - 6, 39.5, ax + gap - 6, 34.5], fillColor=col, strokeColor=None))
    _t(d, width, 56, "schematic", 6.4, "end", GREY)
    return d


def lean_map(p, leans, width=CW):
    """Speed against risk: the archetypes placed as the notes describe them (schematic), her DNA's lean marked."""
    side_w, side_h = width - 20, 190
    d = Drawing(width, side_h + 30)
    ox, oy = 26, 24
    sx = lambda v: ox + (side_w - 20) * (v + 1) / 2
    sy = lambda v: oy + (side_h - 20) * (v + 1) / 2
    d.add(Rect(ox, oy, side_w - 20, side_h - 20, fillColor=colors.HexColor("#fbfbfe"), strokeColor=LINE))
    d.add(Line(sx(0), oy, sx(0), oy + side_h - 20, strokeColor=GRID))
    d.add(Line(ox, sy(0), ox + side_w - 20, sy(0), strokeColor=GRID))
    arche = [("High-FSH, twin-prone", 0.65, 0.45, 0.16), ("Early reproductive ageing", 0.25, 0.05, 0.14),
             ("PCOS", -0.55, 0.55, 0.2), ("Endometriosis", -0.4, 0.4, 0.18), ("Low reserve, poor response", -0.7, -0.1, 0.14),
             ("Long cycle (low FSH)", -0.25, -0.45, 0.13), ("Late reproductive ageing", 0.3, -0.5, 0.14),
             ("Clotting-prone", 0.05, 0.75, 0.1), ("Fibroids", -0.15, 0.2, 0.13)]
    for name, x, y, r in arche:
        d.add(Circle(sx(x), sy(y), r * 60, fillColor=colors.Color(0.6, 0.63, 0.71, 0.18), strokeColor=GREY, strokeWidth=0.5))
        _t(d, sx(x), sy(y) - 2.5, name, 6.6, "middle", INK)
    right, top = ox + side_w - 20, oy + side_h - 20
    _t(d, ox + 4, top - 10, "slower, more risk", 6.8, "start", MUTED)
    _t(d, right - 4, top - 10, "faster, more risk", 6.8, "end", MUTED)
    _t(d, ox + 4, oy + 4, "slower, less risk", 6.8, "start", MUTED)
    _t(d, right - 4, oy + 4, "faster, less risk", 6.8, "end", MUTED)
    _t(d, (ox + right) / 2, 4, "slower to conceive  ←   speed   →  faster to conceive", 7.2, "middle", INK)
    g = Group(String(0, 0, "less risk  ←   pregnancy and condition risk   →  more risk", fontName="Body", fontSize=7.2, fillColor=INK, textAnchor="middle"))
    g.transform = (0, 1, -1, 0, ox - 10, oy + (side_h - 20) / 2)
    d.add(g)
    hx, hy = leans["xy"]
    cx, cy = sx(hx), sy(hy)
    d.add(Circle(cx, cy, 6, fillColor=HER, strokeColor=colors.white, strokeWidth=1.4))
    lab = "Your DNA's lean"
    tw = stringWidth(lab, "Semi", 8)
    # the label where it is furthest from the archetypes' circles and names
    spots = [(cx, cy + 10), (cx, cy - 19), (cx + tw / 2 + 10, cy - 4), (cx - tw / 2 - 10, cy - 4),
             (cx + tw / 2 + 10, cy + 12), (cx - tw / 2 - 10, cy - 20)]
    far = lambda pt: min(math.hypot(pt[0] - sx(x), pt[1] - sy(y)) - r * 60 for _, x, y, r in arche)
    lx, ly = max((pt for pt in spots if ox + tw / 2 < pt[0] < right - tw / 2 and oy < pt[1] < top - 10), key=far)
    d.add(Rect(lx - tw / 2 - 3, ly - 2.5, tw + 6, 11, fillColor=colors.white, strokeColor=HER, strokeWidth=0.6, rx=2, ry=2))
    _t(d, lx, ly, lab, 8, "middle", HER, "Semi")
    _t(d, (ox + right) / 2, top + 4, "archetypes: schematic, placed as the research notes describe them", 6.4, "middle", GREY)
    return d


def matrix(p, width=CW):
    """Markers a clinic reads (rows) against the readable genes (columns): a dot where a study in the GWAS Catalog or
    the variant cards links them, filled when she carries the linked allele."""
    markers = [("FSH", r"follicle stimulating|\bFSH\b"), ("LH", r"luteini|\bLH\b"), ("AMH", r"anti-?m[uü]llerian|\bAMH\b"),
               ("Cycle length", r"menstrual cycle|cycle length"), ("Testosterone, SHBG", r"testosterone|SHBG|sex hormone"),
               ("Menopause age", r"menopause"), ("PCOS", r"polycystic"),
               ("Endometriosis", r"endometriosis"), ("Twins", r"twin"), ("Clotting", r"thromb|embol|coagul|clot")]
    genes = []
    cells = {}
    for v in p.variants:
        gname = v["gene"]
        if gname not in genes:
            genes.append(gname)
        texts = [(g.get("trait") or "", g.get("copies")) for g in J(v.get("gwas"), [])]
        texts += [(s.get("sentence") or "", None) for s in J(v.get("studies"), [])]
        for mi, (mname, pat) in enumerate(markers):
            for txt, cp in texts:
                if re.search(pat, txt, re.I):
                    key = (mi, gname)
                    prev = cells.get(key, -1)
                    cells[key] = max(prev, cp if cp is not None else 0 if prev < 0 else prev)
    rh, cw_ = 15, (width - 38 * mm) / max(1, len(genes))
    h = len(markers) * rh + 40
    d = Drawing(width, h)
    x0 = 38 * mm
    for j, gname in enumerate(genes):
        _t(d, x0 + cw_ * (j + 0.5), h - 12, gname, 6.8, "middle", INK, "Semi")
    for i, (mname, _) in enumerate(markers):
        y = h - 28 - i * rh
        d.add(Line(x0, y - 4, width, y - 4, strokeColor=GRID, strokeWidth=0.4))
        _t(d, x0 - 6, y - 1, mname, 7.4, "end", INK)
        for j, gname in enumerate(genes):
            c = cells.get((i, gname))
            if c is None:
                continue
            cx = x0 + cw_ * (j + 0.5)
            if c > 0:
                d.add(Circle(cx, y + 1.5, 4, fillColor=HER, strokeColor=None))
            else:
                d.add(Circle(cx, y + 1.5, 3.6, fillColor=colors.white, strokeColor=POP, strokeWidth=1))
    legend(d, x0, 2, [("Linked; you carry the linked allele", HER, "dot"), ("Linked; you don't, or not stated", colors.white, "dot")])
    d.add(Circle(x0 + 4 + stringWidth("Linked; you carry the linked allele", "Body", 7.2) + 30, 5, 3.6, fillColor=colors.white, strokeColor=POP, strokeWidth=1))
    return d


def contributions(rows, unit, width=CW, label_w=44 * mm, more_less=None):
    """Signed horizontal bars around zero: [(label, value)]."""
    rh = 14
    h = len(rows) * rh + 26
    d = Drawing(width, h)
    x0, x1 = label_w + 44, width - 44     # room for the value labels on both sides
    m = max(abs(v) for _, v in rows) or 1
    mid = (x0 + x1) / 2
    sx = lambda v: mid + (x1 - x0) / 2 * v / m
    d.add(Line(mid, 14, mid, h - 4, strokeColor=GREY, strokeWidth=0.6))
    if more_less:
        _t(d, mid - 6, 2, f"← {more_less[0]}", 6.8, "end", HER)
        _t(d, mid + 6, 2, f"{more_less[1]} →", 6.8, "start", MUTED)
    for i, (lab, v) in enumerate(rows):
        y = h - 10 - (i + 1) * rh + 4
        _t(d, label_w, y + 1, lab, 7.2, "end", INK)
        a, b = sorted((mid, sx(v)))
        d.add(Rect(a, y - 1, max(1, b - a), 9, fillColor=HER if v < 0 else colors.HexColor("#e8a48a"), strokeColor=None))
        _t(d, sx(v) + (4 if v >= 0 else -4), y + 1, f"{sign(v)}{abs(v):.2f}{unit}", 6.8, "start" if v >= 0 else "end", INK)
    return d


def bars(rows, unit="", vmax=None, width=CW, label_w=70 * mm):
    """Horizontal bars with a colour per row: [(label, value, text, colour)]."""
    bh, gap = 12, 6
    h = len(rows) * (bh + gap) + 20
    d = Drawing(width, h)
    x0, x1 = label_w, width - 60
    vmax = vmax or max(r[1] for r in rows) * 1.1
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    for t in _ticks(0, vmax, 4):
        d.add(Line(sx(t), 12, sx(t), h - 4, strokeColor=GRID, strokeWidth=0.6))
        _t(d, sx(t), 3, f"{t:g}{unit}", 6.6, "middle")
    for i, (lab, v, txt, col) in enumerate(rows):
        y = h - 6 - (i + 1) * (bh + gap) + gap
        _t(d, x0 - 6, y + 3, lab, 7.6, "end", INK)
        d.add(Rect(x0, y, max(1, sx(v) - x0), bh, fillColor=col, strokeColor=None))
        _t(d, sx(v) + 4, y + 3, txt, 7.4, "start", INK, "Semi")
    return d


# --- notes -> flowables ---------------------------------------------------------------------------------------------

USED_TEXT = []      # every piece of text that goes into the PDF, for the language check and the references
CITES = {}          # PMID -> its number, in the order the report first cites it
FIGS = []           # (caption, drawn labels) of every figure, for the number check (verify.py)


def you(x):
    """A value computed from the person's DNA, marked so the number check (verify.py) does not look for it in a
    study; the marks are taken out before anything is printed (cite, figures)."""
    return f"\x03{x}\x04"


def bare(t):
    return t.replace("\x03", "").replace("\x04", "") if isinstance(t, str) else t


_NAMEYEAR = re.compile(r"\b((?:de\s+|te\s+|van\s+|Le\s+|[A-ZÀ-Ž][a-zà-ž]+\s+(?=[A-ZÀ-Ž][\w'’\-]+(?:\s+[A-Z]{1,3})?\s+(?:19|20)\d\d))?[A-ZÀ-Ž][\w'’\-]+)(?:\s+[A-Z]{1,3})?(?:\s+(?:&|and)\s+[A-Z][\w\-]+)?"
                       r"(?:\s+et al\.?)?\s+((?:19|20)\d\d)[a-z]?\b")
_JUNK = {"model", "curve", "decline", "fitted", "to", "and", "&", "the", "of", "moved", "your", "menopause", "estimate",
         "from", "in"}
_BYNAME = {}


CITATIONS = json.load(open(os.path.join(HERE, "citations.json"), encoding="utf-8"))


def _byname():
    """(surname, year) -> PMID: the choices of citations.json, and the names STUDY_PMIDS and the module's rows add."""
    if not _BYNAME:
        for k, pm in CITATIONS["general"].items():
            sur, yr = k.split("|")
            _BYNAME[(sur, yr)] = pm
        for name, pm in STUDY_PMIDS.items():
            if pm:
                au, yr = name.rsplit(" ", 1)
                for w in {au.split()[0], au.split()[-1]}:
                    _BYNAME[(w.lower(), yr)] = pm
    return _BYNAME


def _cite_part(part):
    """One part of a citation group -> (the PMIDs it names, the words it says besides)."""
    pms = re.findall(r"PMID\s+(\d+)", part)
    named = bool(pms)     # a PMID written out decides: the name beside it may also match another paper that year
    rest = re.sub(r",?\s*PMID\s+\d+", "", part)
    found = []
    for m in _NAMEYEAR.finditer(rest):
        sur = m.group(1).split()[-1].lower()
        pm = _byname().get((sur, m.group(2)))
        if pm or pms:
            found.append((m, pm))
    if not pms and not any(pm for _, pm in found):
        return [], part
    for m, pm in reversed(found):
        if pm and not named:
            pms.append(pm)
        rest = rest[:m.start()] + rest[m.end():]
    words = re.findall(r"[^\s,;:]+", rest)
    if all(w.lower().strip(".()") in _JUNK for w in words):
        rest = ""
    rest = re.sub(r"\s+", " ", rest).strip(" ,;:")
    return list(dict.fromkeys(pms)), rest


def cite(text):
    """The '(Author Year, PMID n; Other Year)' groups in a text -> markers \\x01n,m\\x02 that print as superscript
    numbers; the words a group says besides a citation stay. The original text stays in USED_TEXT."""
    def group(m):
        nums, keep = [], []
        for part in (x.strip() for x in m.group(1).split(";")):
            pms, rest = _cite_part(part)
            nums += [CITES.setdefault(pm, len(CITES) + 1) for pm in pms]
            if rest:
                keep.append(rest)
        if not nums:
            return m.group(0)
        mark = "\x01" + ",".join(str(n) for n in dict.fromkeys(nums)) + "\x02"
        return (f" ({'; '.join(keep)})" if keep else "") + mark
    return bare(re.sub(r"\s?\(([^()]*)\)", group, text))


SUP = "<super><font size='6.4' color='#c4572e'>\\1</font></super>"


def sup(text):
    """Markers -> superscript numbers, in text that is already ReportLab markup."""
    return re.sub(r"\x01([\d,]+)\x02", SUP, text)


_inline = ab.inline
ab.inline = lambda t: sup(_inline(t))


def _labels(d):
    """The strings drawn in a figure, their marks taken out as they are read (they are printed from the drawing)."""
    out = []

    def walk(n):
        if isinstance(n, String):
            out.append(n.text)
            n.text = bare(n.text)
        for c in getattr(n, "contents", None) or []:
            walk(c)
    walk(d)
    return out


def _figure_cited(d, caption=None):
    """ab.figure with the caption's citations as superscript numbers."""
    if d is None:
        return []
    FIGS.append((caption or "", _labels(d)))
    ab.FIGN[0] += 1
    out = [Spacer(1, 3), d]
    if caption:
        out.append(Paragraph(f"<b>Figure {ab.FIGN[0]}.</b> {sup(html.escape(cite(caption), quote=False))}", S["cap"]))
    else:
        out.append(Spacer(1, 7))
    return [KeepTogether(out)]


ab.figure = _figure_cited


def section(key, heading, upto=None, demote=0, drop=(), title=None):
    """A notes section by its heading line ('## Title' or '### Title'), up to the next heading of the same or a higher
    level (or up to the heading `upto`), rendered as the research PDFs render them; title renames its heading."""
    text = open(NOTES[key], encoding="utf-8").read()
    lines = text.split("\n")
    lvl = len(heading.split()[0])
    start = next(i for i, l in enumerate(lines) if l.strip() == heading)
    end = len(lines)
    for i in range(start + 1, len(lines)):
        m = re.match(r"^(#{1,6})\s", lines[i])
        if (upto and lines[i].strip() == upto) or (not upto and m and len(m.group(1)) <= lvl):
            end = i
            break
    chunk = "\n".join(lines[start:end])
    if title:
        chunk = heading.split()[0] + " " + title + chunk[len(lines[start]):]
    for d in drop:
        chunk = re.sub(d, "", chunk, flags=re.S)
    return render(chunk, os.path.basename(NOTES[key]), demote)


def render(chunk, name, demote=0):
    USED_TEXT.append(verify.PROSE + re.sub(r"\{\{.*?\}\}", "", chunk))     # written text: its numbers need a source
    chunk = cite(chunk)
    story, buf = [], []

    def flush():
        if buf:
            story.extend(ab.md_blocks("\n".join(buf), demote=demote))
            buf.clear()
    for line in chunk.split("\n"):
        m = bp.MARK.match(line.strip())
        if not m:
            buf.append(line)
            continue
        flush()
        kind, key, cap = m.groups()
        USED_TEXT.append(cap or "")
        if kind == "numbers":
            items = bp.NUMBERS[key]
            story += ab.numbers(items[:2]) + ab.numbers(items[2:])
        elif kind == "table":
            story += bp.readable_table()
        elif key == "forest":
            rows, lo, hi, xl = bp.FORESTS[name]
            story += ab.figure(bp.forest(rows, lo, hi, xlabel=xl), cap)
        else:
            fn = bp.CHARTS.get(key) or bp.GEN_CHARTS.get(key)
            story += ab.figure(fn(), cap)
    flush()
    return bp.split_tables(story)


def P(text, style="p"):
    USED_TEXT.append(re.sub(r"<[^>]+>", "", text))
    return Paragraph(sup(cite(text)), S[style] if isinstance(style, str) else style)


def fig(d, cap):
    USED_TEXT.append(cap)
    return ab.figure(d, cap)


IMAGES = os.path.join(HERE, "images")


def credits():
    p = os.path.join(IMAGES, "credits.json")
    return {c["file"]: c for c in json.load(open(p, encoding="utf-8"))} if os.path.exists(p) else {}


def stock(name, height, caption=None):
    """An openly licensed image from research/fertility/images (credits.json says where it is from), or nothing."""
    from reportlab.platypus import Image
    c = credits().get(name)
    path = os.path.join(IMAGES, name)
    if not c or not os.path.exists(path):
        return []
    img = Image(path)
    img.drawWidth, img.drawHeight = img.imageWidth * height / img.imageHeight, height
    if img.drawWidth > CW:
        img.drawWidth, img.drawHeight = CW, img.imageHeight * CW / img.imageWidth
    cap = (caption or "") + f" Image: {c['author'] or 'unknown'}, {c['licence']}, via Wikimedia Commons."
    return fig(img, cap.strip())


def h2(t, bookmark=True):
    p = Paragraph(html.escape(t), S["h2"])
    if bookmark:
        p._bookmark = (t, 1)
    return [CondPageBreak(40 * mm), p]


def h3(t):
    return [Paragraph(html.escape(t), S["h3"])]


BOX = ParagraphStyle("box", parent=S["p"], fontSize=9.2, leading=13, spaceAfter=3)
BOXH = ParagraphStyle("boxh", parent=S["kicker"], textColor=HER, spaceAfter=3)


def yours(title, lines):
    """The chapter's 'In your DNA' box: her results in words, in the warm colour."""
    USED_TEXT.extend(re.sub(r"<[^>]+>", "", l) for l in lines)
    cells = [[Paragraph(title, BOXH)]] + [[Paragraph(sup(cite(l)), BOX)] for l in lines]
    t = Table(cells, colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fdf4f0")), ("LINEBEFORE", (0, 0), (0, -1), 2.4, HER),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                           ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
    return [t, Spacer(1, 10)]


class Chapter(Paragraph):
    pass


def chapter(n, title, lede):
    USED_TEXT.append(lede)
    p = Chapter(html.escape(title), ParagraphStyle("ch", parent=S["h1"], fontSize=26, leading=31))
    p._bookmark = (f"{n}. {title}" if isinstance(n, int) else title, 0)
    p._chapter = title
    return [NextPageTemplate("body"), PageBreak(), Spacer(1, 4), ab.HR(),
            Paragraph(f"Chapter {n}" if isinstance(n, int) else n, S["kicker"]), p, Paragraph(lede, S["lede"])]


def tbl(rows, widths=None, size=8):
    USED_TEXT.extend(" | ".join(re.sub(r"<[^>]+>", "", str(c)) for c in r) for r in rows)   # a row: one unit
    rows = [[cite(c) if isinstance(c, str) else c for c in r] for r in rows]
    return [ab.table(rows, widths=widths, size=size), Spacer(1, 8)]


# --- what stands out: the person's own findings, ranked ------------------------------------------------------------

def pct_s(x, d=1):
    return f"{you(f'{x * 100:.{d}f}')}%"


def months(y):
    m = round(abs(y) * 12)
    return f"{you(m)} month{'s' if m != 1 else ''}"


def age_at(p, target, months_=12, mine=False, lo=25.0, hi=46.0):
    """The starting age at which the chance of a live birth within months_ falls to target."""
    a, b = lo, hi
    for _ in range(26):
        m = (a + b) / 2
        if p.baby(m, months_, mine) > target:
            a = m
        else:
            b = m
    return (a + b) / 2


def findings(p):
    """Everything notable in her results, each with how unusual it is (the share of women as far out or further)."""
    out = []
    for s in p.scores:
        if s.get("pct") is None:
            continue
        tail = min(s["pct"], 100 - s["pct"]) / 100
        out.append({"rare": tail * (1.0 if s["level"] != "little" else 2.5), "kind": "score", "id": s["id"],
                    "head": f"{s['name']}: {s['band']}",
                    "text": f"{s['name']} score from {you(format(s['used'], ','))} variants read ({s['study']}). The score "
                            f"explains about {you(format(s['r2'] * 100, '.1f'))}% of the differences between women (GWAS impact "
                            f"{s['level']})."})
    d_med = p.est["median"] - p.pop["median"]
    out.append({"rare": 0.3 if abs(d_med) < 0.3 else 0.12, "kind": "meno", "id": "meno",
                "head": f"Estimated menopause {p.est['median']:.1f}",
                "text": f"The studies' women: {you(format(p.pop['median'], '.1f'))}. Your DNA moves the middle of the estimate "
                        f"{months(d_med)} {'earlier' if d_med < 0 else 'later'}, and the chance of menopause before 45 from "
                        f"{pct_s(p.pop['b45'])} to {pct_s(p.est['b45'])} (Mishra 2017; Ruth 2021)."})
    a_pop = age_at(p, 0.5, 12, False)
    a_me = age_at(p, 0.5, 12, True)
    out.append({"rare": 0.13 if abs(a_me - a_pop) > 0.4 else 0.35, "kind": "clock", "id": "clock",
                "head": f"A one-year chance of a baby above one half until about {a_me:.1f}",
                "text": f"For the studies' women the chance of a live birth within a year of trying falls below 50% at a "
                        f"starting age of about {you(f'{a_pop:.1f}')}; with your menopause estimate, at about "
                        f"{you(f'{a_me:.1f}')}, "
                        f"{months(a_me - a_pop)} {'earlier' if a_me < a_pop else 'later'} (Habbema 2015 model, fitted to Leridon 2004)."})
    for rsid, title in (("rs6166", "FSHR N680S"), ("rs6025", "Factor V Leiden"), ("rs1799963", "Prothrombin G20210A"),
                        ("rs10835638", "FSHB −211G>T"), ("rs16991615", "MCM8"), ("rs2305957", "PLK4"),
                        ("rs1394205", "FSHR −29G>A")):
        g = p.geno(rsid)
        if not g or g["freq"] is None:
            continue
        out.append({"rare": g["freq"] * (0.6 if rsid in ("rs6025", "rs1799963") and g["n"] else 1.4), "kind": "geno", "id": rsid,
                    "head": f"{title}: {g['gt']}, a genotype {pct_s(g['freq'], 0)} of European women share",
                    "text": VARIANT_TEXT.get(rsid, lambda g: "")(g)})
    out.sort(key=lambda x: x["rare"])
    return out


def _fshr(g):
    ser = g["n"] == 0  # the reference C is Ser680 on the forward strand
    n_ser = 2 - g["n"]
    return (f"{n_ser} cop{'y' if n_ser == 1 else 'ies'} of Ser680. In women with two copies the cycle ran 2.3 days longer and FSH was "
            f"higher; more FSH was needed in IVF stimulation (Greb 2005; Perez Mayorga 2000)." if n_ser else
            "No copy of Ser680: the more common FSH receptor form in the studies' women (Greb 2005).")


VARIANT_TEXT = {
    "rs6166": _fshr,
    "rs6025": lambda g: ("One copy of factor V Leiden: clot risk 2.97-fold, and 34.7-fold with the pill (Alnor 2024; Vandenbroucke 1994)."
                         if g["n"] == 1 else "Two copies of factor V Leiden: clot risk 5.58-fold (Alnor 2024)." if g["n"] == 2 else
                         "No factor V Leiden: the clot risk of the studies' reference group (Alnor 2024)."),
    "rs1799963": lambda g: ("One copy of prothrombin G20210A: clot risk 2.21-fold (Alnor 2024)." if g["n"] else
                            "No prothrombin G20210A (Alnor 2024)."),
    "rs10835638": lambda g: (f"{you(g['n'])} cop{'y' if g['n'] == 1 else 'ies'} of the T allele that lowers FSH: longer cycles, later menopause "
                             "and less endometriosis in the studies (Ruth 2016; Laisk 2018)." if g["n"] else
                             "No copy of the T allele that lowers FSH (Ruth 2016)."),
    "rs16991615": lambda g: (f"{you(g['n'])} cop{'y' if g['n'] == 1 else 'ies'} of the MCM8 allele linked to higher AMH and later menopause "
                             "(Verdiesen 2022)." if g["n"] else "No copy of the MCM8 allele linked to higher AMH (Verdiesen 2022)."),
    "rs2305957": lambda g: f"{you(g['n'])} cop{'y' if g['n'] == 1 else 'ies'} of the PLK4 G allele, linked in early research to embryo aneuploidy of mitotic origin (McCoy 2015).",
    "rs1394205": lambda g: (f"{you(g['n'])} cop{'y' if g['n'] == 1 else 'ies'} of the T allele; women with GG had lower AMH and needed more FSH per egg (Čuš 2019)."),
    "rs314280": lambda g: f"{you(g['n'])} cop{'y' if g['n'] == 1 else 'ies'} of G; first period 1.2 months later per copy of the other allele (Sulem 2009).",
}


def lean(p):
    """Her DNA's lean on the speed and risk axes: the average of the scores the notes tie to each, in SDs, mapped to the
    map's -1..1 (a summary for the map, explained in the appendix; not a prediction)."""
    z = lambda k: (p.score.get(k) or {}).get("z") or 0
    speed_terms = [(n, v) for k, n, v in (("menopause", "menopause score (later = more time)", z("menopause")),
                                          ("pcos", "PCOS score (higher = slower)", -z("pcos")),
                                          ("endometriosis", "endometriosis score (higher = slower)", -z("endometriosis")))
                   if k in p.shown]
    risk_terms = [(n, z(k)) for k, n in (("pcos", "PCOS score"), ("endometriosis", "endometriosis score"),
                                          ("fibroids", "fibroid score")) if k in p.shown]
    for rsid, w in (("rs6025", 2.0), ("rs1799963", 2.0)):
        g = p.geno(rsid)
        if g and g["n"]:
            risk_terms.append((f"{rsid} carrier", w))
    sp = sum(v for _, v in speed_terms) / max(1, len(speed_terms))
    rk = sum(v for _, v in risk_terms) / max(1, len(risk_terms))
    clip = lambda v: max(-0.92, min(0.92, v / 1.5))
    return {"xy": (clip(sp), clip(rk)), "speed": sp, "risk": rk, "speed_terms": speed_terms, "risk_terms": risk_terms}


def archetype_rows(p):
    """The genetic archetypes of the notes with her indicators and how far she leans."""
    s = p.score
    word = lambda z: "leans clearly" if abs(z) >= 1 else "leans slightly" if abs(z) >= 0.5 else "no clear lean"
    rows = [["Genetic archetype", "Your indicator", "Lean"]]
    mz = s["menopause"]["z"]
    rows.append(["Early reproductive ageing" if mz < 0 else "Late reproductive ageing", s["menopause"]["band"], word(mz)])
    for k, name in (("pcos", "PCOS-leaning"), ("endometriosis", "Endometriosis-leaning"), ("fibroids", "Fibroid-leaning")):
        if k not in p.shown:
            continue
        z = s[k]["z"]
        rows.append([name, s[k]["band"], word(z) if z > 0 else "leans away"])
    g = p.geno("rs10835638")
    rows.append(["Long-cycle (low FSH)", f"FSHB −211: {g['gt']}, {g['n']} T" if g else "not read",
                 ("leans" if g and g["n"] else "no lean") + (f"; cycle score {s['cycle']['band']}" if "cycle" in p.shown else "")])
    f5, f2 = p.geno("rs6025"), p.geno("rs1799963")
    carrier = any(x and x["n"] for x in (f5, f2))
    rows.append(["Clotting-prone", f"F5 {f5['gt'] if f5 else '?'}, F2 {f2['gt'] if f2 else '?'}", "carrier" if carrier else "not a carrier"])
    tw = p.geno("rs11031006"), p.geno("rs17293443")
    rows.append(["Twin-prone (high FSH)", twin_text(p, short=True), twin_lean(p)])
    pl = p.geno("rs2305957")
    rows.append(["Egg-quality-leaning (research)", f"PLK4 {pl['gt']}, {pl['n']} G" if pl else "not read", "early research only"])
    return rows


def twin_factor(p):
    """The chance of twins against the average European woman, from Mbarek 2016's per-copy rises (18% rs11031006-G,
    9% rs17293443-C), multiplied, each against twice the allele's frequency."""
    out = 1.0
    used = []
    for rsid, allele, per in (("rs11031006", "G", 1.18), ("rs17293443", "C", 1.09)):
        g = p.geno(rsid)
        if not g:
            continue
        n = g["gt"].count(allele)
        f = g["af"] if allele == g["alt"] else 1 - g["af"]
        out *= per ** (n - 2 * f)
        used.append((rsid, allele, n, f))
    return out, used


def twin_text(p, short=False):
    tf, used = twin_factor(p)
    parts = ", ".join(f"{you(n)} of 2 {a} at {r}" for r, a, n, _ in used)
    return parts if short else (f"{parts}: about {you(f'{tf:.2f}')} times the average European woman's chance of "
                                "non-identical twins")


def twin_lean(p):
    tf, _ = twin_factor(p)
    return "leans" if tf >= 1.08 else "leans away" if tf <= 0.93 else "no clear lean"


# --- chapters --------------------------------------------------------------------------------------------------------

TITLE = "Reproductive report"
FIELD = 400          # height of the cover's colour field, in points from the top of the page
FIELD_TOP, FIELD_BOTTOM = colors.HexColor("#1c1a33"), colors.HexColor("#43213f")
CORAL, SAND, LAVENDER = colors.HexColor("#e9876a"), colors.HexColor("#f1c98b"), colors.HexColor("#aab6ea")


def front(p):
    toc = TableOfContents()
    toc.levelStyles = [S["toc0"], S["toc1"]]
    story = [Spacer(1, FIELD - ab.MT + 12),
             Paragraph("Across the reproductive years: the cycle and the genes that run it, where your DNA places you, "
                       "what diet, stress, lifestyle and toxins do, the chance of a baby by age and IVF, desire and body "
                       "shape, and endometriosis.", ParagraphStyle("st2", parent=S["lede"], fontSize=12, leading=17)),
             Spacer(1, 6)]
    story += fig(body_types(), "Three bodies, lean to heavier, and what the studies tie to body weight: lean, where "
                               "too little energy can stop ovulation (Gordon 2017, PMID 28368518); the middle, the "
                               "reference group of most studies; heavier, where obesity lowered the monthly chance of "
                               "conceiving (Boxem 2024, PMID 39298166). Your DNA does not read your body. Torsos from "
                               "paintings by Amaury-Duval, Lefebvre and Renoir (public domain, see the image credits).")
    story += [Spacer(1, 4),
              Paragraph(f"Version {version.VERSION} · genome build GRCh38 · 1000 Genomes reference panel. Every number "
                        "about biology, risk or treatment comes from a cited study; your results come from your DNA file "
                        "and the app's fertility module. No answers about your life were used: where an answer would "
                        "change an estimate, the report says so.", S["note"]),
              NextPageTemplate("body"), PageBreak(),
              Paragraph("Contents", S["h1"]), Spacer(1, 4), toc]
    return story


def cover_field(c, p):
    """The cover's top: a colour field with the title, and the cycle as a ring of arcs at the measured mean phase
    lengths (the same as chapter 1), "your cycle" in the middle. Drawn on the page, behind the flowables."""
    W, H = ab.PAGE
    c.saveState()
    clip = c.beginPath()
    clip.rect(0, H - FIELD, W, FIELD)
    c.clipPath(clip, stroke=0, fill=0)
    c.linearGradient(0, H, W * 0.6, H - FIELD, (FIELD_TOP, FIELD_BOTTOM), extend=True)
    cx, cy, R = W - 122, H - 252, 110
    c.setStrokeColor(colors.white)
    for k, (r, a) in enumerate(((R + 24, .14), (R + 44, .06), (R - 46, .12), (R - 62, .05))):
        c.setStrokeAlpha(a)
        c.setLineWidth(0.7)
        c.circle(cx, cy, r, stroke=1, fill=0)
    phases = [("period", 0, 5, CORAL), ("follicular", 5, 16.9, SAND), ("luteal", 16.9, 29.3, LAVENDER)]
    c.setLineCap(0)
    for name, d0, d1, col in phases:
        a0 = 90 - 360 * d0 / 29.3 - 0.8
        ext = -(360 * (d1 - d0) / 29.3 - 1.6)
        c.setStrokeColor(col)
        c.setStrokeAlpha(.92)
        c.setLineWidth(22)
        c.arc(cx - R, cy - R, cx + R, cy + R, a0, ext)
        mid = math.radians(a0 + ext / 2)
        c.setFillColor(colors.white)
        c.setFillAlpha(.78)
        c.setFont("Semi", 8)
        lx, ly = cx + (R - 27) * math.cos(mid), cy + (R - 27) * math.sin(mid)
        c.drawCentredString(lx, ly - 3, name)
    t = math.radians(90 - 360 * 16.9 / 29.3)
    c.setFillAlpha(1)
    c.setFillColor(colors.white)
    c.circle(cx + R * math.cos(t), cy + R * math.sin(t), 6, stroke=0, fill=1)
    c.setFillAlpha(.8)
    c.setFont("Semi", 8)
    c.drawRightString(cx + R * math.cos(t) - 14, cy + R * math.sin(t) - 3, "ovulation")
    c.setFillAlpha(.9)
    c.setFont("Light", 11)
    c.drawCentredString(cx, cy - 4, "your cycle")
    x = ab.MX
    c.setFillColor(colors.white)
    c.setFillAlpha(.7)
    c.setFont("Semi", 8.2)
    c.drawString(x, H - 64, "DNA-ANALYZER  ·  PERSONAL REPORT", charSpace=1.4)
    c.setFillAlpha(1)
    c.setFont("Bold", 50)
    c.drawString(x - 2, H - 140, "Reproductive")
    c.drawString(x - 2, H - 192, "report")
    c.setFillAlpha(.86)
    c.setFont("Light", 14.5)
    c.drawString(x, H - 228, "Fertility, hormones and the reproductive years,")
    c.drawString(x, H - 247, "read from your DNA")
    c.setFillColor(CORAL)
    c.setFillAlpha(1)
    c.setFont("Semi", 13)
    c.drawString(x, H - FIELD + 64, f"Profile {p.id}")
    c.setFillColor(colors.white)
    c.setFillAlpha(.65)
    c.setFont("Body", 9)
    c.drawString(x, H - FIELD + 46, f"{date.today():%d %B %Y}")
    c.restoreState()
    c.saveState()
    c.setFillColor(CORAL)
    c.rect(0, H - FIELD - 3, W, 3, fill=1, stroke=0)
    c.restoreState()


BODIES = ["body_slender.jpg", "body_middle.jpg", "body_full.jpg"]   # torsos cropped from public-domain paintings, chosen by eye


def body_types(width=CW, H=170):
    """Three torsos side by side, unlabelled: the pictures carry it. Nothing if an image is missing."""
    from reportlab.platypus import Image
    cells = []
    for name in BODIES:
        path = os.path.join(IMAGES, name)
        if not os.path.exists(path):
            return None
        img = Image(path)
        img.drawHeight, img.drawWidth = H, img.imageWidth * H / img.imageHeight
        cells.append(img)
    t = Table([cells], colWidths=[width / 3] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return t


CYCLE_HORMONES = [   # relative levels by day (0-1): the textbook shapes the Themes tab draws (th.js), not measurements
    ("FSH", BLUE, [(1, .55), (3, .62), (7, .42), (11, .32), (14, .72), (16, .3), (22, .18), (26, .3), (28, .5)]),
    ("LH", HER, [(1, .2), (10, .22), (12, .32), (13, .7), (14, 1), (15, .42), (17, .2), (28, .18)]),
    ("Oestradiol", colors.HexColor("#4f9a6b"), [(1, .15), (6, .25), (10, .55), (13, .95), (15, .35), (18, .45), (21, .55), (25, .35), (28, .15)]),
    ("Progesterone", colors.HexColor("#9a6bb0"), [(1, .05), (13, .05), (15, .14), (18, .6), (21, .95), (24, .7), (27, .2), (28, .08)]),
]
CYCLE_LINING = [(1, .55), (5, .15), (9, .35), (14, .62), (18, .82), (21, .95), (26, .9), (28, .6)]


def hormone_schematic(width=CW):
    """The four hormones and the lining across a textbook 28-day cycle (schematic shapes)."""
    h = 210
    d = Drawing(width, h)
    x0, x1 = 34, width - 8
    top, bot = h - 30, 78
    lt, lb = 60, 24
    sx = lambda day: x0 + (x1 - x0) * (day - 1) / 27
    sy = lambda v: bot + (top - bot) * v
    bands = [("Period", 1, 5, colors.HexColor("#f6e3dc")), ("Ovulation", 13, 15, colors.HexColor("#eceef4"))]
    for name, a, b, col in bands:
        d.add(Rect(sx(a), lb, sx(b) - sx(a), top - lb + 4, fillColor=col, strokeColor=None))
    d.add(Rect(sx(19), lt + 3, sx(24) - sx(19), 3, fillColor=GREY, strokeColor=None))
    _t(d, (sx(19) + sx(24)) / 2, lt + 9, "implantation window", 6.4, "middle", MUTED)
    for name, a, b in (("PERIOD", 1, 5), ("FOLLICULAR PHASE", 5, 13), ("OVULATION", 13, 15), ("LUTEAL PHASE", 15, 28)):
        _t(d, (sx(a) + sx(b)) / 2, h - 12, name, 6.4, "middle", MUTED, "Semi")
    for name, col, pts in CYCLE_HORMONES:
        f = E.pchip([a for a, _ in pts], [v for _, v in pts])
        line = []
        for k in range(109):
            t = 1 + 27 * k / 108
            line += [sx(t), sy(max(0, min(1.02, f(t))))]
        d.add(PolyLine(line, strokeColor=col, strokeWidth=1.6))
        lx, ly, anchor = {"FSH": (3, .62, "middle"), "LH": (14.4, 1, "start"), "Oestradiol": (12.4, .95, "end"),
                          "Progesterone": (21, .95, "middle")}[name]
        _t(d, sx(lx), sy(ly) + 5, name, 7.2, anchor, col, "Semi")
    f = E.pchip([a for a, _ in CYCLE_LINING], [v for _, v in CYCLE_LINING])
    poly = [sx(1), lb]
    for k in range(109):
        t = 1 + 27 * k / 108
        poly += [sx(t), lb + (lt - lb) * max(0, f(t))]
    poly += [sx(28), lb]
    d.add(Polygon(poly, fillColor=colors.HexColor("#e9b3a1"), strokeColor=None))
    _t(d, x0 - 4, lb + 10, "Lining", 6.6, "end", INK, "Semi")
    _t(d, x0 - 4, (top + bot) / 2, "Hormones", 6.6, "end", INK, "Semi")
    for day in (1, 7, 14, 21, 28):
        _t(d, sx(day), 8, f"day {day}", 6.6, "middle")
    return d


HORMONES = [   # hormone, made in, what it does, when; every claim cited to a saved record
    ("Kisspeptin, neurokinin B, dynorphin", "KNDy cells of the hypothalamus",
     "Kisspeptin drives each GnRH pulse, neurokinin B starts the burst, dynorphin ends it; the kisspeptin cells carry "
     "oestrogen's switch from brake to accelerator (Moore 2023, PMID 38170643; Uenoyama 2021, PMID 34502135)",
     "All cycle; the switch comes just before ovulation"),
    ("GnRH", "Hypothalamus", "Tells the pituitary to release FSH and LH, in pulses (Spaziani 2021, PMID 33271219)",
     "All cycle, from puberty on"),
    ("FSH", "Pituitary", "Recruits and grows follicles; drives the granulosa cells to make oestradiol (Mihm 2011, "
     "PMID 20869180; Wu 2026, PMID 42477782)", "Rises at the turn of the cycle, from about 4 days before the period "
     "(Miro 2005, PMID 15471927)"),
    ("LH", "Pituitary", "Drives the theca cells to make androgens; its surge triggers ovulation; its pulses keep the "
     "corpus luteum making progesterone (Kerin 1982, PMID 6821195; Devoto 2002, PMID 11900886)",
     "Surge for 24–30 hours before ovulation; pulses after"),
    ("Androgens", "Theca cells of the follicle", "The raw material the granulosa cells turn into oestradiol (Wu 2026, "
     "PMID 42477782)", "Follicular phase"),
    ("Oestradiol", "Granulosa cells of the growing follicle; later the corpus luteum",
     "Grows the lining, changes the cervical mucus, and holds GnRH down until it switches to pushing it up (Raine-Fenning "
     "2004, PMID 15327609; Fordney-Settlage 1981, PMID 6118336; Uenoyama 2021, PMID 34502135)",
     "Rises for a week before ovulation; a second hump after"),
    ("Inhibin B", "Small growing follicles", "Released by the group FSH recruits; its fall with age lets FSH rise "
     "(Mihm 2011, PMID 20869180; Robertson 2002, PMID 12190835)", "Early follicular phase"),
    ("Inhibin A", "Dominant follicle, then corpus luteum", "Made alongside oestradiol and progesterone (Mihm 2011, "
     "PMID 20869180)", "Late follicular and luteal phase"),
    ("AMH", "Granulosa cells of small growing follicles", "Holds back the start of new follicles and makes growing ones "
     "less sensitive to FSH (Chen 2023, PMID 37410375)", "Whenever small follicles grow"),
    ("NPPC", "Granulosa cells", "Keeps the egg paused in meiosis, through its receptor NPR2, until the LH surge (Liu 2013, "
     "PMID 23217677)", "Until ovulation"),
    ("Progesterone", "Corpus luteum", "Turns the lining receptive and decidual, warms the body; its fall starts the "
     "period (Gellersen 2014, PMID 25141152; de Mouzon 1984, PMID 6421622; Critchley 2020, PMID 32031903)",
     "Luteal phase, peaking 6–7 days after ovulation (Mihm 2011, PMID 20869180)"),
    ("Prostaglandins F2α and E2", "Lining of the womb", "Contract the muscle of the womb and narrow its vessels: "
     "shedding and cramps (Itani 2022, PMID 35320895; Kirsch 2024, PMID 39161419)", "The period"),
    ("hCG", "The implanting embryo", "Rescues the corpus luteum so progesterone keeps flowing (Baird 2003, PMID 12533407)",
     "From 6–12 days after ovulation, in a pregnancy (Wilcox 1999, PMID 10362823)"),
]


def story_parts(heading):
    """The paragraphs of one section of cycle_story.md, without its heading; '#### ' lines stay as their own parts."""
    lines = open(NOTES["story"], encoding="utf-8").read().split("\n")
    start = next(i for i, l in enumerate(lines) if l.strip() == heading)
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^#{1,3}\s", lines[i])), len(lines))
    text = "\n".join(lines[start + 1:end]).strip()
    return [x.strip() for x in re.split(r"\n\s*\n", text) if x.strip()]


def md(parts):
    return render("\n\n".join(parts if isinstance(parts, list) else [parts]), "cycle_story.md", demote=-1)


def beside(name, width, flows, caption, left=True):
    """An image with its caption next to a block of text: the figure is numbered like any other."""
    from reportlab.platypus import Image
    c = credits().get(name)
    path = os.path.join(IMAGES, name)
    if not c or not os.path.exists(path):
        return flows
    img = Image(path)
    img.drawWidth, img.drawHeight = width, img.imageHeight * width / img.imageWidth
    ab.FIGN[0] += 1
    cap = caption + f" Image: {c['author'] or 'unknown'}, {c['licence']}, via Wikimedia Commons."
    USED_TEXT.append(cap)
    capp = Paragraph(f"<b>Figure {ab.FIGN[0]}.</b> {sup(html.escape(cite(cap), quote=False))}", S["cap"])
    pic = [img, Spacer(1, 3), capp]
    gap = 6 * mm
    cells = [[pic, flows]] if left else [[flows, pic]]
    widths = [width + gap, CW - width - gap] if left else [CW - width - gap, width + gap]
    t = Table(cells, colWidths=widths)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, 0), gap if left else 0),
                           ("LEFTPADDING", (1, 0), (1, 0), 0 if left else gap),
                           ("TOPPADDING", (0, 0), (-1, -1), 2)]))
    return [Spacer(1, 4), t, Spacer(1, 8)]


def hormone_table():
    head = ["Hormone", "Made in", "What it does", "When in the cycle"]
    rows = [head] + [[h, w, d, t] for h, w, d, t in HORMONES]
    return tbl(rows, [27 * mm, 31 * mm, CW - 27 * mm - 31 * mm - 34 * mm, 34 * mm], 7.6)


def bell_chart(width=CW):
    """A bell curve from a measured mean and spread: where most cycle lengths fall."""
    h = 150
    d = Drawing(width, h)
    mu, sd = 28.9, 3.4
    x0, x1, y0, y1 = 30, width - 16, 26, h - 26
    lo, hi = 18, 40
    sx = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    pdf = lambda v: math.exp(-0.5 * ((v - mu) / sd) ** 2)
    sy = lambda f: y0 + (y1 - y0) * f
    shade = [sx(22), y0]
    for k in range(141):
        v = 22 + 14 * k / 140
        shade += [sx(v), sy(pdf(v))]
    shade += [sx(36), y0]
    d.add(Polygon(shade, fillColor=PALE, strokeColor=None))
    line = []
    for k in range(221):
        v = lo + (hi - lo) * k / 220
        line += [sx(v), sy(pdf(v))]
    d.add(PolyLine(line, strokeColor=BLUE, strokeWidth=1.6))
    d.add(Line(sx(28), y0, sx(28), y1 + 6, strokeColor=HER, strokeWidth=1.2, strokeDashArray=[3, 2]))
    _t(d, sx(28) - 4, y1 + 9, "the textbook 28", 7, "end", HER, "Semi")
    _t(d, sx(mu) + 4, y1 + 9, f"the mean, {mu} days", 7, "start", BLUE, "Semi")
    _t(d, sx(35.2), sy(pdf(35.2)) + 8, "95% of cycles: 22 to 36 days (shaded)", 7.4, "start", INK, "Semi")
    d.add(Line(x0, y0, x1, y0, strokeColor=GREY, strokeWidth=0.6))
    for v in range(lo, hi + 1, 2):
        _t(d, sx(v), y0 - 10, str(v), 6.8, "middle")
    _t(d, (x0 + x1) / 2, 2, "cycle length, days", 6.8, "middle")
    return d


bp.CHARTS["bell"] = bell_chart
bp.CHARTS["lengths"] = lambda: bp.hbars([("Believed their cycle was 28 days", 25.3, "25.3%"),
                                         ("Actually had a 28-day cycle", 12.4, "12.4%"),
                                         ("Had cycles of 23 to 35 days", 87, "87%"),
                                         ("Cycles varied by 5 days or more", 52, "52%")], vmax=100, label_w=60 * mm)
bp.CHARTS["agevar"] = lambda: bp.hbars([("Under 20", 46, "+46%"), ("35 to 39, the steadiest", 0, "the reference"),
                                        ("45 to 49", 45, "+45%"), ("Over 50", 200, "+200%")], vmax=200, label_w=46 * mm)


def story_flow(heading):
    """A whole section of cycle_story.md: '#### ' subheadings, [[img file h|caption]] pictures,
    [[beside file w n|caption]] (or besideR, picture on the right) next to the n parts after it, and {{bodytable}}."""
    return flow_parts(story_parts(heading))


def flow_parts(parts):
    st, buf, i = [], [], 0

    def flush():
        if buf:
            st.extend(md(list(buf)))
            buf.clear()
    while i < len(parts):
        x = parts[i]
        m_img = re.match(r"^\[\[img (\S+) (\d+)\|(.*)\]\]$", x, re.S)
        m_bes = re.match(r"^\[\[beside(R?) (\S+) (\d+) (\d+)\|(.*)\]\]$", x, re.S)
        if x.startswith("#### "):
            flush()
            st += h3(x[5:].strip())
        elif m_img:
            flush()
            st += stock(m_img.group(1), int(m_img.group(2)) * mm, " ".join(m_img.group(3).split()))
        elif m_bes:
            flush()
            n = int(m_bes.group(4))
            st += beside(m_bes.group(2), int(m_bes.group(3)) * mm, flow_parts(parts[i + 1:i + 1 + n]),
                         " ".join(m_bes.group(5).split()), left=not m_bes.group(1))
            i += n
        elif x.strip() == "{{bodytable}}":
            flush()
            st += [Spacer(1, 4)] + body_table()
        else:
            buf.append(x)
        i += 1
    flush()
    return st


BODY = [
    ("Temperature", "Luteal phase", "0.33 °C higher on the wrist at night in the early luteal phase than in the fertile "
     "window (Shilaih 2018, PMID 29175999)"),
    ("Heart and breathing", "Follicular vs luteal", "Resting heart rate about 3 beats a minute apart, heart rate "
     "variability 6 ms, breathing 0.6 breaths a minute (Heneghan 2026, PMID 42980658)"),
    ("Sweating", "Luteal phase, in the heat", "More sweat and more blood in the skin (Lee 2014, PMID 25230913)"),
    ("Appetite", "Luteal phase", "About 168 kcal a day more eaten (Tucker 2025, PMID 39008822); cravings for sweet and "
     "salty food late in the phase (Gorczyca 2016, PMID 26043860)"),
    ("Food intake", "Around ovulation", "Dips, while desire rises (Schleifenbaum 2024, PMID 38636206)"),
    ("Movement", "Follicular phase", "Most steps: a mean step count of 10.2 against 8.9 before the period (Ozdemir 2026, PMID "
     "41703916)"),
    ("Acne", "Before the period", "63% of adult women with acne had a premenstrual flare (Lucky 2004, PMID 15096370)"),
    ("Skin barrier", "Mid-luteal vs ovulation", "More water lost through the skin mid-luteal, more hydration at "
     "ovulation (Nikoletić 2025, PMID 40583043)"),
    ("Symptoms", "Across the cycle", "Mood changes 90.6%, tiredness 86.2%, cramps 84.2%, breast pain 83.1% of 6,812 "
     "women (Bruinvels 2021, PMID 33199360)"),
    ("Sleep", "Luteal phase", "More sleep spindles, less REM sleep (Baker 2018, PMID 30098748)"),
    ("Pain", "Follicular phase", "Lab pain tolerated better than later in the cycle (Riley 1999, PMID 10431710)"),
    ("Desire", "Mid-cycle", "Peaks; rises with oestradiol, falls with progesterone (Roney 2013, PMID 23601091)"),
    ("Voice", "Fertile days", "Pitch rises, most in the two days before ovulation (Bryant 2009, PMID 18845518)"),
    ("Thinking", "Across the cycle", "No robust change in 102 studies (Jang 2025, PMID 40096188)"),
    ("Immunity", "Luteal phase", "A type of regulatory T cell rises with progesterone (Weinberg 2011, PMID 21429588)"),
    ("Vagina", "The period", "Lactobacilli dip (Song 2020, PMID 32641429)"),
]


def body_table():
    rows = [["What", "When", "What was found"]] + [[a, b, c] for a, b, c in BODY]
    return tbl(rows, [28 * mm, 36 * mm, CW - 64 * mm], 7.6)


def ov_timeline(width=CW):
    """Hours around ovulation, from the measured intervals."""
    h = 120
    d = Drawing(width, h)
    lo, hi = -42, 12
    x0, x1 = 20, width - 20
    sx = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    ya = 30
    d.add(Line(x0, ya, x1, ya, strokeColor=GREY, strokeWidth=0.8))
    for v in range(-42, 13, 6):
        d.add(Line(sx(v), ya - 3, sx(v), ya, strokeColor=GREY, strokeWidth=0.6))
        _t(d, sx(v), ya - 12, f"{v:+d}" if v else "0", 6.8, "middle")
    _t(d, (x0 + x1) / 2, 4, "hours before and after ovulation", 6.8, "middle")
    d.add(Rect(sx(-36), ya + 62, sx(-28) - sx(-36), 10, fillColor=PALE, strokeColor=BLUE, strokeWidth=0.6))
    _t(d, sx(-36), ya + 76, "LH surge starts: 28 to 36 h before", 7.2, "start", BLUE, "Semi")
    for v, lab, row, col in ((-24, "oestrogen peaks", 8, BLUE), (-15, "LH peaks", 26, BLUE),
                             (-8, "progesterone starts to rise", 44, BLUE), (0, "ovulation", 62, HER)):
        d.add(Line(sx(v), ya, sx(v), ya + row + 8, strokeColor=col, strokeWidth=1.1))
        d.add(Circle(sx(v), ya + row + 8, 2.6, fillColor=col, strokeColor=None))
        left = True
        _t(d, sx(v) + (-5 if left else 5), ya + row + 6, f"{lab} ({v:+d} h)" if v else lab, 7.2,
           "end" if left else "start", col, "Semi")
    return d


def first_week(width=CW):
    """Days after ovulation as bars, from the measured stages."""
    rows = [("Fertilisation", 0, 1), ("Cleavage: 2, 4, 8 cells", 1, 3), ("Morula", 3, 4), ("Blastocyst", 5, 6),
            ("Adhesion to the lining", 6, 7), ("hCG appears in a pregnancy", 6, 12), ("Most embryos implant", 8, 10)]
    bh, gap, lw = 11, 5, 52 * mm
    h = len(rows) * (bh + gap) + 34
    d = Drawing(width, h)
    lo, hi = 0, 15
    x0, x1 = lw, width - 10
    sx = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    for v in range(lo, hi + 1):
        d.add(Line(sx(v), 16, sx(v), h - 10, strokeColor=GRID, strokeWidth=0.5))
        _t(d, sx(v), 6, str(v), 6.8, "middle")
    for k, (lab, a, b) in enumerate(rows):
        y = h - 14 - (k + 1) * (bh + gap) + gap
        _t(d, x0 - 6, y + 3, lab, 7.6, "end", INK)
        d.add(Rect(sx(a), y, sx(b) - sx(a), bh, fillColor=HER if k == len(rows) - 1 else BLUE, strokeColor=None))
    d.add(Line(sx(12), 16, sx(12), h - 6, strokeColor=HER, strokeWidth=1.1, strokeDashArray=[3, 2]))
    _t(d, sx(12) + 3, h - 8, "period due, about 12 days", 6.8, "start", HER, "Semi")
    _t(d, x0 - 12, 6, "days after ovulation", 6.8, "end")
    return d


def loss_bar(width=CW):
    """One bar of 100 pregnancies detected by hCG."""
    h = 56
    d = Drawing(width, h)
    x0, x1 = 6, width - 6
    sx = lambda v: x0 + (x1 - x0) * v / 100
    parts = [(69, "69 continued", BLUE, colors.white), (22, "22 lost before clinical detection", HER, colors.white),
             (9, "9 lost later", HER_PALE, INK)]
    a = 0
    for v, lab, col, tc in parts:
        d.add(Rect(sx(a), 22, sx(a + v) - sx(a), 20, fillColor=col, strokeColor=colors.white, strokeWidth=0.8))
        if v >= 50:
            _t(d, (sx(a) + sx(a + v)) / 2, 29, lab, 7.4, "middle", tc, "Semi")
        elif v >= 15:
            _t(d, (sx(a) + sx(a + v)) / 2, 8, lab, 7.4, "middle", HER, "Semi")
        else:
            _t(d, sx(a + v), 46, lab, 7.4, "end", INK, "Semi")
        a += v
    return d


bp.CHARTS["mucusrate"] = lambda: bp.hbars([("Ovulatory phase", 100, "the most"), ("Follicular phase", 50, "about 50%"),
                                           ("Luteal phase", 30, "about 30%")], vmax=100, label_w=40 * mm)
bp.CHARTS["mucusprob"] = lambda: bp.hbars([("No noticeable secretion", 0.3, "0.3%"),
                                           ("Most fertile type of mucus", 29, "29%"),
                                           ("Peak mucus day", 38, "38%")], vmax=50, label_w=52 * mm)
bp.CHARTS["ovtimeline"] = ov_timeline
bp.CHARTS["spermroute"] = lambda: flow([("Vagina", "sperm head for\nthe cervix"),
                                        ("Cervix", "most in the mucus\n15 min to 2 h"),
                                        ("Womb", "upward waves carry\nthem in minutes"),
                                        ("Tube isthmus", "reservoir: stored,\nselected, matured"),
                                        ("Ampulla", "warmth, then\nchemicals guide them")])
bp.CHARTS["firstweek"] = first_week
bp.CHARTS["noeuploid"] = lambda: bp.hbars([("Age 26 to 37", 6, "2–6%", 2, 6), ("Age 42", 33, "33%"),
                                           ("Age 44", 53, "53%")], vmax=100, label_w=34 * mm)
bp.CHARTS["loss"] = loss_bar
bp.AUTHOR_FIX["24701496"] = "Direkvand-Moghadam"


def ch1(p):
    st = chapter(1, "Your cycle, from day 1", "Each month a loop of hormones between the brain, the pituitary and the "
                 "ovaries grows one egg, releases it and gets the womb ready. If no embryo arrives the lining is shed and "
                 "the loop starts again. This chapter follows one cycle from the first day of a period to the next, or to "
                 "a pregnancy, before your own genetics: your genes come in chapter 2.")
    pl = story_parts("### The players")
    st += h2("The players")
    st += md(pl[0])
    st += beside("anatomy_openstax.jpg", 64 * mm, md(pl[1:3]),
                 "The female reproductive system from the side (a) and from the front (b): the ovaries, the tubes, the "
                 "womb, the cervix and the vagina.")
    st += md(pl[3:])
    st += hormone_table()
    st += h2("How the loop talks to itself")
    st += beside("feedback_openstax.jpg", 82 * mm, md(story_parts("### How the loop talks to itself")),
                 "The loop in its three phases: before ovulation the ovary's hormones hold the brain and pituitary back "
                 "(1), around ovulation oestradiol pushes them (2), and after it progesterone holds them back again (3).")
    st += fig(hormone_schematic(), "Schematic: the usual shapes of the four main hormones and of the lining across a "
                                   "textbook 28-day cycle. Real cycles are rarely 28 days long; the end of this chapter "
                                   "has the measured lengths.")
    pr = story_parts("### Day 1: the period")
    st += h2("Day 1: the period")
    st += md(pr[:2])
    st += stock("uterus_openstax.jpg", 66 * mm, "The ovary, the tube and the womb, with the layers of the womb's wall: "
                                                "the endometrium, the lining that is shed, and the myometrium, the muscle "
                                                "that cramps.")
    st += md(pr[2:])
    fo = story_parts("### The follicular phase: one follicle wins")
    st += h2("The follicular phase: one follicle wins")
    st += md(fo[:3])
    st += stock("follicles_openstax.jpg", 72 * mm, "A follicle's life: from a resting primordial follicle (1) through "
                                                   "the growing stages (2–4) to ovulation (5) and the corpus luteum (6).")
    st += md(fo[3:])
    for head in ("The lining and the cervix get ready", "Ovulation", "The fertile window",
                 "The luteal phase: the corpus luteum", "The two endings", "The whole body across the cycle",
                 "How long the phases really are"):
        st += h2(head)
        st += story_flow("### " + head)
    st += puberty()
    st += h2("Across a lifetime")
    st += story_flow("### Across a lifetime")
    return st


def puberty():
    """The genetics of puberty timing only: it shares signals with the menopause and the egg pool (her genes today);
    the trends, the extremes and the first period itself stay out (2026-12-08)."""
    return section("gen", "### Puberty timing", demote=-1, title="Puberty: when the cycle switches on")


def ch2(p):
    s = p.score["menarche"]
    me = p.me.get("menarche") or {}
    share = p.P["factors"]["menarche"]["shares"]["early"]
    pe = E.phi((E.qnorm(share) - math.sqrt(me["r2"]) * me["z"]) / math.sqrt(1 - me["r2"])) if me else None
    g = p.geno("rs314280")
    st = h2("Your first period")
    st.append(P("Puberty is the reproductive system switching on: a pulse generator in the brain wakes, the ovaries "
                "respond, and the first period follows. When it happens is strongly inherited; chapter 1 has the "
                "studies."))
    lines = [f"<b>First period score</b>: {s['band']} (from {s['used']:,} variants; explains {s['r2'] * 100:.1f}% of the "
             f"differences, {s['study']})."]
    if pe is not None:
        lines.append(f"From the score, a <b>{pe * 100:.0f}% chance</b> your first period came at 11 or younger, against "
                     f"{share * 100:.0f}% of the women in the menopause study (Mishra 2017).")
    if g:
        lines.append(f"<b>LIN28B rs314280</b>: {g['gt']} ({g['read']}). The first puberty gene found; its allele moves "
                     "the first period by about 1.2 months per copy (Sulem 2009).")
    st += yours("In your DNA", lines)
    if s["pct"] < 5 or s["pct"] > 95:
        st += yours("Where you sit", [f"Your first period score is in the {'lowest' if s['pct'] < 50 else 'highest'} "
                                      f"{max(1, round(min(s['pct'], 100 - s['pct'])))}% of European women: the end of the "
                                      "scale the study above found linked to "
                                      f"{'early' if s['pct'] < 50 else 'delayed'} puberty."])
    return st


def timeline(p, width=CW):
    pool = E.egg_pool(p.P["pool"], p.est["median"])
    popf = E.egg_pool(p.P["pool"], p.pop["median"])
    pts = [(a, pool(a)) for a in [x * 0.5 for x in range(0, 121)]]
    ppts = [(a, popf(a)) for a in [x * 0.5 for x in range(0, 121)]]
    d = area_chart([(ppts, POP, 1.2, [3, 2], None), (pts, HER, 1.8, None, None)], "age (years)", "eggs in the pool (log)",
                   0, 60, 300, 1e6, logy=True, xticks=[0, 10, 20, 30, 40, 50, 60], yticks=[1000, 10000, 100000, 1000000],
                   yfmt=lambda t: f"{t:,.0f}", h=170,
                   marks=[(p.est["median"] - 10, pool(p.est["median"] - 10), f"end of fertility, about {you(format(p.est['median'] - 10, '.0f'))}", HER),
                          (p.est["median"], 1000, f"menopause, about {you(format(p.est['median'], '.0f'))}", HER, "left"),
                          (12.5, pool(12.5), "puberty", GREY)],
                   key=[("You", HER, "line"), ("The studies' women", POP, "line")])
    return d


def reading(gene, it):
    """One linked variant in words: a genome-wide association or an expression link, with her copies."""
    n = it.get("copies")
    copies = f"{n} cop{'y' if n == 1 else 'ies'} of {it.get('allele', '?')}"
    verb = {"raises": "which raises", "lowers": "which lowers", "more": "more", "less": "less"}.get(it.get("direction"), "")
    if it.get("kind") == "eqtl":
        tissue = (it.get("tissue") or "").replace("_", " ").lower()
        return f"{gene}: {copies}, {verb} {gene} made in the {tissue} (GTEx)"
    trait = (it.get("trait") or "").strip()
    trait = trait[0].lower() + trait[1:] if trait[:2] != trait[:2].upper() else trait
    who = f" ({it.get('author', '').split()[0]} {it.get('year', '')})" if it.get("author") else ""
    return f"{gene}: {copies}, {verb} {trait}{who}"


# --- chapter 2: the steps of chapter 1 with the genes that run them ---------------------------------------------------

STEPS = json.load(open(os.path.join(TEXT, "cycle_steps.json"), encoding="utf-8"))["steps"]
STEP_CHAINS = {"follicle": "follicular", "ovulation": "ovulation", "luteal": "luteal", "shedding": "menses", "lifetime": "ageing"}
TISSUE_WORD = {"Ovary": "ovary", "Uterus": "womb", "Pituitary": "pituitary", "Brain_Hypothalamus": "hypothalamus",
               "Vagina": "vagina"}


def gene_hits(p):
    """Per gene: her expression links (eQTL, reproductive tissues) and measured forms, across the cluster's sections."""
    out = {}
    for r in p.impact:
        for g in J(r["genes"], []):
            h = out.setdefault(g["gene"], {"eqtl": [], "gwas": [], "study": []})
            for it in g["items"]:
                lst = h.get(it.get("kind"))
                if lst is not None and it not in lst:
                    lst.append(it)
    return out


def gene_tissues():
    out = {}
    for s in STEPS:
        for a in s["attributes"]:
            for g in a["genes"]:
                out.setdefault(g["gene"], set()).update(a["tissues"])
    return out


def cards_by_name(p):
    out = {}
    for ph in p.L("fd_phases"):
        for c in J(ph["cards"], []):
            out.setdefault(c["name"], c)
    return out


def copies_word(n):
    return {0: "no copy", 1: "one copy", 2: "two copies"}.get(n, f"{n} copies")


def attribute_reading(a, hits, cards):
    """One step attribute: the readings that count (her variant changes the gene in the tissue where the step happens,
    or a study measured the form she carries), each signed for the step by the gene's role; changes seen only in other
    tissues; the genes with no change found."""
    counted, elsewhere, quiet, common, studied = [], [], [], [], []
    for g in a["genes"]:
        ex = (hits.get(g["gene"]) or {}).get("eqtl") or []
        here = [e for e in ex if e["tissue"] in a["tissues"]]
        other = [e for e in ex if e["tissue"] not in a["tissues"]]
        for e in here:
            d = 1 if e["direction"] == "more" else -1
            counted.append({"gene": g["gene"], "kind": "eqtl", "it": e, "sign": g["sign"] * d, "why": g["why"]})
        if other and not here:
            elsewhere.append({"gene": g["gene"], "why": g["why"], "items": other})
        if not ex:
            quiet.append(g["gene"])
    for c in a.get("cards", []):
        card = cards.get(c["name"])
        if not card:
            continue
        n = card.get("copies") or 0
        if not n:
            common.append(card)
            continue
        if not c["sign"]:
            studied.append(card)
            continue
        counted.append({"gene": card["gene"], "kind": "card", "card": card, "sign": c["sign"], "why": c.get("why")})
    done = {r["gene"] for r in counted} | {r["gene"] for r in elsewhere} | {c["gene"] for c in common + studied}
    quiet = [g for g in quiet if g not in done]
    signs = [r["sign"] for r in counted if r["sign"]]
    verdict = (("unsigned" if counted else "none") if not signs else "up" if all(x > 0 for x in signs)
               else "down" if all(x < 0 for x in signs) else "mixed")
    return {"counted": counted, "elsewhere": elsewhere, "quiet": quiet, "common": common, "studied": studied, "verdict": verdict,
            "up": sum(1 for x in signs if x > 0), "down": sum(1 for x in signs if x < 0)}


def step_results(p):
    hits, cards = gene_hits(p), cards_by_name(p)
    return [(s, a, attribute_reading(a, hits, cards)) for s in STEPS for a in s["attributes"]]


def verdict_word(a, r):
    return {"up": a["words"][0], "down": a["words"][1], "mixed": "mixed", "none": "no change found",
            "unsigned": "changed, direction not known"}[r["verdict"]]


def eqtl_words(gene, e):
    made = "more" if e["direction"] == "more" else "less"
    return (f"{copies_word(e['copies'])} of {e['allele']} at {e['rsid']}: {gene} is made {made} in the "
            f"{TISSUE_WORD.get(e['tissue'], e['tissue'].lower())} (GTEx)")


def pull_words(a, sign):
    if sign > 0:
        return f"a pull towards <b>{a['words'][0]}</b>"
    if sign < 0:
        return f"a pull towards <b>{a['words'][1]}</b>"
    return "its direction for this step is not known"


def card_words(card):
    s0 = next((x for x in card.get("studies", []) if x.get("sentences")), None)
    ref = f"{s0['study']}, PMID {s0['pmid']}" if s0 and s0.get("pmid") else (s0 or {}).get("study")
    found = f" The study: “{html.escape(s0['sentences'][0].rstrip('.'))}” ({ref})." if s0 else ""
    return f"measured form {html.escape(card['name'])}: you carry {html.escape(card['form'])} ({card['genotype']}).{found}"


GENE_P = ParagraphStyle("gene", parent=S["p"], leftIndent=10, spaceAfter=5)
NOTE_P = ParagraphStyle("gnote", parent=S["note"], leftIndent=10, spaceAfter=6)


def chain_fig(chain, state, width=CW):
    """One pathway as boxes: steps in grey, genes coloured by what her DNA does to them where they act."""
    per = min(len(chain), 6)
    rows = math.ceil(len(chain) / per)
    gap, bh, rh = 12, 26, 52
    bw = (width - gap * (per - 1)) / per
    h = rows * rh + 6
    d = Drawing(width, h)
    for i, node in enumerate(chain):
        r, c = divmod(i, per)
        if r % 2:
            c = per - 1 - c                      # the second row runs back, so the arrows stay short
        x, y = c * (bw + gap), h - (r + 1) * rh + 18
        g = node.get("gene")
        sub = ""
        if g:
            kind, sub = state(g)
            fill, ink = {"counted": (HER, colors.white), "elsewhere": (HER_PALE, INK)}.get(kind, (colors.white, INK))
            d.add(Rect(x, y, bw, bh, fillColor=fill, strokeColor=HER if fill != colors.white else LINE, strokeWidth=0.7, rx=3, ry=3))
            _t(d, x + bw / 2, y + 10, g, 8.2, "middle", ink, "Semi")
        else:
            d.add(Rect(x, y, bw, bh, fillColor=PALE, strokeColor=None, rx=3, ry=3))
            words = node["label"].split()
            lines, cur = [], ""
            for w in words:
                if stringWidth(cur + " " + w, "Body", 7.2) > bw - 6 and cur:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for k, ln in enumerate(lines[:2]):
                _t(d, x + bw / 2, y + bh / 2 + (3 if len(lines) > 1 else -2.5) - k * 9, ln, 7.2, "middle", INK)
        if sub:
            _t(d, x + bw / 2, y - 9, sub, 6.4, "middle", HER if sub != "no change found" else GREY)
        if i < len(chain) - 1:
            r2_, c2 = divmod(i + 1, per)
            if r2_ != r:                          # down to the next row
                d.add(Line(x + bw / 2, y - 13, x + bw / 2, y - rh + bh + 3, strokeColor=GREY, strokeWidth=0.9))
                yy = y - rh + bh + 3
                d.add(Polygon([x + bw / 2, yy, x + bw / 2 - 2.5, yy + 4, x + bw / 2 + 2.5, yy + 4], fillColor=GREY, strokeColor=None))
            elif r % 2 == 0:
                ax = x + bw + 1
                d.add(Line(ax, y + bh / 2, ax + gap - 2, y + bh / 2, strokeColor=GREY, strokeWidth=0.9))
                d.add(Polygon([ax + gap - 2, y + bh / 2, ax + gap - 6, y + bh / 2 + 2.5, ax + gap - 6, y + bh / 2 - 2.5], fillColor=GREY, strokeColor=None))
            else:
                ax = x - 1
                d.add(Line(ax, y + bh / 2, ax - gap + 2, y + bh / 2, strokeColor=GREY, strokeWidth=0.9))
                d.add(Polygon([ax - gap + 2, y + bh / 2, ax - gap + 6, y + bh / 2 + 2.5, ax - gap + 6, y + bh / 2 - 2.5], fillColor=GREY, strokeColor=None))
    return d


def chain_state(hits, cards, tissues):
    """For a gene in a pathway drawing: a change where it acts, a change only elsewhere, or none."""
    carried = {c["gene"]: c for c in cards.values() if (c.get("copies") or 0) > 0 and c.get("effect") != "none"}

    def state(g):
        ex = (hits.get(g) or {}).get("eqtl") or []
        here = [e for e in ex if e["tissue"] in tissues.get(g, set())]
        if here:
            e = max(here, key=lambda it: abs(it["nes"] * it["copies"]))
            return "counted", f"{'more' if e['direction'] == 'more' else 'less'} in {TISSUE_WORD.get(e['tissue'], e['tissue'])}"
        if g in carried:
            return "counted", "measured form"
        if ex:
            return "elsewhere", "other tissue only"
        return None, "no change found"
    return state


def attribute_map(results, width=CW):
    """Chapter 2 on one page: every step attribute with where her genes push it, and the genes behind it."""
    rh, sh = 17, 15
    n_steps = len({s["id"] for s, _, _ in results})
    h = len(results) * rh + n_steps * sh + 30
    d = Drawing(width, h)
    x0 = 68 * mm
    x1 = x0 + 38 * mm
    mid = (x0 + x1) / 2
    tx = x1 + 14 * mm
    y = h - 8
    _t(d, mid, y - 2, "where your genes push each step", 6.6, "middle", MUTED, "Semi")
    _t(d, tx, y - 2, "the genes behind it", 6.6, "start", MUTED, "Semi")
    y -= 14
    last = None
    for s, a, r in results:
        if s["id"] != last:
            last = s["id"]
            y -= sh
            _t(d, 0, y + 4, s["title"].upper(), 6.6, "start", MUTED, "Semi")
            d.add(Line(0, y + 1, width, y + 1, strokeColor=GRID, strokeWidth=0.5))
        y -= rh
        _t(d, 6, y + 3, a["name"], 7.6, "start", INK, "Semi")
        d.add(Line(x0, y + 5, x1, y + 5, strokeColor=LINE, strokeWidth=0.8))
        d.add(Line(mid, y + 2, mid, y + 8, strokeColor=GREY, strokeWidth=0.6))
        _t(d, x0 - 3, y + 2.6, a["words"][1], 6.2, "end", MUTED)
        _t(d, x1 + 3, y + 2.6, a["words"][0], 6.2, "start", MUTED)
        v = r["verdict"]
        if v == "mixed":
            d.add(Rect(x0 + 6, y + 2.5, x1 - x0 - 12, 5, fillColor=HER_PALE, strokeColor=HER, strokeWidth=0.6))
        elif v in ("up", "down"):
            cx = x1 - 7 if v == "up" else x0 + 7
            d.add(Circle(cx, y + 5, 4.2, fillColor=HER, strokeColor=colors.white, strokeWidth=0.8))
        else:
            d.add(Circle(mid, y + 5, 3.4, fillColor=colors.white, strokeColor=GREY, strokeWidth=0.8))
        genes = []
        for c in r["counted"]:
            mark = "+" if c["sign"] > 0 else "−" if c["sign"] < 0 else "?"
            label = c["gene"] if c["kind"] == "eqtl" else c["card"]["name"]
            if f"{label} {mark}" not in genes:
                genes.append(f"{label} {mark}")
        keep = list(genes)
        txt = ", ".join(keep) if keep else "no change found"
        while len(keep) > 1 and stringWidth(txt, "Body", 6.8) > width - tx:
            keep.pop()
            txt = ", ".join(keep) + " …"
        _t(d, tx, y + 2.6, txt, 6.8, "start", INK if genes else GREY)
    return d


# --- the genes of each phase, as on the Fertility tab's cycle (explorer th.js drawCycle) ---------------------------------

THEME_GENES = os.path.join(ROOT, "data", "output", "explorer_GRCh38", "datasets", "theme_genes.json")
# Core cycle genes and the phases they act in: the same placement as the explorer's CYCLE_GENES
CYCLE_GENES = {
    "GNRH1": ["follicular", "ovulation"], "GNRHR": ["follicular", "ovulation"], "KISS1R": ["ovulation"],
    "FSHB": ["menses", "follicular"], "FSHR": ["follicular"], "AMH": ["follicular"], "AMHR2": ["follicular"],
    "GDF9": ["follicular"], "BMP15": ["follicular"], "FOXL2": ["follicular"], "CYP17A1": ["follicular"],
    "CYP19A1": ["follicular", "luteal"], "HSD17B1": ["follicular"], "ESR1": ["follicular", "ovulation"],
    "ESR2": ["follicular"], "LHB": ["ovulation"], "LHCGR": ["ovulation", "luteal"], "PGR": ["ovulation", "luteal"],
    "PTGS2": ["ovulation", "menses"], "STAR": ["luteal"], "CYP11A1": ["luteal"], "HSD3B2": ["luteal"],
    "HOXA10": ["luteal"], "LIF": ["luteal"], "OXTR": ["menses"], "SHBG": ["follicular", "luteal"],
}
# Other notable genes of the female fertility theme, placed by their Gene Ontology mechanism (explorer MECH_PHASES)
MECH_PHASES = {"eggs": ["follicular"], "axis": ["follicular", "ovulation"], "hormones": ["follicular", "luteal"],
               "cycle": ["ovulation", "luteal"], "implantation": ["luteal"], "uterus": ["menses"], "ovary": ["follicular"]}
REPRO_ORGANS = {"ovaries", "endometrium", "uterus", "pituitary"}
PHASE_ROWS = [("menses", "Menstruation, days 1 to 5", "The lining is shed; prostaglandins contract the womb."),
              ("follicular", "The follicular phase, days 1 to 13", "FSH grows the follicles, one wins and makes oestradiol."),
              ("ovulation", "Ovulation, days 13 to 15", "The LH surge breaks the follicle open and frees the egg."),
              ("luteal", "The luteal phase, days 15 to 28", "The corpus luteum makes progesterone and the lining "
                                                            "becomes receptive.")]
CALL_RANK = {"GoF": 0, "LoF": 1, "altered": 2, "variant": 3, "normal": 4}
CALL_WORD = {"GoF": "more active", "LoF": "less active", "altered": "changed, direction unclear",
             "normal": "typical", "variant": "trait-linked variants", "unknown": "no known effect", None: "not read"}
CALL_FILL = {"GoF": POP_PALE, "LoF": HER_PALE, "normal": colors.HexColor("#dcefe0"),
             "variant": colors.HexColor("#eceef4")}
CALL_EDGE = {"GoF": POP, "LoF": HER, "normal": colors.HexColor("#3f8a55"), "variant": GREY,
             "altered": INK}
COMP = {"A": "T", "C": "G", "G": "C", "T": "A"}


def theme_calls(pid):
    rows = [r for r in json.load(open(THEME_GENES, encoding="utf-8"))
            if r.get("theme") == "fertility_female" and r.get("person") == pid]
    return {r["gene"]: r for r in rows}


def gene_call(g):
    """The explorer's thCall: the call at a genotyped SNP, the gene-level call, or carried trait-linked alleles."""
    if not g:
        return None
    if g.get("genotype") or (g.get("call_source") == "api" and g.get("function")):
        return g.get("function") or "normal"
    return "variant" if (g.get("carried") or 0) > 0 else None


def phase_genes(calls, phase):
    key = [n for n, ph in CYCLE_GENES.items() if phase in ph]
    more = []
    for n, g in calls.items():
        ev = J(g.get("evidence"), {}) or {}
        if n in CYCLE_GENES or not g.get("notable") or not REPRO_ORGANS & set(ev.get("organs") or []):
            continue
        if any(phase in MECH_PHASES.get(m, []) for m in (ev.get("mechanisms") or {})):
            more.append(n)
    out = key + more
    return sorted(out, key=lambda n: CALL_RANK.get(gene_call(calls.get(n)), 5))


def eur_share(rsid, gt, vep):
    """How often a genotype occurs among Europeans (1000 Genomes EUR allele frequencies via Ensembl, Hardy-Weinberg),
    and the frequency of each allele. None when the site or the strand cannot be matched."""
    rec = vep.get(rsid) or {}
    als, af = rec.get("alleles") or [], dict(rec.get("eur_af") or {})
    if not als or not gt or len(gt) != 2:
        return None
    if len(als[0]) != 1:
        return None
    # Ensembl lists the frequency of each alternative allele; the reference has the rest, an unlisted one is absent
    freq = {a: af.get(a, 0.0) for a in als[1:] if len(a) == 1}
    freq[als[0]] = max(0.0, 1 - sum(freq.values()))
    # the file's strand first, then the other strand when the genotype is absent or impossible there (a 0% genotype)
    best = None
    for flip in (False, True):
        a, b = (COMP.get(gt[0]), COMP.get(gt[1])) if flip else (gt[0], gt[1])
        if a in freq and b in freq:
            share = freq[a] ** 2 if a == b else 2 * freq[a] * freq[b]
            if share > 0:
                best = (share, flip)
                break
    if not best:
        return None
    share, flip = best
    back = (lambda x: COMP[x]) if flip else (lambda x: x)
    return share, {back(k): v for k, v in freq.items()}


def effect_allele(g):
    ev = g.get("fn_evidence") or ""
    m = re.match(r"^([ACGT]) (raises|lowers) ", ev)
    if m:
        return m.group(1)
    return g.get("minor")


def copies_words(n, allele):
    return f"{you(n)} cop{'y' if n == 1 else 'ies'} of {allele}"


def pct_words(x):
    v = x * 100
    return you(f"{v:.0f}" if v >= 10 else f"{v:.1f}" if v >= 0.95 else f"{v:.2f}") + "%"


def gene_role(n, fns, info):
    f = (fns.get(n) or {}).get("function") or ""
    src = "UniProt"
    if not f:
        f, src = (info.get(n) or {}).get("summary") or "", "NCBI Gene"
    f = re.sub(r"\s*\{[^}]*\}", "", re.sub(r"\(PubMed:[^)]*\)", "", f)).strip()
    f = re.sub(r"\s*\[[^\]]*\]", "", re.sub(r"\s*\([^()]*et al[^()]*\)", "", f))
    f = re.sub(r",?\s*\.{3,}\s*$|\s*…$", "", f).strip()
    first = re.split(r"(?<=[a-z0-9\)])\.\s+(?=[A-Z])", f)[0].rstrip(".") if f else ""
    if len(first) > 230:
        first = first[:first.rfind(" ", 0, 225)] + " …"
    name = (info.get(n) or {}).get("name") or (fns.get(n) or {}).get("protein") or ""
    if not first:
        return f"{you(name[:1].upper() + name[1:])}." if name else "", None
    return (f"*{you(name)}*. " if name else "") + you(first) + ".", src


TRAIT_NAMES = {"uterine corpus leiomyoma": "uterine fibroids", "polycystic ovary syndrome": "PCOS",
               "estrogen-receptor positive breast cancer": "oestrogen-receptor positive breast cancer",
               "estrogen-receptor negative breast cancer": "oestrogen-receptor negative breast cancer",
               "breast carcinoma": "breast cancer", "estradiol level": "oestradiol levels",
               "testosterone level": "testosterone levels"}
TRAIT_LEVEL = {"estradiol measurement": "oestradiol levels"}
TRAIT_AGE = {"age at menopause": ("a later menopause", "an earlier menopause"),
             "age at menarche": ("a later first period", "an earlier first period")}


def trait_words(what, direction):
    """A GWAS trait and the direction of the allele, in words."""
    if what in TRAIT_AGE and direction in ("raises", "lowers"):
        return TRAIT_AGE[what][direction == "lowers"]
    if what in TRAIT_AGE:
        return "the timing of " + ("the menopause" if "menopause" in what else "the first period")
    if what in TRAIT_LEVEL:
        lv = TRAIT_LEVEL[what]
        return {"raises": "higher ", "lowers": "lower "}.get(direction, "") + lv
    names = " and ".join(TRAIT_NAMES.get(x.strip(), x.strip()) for x in what.split(","))
    return {"raises": "a higher risk of ", "lowers": "a lower risk of "}.get(direction, "") + names


def gene_rows(p, phase, calls, vep, fns, info):
    rows, styles = [["Gene", "Your DNA", "What your variant does", "How common in Europeans", "What the gene does"]], []
    for i, n in enumerate(phase_genes(calls, phase), start=1):
        g = calls.get(n)
        c = gene_call(g)
        role, _ = gene_role(n, fns, info)
        dna, does, common = "", "", ""
        if c == "variant":
            fs = [f for f in (J(g.get("evidence"), {}) or {}).get("findings") or []
                  if f.get("items") and f["items"][0].get("source") == "GWAS"]
            d1, d2, d3 = [], [], []
            for f in fs[:3]:
                it = f["items"][0]
                d1.append(f"{f['rsid']} {f['genotype']}")
                what = trait_words(it["what"], it.get("direction"))
                d2.append(f"{copies_words(it['copies'], it['allele'])}, linked to {what} "
                          f"({it['source']}, PMID {it['pubmed']})")
                sh = eur_share(f["rsid"], f["genotype"], vep)
                d3.append(f"{f['genotype']}: {pct_words(sh[0])}" + (f"; {it['allele']} allele {pct_words(sh[1][it['allele']])}"
                                                                     if it["allele"] in sh[1] else "") if sh else "not known")
            dna, does, common = "<br/>".join(d1), "<br/>".join(d2), "<br/>".join(d3)
            if not fs:
                dna, does = "variants near the gene", f"{g.get('carried')} trait-linked variant(s) from the gene library."
        elif g and g.get("genotype"):
            al = effect_allele(g)
            dose = g.get("dose")
            ev = re.sub(r";\s*\d+ cop(y|ies)$", "", g.get("fn_evidence") or "")
            dna = f"{g['rsid']} {g['genotype']}"
            head = f"**{CALL_WORD.get(c, c)}**" + (f" ×{dose}" if dose and c in ("GoF", "LoF") else "")
            # The call counts one allele: the one the evidence names, or its partner (an allele that raises expression
            # makes its partner the one with less). The copies are named only when the count matches the call.
            gt = g["genotype"]
            m = re.match(r"^([ACGT]) (raises|lowers) (\S+) expression", ev)
            said = ""
            if m and c in ("GoF", "LoF") and dose:
                # the allele behind the call: the one that raises expression for more active, lowers it for less
                up = (m.group(2) == "raises") == (c == "GoF")
                other = [x for x in dict.fromkeys(gt) if x != al] or [None]
                x = al if up else other[0]
                if x and gt.count(x) == dose:
                    said = copies_words(dose, x) + f", the allele with {'more' if c == 'GoF' else 'less'} {m.group(3)} made"
            elif al and dose is not None and gt.count(al) == dose:
                said = copies_words(dose, al) + (f", the allele with {'more' if m.group(2) == 'raises' else 'less'} "
                                                 f"{m.group(3)} made" if m and m.group(1) == al else "")
            elif m and dose is not None:
                other = [x for x in dict.fromkeys(gt) if x != al]
                if other and gt.count(other[0]) == dose:
                    said = copies_words(dose, other[0]) + (f", the allele with {'less' if m.group(2) == 'raises' else 'more'} "
                                                           f"{m.group(3)} made")
            does = head + (f": {said}. " if said else ". ") + ev[:1].upper() + ev[1:] + "."
            sh = eur_share(g["rsid"], g["genotype"], vep)
            if sh:
                common = f"{g['genotype']}: {pct_words(sh[0])}" + "".join(f"<br/>{x} allele: {pct_words(sh[1][x])}"
                                                                           for x in dict.fromkeys(g["genotype"]) if x in sh[1])
            else:
                common = "not known"
        elif g and c == "normal":
            dna = "gene read"
            does = "**typical**: " + re.sub(r"variants read", "variants of the gene read in your file",
                                         g.get("fn_evidence") or "no change with a known effect") + "."
            common = "the common forms"
        else:
            dna, does, common = "not in your file", "No reading.", ""
        rows.append([f"**{n}**", dna, does, common, role])
        fill, edge = CALL_FILL.get(c), CALL_EDGE.get(c)
        if fill:
            styles.append(("BACKGROUND", (0, i), (0, i), fill))
        if edge:
            styles.append(("LINEBEFORE", (0, i), (0, i), 3, edge))
        if c == "altered":
            styles.append(("BOX", (0, i), (0, i), 0.6, INK, None, (1, 1.5)))
    return rows, styles


def call_legend(width=CW):
    d = Drawing(width, 18)
    x = 0
    for c, lab in (("GoF", "more active"), ("LoF", "less active"), ("altered", "changed, direction unclear"),
                   ("variant", "trait-linked variants"), ("normal", "typical"), (None, "not read or no known effect")):
        d.add(Rect(x, 5, 9, 9, fillColor=CALL_FILL.get(c, colors.white), strokeColor=CALL_EDGE.get(c, LINE),
                   strokeWidth=0.8, strokeDashArray=[1, 1.5] if c == "altered" else None))
        _t(d, x + 13, 7, lab, 7.2, "start", INK)
        x += 13 + stringWidth(lab, "Body", 7.2) + 14
    return d


PHASE_DAYS = {"menses": (1, 5), "follicular": (1, 13), "ovulation": (13, 15), "luteal": (15, 28)}
PHASE_RECAP = {
    "menses": "Progesterone and oestradiol have fallen at the end of the last cycle, the lining is shed, and FSH is "
              "already rising for the next round. Chapter 1, Day 1: the period.",
    "follicular": "FSH recruits a group of follicles; one wins, and its oestradiol rebuilds the lining and thins the "
                  "cervical mucus. Chapter 1, The follicular phase.",
    "ovulation": "Rising oestradiol flips the brain from brake to accelerator; the LH surge matures the egg and breaks "
                 "the follicle open. Chapter 1, Ovulation.",
    "luteal": "The emptied follicle becomes the corpus luteum; its progesterone makes the lining receptive and warms the "
              "body, and without an embryo it fades and the period follows. Chapter 1, The luteal phase."}


def phase_reminder(ph, width=CW):
    """The textbook hormone curves of chapter 1, small, with the phase's days lit and the rest washed out."""
    h = 116
    d = Drawing(width, h)
    x0, x1 = 34, width - 8
    top, bot, lt, lb = h - 22, 62, 50, 28
    sx = lambda day: x0 + (x1 - x0) * (day - 1) / 27
    sy = lambda v: bot + (top - bot) * v
    a, b = PHASE_DAYS[ph]
    d.add(Rect(sx(a), lb - 2, sx(b) - sx(a), top - lb + 8, fillColor=colors.HexColor("#f6e3dc"), strokeColor=None))
    for name, col, pts in CYCLE_HORMONES:
        f = E.pchip([u for u, _ in pts], [v for _, v in pts])
        line = []
        for k in range(109):
            t = 1 + 27 * k / 108
            line += [sx(t), sy(max(0, min(1.02, f(t))))]
        d.add(PolyLine(line, strokeColor=col, strokeWidth=1.3))
    f = E.pchip([u for u, _ in CYCLE_LINING], [v for _, v in CYCLE_LINING])
    poly = [sx(1), lb]
    for k in range(109):
        t = 1 + 27 * k / 108
        poly += [sx(t), lb + (lt - lb) * max(0, f(t))]
    poly += [sx(28), lb]
    d.add(Polygon(poly, fillColor=colors.HexColor("#e9b3a1"), strokeColor=None))
    for lo, hi in ((1, a), (b, 28)):   # wash out the days outside the phase
        if hi > lo:
            d.add(Rect(sx(lo), lb - 2, sx(hi) - sx(lo), top - lb + 8, fillColor=colors.white, fillOpacity=0.72,
                       strokeColor=None))
    for name, lo, hi in (("PERIOD", 1, 5), ("FOLLICULAR", 5, 13), ("OVULATION", 13, 15), ("LUTEAL", 15, 28)):
        on = {"menses": "PERIOD", "follicular": "FOLLICULAR", "ovulation": "OVULATION", "luteal": "LUTEAL"}[ph] == name
        _t(d, (sx(lo) + sx(hi)) / 2, h - 10, name, 6.4, "middle", HER if on else MUTED, "Semi" if on else "Body")
    _t(d, x0 - 4, lb + 6, "Lining", 6.2, "end", INK, "Semi")
    _t(d, x0 - 4, (top + bot) / 2, "Hormones", 6.2, "end", INK, "Semi")
    x = sx(1)
    for name, col, _ in CYCLE_HORMONES:   # a small key in place of the curve labels
        d.add(Line(x, 4, x + 10, 4, strokeColor=col, strokeWidth=1.6))
        _t(d, x + 13, 1.5, name, 6.4, "start", INK)
        x += 13 + stringWidth(name, "Body", 6.4) + 12
    for day in (1, 7, 14, 21, 28):
        _t(d, sx(day), lb - 10, f"day {day}", 6, "middle")
    return d


def phase_tables(p):
    from reportlab.platypus import Table, TableStyle
    ctx = gene_context(p)
    calls, fns, vep, info = ctx["calls"], ctx["fns"], ctx["vep"], ctx["info"]
    st = h2("Your genes in each phase")
    st.append(P("Before the steps one by one, the genes of each phase in one table, the same genes and colours as the "
                "Fertility tab's cycle. A gene is placed in a phase by what it does there (its Gene Ontology process and "
                "the organs it works in). The colour says what your own variant does to the gene: blue when it makes "
                "the gene <b>more active</b> (more of it is made, or the protein works harder), red when it makes it "
                "<b>less active</b>, a dotted box when it changes the gene in a way whose direction is unclear, grey "
                "when you carry variants near the gene that large studies linked to a fertility trait, and green when "
                "the variants read in the gene are the common, typical forms."))
    st.append(P("A gene comes in two copies, one from each parent. <b>×1</b> means one of your two copies carries the "
                "variant, <b>×2</b> that both do, so the effect is there twice. Every variant is also put against the "
                "population: the share of Europeans with your genotype (from the allele frequencies of the 1000 Genomes "
                "project, assuming the two copies combine at random) and how common the variant allele itself is. "
                "A genotype half of Europeans share is ordinary; one under 5% is uncommon. Most expression changes "
                "were measured in tissues other than the reproductive organs; the notes after the tables say where each "
                "change was measured."))
    st.append(Spacer(1, 2))
    st.append(call_legend())
    widths = [17 * mm, 25 * mm, 50 * mm, 26 * mm, CW - 118 * mm]
    for ph, title, lead in PHASE_ROWS:
        rows, styles = gene_rows(p, ph, calls, vep, fns, info)
        for r in rows[1:]:
            USED_TEXT.append(re.sub(r"<br/>|\*", " ", " ".join(r)))
        head = [CondPageBreak(95 * mm)] + h3(title)
        head += fig(phase_reminder(ph), PHASE_RECAP[ph])
        cnt = {}
        for n in phase_genes(calls, ph):
            c = gene_call(calls.get(n))
            cnt[c] = cnt.get(c, 0) + 1
        parts = [f"{cnt[c]} {w}" for c, w in (("GoF", "more active"), ("LoF", "less active"),
                                               ("altered", "changed in an unclear direction"),
                                               ("variant", "with trait-linked variants"), ("normal", "typical"))
                 if cnt.get(c)]
        head.append(P(f"{lead} {len(rows) - 1} genes: {', '.join(parts)}.", NOTE_P))
        t = ab.table(rows, widths=widths, size=7)
        t.setStyle(TableStyle(styles))
        st += head + [t, Spacer(1, 8)]
    st.append(P("Gene descriptions: UniProt where the fertility module saved one, otherwise the NCBI Gene summary "
                "(via MyGene.info). Variant effects: GTEx for expression, UniProt and MaveDB for protein changes, the GWAS "
                "Catalog for trait links. Population shares: 1000 Genomes European samples, via Ensembl.", NOTE_P))
    return st


# --- chapter 2, second half: what the changes of each phase mean ------------------------------------------------------

MECH_WORD = {"axis": "Hormone signals", "ovary": "Follicle and ovary", "eggs": "The egg", "hormones": "Making hormones",
             "cycle": "Cycle timing", "implantation": "Lining, implantation", "uterus": "The womb", "tubes": "The tubes",
             "pregnancy": "Early pregnancy", "drive": "Desire, behaviour"}
STEP_PHASE = {"loop": "follicular", "follicle": "follicular", "oestradiol": "follicular", "ovulation": "ovulation",
              "luteal": "luteal", "lining": "luteal", "shedding": "menses", "lifetime": "follicular"}
STEP_GROUP = {"loop": "axis", "follicle": "ovary", "oestradiol": "hormones", "ovulation": "cycle", "luteal": "hormones",
              "lining": "implantation", "shedding": "uterus", "lifetime": "eggs"}
REPRO_TISSUE = set(TISSUE_WORD)
PHASE_NAME = {"menses": "Menstruation", "follicular": "The follicular phase", "ovulation": "Ovulation",
              "luteal": "The luteal phase"}
_CTX = {}


def gene_context(p):
    """Everything the phase tables and the phase notes read about her genes, fetched once per profile."""
    if p.id in _CTX:
        return _CTX[p.id]
    calls = theme_calls(p.id)
    fns = {r["gene"]: r for r in p.L("fd_genes")}
    hits, cards = gene_hits(p), cards_by_name(p)
    results = [(st_, a, attribute_reading(a, hits, cards)) for st_ in STEPS for a in st_["attributes"]]
    steps = {}   # gene -> the chapter-1 steps where her reading counts, with its pull
    for st_, a, r in results:
        for c in r["counted"]:
            steps.setdefault(c["gene"], []).append((st_, a, c))
    allg = sorted({n for ph, _, _ in PHASE_ROWS for n in phase_genes(calls, ph)} | set(steps))
    rsids = set()
    for n in allg:
        g = calls.get(n) or {}
        if g.get("rsid"):
            rsids.add(g["rsid"])
        for f in (J(g.get("evidence"), {}) or {}).get("findings") or []:
            rsids.add(f["rsid"])
    for lst in steps.values():
        for _, _, c in lst:
            if c["kind"] == "eqtl":
                rsids.add(c["it"]["rsid"])
    from cluster_analysis import sources
    ctx = {"calls": calls, "fns": fns, "hits": hits, "cards": cards, "results": results, "steps": steps,
           "vep": sources.ensembl_vep(sorted(rsids)), "info": sources.mygene_info(allg)}
    _CTX[p.id] = ctx
    return ctx


def group_of(g, ph):
    """The part of the phase a gene works in: its first Gene Ontology mechanism that belongs to the phase."""
    facets = J((g or {}).get("facets"), []) or []
    for m in facets:
        if ph in MECH_PHASES.get(m, []) and m in MECH_WORD:
            return m
    for m in [(g or {}).get("primary")] + facets:
        if m in MECH_WORD:
            return m
    return "axis"


def gene_facts(n, ctx):
    """One gene as the phase notes tell it: her call, the evidence behind it, where it leads, how common it is."""
    g = ctx["calls"].get(n) or {}
    ev = J(g.get("evidence"), {}) or {}
    c = gene_call(g)
    steps = ctx["steps"].get(n, [])
    repro = [x for x in (ctx["hits"].get(n) or {}).get("eqtl") or [] if x["tissue"] in REPRO_TISSUE]
    dose = g.get("dose")
    if c in (None, "normal", "unknown") and steps:   # read only through a step: her reading there sets the call
        first = steps[0][2]
        if first["kind"] == "eqtl":
            c, dose = ("GoF" if first["it"]["direction"] == "more" else "LoF"), first["it"]["copies"]
        else:
            c = "altered"
    rsid, gt = g.get("rsid"), g.get("genotype")
    gw = []
    for f in ev.get("findings") or []:
        for it in f.get("items") or []:
            if it.get("source") == "GWAS" and (it.get("copies") or 0) > 0 and it.get("pubmed"):
                gw.append({**it, "rsid": f["rsid"], "genotype": f["genotype"]})
                if not rsid:
                    rsid, gt = f["rsid"], f["genotype"]
    if not rsid and steps and steps[0][2]["kind"] == "eqtl":
        rsid = steps[0][2]["it"]["rsid"]
    sh = eur_share(rsid, gt, ctx["vep"]) if rsid and gt else None
    dis = sorted(((k, v["genetic"]) for k, v in (ev.get("diseases") or {}).items() if (v.get("genetic") or 0) >= 0.3),
                 key=lambda x: -x[1])
    measured = [st_c for st_c in steps if st_c[2]["kind"] == "card"]
    strength = (3 if repro or measured or g.get("basis") == "protein" else 0) + (2 if gw else 0) + (1 if dis else 0)
    want = {"GoF": "more", "LoF": "less"}.get(c)
    opp = [x for x in repro if want and x["direction"] != want]
    return {"gene": n, "g": g, "call": c, "dose": dose, "opp": opp, "rsid": rsid, "gt": gt, "share": sh[0] if sh else None,
            "repro": repro, "steps": steps, "gwas": gw, "dis": dis, "strength": strength}


def changed_in(ph, ctx):
    """The genes of a phase that her DNA changes, with the genes whose step reading counts in this phase."""
    names = [n for n in phase_genes(ctx["calls"], ph) if gene_call(ctx["calls"].get(n)) not in (None, "normal", "unknown")]
    for n, lst in ctx["steps"].items():
        if n not in names and any(STEP_PHASE[st_["id"]] == ph for st_, _, _ in lst):
            names.append(n)
    out = [gene_facts(n, ctx) for n in names]
    for f in out:
        f["group"] = group_of(ctx["calls"].get(f["gene"]), ph)
        for st_, _, _ in f["steps"]:
            if STEP_PHASE[st_["id"]] == ph:
                f["group"] = STEP_GROUP[st_["id"]]
                break
    return [f for f in out if f["call"] not in (None, "normal", "unknown")]


def chip_w(label, size=6.6):
    return stringWidth(label, "Semi", size) + 8


def chip(d, x, y, label, call, size=6.6, h=11):
    w = chip_w(label, size)
    d.add(Rect(x, y, w, h, rx=2.5, ry=2.5, fillColor=CALL_FILL.get(call, colors.white),
               strokeColor=CALL_EDGE.get(call, LINE), strokeWidth=0.8,
               strokeDashArray=[1, 1.5] if call == "altered" else None))
    _t(d, x + w / 2, y + 3.2, label, size, "middle", INK, "Semi")
    return w


def chip_label(f):
    return f["gene"] + (f" ×{f['dose']}" if f["dose"] == 2 and f["call"] in ("GoF", "LoF") else "")


def tug_of_war(items, width=CW):
    """One phase: each part of it as a row, the genes your DNA makes less active pulling left, more active right,
    the rest (direction unclear, trait-linked) at the side."""
    groups = [m for m in MECH_WORD if any(f["group"] == m for f in items)]
    lw, gap = 30 * mm, 4
    side = (width - lw - 44 * mm) / 2
    mid = lw + side
    ox = mid + side + 6 * mm
    rows = []
    for m in groups:
        fs = [f for f in items if f["group"] == m]
        lines = {}
        for key, sel, room in (("L", ("LoF",), side - 4), ("R", ("GoF",), side - 4), ("O", ("altered", "variant"), width - ox)):
            lanes, cur, used = [], [], 0
            for f in sorted((f for f in fs if f["call"] in sel), key=lambda f: -f["strength"]):
                w = chip_w(chip_label(f)) + gap
                if cur and used + w > room:
                    lanes.append(cur)
                    cur, used = [], 0
                cur.append(f)
                used += w
            if cur:
                lanes.append(cur)
            lines[key] = lanes
        rows.append((m, lines, max(1, *(len(v) for v in lines.values()))))
    lh = 14
    h = sum(k for _, _, k in rows) * lh + len(rows) * 6 + 30
    d = Drawing(width, h)
    y = h - 12
    _t(d, mid - 6, y, "← less active", 6.8, "end", HER, "Semi")
    _t(d, mid + 6, y, "more active →", 6.8, "start", POP, "Semi")
    _t(d, ox, y, "direction unclear, trait-linked", 6.8, "start", MUTED, "Semi")
    y -= 8
    top = y
    for m, lines, k in rows:
        y -= k * lh + 6
        d.add(Line(0, y + 2, width, y + 2, strokeColor=GRID, strokeWidth=0.5))
        _t(d, 0, y + 2 + (k * lh) / 2 + 1, MECH_WORD[m], 7.4, "start", INK, "Semi")
        for key, lanes in lines.items():
            for j, lane in enumerate(lanes):
                yy = y + 2 + (k - 1 - j) * lh + 3
                if key == "L":
                    x = mid - 4
                    for f in lane:
                        w = chip_w(chip_label(f))
                        x -= w
                        chip(d, x, yy, chip_label(f), f["call"])
                        x -= gap
                else:
                    x = mid + 4 if key == "R" else ox
                    for f in lane:
                        x += chip(d, x, yy, chip_label(f), f["call"]) + gap
    d.add(Line(mid, y + 2, mid, top, strokeColor=INK, strokeWidth=0.8))
    return d


def lc(t):
    return t[:1].lower() + t[1:] if t[1:2].islower() else t


def share_words(f):
    if f["share"] is None:
        return ""
    return f"{f['gt']}, shared by {pct_words(f['share'])} of European women"


def evidence_words(f, ctx):
    """What her variant does and where it was measured, with the reproductive tissue first."""
    g, n, out = f["g"], f["gene"], []
    ev = re.sub(r";\s*\d+ cop(y|ies)$", "", g.get("fn_evidence") or "")
    ev = re.sub(r"\(strongest: ([^)]*)\)", lambda m: "(strongest: " + m.group(1).lower() + ")", ev)
    if f["repro"]:
        parts = []
        for e in sorted(f["repro"], key=lambda e: -abs(e.get("nes") or 0))[:3]:
            parts.append(f"{'more' if e['direction'] == 'more' else 'less'} in the "
                         f"{TISSUE_WORD.get(e['tissue'], e['tissue'])}")
        out.append(f"In the reproductive tissues GTEx measured, your copies of {f['repro'][0]['allele']} at "
                   f"{f['repro'][0]['rsid']} go with {n} made {', '.join(parts)}.")
        m = re.match(r"^[ACGT] (raises|lowers) ", ev)
        far = re.search(r"in (\d+) tissues?", ev)
        if ev and m:
            out.append(f"Across the body: {ev}.")
        if f["opp"]:
            ts = sorted({TISSUE_WORD.get(e["tissue"], e["tissue"]) for e in f["opp"]})
            t = ", ".join(ts[:-1]) + " and " + ts[-1] if len(ts) > 1 else ts[0]
            out.append(f"So the reading in the {t} goes the other way from the call, which follows the body-wide measurement; "
                       f"which direction holds where this phase happens has not been settled.")
    elif ev:
        out.append(ev[:1].upper() + ev[1:] + ("." if not ev.endswith(".") else ""))
        if g.get("basis") == "expression" or re.search(r"expression", ev):
            out.append("None of these tissues is a reproductive one, so whether the change holds in the ovary, the "
                       "pituitary or the womb has not been measured.")
    for st_, a, c in f["steps"]:
        if c["kind"] == "card":
            out.append("The " + card_words(c["card"])[0:1].lower() + card_words(c["card"])[1:])
    return " ".join(out)


def where_it_leads(f):
    out = []
    seen = set()
    for st_, a, c in f["steps"]:
        if a["name"] in seen or not c["sign"]:
            continue
        seen.add(a["name"])
        out.append(f"For <i>{html.escape(lc(a['name']))}</i> (chapter 1, {html.escape(st_['title'].split(':')[0])}) "
                   f"this is {pull_words(a, c['sign'])}: {html.escape((c['why'] or '').rstrip('.'))}.")
    if f["dis"]:
        names = [TRAIT_NAMES.get(k, k) for k, _ in f["dis"][:4]]
        out.append(f"Human genetics ties {f['gene']} to {', '.join(names[:-1]) + ' and ' + names[-1] if len(names) > 1 else names[0]} "
                   f"(Open Targets, genetic association score {', '.join(you(f'{v:.2f}') for _, v in f['dis'][:4])}).")
    for it in f["gwas"][:3]:
        eff = it.get("effect")
        size = (f", odds ratio {you(f'{eff:.3g}')} per copy" if it.get("kind") == "odds ratio" and eff else
                f", effect {you(f'{eff:.2g}')} per copy" if eff else "")
        out.append(f"Your {it['rsid']} ({it['genotype']}): {copies_words(it['copies'], it['allele'])}, linked to "
                   f"{trait_words(it['what'], it.get('direction'))}{size} (PMID {it['pubmed']}).")
    return " ".join(out)


def gene_note(f, ctx):
    n, c = f["gene"], f["call"]
    col = {"GoF": "#3b5bdb", "LoF": "#c4572e"}.get(c, "#5c6378")
    tag = CALL_WORD.get(c, c) + (f" ×{f['dose']}" if f["dose"] and c in ("GoF", "LoF") else "")
    head = f"<b>{n}</b> · <font color='{col}'><b>{tag}</b></font>"
    if f["share"] is not None:
        head += f" · {html.escape(share_words(f))}"
    role, _ = gene_role(n, ctx["fns"], ctx["info"])
    role = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", html.escape(role))
    body = [P(head, GENE_HEAD)]
    if role:
        body.append(P(role, GENE_P))
    e = evidence_words(f, ctx)
    if e:
        body.append(P("<font color='#c4572e'>Yours:</font> " + e, GENE_P))
    w = where_it_leads(f)
    if w:
        body.append(P("<font color='#c4572e'>Where it leads:</font> " + w, GENE_P))
    return [KeepTogether(body)]


GENE_HEAD = ParagraphStyle("genehead", parent=S["p"], leftIndent=0, spaceBefore=4, spaceAfter=1.5, fontSize=9.6,
                           leading=13)


def phase_meaning(p, ph, ctx, told):
    """One phase: the tug of war, the best-supported changes told gene by gene, the rest in one line."""
    items = changed_in(ph, ctx)
    if not items:
        return []
    st = h2(f"{PHASE_NAME[ph]}: what your changes mean")
    more = [f for f in items if f["call"] == "GoF"]
    less = [f for f in items if f["call"] == "LoF"]
    other = [f for f in items if f["call"] not in ("GoF", "LoF")]
    strong = [f for f in items if f["strength"] >= 2]
    rare = sorted((f for f in items if f["share"] is not None), key=lambda f: f["share"])
    cnt = [x for x in (f"{len(more)} more active" if more else "", f"{len(less)} less active" if less else "",
                       f"{len(other)} changed in another way" if other else "") if x]
    lead = f"Your DNA changes {len(items)} gene{'s' if len(items) != 1 else ''} of this phase: {', '.join(cnt)}. "
    lead += (f"{len(strong)} of them {'have' if len(strong) != 1 else 'has'} more than a single expression measurement "
             "behind {0}: a reading in a reproductive tissue, a study of the form you carry, or a genome-wide study "
             "of a fertility trait. ".format("them" if len(strong) != 1 else "it")) if strong else \
        "Each rests on one expression measurement in tissues outside the reproductive system. "
    if rare:
        r0 = rare[0]
        lead += (f"The least common is {r0['gene']}: {pct_words(r0['share'])} of European women share your genotype"
                 + ("; the rest are shared by a fifth or more." if len(rare) > 1 and rare[1]["share"] >= 0.2 else "."))
    st.append(P(lead))
    st += fig(tug_of_war(items), f"{PHASE_NAME[ph]}: the genes your DNA changes, by the part of the phase they work in. "
                                 "Left of the line: less active; right: more active; ×2: both copies.")
    for f in sorted(items, key=lambda f: (-f["strength"], CALL_RANK.get(f["call"], 5))):
        if f["gene"] in told:
            continue
        if f["strength"] < 1 and not f["steps"]:
            continue
        told.add(f["gene"])
        st += gene_note(f, ctx)
    weak = [f for f in items if f["gene"] not in told and f["strength"] < 1 and not f["steps"]]
    if weak:
        parts = []
        for f in weak:
            tis = re.search(r"\(strongest: ([^)]*)\)|in 1 tissue \(([^)]*)\)", f["g"].get("fn_evidence") or "")
            where = (tis.group(1) or tis.group(2)).lower() if tis else ""
            parts.append(f"<b>{f['gene']}</b> {CALL_WORD.get(f['call'])}"
                         + (f" ×{f['dose']}" if f["dose"] and f["call"] in ("GoF", "LoF") else "")
                         + (f" ({where})" if where else ""))
            told.add(f["gene"])
        st.append(P("Also changed, measured only in tissues outside the reproductive system and with no genetic link "
                    "to a fertility trait yet: " + "; ".join(parts) + ". Their part in this phase comes from what the "
                    "genes do, not from a measurement in the ovary or the womb.", NOTE_P))
    lines = []
    if more:
        lines.append(f"<b>More active</b>: {', '.join(chip_label(f) for f in sorted(more, key=lambda f: -f['strength']))}.")
    if less:
        lines.append(f"<b>Less active</b>: {', '.join(chip_label(f) for f in sorted(less, key=lambda f: -f['strength']))}.")
    if other:
        lines.append(f"<b>Changed in another way</b>: {', '.join(f['gene'] for f in other)}.")
    pulls = []
    for f in items:
        for st_, a, c in f["steps"]:
            if STEP_PHASE[st_["id"]] == ph and c["sign"]:
                pulls.append(f"{lc(a['name'])} towards {a['words'][0] if c['sign'] > 0 else a['words'][1]} ({f['gene']})")
    if pulls:
        lines.append("<b>Steps of chapter 1 your readings pull</b>: " + "; ".join(dict.fromkeys(pulls)) + ".")
    st += yours(f"{PHASE_NAME[ph]} in your genes", lines)
    return st


def cycle_columns(ctx, width=CW):
    """The four phases side by side, every gene your DNA changes as a chip, as on the Fertility tab's cycle."""
    cols = [(ph, changed_in(ph, ctx)) for ph, _, _ in PHASE_ROWS]
    cw = width / 4
    lh = 14
    lanes = {}
    for ph, items in cols:
        out, cur, used = [], [], 0
        for f in sorted(items, key=lambda f: (CALL_RANK.get(f["call"], 5), -f["strength"])):
            w = chip_w(chip_label(f)) + 3
            if cur and used + w > cw - 8:
                out.append(cur)
                cur, used = [], 0
            cur.append(f)
            used += w
        if cur:
            out.append(cur)
        lanes[ph] = out
    k = max(len(v) for v in lanes.values())
    h = k * lh + 44
    d = Drawing(width, h)
    for i, (ph, items) in enumerate(cols):
        x0 = i * cw
        d.add(Rect(x0 + 1, 0, cw - 2, h, fillColor=colors.HexColor("#fbf7f5"), strokeColor=None))
        _t(d, x0 + 5, h - 12, PHASE_NAME[ph].replace("The ", "").upper(), 6.8, "start", HER, "Semi")
        typ = sum(1 for n in phase_genes(ctx["calls"], ph) if gene_call(ctx["calls"].get(n)) == "normal")
        _t(d, x0 + 5, 5, f"{len(items)} changed · {typ} typical", 6.4, "start", MUTED)
        for j, lane in enumerate(lanes[ph]):
            x = x0 + 5
            for f in lane:
                x += chip(d, x, h - 32 - j * lh, chip_label(f), f["call"]) + 3
    return d


def share_strip(facts, width=CW):
    """Every gene your DNA changes, placed by how many European women share your genotype."""
    fs = sorted((f for f in facts if f["share"] is not None), key=lambda f: f["share"])
    x0, x1 = 6, width - 6
    sx = lambda v: x0 + (x1 - x0) * v
    lanes = []
    place = []
    for f in fs:
        w = chip_w(chip_label(f), 6.2)
        x = min(max(sx(f["share"]) - w / 2, x0), x1 - w)
        for j, lane in enumerate(lanes):
            if x > lane + 2:
                lanes[j] = x + w
                place.append((f, x, j))
                break
        else:
            lanes.append(x + w)
            place.append((f, x, len(lanes) - 1))
    lh = 11.5
    h = len(lanes) * lh + 34
    d = Drawing(width, h)
    ya = 18
    d.add(Rect(sx(0), ya, sx(0.05) - sx(0), h - ya - 4, fillColor=colors.HexColor("#f6e3dc"), strokeColor=None))
    d.add(Line(x0, ya, x1, ya, strokeColor=GREY, strokeWidth=0.8))
    for v in (0, 0.05, 0.25, 0.5, 0.75, 1):
        d.add(Line(sx(v), ya - 3, sx(v), ya, strokeColor=GREY, strokeWidth=0.6))
        _t(d, sx(v), ya - 11, f"{v * 100:.0f}%", 6.6, "middle")
    _t(d, sx(0.025), h - 10, "uncommon", 6.4, "middle", HER, "Semi")
    _t(d, (x0 + x1) / 2, 0, "European women who share your genotype", 6.8, "middle")
    for f, x, j in place:
        chip(d, x, ya + 4 + j * lh, chip_label(f), f["call"], 6.2, 10)
    return d


def overview(p, ctx):
    from reportlab.platypus import TableStyle
    st = h2("Your cycle in your genes: the overview")
    st.append(P("Every gene of the four phases that your DNA changes, in one place. First by phase, as on the Fertility "
                "tab's cycle; then by how common your genotype is, so the unusual ones stand out; then each change with "
                "where it leads, the best-supported first."))
    st += fig(cycle_columns(ctx), "The genes your DNA changes in each phase: blue more active, red less active, dotted "
                                  "direction unclear, grey trait-linked variants; ×2 when both copies carry it.")
    seen, facts = set(), []
    for ph, _, _ in PHASE_ROWS:
        for f in changed_in(ph, ctx):
            if f["gene"] not in seen:
                seen.add(f["gene"])
                f["phases"] = [PHASE_NAME[x].replace("The ", "").split()[0].lower() for x, _, _ in PHASE_ROWS
                               if any(y["gene"] == f["gene"] for y in changed_in(x, ctx))]
                facts.append(f)
    known = [f for f in facts if f["share"] is not None]
    big = sum(1 for f in known if f["share"] >= 0.25)
    rare = sum(1 for f in known if f["share"] < 0.05)
    st += fig(share_strip(facts), "How common each of your changes is: the share of European women with your genotype "
                                  f"(1000 Genomes, via Ensembl). {big} of the {len(known)} are shared by a quarter or "
                                  f"more of European women, {rare} by fewer than 1 in 20.")
    rows = [["Gene", "Your change", "Phases", "Shared by", "Where it leads"]]
    styles = []
    for i, f in enumerate(sorted(facts, key=lambda f: (-f["strength"], CALL_RANK.get(f["call"], 5))), start=1):
        lead = []
        for st_, a, c in f["steps"]:
            if c["sign"]:
                lead.append(f"{lc(a['name'])}: {a['words'][0] if c['sign'] > 0 else a['words'][1]}")
            elif c["kind"] == "card":
                lead.append(f"measured form {c['card']['name']}")
        if f["repro"] and not lead:
            e = f["repro"][0]
            lead.append(f"{'more' if e['direction'] == 'more' else 'less'} made in the "
                        f"{TISSUE_WORD.get(e['tissue'], e['tissue'])}" + (" (the opposite of the call)" if f["opp"] else ""))
        lead += [TRAIT_NAMES.get(k, k) for k, _ in f["dis"][:3]]
        for it in f["gwas"][:1]:
            lead.append(f"GWAS: linked to {trait_words(it['what'], it.get('direction'))}")
        tag = CALL_WORD.get(f["call"], f["call"]) + (f" ×{f['dose']}" if f["dose"] and f["call"] in ("GoF", "LoF") else "")
        rows.append([f"**{f['gene']}**", tag, ", ".join(dict.fromkeys(f["phases"])),
                     pct_words(f["share"]) if f["share"] is not None else "—",
                     "; ".join(dict.fromkeys(lead)) or "no link to a fertility trait yet"])
        if CALL_FILL.get(f["call"]):
            styles.append(("BACKGROUND", (0, i), (0, i), CALL_FILL[f["call"]]))
        styles.append(("LINEBEFORE", (0, i), (0, i), 3, CALL_EDGE.get(f["call"], LINE)))
        if f["call"] == "altered":
            styles.append(("BOX", (0, i), (0, i), 0.6, INK, None, (1, 1.5)))
    for r in rows[1:]:
        USED_TEXT.append(" ".join(r))
    st += h3("Every change, and where it leads")
    t = ab.table(rows, widths=[19 * mm, 30 * mm, 30 * mm, 17 * mm, CW - 96 * mm], size=7.2)
    t.setStyle(TableStyle(styles))
    st += [t, Spacer(1, 8)]
    lines = []
    for ph, _, _ in PHASE_ROWS:
        it = changed_in(ph, ctx)
        if it:
            mo = [chip_label(f) for f in it if f["call"] == "GoF"]
            le = [chip_label(f) for f in it if f["call"] == "LoF"]
            lines.append(f"<b>{PHASE_NAME[ph]}</b>: " + "; ".join(x for x in (
                f"more active {', '.join(mo[:6])}{' …' if len(mo) > 6 else ''}" if mo else "",
                f"less active {', '.join(le[:6])}{' …' if len(le) > 6 else ''}" if le else "") if x) + ".")
    rare = sorted((f for f in facts if f["share"] is not None), key=lambda f: f["share"])[:3]
    if rare:
        lines.append("<b>Least common</b>: " + ", ".join(f"{f['gene']} ({pct_words(f['share'])})" for f in rare) + ".")
    st += yours("Your cycle in your genes", lines)
    return st


def cycle_glance(p, ctx):
    """Chapter 2 opens with this: each phase, the steps chapter 1 described, and which way the person's genes push each
    one, with what the reading rests on. Directions only: no source says which way is better for a step."""
    from reportlab.platypus import TableStyle
    st = h2("Your cycle at a glance")
    st.append(P("Before the genes one by one, the whole cycle in brief. Each phase is made of the steps chapter 1 "
                "described: the follicle growing, oestradiol being made, the surge that releases the egg, and so on. For "
                "each step the table says which way your genes push it, and what that rests on."))
    counted = lambda r: [c for c in r["counted"] if c["sign"]]
    lines = []
    for ph, _, _ in PHASE_ROWS:
        res = [(a, r) for s_, a, r in ctx["results"] if STEP_PHASE[s_["id"]] == ph and counted(r)]
        if res:
            lines.append(f"<b>{PHASE_NAME[ph]}</b>: " + "; ".join(
                f"{lc(a['name'])} {verdict_word(a, r)}" for a, r in res) + ".")
        else:
            lines.append(f"<b>{PHASE_NAME[ph]}</b>: no step pushed by a change where it happens.")
    st += yours("Your cycle at a glance", lines)
    st.append(P("A step counts as pushed only when one of your variants changes one of its genes <b>in the tissue where "
                "the step happens</b> (GTEx measured it there, in the ovary, womb, pituitary or hypothalamus), or when a "
                "study measured the form of the gene you carry. Each gene's role in the step (more of it drives the step, "
                "or holds it back) comes from UniProt or the study named in chapter 1, so a gene made in larger amounts "
                "can push a step either way. <b>Mixed</b> means your variants pull the step in both directions. "
                "<b>No change found</b> means none of your variants changes the step's genes where it happens; the "
                "genes may still differ in other tissues, which the phase tables below show."))
    st.append(P("The direction is not a grade. A stronger or weaker step is a difference between people, and the studies "
                "behind these genes measured how much of a gene is made, not how well a cycle works.", NOTE_P))
    for ph, title, _ in PHASE_ROWS:
        res = [(s_, a, r) for s_, a, r in ctx["results"] if STEP_PHASE[s_["id"]] == ph]
        rows = [["Step", "Your genes push it", "What this rests on"]]
        styles = []
        for i, (s_, a, r) in enumerate(res, start=1):
            behind = []
            for c in r["counted"]:
                if c["kind"] == "eqtl":
                    e = c["it"]
                    behind.append(f"**{c['gene']}** made {'more' if e['direction'] == 'more' else 'less'} in the "
                                  f"{TISSUE_WORD.get(e['tissue'], e['tissue'].lower())} ({e['rsid']}, GTEx)")
                else:
                    behind.append(f"**{c['gene']}**: you carry the studied form {html.escape(c['card']['name'])}")
            if not behind and r["elsewhere"]:
                behind.append("changes in " + ", ".join(f"**{x['gene']}**" for x in r["elsewhere"][:4])
                              + " seen only in other tissues")
            if not behind:
                behind.append("none of your variants changes these genes where the step happens")
            word = verdict_word(a, r)
            if r["verdict"] == "mixed":
                word = f"mixed: {you(r['up'])} {a['words'][0]}, {you(r['down'])} {a['words'][1]}"
            rows.append([f"{a['name']}", f"**{word}**" if r["verdict"] in ("up", "down", "mixed") else word,
                         "; ".join(behind)])
            fill = {"up": POP_PALE, "down": HER_PALE, "mixed": colors.HexColor("#eceef4")}.get(r["verdict"])
            if fill:
                styles.append(("BACKGROUND", (1, i), (1, i), fill))
            styles.append(("LINEBEFORE", (1, i), (1, i), 3, {"up": POP, "down": HER, "mixed": GREY}.get(r["verdict"], LINE)))
        cnt = {}
        for n in phase_genes(ctx["calls"], ph):
            c = gene_call(ctx["calls"].get(n))
            cnt[c] = cnt.get(c, 0) + 1
        parts = [f"{you(cnt[c])} {w}" for c, w in (("GoF", "more active"), ("LoF", "less active"),
                                                    ("altered", "changed in an unclear direction"), ("normal", "typical"))
                 if cnt.get(c)]
        facts = [f for f in changed_in(ph, ctx) if f["share"] is not None]
        rare = min(facts, key=lambda f: f["share"]) if facts else None
        note = (f"Across all {you(sum(cnt.values()))} genes of the phase, in any tissue: {', '.join(parts)}."
                if parts else "")
        if rare:
            note += (f" Your least common genotype here: {rare['gene']} {rare['gt']}, shared by "
                     f"{pct_words(rare['share'])} of European women.")
        for r_ in rows[1:]:
            USED_TEXT.append(re.sub(r"\*", "", " ".join(r_)))
        USED_TEXT.append(note)
        t = ab.table(rows, widths=[38 * mm, 40 * mm, CW - 78 * mm], size=7.4)
        t.setStyle(TableStyle(styles))
        st += [CondPageBreak(45 * mm)] + h3(title) + [t, Spacer(1, 3)] + ([P(note, NOTE_P)] if note else [])
    return st


def ch_genes(p):
    ctx = gene_context(p)
    st = chapter(2, "Your genes through the cycle", "The same phases as chapter 1, now with the genes that run them: what "
                 "each gene does, what your DNA changes in it, how common that is, and where it leads.")
    st.append(P("Every step of the cycle is carried out by proteins, and every protein is made from a gene. This chapter "
                "takes the four phases of chapter 1 and, for each, names the genes that do the work, says what each one "
                "does (from UniProt, the reference database of proteins, and the Gene Ontology map of biological "
                "processes) and what your variants change in it."))
    st.append(P("A variant can change a gene in two ways the report can read. It can change <b>how much</b> of the gene "
                "is made, which the GTEx project measured in donated tissue for each common variant. Or it can change "
                "<b>the protein itself</b>, and then a study that compared people with each form says what that did. "
                "Most expression measurements come from tissues such as skin, muscle or blood; the report says so each "
                "time, and gives most weight to changes measured in a reproductive tissue, to forms a study measured, and "
                "to genes that genome-wide studies tied to a fertility trait."))
    st.append(P("The chapter has four parts: the cycle at a glance, which way your genes push each step; the genes of "
                "each phase in a table; then, phase by phase, what your changes mean, the best-supported first; and last, "
                "every change on one overview."))
    st += cycle_glance(p, ctx)
    st += phase_tables(p)
    told = set()
    for ph, _, _ in PHASE_ROWS:
        st += phase_meaning(p, ph, ctx, told)
    st += overview(p, ctx)
    return st


def stands_out(p):
    story = h2("What stands out in your DNA")
    story.append(P("Your results ranked by how unusual they are: the fewer women share a result, the higher it comes. "
                   "Each points to the chapter that explains it."))
    where = {"score": {"menarche": 3, "menopause": AGE_CH, "cycle": 3, "heavy_bleeding": 3, "endometriosis": ENDO,
                       "fibroids": 3, "pcos": 3, "testosterone": SEX_CH}, "meno": AGE_CH, "clock": AGE_CH, "pain": 3,
             "geno": 2}
    for k, f in enumerate(findings(p)[:7]):
        ch = where[f["kind"]].get(f["id"], 3) if isinstance(where[f["kind"]], dict) else where[f["kind"]]
        story.append(KeepTogether([P(f"<font color='#c4572e'><b>{k + 1}.</b></font> <b>{html.escape(f['head'])}</b>",
                                     ParagraphStyle("fh", parent=S["p"], fontSize=10.4, leading=14, spaceAfter=1)),
                                   P(html.escape(f["text"]) + f" <font color='#5c6378'>Chapter {ch}.</font>",
                                     ParagraphStyle("ft", parent=S["p"], leftIndent=13, spaceAfter=8))]))
    return story


def ch_scores(p):
    rows = [s for s in p.scores if s.get("pct") is not None]
    rows.sort(key=lambda x: -x["r2"])
    st = chapter(3, "Your DNA scores, archetypes and clinical markers", "A DNA score adds up thousands of small effects "
                 "across the genome into one number and places you among European women. This chapter explains what a "
                 "score can and cannot say, shows your scores, places them among the archetypes of fertility, and ends "
                 "with the genes behind the markers a clinic reads.")
    st += section("gen", "## In one page", demote=0, title="Genetics in one page")
    st += h2("Your scores on one scale")
    st.append(P("Each line is one score, placed among European women: <b>Top N%</b> means N in 100 score as high or "
                "higher, <b>Bottom N%</b> as low or lower, followed by what that direction means. The impact says how much "
                "of the trait the genetics studied so far can explain."))
    st += fig(score_strip(p), "Your scores on one scale, most unusual first; the dashed line is the average.")
    st += stands_out(p)
    st += h2("How much of each trait your DNA file can explain")
    st.append(P("Twin studies measure how much of a trait is inherited in total; a DNA score captures the part the "
                "genome-wide studies have found so far. The gap between the two is why a score shifts the odds without "
                "deciding them. These are the shares your scores capture:"))
    st += fig(bars([(r["name"], r["r2"] * 100, f"{r['r2'] * 100:.1f}% · GWAS impact {r['level']}", GREY) for r in rows],
                   unit="%", vmax=12, label_w=56 * mm),
              "Share of the differences between women each of your scores explains (the score's own evaluation, or the "
              "lead variants' share in their study).")
    st += yours("In your DNA", [f"<b>{r['name']}</b>: {r['band']}" for r in rows[:3]] +
                ["Age dominates every chance in this report; your scores move the curves the studies draw by age."])
    st += ch4(p)
    st += ch6(p)
    return st


def ch4(p):
    lv = lean(p)
    st = h2("Archetypes of fertility")
    st.append(P("Some women conceive fast and carry more of the risks that come with it; others take longer with fewer. "
                "The archetypes below are the patterns the studies describe, and where your DNA leans among them."))
    sp, rk = lv["speed"], lv["risk"]
    st += yours("In your DNA", [
        f"<b>Speed</b>: your scores lean {'towards faster' if sp > 0.15 else 'towards slower' if sp < -0.15 else 'to neither side'} "
        f"(summary {sp:+.2f} SD: menopause, PCOS and endometriosis scores).",
        f"<b>Risk</b>: {'towards more' if rk > 0.15 else 'towards less' if rk < -0.15 else 'to neither side'} "
        f"(summary {rk:+.2f} SD: PCOS, endometriosis and fibroid scores, and the clotting variants).",
        f"<b>Twins</b>: {twin_text(p)} (Mbarek 2016)."])
    st += fig(lean_map(p, lv), "Speed against risk. The archetypes are placed as the research notes describe them, "
                               "sized roughly by how common they are (schematic); your mark is the average of your scores on "
                               "each axis (method in the appendix).")
    st += section("cycle", "## Archetypes of fertility: an overview", upto="### Ovulation disorders by hormone pattern")
    st += h2("Your genetic archetypes")
    st.append(P("The genetics notes describe the archetypes a DNA file can speak to. For each, your indicator and how far "
                "you lean (one standard deviation or more: clearly; half: slightly)."))
    st += tbl(archetype_rows(p), [52 * mm, 70 * mm, CW - 122 * mm], 8)
    st += section("extra", "## Twinning: the fast end of fertility")
    return st


def ch5(p):
    st = chapter(AGE_CH, "Getting older, the chance of a baby, and IVF", "This chapter brings the report together. "
                 "Every woman is born with all the eggs she will have; the pool shrinks from birth, the menopause comes "
                 "when about a thousand are left, and the chance of a pregnancy falls along the way. Your scores from "
                 f"chapter 3 move when that happens, the outside factors of chapter {OUT_CH} move it further, and "
                 "together they set how late a woman can start trying and still have the children she wants, and what "
                 "IVF can add.")
    st += built_on(p)
    mp = p.me.get("menopause") or {}
    d_med = p.est["median"] - p.pop["median"]
    st += yours("In your DNA", [
        f"<b>Menopause score</b> (chapter 3): {p.score['menopause']['band']} ({mp.get('read', '?')} of {mp.get('leads', 52)} "
        f"lead variants read; they explain {mp.get('r2', 0) * 100:.1f}% of the differences, Ruth 2021). It sets your "
        "menopause estimate and egg reserve, and through them the end of fertility in your starting ages.",
        f"<b>Estimated menopause</b>: {p.est['median']:.1f}; "
        f"the studies' women {p.pop['median']:.1f} ({months(d_med)} {'earlier' if d_med < 0 else 'later'} for you).",
        f"<b>Before 45</b>: {pct_s(p.est['b45'])} against {pct_s(p.pop['b45'])}; <b>before 40</b>: {pct_s(p.est['b40'])} "
        f"against {pct_s(p.pop['b40'])}."])
    xs = [E.AGES[i] for i in range(len(E.AGES))]
    pop_d = [(x, p.pop["drawn"][i] * 10 * 100) for i, x in enumerate(xs)]
    me_d = [(x, p.est["drawn"][i] * 10 * 100) for i, x in enumerate(xs)]
    st += fig(area_chart([(pop_d, POP, 1.2, [3, 2], None), (me_d, HER, 1.8, None, HER_PALE)], "age at menopause",
                         "share of women per year (%)", 38, 62, 0, max(v for _, v in me_d + pop_d) * 1.15,
                         xticks=[38, 40, 45, 50, 55, 60, 62], yticks=[0, 5, 10, 15], yfmt=lambda t: f"{t:g}%",
                         key=[("You", HER, "line"), ("The studies' women (Mishra 2017)", POP, "line")],
                         marks=[(p.est["median"], 0.5, f"your middle: {you(format(p.est['median'], '.1f'))}", HER)]),
              "When the menopause is likely to come: your estimate against the 51,450 women of InterLACE.")
    st += fig(waterfall([(s["label"], s["median"], "pop" if s["id"] == "population" else "dna") for s in p.meno], "",
                        lambda v: f"{v:.1f}"), "What moved the middle of your estimate, in years.")
    vs = J(mp.get("variants"), [])
    if vs:
        big = sorted(vs, key=lambda v: -abs(v["years"]))[:12]
        block = h3("The genes behind your menopause score")
        block.append(P("Each lead variant with your copies of the allele the study measured, and what it adds against the "
                       "average European woman: years per copy times your copies minus the average (Ruth 2021)."))
        block += fig(contributions([(f"{v['gene'] or v['rsid']} ({v['copies']} of 2)", v["years"]) for v in big], " y",
                                   more_less=("earlier", "later")),
                     "Your twelve largest contributions to the menopause score, in years: the deep bars make it earlier, "
                     "the light ones later.")
        st.append(KeepTogether(block))
    st += h3(f"Your DNA against the outside factors of chapter {OUT_CH}")
    rows = [["What the study measured", "Middle of the menopause estimate", "Before 40", "Before 45"],
            ["Your DNA alone", you(f"{p.est['median']:.1f}"), pct_s(p.est["b40"]), pct_s(p.est["b45"])]]
    for w in p.what_if:
        rows.append([w["label"], you(f"{p.est['median'] + w['median']:.1f} ({sign(w['median'])}{abs(w['median']):.1f})"),
                     pct_s(w["b40"]), pct_s(w["b45"])])
    st += yours("How the outside factors would move your estimate", [
        "The table applies each factor the menopause studies measured to your DNA estimate, as the Fertility tab does "
        "when a box is answered. It shows the size of each factor next to your genes; it is not a reading of your life.",
        f"Your DNA moved the middle of the estimate {abs(p.est['median'] - p.pop['median']):.1f} years; "
        f"smoking 20 or more a day would move it a further {abs(p.what_if[0]['median']):.1f}."])
    st += tbl(rows, [70 * mm, 46 * mm, 26 * mm, CW - 142 * mm], 8.2)
    rows3 = [("Your DNA (menopause and first period scores)", abs(p.est["median"] - p.pop["median"]))]
    rows3 += [(w["label"], abs(w["median"])) for w in p.what_if]
    st += fig(bars([(a, b, you(f"{b:.1f} years"), HER if a.startswith("Your DNA") else GREY) for a, b in sorted(rows3, key=lambda x: -x[1])],
                   label_w=70 * mm),
              "What moves the middle of the menopause estimate most: your DNA against each outside factor the studies measured.")
    pool = E.egg_pool(p.P["pool"], p.est["median"])
    popf = E.egg_pool(p.P["pool"], p.pop["median"])
    ages = [20 + x * 0.25 for x in range(141)]
    st += fig(area_chart([([(a, popf(a)) for a in ages], POP, 1.2, [3, 2], None), ([(a, pool(a)) for a in ages], HER, 1.8, None, None)],
                         "age (years)", "eggs in the pool (log)", 20, 55, 500, 400000, logy=True,
                         xticks=[20, 25, 30, 35, 40, 45, 50, 55], yticks=[1000, 10000, 100000], yfmt=lambda t: f"{t:,.0f}",
                         key=[("You", HER, "line"), ("The studies' women", POP, "line")],
                         marks=[(30, pool(30), you(f"{pool(30):,.0f}") + " at 30", HER),
                                (40, pool(40), you(f"{pool(40):,.0f}") + " at 40", HER)]),
              "Your egg reserve by age (Wallace & Kelsey 2010 curve, moved to your menopause estimate).")
    st += section("cycle", "## Age: the one factor that dominates", upto="### Measuring the reserve: AMH, FSH and their limits")
    st += section("cycle", "### Cycles change before they stop", demote=-1)
    st += section("cycle", "### When the menopause comes", demote=-1)
    st += section("cycle", "## The menopause transition")
    st += fig(timeline(p), "Your reproductive lifespan: the egg pool from your menopause estimate (Wallace 2010 curve), "
                           "with the menopause range and the end of fertility about ten years before it (te Velde 2002).")
    st += reserve_part(p)
    st += chance_part(p)
    st += factors_part(p)
    st += pregnancy_part(p)
    st += ivf_part(p)
    return st


def ch6(p):
    st = h2("The genes behind the clinical fertility markers")
    st.append(P("A clinic reads fertility through a handful of markers: AMH for the reserve, FSH and LH for the "
                "pituitary's drive, the sex hormones, the cycle itself, and clotting. Each has genes that set part of it."))
    st += fig(matrix(p), "The markers a clinic reads against the readable genes in your file: a link where a study in "
                         "the GWAS Catalog or a variant card ties them, filled where you carry the linked allele.")
    st += section("gen", "### FSHB: one variant, many outcomes", demote=-1)
    st += section("gen", "## Hormone genetics")
    st += section("cycle", "## Reading the reserve and the cycle")
    st += section("gen", "## How heritable each trait is")
    return st


def ch7(p):
    st = chapter(8, "How these genes act in you", "Your results one by one: first the scores, which add up thousands of "
                 "small effects, then the single variants whose effects were measured.")
    st.append(P("Ranked by impact, so the scores that capture most of their trait come first."))
    for s in sorted([x for x in p.scores if x.get("pct") is not None], key=lambda x: -x["impact"]):
        block = h3(f"{s['name']}: {s['band']}")
        block.append(P(f"From {s['used']:,} variants read of {s['variants']:,} in the score ({s['study']}); it explains "
                       f"about {s['r2'] * 100:.1f}% of the differences between women: GWAS impact {s['level']}."))
        top, seen = [], set()
        for v in sorted(s["top"], key=lambda v: -abs(v.get("shift") or 0)):
            g = (v.get("gene") or "").strip() or v["rsid"]
            if g in seen:
                continue
            seen.add(g)
            top.append({**v, "gene": g})
        top = top[:5]
        if top:
            items = "; ".join(f"{v.get('gene') or v['rsid']} ({v['copies']} of 2 {v['allele']}, "
                              f"{'towards ' + s['more'] if (v.get('shift') or 0) > 0 else 'towards ' + s['less']})" for v in top)
            block.append(P(f"<font color='#5c6378'>Largest of your contributions: {html.escape(items)}.</font>", "note"))
        st += [KeepTogether(block)]
    st += h2("The single variants")
    st.append(P("The sixteen variants the app reads well, with your genotype, how it was read and how common your "
                "genotype is among European women (1000 Genomes)."))
    rows = [["Variant", "Gene", "You", "How read", "Women with your genotype", "What the studies found"]]
    meaning = {
        "rs10835638": "T lowers FSH: longer cycles, later menopause, less endometriosis",
        "rs11031006": "G: more twins, higher FSH, earlier first period and menopause",
        "rs6166": "Ser680 (C here): longer cycle, more FSH needed in IVF",
        "rs6165": "Moves with N680S", "rs1394205": "GG: AMH lower, more FSH per egg in IVF",
        "rs2293275": "No PCOS link in a meta-analysis", "rs16991615": "A: higher AMH, later menopause",
        "rs10417628": "Strongest AMH-level signal (may be the assay)", "rs314280": "Later first period per allele",
        "rs555607708": "c.1100delC: breast cancer risk; later menopause", "rs2305957": "Embryo aneuploidy (research)",
        "rs17293443": "C: more twins", "rs6025": "T: factor V Leiden, clot risk", "rs1799963": "A: prothrombin, clot risk",
        "rs1801133": "Inconsistent for pregnancy loss", "rs1801131": "Mixed results"}
    for v in p.variants:
        g = p.geno(v["rsid"])
        rows.append([v["rsid"], v["gene"], g["gt"] if g else "not read", (v.get("read_text") or "") if g else "outside the file",
                     f"{g['freq'] * 100:.0f}%" if g and g["freq"] is not None else "—", meaning.get(v["rsid"], "")])
    st += tbl(rows, [22 * mm, 15 * mm, 13 * mm, 32 * mm, 24 * mm, CW - 106 * mm], 7.4)
    for rsid, title, labels in (("rs6166", "FSHR N680S: the FSH receptor", {"title": "FSHR N680S (rs6166)", 0: "Ser/Ser", 1: "Asn/Ser", 2: "Asn/Asn"}),
                                ("rs10835638", "FSHB −211G>T: how much FSH is made", {"title": "FSHB −211G>T (rs10835638)", 0: "GG", 1: "GT", 2: "TT"}),
                                ("rs6025", "Factor V Leiden", {"title": "Factor V Leiden (rs6025)", 0: "no copy", 1: "one copy", 2: "two copies"})):
        d = genotype_bars(p, rsid, labels)
        if d:
            st += fig(d, f"{title}: how often each genotype occurs among European women; yours in the warm colour.")
    ors = []
    for v in p.variants:
        for g in J(v.get("gwas"), []):
            if g.get("kind") == "or" and g.get("effect") and g.get("copies") is not None:
                ors.append((f"{v['gene']} {g['allele']} → {g['trait'][:38]} (you: {g['copies']})", g["effect"], g["effect"], g["effect"]))
    if ors:
        ors = sorted(ors, key=lambda r: -r[1])[:12]
        st.append(KeepTogether(h3("The odds your variants carry") + fig(bp.forest(ors, 0.5, 3, xlabel="odds ratio per copy, as reported (log scale)", ticks=(0.5, 0.75, 1, 1.5, 2, 3), label_w=96 * mm),
                  "Odds ratios per copy of the reported allele in the GWAS Catalog for your readable variants; your copies in "
                  "brackets.")))
    st += section("gen", "## Polygenic scores in practice")
    return st


def ch8(p):
    st = chapter(OUT_CH, "Outside factors: diet, stress, lifestyle and toxins", "What a woman eats, the stress she is "
                 "under, how she moves and sleeps, and the toxins she meets act on the same steps the genes do, and "
                 "some move the odds more than any score. This chapter goes through each in depth, from the studies "
                 f"that measured it; chapter {AGE_CH} then puts them next to your DNA, in your menopause estimate and "
                 "in the age to start a family.")
    st += section("cycle", "## What shifts the odds", upto="### Smoking")
    st += section("out", "## How the factors compare")
    st += section("out", "## Diet")
    st += section("cycle", "### Alcohol, caffeine, diet and supplements", title="Alcohol, supplements and what the reviews conclude")
    st += section("out", "## Stress")
    st += section("cycle", "### Stress, sleep and shift work", title="Stress, night work and pregnancy loss")
    st += section("out", "## Lifestyle")
    st += section("cycle", "### Body weight")
    st += section("out", "## Toxins")
    st += section("cycle", "### Smoking", title="Smoking and the menopause")
    st += section("gen", "## What the risk factors do, by genetic proof")
    st += h2("How the report mixes DNA and outside factors")
    st.append(P("A score shifts where a woman sits on a hidden scale of liability, so it moves the population's curve "
                "rather than replacing it; a study's ratio for an outside factor multiplies the odds within each age band. "
                "The two are taken as independent unless a study adjusted one for the other, and the ratios come from "
                "models adjusted for the other factors in the same study. The formulas are in the technical appendix."))
    st.append(P("Smoking, weight and alcohol also change the monthly chance of conceiving and the odds of a miscarriage: "
                f"chapter {AGE_CH}, What moves the age, puts each one into your latest starting ages."))
    return st


def built_on(p):
    """Chapter 5 opens with what it takes from chapters 3, 4 and 6."""
    sp = lean(p)["speed"]
    lines = [f"<b>Your archetype lean</b> (chapter 3): on the speed axis, "
             f"{'towards faster' if sp > 0.15 else 'towards slower' if sp < -0.15 else 'to neither side'}. Of the "
             "scores behind it, the model here uses the menopause score; endometriosis comes in as a factor of its own.",
             f"<b>The outside factors</b> (chapter {OUT_CH}): smoking, weight, children and alcohol. Here they move your "
             "menopause estimate and your starting ages, each by the size its study measured."]
    ea = endometriosis().lifetime(p.id)
    if ea is not None:
        lines.append(f"<b>Endometriosis</b> (chapter {ENDO}): a lifetime chance of about {you(f'{ea * 100:.1f}')} in 100 "
                     "from your risk variants; a factor in What moves the age.")
    st = [P("Chapters 3 and 4 were the background: what your scores say, and what the outside factors do. This chapter "
            "puts them to one question, the chance of a baby by the age a woman starts trying.")]
    st += yours("What this chapter builds on", lines)
    return st


def reserve_part(p):
    """What a lower egg reserve means and why it lowers the chance of a baby: the notes' sections on measuring the
    reserve, egg quality and DNA repair, then how they add up, and her own reserve."""
    st = h2("What a lower egg reserve means")
    st.append(P("The egg reserve is the number of resting follicles left in the ovaries, each holding one immature egg. "
                "It is never refilled: every month a group of follicles leaves the pool, usually one ovulates and the "
                "rest die off, so the reserve only falls. A lower reserve for her age means a woman is further along the "
                "same path. The sections below say how the reserve is measured, what happens to egg quality, and why "
                "both change with age; then how they add up."))
    st += section("cycle", "### Measuring the reserve: AMH, FSH and their limits")
    st += section("cycle", "### Egg quality: chromosome errors")
    st += section("cycle", "### DNA repair and the pace of ovarian ageing")
    st += h3("Why a lower reserve lowers the chance of a baby")
    st.append(P("In a given month the count itself matters little: a woman ovulates one egg a month whether her pool is "
                "large or small, and in women trying naturally a low AMH did not lower the chance of conceiving "
                "(Steiner 2017, PMID 29049585). What lowers the monthly chance with age is the quality of the eggs: more "
                "of them carry a wrong number of chromosomes, so fewer embryos can grow and more pregnancies end in a "
                "miscarriage (Franasiak 2014, PMID 24355045; Magnus 2019, PMID 30894356)."))
    st.append(P("A lower reserve still lowers the chance of a baby, in three ways. It shortens the years left: the "
                "declining pool first makes the cycles irregular and then stops them (Broekmans 2009, PMID 19589949), "
                "and fertility ends years before the menopause (te Velde 2002), so a reserve that runs out sooner moves "
                "that end sooner. It goes with ovarian ageing, which also wears down the eggs: the same DNA repair genes "
                "keep the follicles alive and set the age of menopause (Titus 2013, PMID 23408054; Ruth 2021). And in "
                "IVF it limits how many eggs a stimulation yields, while the number of eggs predicted live birth "
                "(Sunkara 2011, PMID 21558332; Lebovitz 2022, PMID 36180882)."))
    st.append(P("This is how the report uses your reserve: your menopause estimate moves your egg-pool curve and the age "
                "at which fertility ends, and the chance-of-a-baby model below takes that end from it. It does not lower "
                "your chance in a given month for a smaller pool, because the studies of natural conception found no "
                "such link."))
    mine, theirs = E.egg_pool(p.P["pool"], p.est["median"])(35), E.egg_pool(p.P["pool"], p.pop["median"])(35)
    d = mine / theirs - 1
    st += yours("Your reserve", [
        f"<b>Estimated pool at {you('35')}</b>: {you(f'{mine:,.0f}')} eggs against {you(f'{theirs:,.0f}')} for the "
        f"studies' women (Wallace 2010 curve, moved to your menopause estimate): {you(f'{abs(d) * 100:.0f}')}% "
        f"{'fewer' if d < 0 else 'more'}.",
        f"A {'smaller' if d < 0 else 'larger'} reserve for your age moves the end of fertility "
        f"{'earlier' if d < 0 else 'later'} in the model, and in IVF it is what sets how many eggs a stimulation "
        "yields. In a given month, the model gives you the studies' women's chance at each age."])
    return st


def chance_part(p):
    """The chance of a baby by the age trying starts, and the latest starting ages: the studies first (Leridon,
    Habbema, in the notes), then the same model with her DNA (estimates.Plan)."""
    pl = plans(p)
    me, pop = pl["Your DNA"], pl["pop"]
    st = h2("The chance of a baby, and the age to start")
    st.append(P("The chance per cycle is about one in four for young couples and falls with age; over a year most "
                "couples conceive. The studies below measured how fast, and two simulations turned the decline into "
                "the latest age to start trying."))
    st += section("cycle", "## How fast couples conceive", demote=1)
    st += section("cycle", "### What this means per cycle and per year", title="What this means by starting age")
    st.append(P("The report runs Habbema's model for you: one chance per month that varies between couples and falls "
                "with age, miscarriage rising with age, and the end of fertility, which your menopause estimate above "
                "moves. Your starting ages are the latest for a 90%, 75% and 50% chance of a live birth within four "
                "years of trying, without IVF."))
    a = {t: me.start_age(t) for t in (0.9, 0.75, 0.5)}
    b = {t: pop.start_age(t) for t in (0.9, 0.75, 0.5)}
    h_me, h_pop = me.start_age(0.5, 12), pop.start_age(0.5, 12)
    st += yours("Your chance and your starting ages", [
        f"<b>Within a year</b>, starting at 35: {pct_s(me.baby(35, 12))} (the studies' women {pct_s(pop.baby(35, 12))}); "
        f"at 40: {pct_s(me.baby(40, 12))} ({pct_s(pop.baby(40, 12))}). The one-year chance falls below one half at a "
        f"starting age of about <b>{age_s(h_me)}</b> for you and {age_s(h_pop)} for the studies' women."] + [
        f"<b>{int(t * 100)}% chance</b> of a baby within four years: latest starting age about <b>{age_s(a[t])}</b> "
        f"(the studies' women: {age_s(b[t])})." for t in (0.9, 0.75, 0.5)])
    ages = [x / 2 for x in range(40, 93)]
    cur = lambda q, m: [(x, q.baby(x, m) * 100) for x in ages]
    marks = [(a[t], t * 100, f"{int(t * 100)}%: {you(format(a[t], '.1f'))}", HER, "left") for t in (0.9, 0.75, 0.5) if a[t]]
    st += fig(area_chart([(cur(pop, 12), POP, 1.0, None, None), (cur(me, 12), HER, 1.8, None, None),
                          (cur(pop, 48), POP, 1.0, [3, 2], None), (cur(me, 48), HER, 1.6, [4, 2], None)],
                         "age when trying starts", "chance of a live birth (%)", 20, 46, 0, 100,
                         xticks=[20, 25, 30, 35, 40, 45], yticks=[0, 25, 50, 75, 100], yfmt=lambda t: f"{t:g}%",
                         key=[("You", HER, "line"), ("The studies' women", POP, "line"),
                              ("solid: within 1 year · dashed: within 4", GREY, "none")], marks=marks, h=170),
              "Your chance of a live birth within one year (solid) and four years (dashed) by the age trying starts, "
              "against the studies' women, with your latest starting ages for each chance within four years "
              "(Habbema 2015 model, Steiner 2016 decline, fitted to Leridon 2004).")
    cols = [25, 28, 30, 32, 34, 36, 38, 40, 42, 44]
    rows = [["Starting age"] + [str(x) for x in cols]]
    for lab, q, m in (("You, 1 year", me, 12), ("Studies' women, 1 year", pop, 12), ("You, 4 years", me, 48),
                      ("Studies' women, 4 years", pop, 48)):
        rows.append([lab] + [f"{q.baby(x, m) * 100:.0f}%" for x in cols])
    st += tbl(rows, [34 * mm] + [(CW - 34 * mm) / len(cols)] * len(cols), 7.6)
    return st


def pregnancy_part(p):
    st = []
    st += section("extra", "## Pregnancy: the risks that rise with age")
    f5, f2 = p.geno("rs6025"), p.geno("rs1799963")
    lines = [f"<b>Factor V Leiden</b>: {f5['gt']}. " + VARIANT_TEXT["rs6025"](f5) if f5 else "Factor V Leiden: not read.",
             f"<b>Prothrombin</b>: {f2['gt']}. " + VARIANT_TEXT["rs1799963"](f2) if f2 else "Prothrombin: not read.",
             f"<b>Twins</b>: about {twin_factor(p)[0]:.2f} times the average European woman's chance (Chapter 3)."]
    lines += [f"<b>{p.score[k]['name']}</b>: {p.score[k]['band']}." for k in ("pcos", "testosterone") if k in p.shown]
    # the notes' second pregnancy section, under the first: its Magnus 2019 sentence repeats the first section's
    st += section("cycle", "## Pregnancy: what changes the odds after conception", demote=1, title="After conception",
                  drop=(r" The risk was lowest at 25.29 \(10%\).*?PMID 30894356\)\.",))
    st += section("cycle", "### Conditions that act on specific steps")
    st += yours("Your DNA in pregnancy", lines)
    return st


# The effects the starting-age model applies (estimates.Plan): each one printed in the chapter beside its study, so the
# number check holds the printed and the used value to the abstract. Smoking's effect on the monthly chance is the
# module's (Wesselink 2019, fer_meno), its effect on menopause the menopause estimate's categories (Zhu 2018).
PLAN_EFFECTS = {
    "bmi": {"over": {"fecundability": 0.88, "loss_or": 1.49},       # Boxem 2024: overweight
            "obese": {"fecundability": 0.72, "loss_or": 1.44}},     # Boxem 2024: obesity
    "alcohol": {"14plus": {"fecundability": 0.82}},                 # Mikkelsen 2016: 14 or more servings a week
    "endometriosis": {"infertility_rr": 1.77, "calibrate_age": 30,  # Prescott 2016: infertility under 35
                      "loss_or": 1.75,                              # Zullo 2017: miscarriage
                      "menopause_hr": 1.28, "menopause_before": 45},  # Thombre Kulkarni 2022: menopause before 45
}
PLAN_ROWS = [
    ("Your DNA", {}, "your menopause estimate, earlier in this chapter, moves the end of fertility"),
    ("With endometriosis", {"endometriosis": True},
     "infertility 1.77 times as common under 35 (Prescott 2016, PMID 27141041); miscarriage odds 1.75 (Zullo 2017, "
     "PMID 28874260); natural menopause before 45 at a hazard of 1.28 (Thombre Kulkarni 2022, PMID 35061039)"),
    ("Overweight", {"bmi": "over"},
     "monthly chance 0.88, miscarriage odds 1.49 (Boxem 2024, PMID 39298166); the menopause estimate's weight group"),
    ("Obesity", {"bmi": "obese"},
     "monthly chance 0.72, miscarriage odds 1.44 (Boxem 2024, PMID 39298166); the menopause estimate's weight group"),
    ("Smoking now", {"smoking": "current"},
     "monthly chance 0.90 (Wesselink 2019, PMID 30576495); an earlier menopause (Zhu 2018, PMID 30481189)"),
    ("Smoking 10 to 19 a day, for 10 or more years", {"smoking": "current_10", "smoking_heavy": True},
     "monthly chance 0.77 (Wesselink 2019, PMID 30576495); an earlier menopause (Zhu 2018, PMID 30481189)"),
    ("Alcohol, 14 or more servings a week", {"alcohol": "14plus"},
     "monthly chance 0.82, interval 0.60 to 1.12, so not clearly lower (Mikkelsen 2016, PMID 27581754)"),
]


def plans(p):
    """The studies' women, her DNA, and her DNA with each factor of PLAN_ROWS."""
    if not hasattr(p, "_plans"):
        p._plans = {"pop": E.Plan(p.P, {}, {}, PLAN_EFFECTS)}
        for label, ans, _ in PLAN_ROWS:
            p._plans[label] = E.Plan(p.P, p.me, ans, PLAN_EFFECTS)
    return p._plans


def age_s(a):
    return you(f"{a:.1f}") if a else "not reached"


def factors_part(p):
    pl = plans(p)
    me, pop = pl["Your DNA"], pl["pop"]
    a = {t: me.start_age(t) for t in (0.9, 0.75, 0.5)}
    b = {t: pop.start_age(t) for t in (0.9, 0.75, 0.5)}
    st = []
    st += h2("What moves the age")
    st.append(P("The same model with one factor at a time added to your DNA. Each factor changes what its study "
                "measured: the monthly chance of conceiving, the odds of a miscarriage, or the age of menopause, which "
                "moves the end of fertility. A factor that lowers the monthly chance moves the starting ages earlier."))
    rows = [["", "What the studies measured", "90%", "75%", "50%"]]
    rows.append(["The studies' women", "the model as published", age_s(b[0.9]), age_s(b[0.75]), age_s(b[0.5])])
    for label, _, what in PLAN_ROWS:
        q = pl[label]
        rows.append([f"**{label}**", what] + [age_s(q.start_age(t)) for t in (0.9, 0.75, 0.5)])
    for r_ in rows[1:]:
        USED_TEXT.append(" ".join(r_).replace("**", ""))
    st += tbl(rows, [36 * mm, CW - 90 * mm, 18 * mm, 18 * mm, 18 * mm], 7.4)
    st.append(P("Latest starting age for each chance of a live birth within four years, without IVF. “Not reached”: "
                "below that chance at every starting age from 18.", NOTE_P))
    e = pl["With endometriosis"]
    endo, endo_a = [], endometriosis().lifetime(p.id)
    if endo_a is not None:
        endo.append(f"Your risk variants give a lifetime chance of endometriosis of about {you(f'{endo_a * 100:.1f}')} "
                    f"in 100 (chapter {ENDO}). With it, the 75% starting age moves from {age_s(a[0.75])} to "
                    f"{age_s(e.start_age(0.75))}.")
    st += yours("The factors, for you", endo + [
        "Each row adds one factor; the report has no answers about your life. With your answers (weight, smoking, "
        "alcohol, a diagnosis of endometriosis) the same model combines them all with your DNA."])
    return st


def ivf_part(p):
    st = h2("IVF: how it works and what the studies show by age")
    st.append(P("IVF grows several eggs at once, fertilises them outside the body and returns an embryo to the womb. "
                "Age decides most of its outcome; the reserve and the FSH receptor shape the stimulation."))
    st += fig(flow([("Stimulation", "FSH for about\nten days"), ("Egg collection", "eggs taken from\nthe follicles"),
                    ("Fertilisation", "IVF or ICSI"), ("Embryo culture", "3 to 6 days"), ("Transfer", "one embryo\nto the womb"),
                    ("Freezing", "the rest kept\nfor later")]), "IVF step by step (schematic).")
    fsh = p.geno("rs6166")
    sz = []
    for r in p.impact:
        for g in J(r["genes"], []):
            if g["gene"] == "FSHR":
                for it in g["items"]:
                    for z in it.get("sizes") or []:
                        if "IVF" in z["name"] or "ampoule" in z["name"]:
                            sz.append(z)
    lines = []
    if fsh:
        lines.append(f"<b>FSHR N680S</b>: {fsh['gt']}. " + _fshr(fsh))
    for z in sz[:1]:
        # the module's size is the difference from women without the allele (46.8 against 31.8 ampoules)
        lines.append(f"In the study, women with {z['copies']} cop{'y' if z['copies'] == 1 else 'ies'} of Ser680 needed "
                     f"{z['value']:g} more {z['unit']} of FSH in IVF stimulation than women with none ({z['study']}). "
                     "Its clinical relevance alone is limited (Simoni 2014).")
    g2 = p.geno("rs1394205")
    if g2:
        lines.append(f"<b>FSHR −29G>A</b>: {g2['gt']}. " + VARIANT_TEXT["rs1394205"](g2))
    lines.append("<b>Reserve</b>: your estimated pool and what it means for the eggs a stimulation yields are in "
                 "What a lower egg reserve means, earlier in this chapter.")
    st += yours("In your DNA", lines)
    st += section("cycle", "## Assisted reproduction: what works and for whom")
    st += section("cycle", "## Fertility preservation and egg freezing")
    st += section("gen", "## Response to fertility drugs")
    st += h2("What the guidelines and studies show at your scores")
    st.append(P("The age frame is the same for every woman: live birth with 15 eggs falls from 40% at 18–34 to 16% at 40 "
                "and over (Sunkara 2011); eggs frozen at 35 or younger gave a live birth to 52% of the women who returned, "
                "at 40 or older to 19% (Hirsch 2024). Your DNA moves the reserve, not this frame: an earlier menopause "
                "estimate puts the same steps earlier in life, a later one later. The archetypes in chapter 3 have their "
                "own trial results there."))
    return st


def ch_sex(p):
    t, e = p.score["testosterone"], p.score["endometriosis"]
    pE = next((x.get("pE") for x in p.pain if x["id"] == "endo"), None)
    st = chapter(SEX_CH, "Sex life and hormonal health", "Desire and the choice of a partner run on the same hormones "
                 "as the cycle: oestrogen, progesterone and testosterone, with oxytocin, prolactin and kisspeptin around "
                 "them. Body shape follows the same hormones and ties to fertility. The chapter ends with the genetics "
                 "of when people start a sex life and a family, and with the pain that can come with endometriosis.")
    lines = [f"<b>Testosterone score</b>: {t['band']} (explains {t['r2'] * 100:.1f}% of the differences between women, {t['study']})."]
    if "pcos" in p.shown:
        lines.append(f"<b>PCOS score</b> (chapter 3): {p.score['pcos']['band']}. PCOS goes with higher testosterone "
                     "and a higher waist-to-hip ratio, both below.")
    if "menarche" in p.shown:
        lines.append(f"<b>First period score</b> (chapter 3): {p.score['menarche']['band']}. Earlier puberty leads on to "
                     "an earlier first sex and first birth (Day 2016, PMID 27089180).")
    if pE is not None and "endometriosis" in p.shown:
        lines.append(f"<b>Endometriosis score</b>: {e['band']}: a {pE * 100:.1f}% chance of endometriosis by the ages "
                     "of 22 to 27, against 3.1% of the women of that age in Ju 2015. Pain during sex is one of its signs "
                     f"(chapter {ENDO}).")
    st += yours("In your DNA", lines)
    st += section("sex", "## What drives desire")
    st += section("gen", "### Testosterone and the other sex hormones", title="The genetics of testosterone")
    st += section("sex", "## Body shape and the waist-to-hip ratio")
    st += section("extra", "## Mating behaviour and the timing of reproduction",
                  drop=(r"\nDesire follows the cycle\. In a preregistered.*?PMID 38636206\)\.\n",))
    st += section("extra", "## Sex life and hormonal health", title="Pain during sex")
    return st


def report_lines(p, plan_me):
    st = chapter("Summary", "Your report, in one line per chapter", "The main result of each chapter, in the order "
                 "they come.")
    s = p.score
    moved = [f"{a['name']}: {verdict_word(a, r)}" for _, a, r in step_results(p) if r["verdict"] != "none"]
    a90 = plan_me.start_age(0.9)
    rows = [["Chapter", "Your result"],
            ["2. Your genes through the cycle", "; ".join(moved[:4]) or "no change found in the steps read"],
            ["3. Your DNA scores", f"Most unusual: {findings(p)[0]['head']}"],
            ["3. Archetypes", f"Twins {twin_factor(p)[0]:.2f}× the average"],
            ]
    if "testosterone" in p.shown:
        later = [[f"{SEX_CH}. Hormones", f"Testosterone: {s['testosterone']['band']}"]]
    else:
        later = []
    rows += [[f"{AGE_CH}. Getting older", f"Menopause about {p.est['median']:.1f}; before 45: {pct_s(p.est['b45'])}"],
             [f"{AGE_CH}. The chance of a baby",
              f"One-year chance above one half until about {age_s(plan_me.start_age(0.5, 12))}"],
             [f"{AGE_CH}. The age to start", "A 90% chance of a baby within four years: latest starting age about "
              + age_s(a90)]] + later
    if getattr(p, "endo_line", None):
        rows.append([f"{ENDO}. Endometriosis", p.endo_line])
    st += tbl(rows, [46 * mm, CW - 46 * mm], 8.4)
    return st


def back(p):
    st = chapter("Appendix", "What a DNA file cannot read", "A consumer DNA file reads common variants well. Some of the "
                 "best-known causes of infertility are outside its reach.")
    rows = [["What", "What the study found", "Study"]] + [[o["name"], o["sentence"], o["study"]] for o in p.outside]
    st += tbl(rows, [50 * mm, CW - 80 * mm, 30 * mm], 7.8)
    st += section("gen", "## What did not hold up")
    st += chapter("Appendix", "Technical appendix", "How the numbers in this report are made.")
    st.append(P(f"<b>Your file.</b> Profile {p.id}, genome build GRCh38, imputed against the 1000 Genomes high-coverage "
                f"panel; DNA-Analyzer version {version.VERSION}. Scores are placed among the European samples of the panel; "
                "the percentile is the share of them scoring lower, from the exact z, never rounded into bands."))
    st.append(P("<b>Menopause.</b> The ages at natural menopause of the 51,450 InterLACE women (Mishra 2017) as a smooth "
                "curve; the menopause score shifts each age's liability L = Φ⁻¹(F(age)) to N(r·z, 1 − r²), "
                "r² the share of differences your read lead variants explain (sum of χ²/N); the first period score adds "
                "the chance of a first period at 11 or younger, Φ((Φ⁻¹(14.1%) − r·z)/√(1 − r²)), "
                "mixing the study's ratios for the two groups."))
    st.append(P("<b>Egg pool.</b> Wallace & Kelsey 2010: log10(eggs) = a/4 · [1 + erf((age − b + c/2)/(d√2))] "
                "· [1 − erf((age − b − c/2)/(e√2))], with a set so 1,000 remain at your age at menopause, the count Faddy 1992 puts at the menopause."))
    st.append(P("<b>Chance of a baby.</b> The monthly model of Habbema 2015: couples' monthly chances follow a Beta "
                "distribution (mean 23%), falling with age by Steiner & Jukic 2016's ratios, minus pregnancy loss by age, "
                "none once sterile; the spread fitted to Leridon 2004. Your sterility ages follow your menopause estimate at "
                "the same rank (te Velde 2002)."))
    lv = lean(p)
    st.append(P("<b>The archetype map.</b> Speed is the average of your menopause score and the negated PCOS and "
                "endometriosis scores; risk the average of the PCOS, endometriosis and fibroid scores, with 2 SD added for "
                "each clotting variant carried. Each in SDs, divided by 1.5 for the map. Your values: speed "
                f"{lv['speed']:+.2f}, risk {lv['risk']:+.2f}. A summary for orientation, not a prediction."))
    st.append(P("<b>Twins.</b> Mbarek 2016: 18% more twin births per copy of rs11031006-G and 9% per rs17293443-C, each "
                "against twice the allele's European frequency, multiplied."))
    st.append(P("<b>Genotype frequencies.</b> From the allele frequency in the panel's Europeans, assuming Hardy–Weinberg "
                "proportions."))
    st += section("gen", "## Glossary")
    cr = credits()
    if cr:
        st += h2("Image credits")
        st += tbl([["Image", "Source", "Author", "Licence", "Changed"]] +
                  [[c["file"], c["url"], c["author"] or "unknown", c["licence"], c["changed"]] for c in cr.values()],
                  [26 * mm, 62 * mm, 30 * mm, 22 * mm, CW - 140 * mm], 7.4)
    return st


# --- references, checks, build -------------------------------------------------------------------------------------

class _Records:
    """PMID -> PubMed record, through the lookup cache; None for a PMID PubMed does not know."""
    def get(self, pm, default=None):
        try:
            return pubmed.record(pm)
        except LookupError:
            return default


def sources():
    return _Records()


STUDY_PMIDS = {"Greb 2005": "15886248", "Perez Mayorga 2000": "10999835", "Simoni 2014": "24288354",
               "Mishra 2017": "28119483", "Ju 2015": None, "Jones 2016": "27454463", "Wallace 2010": "20111701",
               "Habbema 2015": "26185187",
               "Ruth 2021": "34349265", "Mbarek 2016": "27132594", "Alnor 2024": "39167180", "Vandenbroucke 1994": "7968118",
               "Sulem 2009": "19448622", "Čuš 2019": "30406448", "Verdiesen 2022": "35274129", "Ruth 2016": "26732621",
               "Laisk 2018": "30202859", "Wesselink 2019": None, "Zhu 2018": "30481189", "te Velde 2002": None,
               "Steiner 2016": None, "Leridon 2004": "15205397", "Sunkara 2011": "21558332", "Hirsch 2024": "38654466",
               "Bull 2019": "31482137", "McCoy 2015": "25859044"}


def references(p):
    text = "\n".join(USED_TEXT)
    pmids = list(dict.fromkeys(re.findall(r"PMID (\d+)", text)))
    for r in p.meno_rows + p.cyc_rows + p.outside:
        if r.get("pmid"):
            pmids.append(str(r["pmid"]))
    for s in p.scores:
        if s["pmid"]:
            pmids.append(s["pmid"])
    for name, pm in STUDY_PMIDS.items():
        if pm and name in text:
            pmids.append(pm)
    pmids = list(dict.fromkeys(pmids + list(CITES)))
    recs = sources()
    from cluster_analysis.fertility import module
    out = []
    missing = []
    for pm in pmids:
        r = recs.get(pm)
        if r:
            out.append((bp.AUTHOR_FIX.get(pm) or r.get("first_author") or "Anonymous", r.get("year") or "", r.get("title") or "", r.get("journal") or "", pm))
            continue
        try:
            a = module.abstract(pm)
            out.append((a["study"].rsplit(" ", 1)[0], a["study"].rsplit(" ", 1)[-1], a["title"] or "", a["journal"] or "", pm))
        except Exception:   # noqa: BLE001  (a PMID that resolves nowhere stops the build below)
            missing.append(pm)
    if missing:
        raise SystemExit(f"cited but not saved: {missing}")
    numbered = sorted((x for x in out if x[4] in CITES), key=lambda x: CITES[x[4]])
    rest = sorted((x for x in out if x[4] not in CITES), key=lambda x: x[0].lower())
    st = chapter("Appendix", "References", f"The {len(out)} studies this report draws on, from their saved records. The "
                 "small numbers in the text point to the first list; the second holds the studies behind the scores and "
                 "tables.")
    sty = ParagraphStyle("ref", parent=S["note"], leftIndent=16, firstLineIndent=-16)
    for au, yr, ti, jo, pm in numbered:
        st.append(Paragraph(f"{CITES[pm]}.&nbsp;&nbsp;<b>{html.escape(au)} {yr}.</b> {html.escape(ti)} "
                            f"<i>{html.escape(jo)}</i>. PMID {pm}.", sty))
    if rest:
        st += h2("Behind the scores and tables", bookmark=False)
        for au, yr, ti, jo, pm in rest:
            st.append(Paragraph(f"<b>{html.escape(au)} {yr}.</b> {html.escape(ti)} <i>{html.escape(jo)}</i>. PMID {pm}.", sty))
    return st, len(out)


def check_language():
    """The rule of cluster_analysis/agent/language.py over every sentence the report prints; the notes cite trials and
    guidelines, so an attributed sentence passes as the module allows."""
    bad = []
    for t in USED_TEXT:
        t = re.sub(r"(?<!\n)\n(?![\n|#-])", " ", t or "")   # the wrapped lines of one paragraph
        for s in re.split(r"(?<=[.!?])\s+|\n+", t):
            # an allele letter is not a dose ("2 of 2 G", "-211G>T"): doses are written in lower case
            hits = [h for h in language.advice(s) if not re.fullmatch(r"\d[\d.,–-]*\s?G", h)
                    and h + "/" not in s]   # a measured level ("1.5 IU/L") is not a dose
            if hits:
                bad.append((s.strip()[:140], hits))
    return bad


class Doc(ab.Book):
    def __init__(self, path, p):
        super().__init__(path)
        self.p = p
        self.title = f"{TITLE} · {p.id}"
        self.author = "DNA-Analyzer"

    def afterFlowable(self, f):
        super().afterFlowable(f)
        if isinstance(f, Chapter):
            self.chap = f._chapter

    def cover_page(self, c, doc):
        cover_field(c, self.p)

    def body_page(self, c, doc):
        c.saveState()
        c.setFillColor(HER)
        c.rect(0, ab.PAGE[1] - 3, ab.PAGE[0], 3, fill=1, stroke=0)
        c.setFont("Body", 7.6)
        c.setFillColor(MUTED)
        c.drawString(ab.MX, ab.PAGE[1] - 13 * mm, f"{TITLE} · {self.p.id}")
        c.drawRightString(ab.PAGE[0] - ab.MX, ab.PAGE[1] - 13 * mm, self.chap)
        c.drawString(ab.MX, 11 * mm, f"DNA-Analyzer {version.VERSION} · personal, not for distribution")
        c.drawRightString(ab.PAGE[0] - ab.MX, 11 * mm, str(doc.page))
        c.restoreState()


OUT_CH = 4  # outside factors: the explanation chapter 5 builds on
AGE_CH = 5  # getting older, the chance of a baby, and IVF
SEX_CH = 6  # sex life and hormonal health
ENDO = 7    # the chapter number of endometriosis


def endometriosis():
    """Chapter 7 (endometriosis.py), which shares this module's citations, figure numbers and language check."""
    from cluster_analysis.fertility.report import endometriosis as endo
    return endo


def cited_pmids(text):
    """The PMIDs a text cites, by the same reading as cite()."""
    pms = re.findall(r"PMID:?\s*(\d+)", text)     # the notes' tables name a study's PMID in its own column
    if "" in text:                             # a caption cite() has already numbered
        back = {n: pm for pm, n in CITES.items()}
        pms += [back[int(n)] for m in re.findall(r"([\d,]+)", text) for n in m.split(",") if int(n) in back]
    for g in re.findall(r"\(([^()]*)\)", text):
        for part in g.split(";"):
            pms += _cite_part(part.strip())[0]
    # a table cell, a chart label or a caption that names its study without brackets ("Missmer 2004", "Faddy 1992")
    for m in re.finditer(r"\b[A-ZÀ-Ž][\w'’-]+(?:(?: &| and) [A-ZÀ-Ž][\w'’-]+| et al\.?)? (?:19|20)\d\d[a-z]?\b", text):
        pms += _cite_part(m.group(0))[0]
    return list(dict.fromkeys(pms))


def pin(text):
    """A text with the PMIDs it cites now written after it ("[PMID n]"), for a check that runs later."""
    pms = cited_pmids(text or "")
    return (text or "") + "".join(f" [PMID {pm}]" for pm in pms if f"PMID {pm}" not in (text or ""))


def abstract_text(pm):
    r = sources().get(pm) or {}
    return f"{r.get('title') or ''} {r.get('abstract') or ''}"


def numbers_check(p, strict=True, name=CHECK):
    """verify.py over the whole report: a number beside a citation that its studies do not give stops the build.
    The list of problems goes to the profile's reports/ folder (fertility_report_check.json)."""
    problems, stats = verify.check(USED_TEXT, FIGS, cited_pmids, abstract_text)
    uncited = stats["uncited_units"]
    os.makedirs(p.out, exist_ok=True)
    with open(os.path.join(p.out, name), "w", encoding="utf-8") as f:
        json.dump({"stats": {k: v for k, v in stats.items() if k != "uncited_units"}, "problems": problems,
                   "uncited": uncited}, f, indent=1, ensure_ascii=False)
    print(f"numbers: {stats['found']} found in their studies, {stats['derived']} derived (derived.json), "
          f"{stats['yours']} yours, {stats['ticks']} axis ticks, {stats['uncited']} in uncited text; "
          f"{len(problems)} not found")
    stats.pop("uncited_units", None)
    if problems and strict:
        for x in problems[:12]:
            print(f"  {x['number']:>8}  PMID {','.join(x['pmids'])}  |  {x['text'][:110]}")
        raise SystemExit(f"{len(problems)} numbers are not in the studies they cite "
                         f"({name} in the profile's reports/ folder)")


def build(pid, age=None, out=None, strict=True):
    USED_TEXT.clear()
    CITES.clear()
    FIGS.clear()
    ab.FIGN[0] = 0
    p = Person(pid, age)
    for r in list(p.score.values()) + p.meno_rows + p.cyc_rows + p.outside:   # the studies the module names
        if r.get("study") and r.get("pmid"):
            w = str(r["study"]).split()
            _byname()[(w[0].lower(), w[-1])] = str(r["pmid"])
            _byname().setdefault((w[-2].lower(), w[-1]), str(r["pmid"]))   # "te Velde 2002": cited by its surname
    story = front(p)
    for f in (ch1, ch_genes, ch_scores, ch8, ch5, ch_sex):
        story += f(p)
    endo, endo_tech = endometriosis().fertility_chapter(p, ENDO)
    story += endo
    story += report_lines(p, plans(p)["Your DNA"])
    story += back(p)
    story += endo_tech
    refs, n = references(p)
    story += refs
    bad = check_language()
    if bad:
        for s, h in bad:
            print("  language:", h, "|", s)
        raise SystemExit(f"{len(bad)} sentences break the language rule")
    numbers_check(p, strict)
    out = out or os.path.join(p.out, PDF)
    doc = Doc(out, p)
    doc.multiBuild(story)
    print(f"{out}: {doc.page} pages, {ab.FIGN[0]} figures, {n} references")
    return out, doc.page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profiles", nargs="+")
    ap.add_argument("--age", type=float)
    ap.add_argument("--no-strict", action="store_true", help="write the PDF even if numbers fail the check (drafts)")
    a = ap.parse_args()
    for pid in a.profiles:
        why = refuse(pid)
        if why:
            raise SystemExit(f"{pid}: {why}")
        build(pid, a.age, strict=not a.no_strict)


if __name__ == "__main__":
    main()
