"""The fertility report's charts drawn from the notes (text/*.md): the {{chart:name}}, {{numbers:name}} and
{{table:name}} markers of the notes, each chart a vector drawing of numbers its caption cites."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
from cluster_analysis.fertility.report import book as ab  # noqa: E402
from reportlab.graphics.shapes import Circle, Drawing, Group, Line, PolyLine, Rect, String  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.pdfbase.pdfmetrics import stringWidth  # noqa: E402
from reportlab.platypus import CondPageBreak, NextPageTemplate, PageBreak, Paragraph, Spacer  # noqa: E402
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402

S, CW, INK, MUTED, BLUE, LINE, PALE = ab.S, ab.CW, ab.INK, ab.MUTED, ab.BLUE, ab.LINE, ab.PALE
VINE_STEM, VINE_LEAF, VINE_LEAF2 = (colors.HexColor(c) for c in ("#8aa98e", "#a7bfa6", "#c2cfa4"))


def _vine_leaf(c, x, y, ang, L, w, fill, alpha):
    """One pointed leaf growing from (x, y) at an angle, drawn as two curves with a pale rib."""
    c.saveState()
    c.translate(x, y)
    c.rotate(ang)
    c.setFillColor(fill)
    c.setFillAlpha(alpha)
    p = c.beginPath()
    p.moveTo(0, 0)
    p.curveTo(w * 1.15, L * 0.28, w * 0.85, L * 0.72, 0, L)
    p.curveTo(-w * 0.85, L * 0.72, -w * 1.15, L * 0.28, 0, 0)
    c.drawPath(p, fill=1, stroke=0)
    c.setStrokeColor(colors.white)
    c.setStrokeAlpha(alpha * 0.85)
    c.setLineWidth(0.4)
    c.line(0, L * 0.08, 0, L * 0.88)
    c.restoreState()


def margin_vine(c, page, W, H, x0=11 * mm, amp=2.1 * mm, step=42):
    """A stem running down the left margin of a page, its leaves alternating: a decoration beside the text, never part
    of it, and clear of the text column (which starts a page margin in). The wave and the leaves follow a measure that
    runs on from page to page, so the stem leaves the foot of one page at the very place it meets the head of the next:
    read in a scroll, one plant grows the length of the report. It keeps to the same side for that reason (the user,
    2026-12-15: mirroring to the outer edge broke the line at every page and read as a jump)."""
    sx = lambda v: v
    t0 = page * H                       # how far down the report this page begins: the vine carries on from there
    wave = lambda t: x0 + amp * math.sin(t / 95.0)
    c.saveState()
    c.setStrokeColor(VINE_STEM)
    c.setStrokeAlpha(0.45)
    c.setLineWidth(0.8)
    c.setLineCap(1)
    p = c.beginPath()
    ys = list(range(int(H) + 8, -9, -3))
    p.moveTo(sx(wave(t0 + H - ys[0])), ys[0])
    for y in ys[1:]:
        p.lineTo(sx(wave(t0 + H - y)), y)
    c.drawPath(p, fill=0, stroke=1)
    k = int(t0 // step)                 # the leaves keep their places along the stem from one page to the next
    while True:
        t = (k + 1) * step
        y = H - (t - t0)
        if y < -12:
            break
        if y <= H + 12:
            side = 1 if k % 2 else -1
            L = 12 + ((k * 37) % 4)
            ang = side * 52
            _vine_leaf(c, sx(wave(t)), y, ang, L, L * 0.32,
                       VINE_LEAF if k % 3 else VINE_LEAF2, 0.42)
        k += 1
    c.restoreState()


SOFT = colors.HexColor("#9aa8e6")
WARM = colors.HexColor("#c4572e")
GRID = colors.HexColor("#e7e9f2")


# --- charts ----------------------------------------------------------------------------------------------------------

def _t(d, x, y, s, size=7.4, anchor="start", col=MUTED, font="Body"):
    d.add(String(x, y, s, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor))


LESS = colors.HexColor("#3f8f78")


def effect_bars(groups, width=CW, vmax=80, label_w=96 * mm):
    """Changes in risk as plain percentages, one block per direction: groups = [(title, colour, [(label, pct)])]."""
    bh, gap, gh = 11, 4, 18
    h = sum(gh + len(r) * (bh + gap) for _, _, r in groups) + 22
    d = Drawing(width, h)
    x0, x1 = label_w, width - 46
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    for v in range(0, vmax + 1, 20):
        d.add(Line(sx(v), 14, sx(v), h - gh + 4, strokeColor=GRID, strokeWidth=0.6))
        _t(d, sx(v), 4, f"{v}%", 6.8, "middle")
    y = h
    for title, col, rows in groups:
        y -= gh
        _t(d, 4, y + 5, title, 8, "start", col, "Semi")
        for lab, v in rows:
            y -= bh + gap
            _t(d, x0 - 6, y + 2.8, lab, 7.4, "end", INK)
            d.add(Rect(x0, y, sx(v) - x0, bh, fillColor=col, strokeColor=None))
            _t(d, sx(v) + 4, y + 2.8, f"{v}% " + ("less" if col == LESS else "more"), 7.4, "start", col, "Semi")
    return d


def hbars(rows, unit="%", vmax=100, width=CW, label_w=48 * mm, note=None):
    """Horizontal bars: rows of (label, value, shown text[, low, high])."""
    bh, gap = 13, 7
    h = len(rows) * (bh + gap) + 22
    d = Drawing(width, h)
    x0, x1 = label_w, width - 34
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    for v in range(0, vmax + 1, 25 if vmax >= 100 else 10 if vmax >= 30 else 1 if vmax <= 10 else 5):
        d.add(Line(sx(v), 14, sx(v), h - 4, strokeColor=GRID, strokeWidth=0.6))
        _t(d, sx(v), 4, f"{v}{unit}", 6.8, "middle")
    for i, r in enumerate(rows):
        y = h - 8 - (i + 1) * (bh + gap) + gap
        lab, v, txt = r[:3]
        _t(d, x0 - 6, y + 3.6, lab, 7.8, "end", INK)
        top = r[4] if len(r) > 3 else v   # a range is drawn to its upper end, its label gives both
        d.add(Rect(x0, y, sx(top) - x0, bh, fillColor=BLUE, strokeColor=None))
        _t(d, sx(top) + 4, y + 3.6, txt, 7.6, "start", INK, "Semi")
    return d


def grouped(groups, series, width=CW, vmax=100):
    """Vertical grouped bars: groups of (label, [values per series]); series names with their colours."""
    h = 150
    d = Drawing(width, h)
    x0, y0, y1 = 30, 24, h - 22
    sy = lambda v: y0 + (y1 - y0) * v / vmax
    for v in range(0, vmax + 1, 25):
        d.add(Line(x0, sy(v), width, sy(v), strokeColor=GRID, strokeWidth=0.6))
        _t(d, x0 - 5, sy(v) - 2.5, f"{v}%", 6.8, "end")
    gw = (width - x0) / len(groups)
    bw = min(34, gw / (len(series) + 1.5))
    for g, (lab, vals) in enumerate(groups):
        cx = x0 + gw * (g + 0.5)
        for k, v in enumerate(vals):
            bx = cx - bw * len(vals) / 2 + k * bw
            d.add(Rect(bx + 1, y0, bw - 2, sy(v) - y0, fillColor=series[k][1], strokeColor=None))
            _t(d, bx + bw / 2, sy(v) + 3, f"{v}%", 7.4, "middle", INK, "Semi")
        _t(d, cx, y0 - 12, lab, 7.8, "middle", INK)
    lx = x0
    for name, col in series:
        d.add(Rect(lx, h - 10, 8, 8, fillColor=col, strokeColor=None))
        _t(d, lx + 11, h - 8.5, name, 7.4, "start", INK)
        lx += stringWidth(name, "Body", 7.4) + 26
    return d


def forest(rows, lo=0.5, hi=2.0, width=CW, label_w=78 * mm, xlabel="ratio (log scale)", ticks=None):
    """Rows of (label, estimate, low, high[, group]); a log axis with the line of no effect at 1."""
    rh = 15
    h = len(rows) * rh + 34
    d = Drawing(width, h)
    x0, x1 = label_w, width - 64
    sx = lambda v: x0 + (x1 - x0) * (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo))
    ticks = [t for t in (ticks or ((0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.25, 1.5) if hi <= 2 else (0.5, 1, 2, 3, 5, 10))) if lo <= t <= hi]
    for t in ticks:
        d.add(Line(sx(t), 22, sx(t), h - 4, strokeColor=GRID if t != 1 else MUTED, strokeWidth=0.6 if t != 1 else 0.9,
                   strokeDashArray=None if t != 1 else [2, 2]))
        _t(d, sx(t), 12, f"{t:g}", 6.8, "middle")
    _t(d, (x0 + x1) / 2, 2, xlabel, 6.8, "middle")
    for i, r in enumerate(rows):
        lab, est, a, b = r[:4]
        y = h - 12 - i * rh
        _t(d, x0 - 8, y - 2.6, lab, 7.6, "end", INK)
        col = BLUE if est >= 1 else WARM
        d.add(Line(sx(max(a, lo)), y, sx(min(b, hi)), y, strokeColor=col, strokeWidth=1.1))
        d.add(Rect(sx(est) - 3, y - 3, 6, 6, fillColor=col, strokeColor=None))
        _t(d, x1 + 8, y - 2.6, f"{est:.2f} ({a:.2f}–{b:.2f})", 7.2, "start", INK)
    return d


def line_chart(pts, xlab, ylab, width=CW, logy=False, ylo=0, yhi=100, yticks=None, xticks=None, marks=(), fmt=None,
               h=150, dots=True):
    d = Drawing(width, h)
    x0, x1, y0, y1 = 44, width - 16, 26, h - 10
    xs = [p[0] for p in pts]
    xa, xb = (xticks[0], xticks[-1]) if xticks else (min(xs), max(xs))
    sx = lambda v: x0 + (x1 - x0) * (v - xa) / (xb - xa)
    if logy:
        sy = lambda v: y0 + (y1 - y0) * (math.log10(v) - math.log10(ylo)) / (math.log10(yhi) - math.log10(ylo))
    else:
        sy = lambda v: y0 + (y1 - y0) * (v - ylo) / (yhi - ylo)
    for t in yticks or []:
        d.add(Line(x0, sy(t), x1, sy(t), strokeColor=GRID, strokeWidth=0.6))
        _t(d, x0 - 5, sy(t) - 2.5, fmt(t) if fmt else f"{t:g}", 6.8, "end")
    for t in xticks or []:
        _t(d, sx(t), y0 - 11, f"{t:g}", 6.8, "middle")
    _t(d, (x0 + x1) / 2, 2, xlab, 7, "middle")
    g = Group(String(0, 0, ylab, fontName="Body", fontSize=7, fillColor=MUTED, textAnchor="middle"))
    g.transform = (0, 1, -1, 0, 9, (y0 + y1) / 2)   # turned a quarter, reading upwards
    d.add(g)
    d.add(PolyLine([c for p in pts for c in (sx(p[0]), sy(p[1]))], strokeColor=BLUE, strokeWidth=1.6))
    if dots:
        for p in pts:
            d.add(Circle(sx(p[0]), sy(p[1]), 2.6, fillColor=BLUE, strokeColor=colors.white, strokeWidth=0.8))
            if p[1]:
                _t(d, sx(p[0]), sy(p[1]) + 6, f"{p[1]:g}%", 7.4, "middle", INK, "Semi")
    for mx, my, text in marks:
        d.add(Circle(sx(mx), sy(my), 3, fillColor=WARM, strokeColor=colors.white, strokeWidth=0.8))
        right = sx(mx) > x1 - 80   # near the right edge the label goes to the left of its point
        _t(d, sx(mx) + (-6 if right else 6), sy(my) + (9 if right else 3), text, 7.4, "end" if right else "start", INK, "Semi")
    return d


def scatter_loglog(pts, width=CW, h=190):
    """pts: (label, n people, loci, colour key)."""
    d = Drawing(width, h)
    x0, x1, y0, y1 = 44, width - 110, 26, h - 12
    xa, xb, ya, yb = 3e3, 1e6, 2, 2000
    sx = lambda v: x0 + (x1 - x0) * (math.log10(v) - math.log10(xa)) / (math.log10(xb) - math.log10(xa))
    sy = lambda v: y0 + (y1 - y0) * (math.log10(v) - math.log10(ya)) / (math.log10(yb) - math.log10(ya))
    for t, s in ((1e4, "10,000"), (1e5, "100,000"), (1e6, "1,000,000")):
        d.add(Line(sx(t), y0, sx(t), y1, strokeColor=GRID, strokeWidth=0.6))
        _t(d, sx(t), y0 - 11, s, 6.8, "middle")
    for t in (3, 10, 30, 100, 300, 1000):
        d.add(Line(x0, sy(t), x1, sy(t), strokeColor=GRID, strokeWidth=0.6))
        _t(d, x0 - 5, sy(t) - 2.5, f"{t:,}", 6.8, "end")
    _t(d, (x0 + x1) / 2, 2, "people studied (cases and controls)", 7, "middle")
    for lab, n, k, side in pts:
        col = BLUE if "enopause" in lab or "enarche" in lab or "AMH" in lab or "ycle" in lab else WARM
        d.add(Circle(sx(n), sy(k), 3.2, fillColor=col, strokeColor=colors.white, strokeWidth=0.8))
        _t(d, sx(n) + (6 if side == "r" else -6), sy(k) - 2.5, f"{lab} ({k:,})", 7.2, "start" if side == "r" else "end", INK)
    _t(d, x1 + 12, y1 - 6, "● timing and hormones", 7.2, "start", BLUE)
    _t(d, x1 + 12, y1 - 18, "● conditions", 7.2, "start", WARM)
    return d


def cycle_strip(width=CW):
    """One cycle at the measured mean lengths: menses, follicular phase, ovulation, luteal phase; the fertile window
    and the usual implantation days."""
    h = 92
    d = Drawing(width, h)
    x0, x1 = 6, width - 6
    total, fol = 29.3, 16.9
    sx = lambda day: x0 + (x1 - x0) * day / 30
    y, bh = 34, 20
    d.add(Rect(sx(0), y, sx(fol) - sx(0), bh, fillColor=PALE, strokeColor=None))
    d.add(Rect(sx(fol), y, sx(total) - sx(fol), bh, fillColor=colors.HexColor("#dfe4f8"), strokeColor=None))
    d.add(Rect(sx(0), y, sx(5) - sx(0), bh, fillColor=colors.HexColor("#e9b3a1"), strokeColor=None))
    d.add(Rect(sx(fol - 5), y + bh, sx(fol) - sx(fol - 5), 8, fillColor=BLUE, strokeColor=None))
    d.add(Rect(sx(fol + 8), y + bh, sx(fol + 10) - sx(fol + 8), 8, fillColor=SOFT, strokeColor=None))
    d.add(Line(sx(fol), y - 4, sx(fol), y + bh + 14, strokeColor=WARM, strokeWidth=1.4))
    _t(d, sx(2.5), y + 6.5, "Period", 7.6, "middle", INK, "Semi")
    _t(d, sx((5 + fol) / 2), y + 6.5, "Follicular phase, mean 16.9 days", 7.6, "middle", INK, "Semi")
    _t(d, sx((fol + total) / 2), y + 6.5, "Luteal phase, mean 12.4 days", 7.6, "middle", INK, "Semi")
    _t(d, sx(fol - 2.5), y + bh + 18, "Fertile window: 6 days", 7.4, "middle", BLUE, "Semi")
    _t(d, sx(fol + 9), y + bh + 18, "Implantation, days 8–10", 7.4, "middle", colors.HexColor("#5b6bb8"), "Semi")
    _t(d, sx(fol), y - 13, "Ovulation", 7.4, "middle", WARM, "Semi")
    for day in range(0, 31, 5):
        _t(d, sx(day), 6, f"day {day}", 6.8, "middle")
    _t(d, sx(total), y - 13, "29.3 days", 7.2, "middle", INK)
    return d


def faddy(age):
    return 25000 * math.exp(-0.097 * (age - 37.5)) if age < 37.5 else 25000 * math.exp(-0.237 * (age - 37.5))


CHARTS = {
    "cycle": cycle_strip,
    "implant": lambda: hbars([("Implanted by day 9", 13, "13%"), ("Day 10", 26, "26%"), ("Day 11", 52, "52%"),
                              ("After day 11", 82, "82%")], label_w=36 * mm),
    "ttp": lambda: line_chart([(0, 0), (1, 38), (3, 68), (6, 81), (12, 92)], "cycles of trying", "conceived",
                              yticks=[0, 25, 50, 75, 100], xticks=[0, 1, 3, 6, 9, 12], fmt=lambda t: f"{t:g}%"),
    "follicles": lambda: _follicles(),
    "archetypes": lambda: hbars([("Infertility, lifetime (Cox 2022)", 17.5, "17.5%"), ("PCOS, Rotterdam (Neven 2026)", 12.1, "12.1%"),
                                 ("Unexplained, of infertile couples (Isaksson 2004)", 15, "10–20%", 10, 20),
                                 ("POI (ESHRE guideline, Panay 2024)", 3.5, "3.5%"), ("Low energy, female athletes (Gallant 2025)", 44.2, "44.2%")],
                                vmax=50, label_w=62 * mm),
    "phasevar": lambda: hbars([("Luteal phase, more than 3 days", 58.8, "58.8%"), ("Cycle, more than 7 days", 43.0, "43.0%"),
                               ("Follicular phase, more than 7 days", 41.7, "41.7%"), ("Bleeding, more than 3 days", 11.6, "11.6%")],
                              vmax=100, label_w=60 * mm),
    "implantday": lambda: hbars([("By day 9", 13, "13%"), ("Day 10", 26, "26%"), ("Day 11", 52, "52%"), ("After day 11", 82, "82%")], vmax=100),
    "repeat": lambda: hbars([("3 cycles, optimal, 1999–2007", 57.1, "57.1%"), ("6 cycles, prognosis-adjusted", 65.3, "65.3%"),
                             ("8 cycles, optimal, 1999–2007", 82.4, "82.4%")], vmax=100, label_w=58 * mm),
    "swan": lambda: hbars([("Slow decline", 26.9, "26.9%"), ("Flat", 28.6, "28.6%"), ("Rise, then slow decline", 13.1, "13.1%"),
                           ("Rise, then steep decline", 31.5, "31.5%")], vmax=50, label_w=54 * mm),
    "amh": lambda: hbars([("20–24", 6.23, "6.23"), ("25–29", 5.65, "5.65"), ("30–32", 4.55, "4.55"), ("33–36", 3.74, "3.74"),
                          ("37–39", 2.78, "2.78"), ("40 and over", 1.09, "1.09")], unit="", vmax=8),
    "eggs": lambda: hbars([("18–34", 40, "40%"), ("35–37", 36, "36%"), ("38–39", 27, "27%"), ("40 and over", 16, "16%")], vmax=50),
    "ivf40": lambda: hbars([("38–39", 25.9, "25.9%"), ("40–41", 16.4, "16.4%"), ("42–43", 7, "7%"), ("44 and over", 1.2, "1.2%")], vmax=50),
    "freezing": lambda: hbars([("Came back for their eggs, 10 studies (Hirsch 2024)", 11.1, "11.1%"),
                               ("Came back within 5–7 years, US (Lee 2026)", 5.7, "5.7%"),
                               ("Came back within 10 years, Australia, NZ (Fitzgerald 2026)", 27.9, "27.9%"),
                               ("Returning women with a baby (Hirsch 2024)", 28, "28%"),
                               ("... frozen at 35 or younger (Hirsch 2024)", 52, "52%"),
                               ("... frozen at 40 or older (Hirsch 2024)", 19, "19%"),
                               ("Returning women with no usable embryo (Lee 2026)", 21.5, "21.5%"),
                               ("Warmed eggs that became a child (Doyle 2016)", 6.4, "6.4%")],
                              vmax=60, label_w=86 * mm),
    "mother": lambda: effect_bars([
        ("Less with children and breastfeeding", LESS, [
            ("Endometriosis: 4+ children vs 2 (Missmer 2004)", 50),
            ("Multiple sclerosis, first attack: per birth (Ponsonby 2012)", 49),
            ("Endometrial cancer: two births vs none (Wu 2015)", 38),
            ("Ovarian cancer: breastfed 12+ months (Babic 2020)", 34),
            ("Ovarian cancer, clear-cell: per birth (Gaitskell 2018)", 25),
            ("Breast cancer: 34+ years after a birth (Nichols 2019)", 23),
            ("Rheumatoid arthritis: two births vs none (Ren 2017)", 16),
            ("Death from any cause: children vs none (Zeng 2016)", 16),
            ("Cardiovascular disease: ever breastfed (Tschiderer 2022)", 11)]),
        ("More: for some years after a birth, with later births, and for the heart", WARM, [
            ("Breast cancer: about 5 years after a birth (Nichols 2019)", 80),
            ("Breast cancer: latest vs earliest last birth (Wu 2020)", 22),
            ("Cardiovascular disease: any births vs none (Li 2019)", 14),
            ("Breast cancer, luminal A: per year later at first birth (Sisti 2016)", 3)])]),
    "euploid": lambda: hbars([("Age 26–37", 4, "2–6%", 2, 6), ("Age 42", 33, "33%"), ("Age 44", 53, "53%")],
                             label_w=30 * mm),
    "dunson": lambda: hbars([("Woman aged 19–26", 8, "8%"), ("27–34", 13.5, "13–14%"),
                             ("35–39", 18, "18%")], vmax=25, label_w=34 * mm),
    "leridon": lambda: grouped([("Starting at 30", [75, 91]), ("Starting at 35", [66, 84]), ("Starting at 40", [44, 64])],
                               [("within 1 year", BLUE), ("within 4 years", SOFT)]),
}


def _follicles():
    pts = [(a, faddy(a)) for a in [15 + i * 0.5 for i in range(73)]]
    d = line_chart(pts, "age (years)", "follicles", logy=True, ylo=500, yhi=400000,
                   yticks=[1000, 10000, 100000], xticks=[15, 20, 25, 30, 35, 40, 45, 50],
                   marks=[(37.5, 25000, "25,000 at 37.5: the decline speeds up"), (51, 1000, "1,000 at about 51")],
                   fmt=lambda t: f"{t:,.0f}", dots=False)
    return d


GEN_CHARTS = {
    "archetype_dna": lambda: hbars([("Low reserve, early menopause, POI", 3, "scores and single variants; not FMR1 or karyotype"),
                                    ("PCOS", 3, "score, FSHB, testosterone and BMI scores"),
                                    ("Endometriosis", 2, "score and FSHB; not somatic mutations"),
                                    ("Uterine fibroids", 2, "score; not FH or MED12"),
                                    ("Recurrent pregnancy loss", 1, "clotting variants (weak), coeliac HLA"),
                                    ("Hypothalamic amenorrhea", 1, "rare variants not readable"),
                                    ("Unexplained infertility", 1, "hidden-condition scores only"),
                                    ("Tubal factor", 0, "nothing usable yet")], unit="", vmax=3, label_w=56 * mm),
    "carriers": lambda: hbars([("Individuals carrying a pathogenic variant, IVF and general (Capalbo)", 10.4, "10.4%"),
                               ("Individuals carrying one, 1,736 genes (Lu)", 38.5, "38.5%"),
                               ("Couples with one carrier partner (Capalbo)", 22.6, "22.6%"),
                               ("Couples at increased risk (Capalbo)", 2.6, "2.6%"),
                               ("Couples at increased risk, 1,736 genes (Xiao)", 5.3, "5.3%")], vmax=50, label_w=78 * mm),
    "penetrance": lambda: hbars([("Found in reproductively healthy women", 99.93, "13,699 of 13,708"), ("Found in women with POI", 0.07, "9")],
                                vmax=100, label_w=62 * mm),
    "thrombo": lambda: forest([("Factor V Leiden, one copy", 2.97, 2.41, 3.67), ("Factor V Leiden, two copies", 5.58, 4.61, 6.74),
                               ("Prothrombin G20210A, one copy", 2.21, 1.70, 2.87), ("Prothrombin G20210A, two copies", 5.16, 3.12, 8.52),
                               ("One copy of each", 4.64, 2.25, 9.58)], 1, 10, xlabel="odds of venous thrombosis (log scale)",
                              ticks=(1, 2, 3, 5, 10), label_w=58 * mm),
    "pcos_mr": lambda: forest([("Fasting insulin", 6.98, 2.02, 24.13),
                               ("Testosterone, per SD", 1.51, 1.33, 1.72)], 1, 30, xlabel="odds of PCOS (log scale)",
                              ticks=(1, 2, 3, 5, 10, 20, 30), label_w=58 * mm),
    "herit": lambda: hbars([("Menopause age, sisters (de Bruin 2001)", 86, "0.85–0.87", 85, 87), ("Menopause age, twins (de Bruin 2001)", 71.5, "0.71–0.72", 71, 72),
                            ("Chronic pelvic pain, twins (Zondervan 2005)", 41, "0.41"), ("Time to pregnancy, women (Ahrenfeldt 2020)", 28, "0.28"),
                            ("Age at first birth, UK twins (Tropf 2015)", 26, "0.26"), ("Time to pregnancy, men (Ahrenfeldt 2020)", 4, "0.04")],
                           vmax=100, label_w=70 * mm),
    "poi_yield": lambda: hbars([("Any genetic cause, all methods", 22.5, "about 20–25%", 20, 25), ("Chromosomal", 11.5, "10–13%", 10, 13),
                                ("Panel: a pathogenic variant found", 19.3, "19.3%"), ("Panel: clinically relevant", 7.5, "7.5%"),
                                ("Panel: 40 strongest genes only", 4.4, "4.4%"), ("Panel: primary amenorrhea", 15.4, "15.4%")],
                               vmax=30, label_w=60 * mm),
    "dnm": lambda: hbars([("Mother", 0.37, "0.37 more a year"), ("Father", 1.51, "1.51 more a year")], unit="", vmax=2),
    "menarche_extremes": lambda: hbars([("Top 1%: delayed puberty", 11, "about 11-fold"), ("Bottom 1%: precocious puberty", 14, "about 14-fold")],
                                       unit="×", vmax=20, label_w=56 * mm),
    "pcos_men": lambda: forest([("Obesity", 1.09, 1.08, 1.10), ("Type 2 diabetes", 1.08, 1.05, 1.10), ("Coronary artery disease", 1.03, 1.01, 1.04),
                                ("Marked androgenic alopecia", 1.03, 1.02, 1.05)], 0.95, 1.15, xlabel="odds ratio per SD of the PCOS score (log scale)",
                               ticks=(0.95, 1, 1.05, 1.1, 1.15), label_w=56 * mm),
    "fvl": lambda: forest([("Pill, no factor V Leiden", 3.8, 2.4, 6.0), ("Factor V Leiden, no pill", 7.9, 3.2, 19.4),
                           ("Both", 34.7, 7.8, 154)], 1, 200, xlabel="relative risk of venous thrombosis (log scale)",
                          ticks=(1, 2, 5, 10, 20, 50, 100, 200), label_w=56 * mm),
    "h2": lambda: hbars([("Menopause age (twins, de Bruin 2001)", 72, "71–72%"),
                         ("PCOS (review, Mykhalchenko 2017)", 70, "up to 70%"),
                         ("Menopause age (twins, Snieder 1998)", 63, "63%"),
                         ("Endometriosis (twins, Treloar 1999)", 51, "51%"),
                         ("Menarche age (twins, Snieder 1998)", 45, "45%")], label_w=62 * mm),
    "loci": lambda: scatter_loglog([("Menopause, Day 2015", 70000, 44, "l"), ("Menopause, Ruth 2021", 200000, 290, "l"),
                                    ("Menarche, Day 2017", 370000, 389, "r"), ("Menarche, Kentistou 2024", 800000, 1080, "l"),
                                    ("AMH, Verdiesen 2022", 7049, 4, "r"), ("Cycle length, Laisk 2018", 44871, 5, "r"),
                                    ("PCOS, Day 2018", 113238, 14, "r"), ("Endometriosis, Rahmioglu 2023", 762600, 42, "l"),
                                    ("Infertility, Venkatesh 2025", 783248, 25, "r")]),
}

FORESTS = {
    "outside.md": ([("Obesity vs normal weight, FOR (Zhou 2024)", 0.76, 0.69, 0.83),
                    ("Overweight vs normal weight, FOR (Zhou 2024)", 0.93, 0.88, 0.99),
                    ("Underweight vs normal weight, FOR (Zhou 2024)", 0.95, 0.91, 0.99),
                    ("Both partners BMI 35+, FOR (Sundaram 2017)", 0.41, 0.17, 0.98),
                    ("Alcohol over 12.5 g a day, RR (Fan 2017)", 0.77, 0.61, 0.94),
                    ("Sugar-sweetened drinks, 7+ a week (Hatch 2018)", 0.81, 0.70, 0.94),
                    ("Fried shellfish, most vs none (Wise 2020)", 0.77, 0.61, 0.98),
                    ("Lowest food folate, Danish (Cueto 2022)", 0.80, 0.68, 0.94),
                    ("Dairy 18+ vs under 7 a week (Wise 2017)", 1.11, 0.94, 1.31),
                    ("Vitamin D under 20 ng/ml (Jukic 2019)", 0.55, 0.23, 1.32),
                    ("Omega-3 supplements (Stanhiser 2022)", 1.51, 1.12, 2.04),
                    ("Stress marker, top third, FOR (Lynch 2014)", 0.71, 0.51, 1.00),
                    ("Perceived stress 25+ vs under 10 (Wesselink 2018)", 0.87, 0.74, 1.02),
                    ("Vigorous exercise 5+ h a week (Wise 2012)", 0.68, 0.54, 0.85),
                    ("Moderate exercise 5+ h a week (Wise 2012)", 1.18, 0.98, 1.43),
                    ("Trouble sleeping most nights (Willis 2019)", 0.87, 0.79, 0.95),
                    ("Cannabis before conception, FOR (Mumford 2021)", 0.59, 0.38, 0.92),
                    ("Smoking 10+ years (Radin 2014)", 0.85, 0.72, 1.00),
                    ("Vaping now (Harlow 2021)", 0.84, 0.67, 1.06),
                    ("Passive smoking as an adult (Radin 2014)", 0.92, 0.82, 1.03),
                    ("Cadmium in the blood, FOR (Buck Louis 2012)", 0.78, 0.63, 0.97),
                    ("PFOA, top vs bottom quarter (Bach 2015)", 1.10, 0.93, 1.30),
                    ("Partner: caffeine 300+ mg a day (Wesselink 2016)", 0.72, 0.54, 0.96),
                    ("Partner: under 25 vs 30-35 (Boxem 2025)", 0.71, 0.58, 0.87)],
                   0.15, 2.5, "fecundability ratio (log scale): below 1, fewer conceptions per cycle",
                   (0.2, 0.3, 0.5, 0.7, 1, 1.5, 2)),
    "start_age.md": ([("Breast cancer, about 5 years after a birth (Nichols 2019)", 1.80, 1.63, 1.99),
                      ("Breast cancer, 34+ years after a birth (Nichols 2019)", 0.77, 0.67, 0.88),
                      ("Breast cancer, latest vs earliest last birth (Wu 2020)", 1.22, 1.04, 1.42),
                      ("Ovarian cancer, clear-cell, per birth (Gaitskell 2018)", 0.75, 0.65, 0.85),
                      ("Ovarian cancer, per 12 months breastfeeding (Gaitskell 2018)", 0.89, 0.84, 0.94),
                      ("Ovarian cancer, breastfed 12+ months (Babic 2020)", 0.66, 0.58, 0.75),
                      ("Endometrial cancer, two births vs none (Wu 2015)", 0.62, 0.53, 0.74),
                      ("Endometriosis, 4+ children vs 2 (Missmer 2004)", 0.5, 0.4, 0.7),
                      ("Multiple sclerosis, first attack, per birth (Ponsonby 2012)", 0.51, 0.36, 0.72),
                      ("Rheumatoid arthritis, two births vs none (Ren 2017)", 0.84, 0.79, 0.89),
                      ("Cardiovascular disease, any births vs none (Li 2019)", 1.14, 1.09, 1.18),
                      ("Cardiovascular disease, ever breastfed (Tschiderer 2022)", 0.89, 0.83, 0.95)],
                     0.3, 2.5, "ratio (log scale): below 1, less of the disease", (0.3, 0.5, 0.7, 1, 1.5, 2)),
    "cycle_and_age.md": ([("Overweight vs normal weight", 0.88, 0.80, 0.98), ("Obesity vs normal weight", 0.72, 0.63, 0.82),
                          ("Alcohol 1–3 servings a week", 0.97, 0.91, 1.03), ("Alcohol 4–7", 1.01, 0.93, 1.10),
                          ("Alcohol 8–13", 1.01, 0.87, 1.16), ("Alcohol 14 or more", 0.82, 0.60, 1.12)],
                         0.5, 1.5, "fecundability ratio (log scale): below 1, fewer conceptions per cycle"),
    "genetics.md": ([("Factor V Leiden → recurrent loss", 2.44, 1.96, 3.03),
                     ("Prothrombin G20210A → recurrent loss", 2.08, 1.61, 2.68),
                     ("MTHFR C677T, dominant → recurrent loss", 1.43, 1.25, 1.64),
                     ("MTHFR TT, European ancestry → recurrent loss", 1.27, 0.91, 1.76),
                     ("Testosterone +1 SD (genetic) → PCOS", 1.51, 1.33, 1.72),
                     ("FSHB rs10835638 T, per copy → no children", 1.06, 1.02, 1.11),
                     ("FSHB rs10835638 T, per copy → endometriosis", 0.79, 0.69, 0.90),
                     ("Infertility → coeliac disease", 3.5, 1.3, 9.0)],
                    0.5, 10, "odds ratio (log scale)"),
    "supplements.md": ([("Antioxidants, women → live birth", 1.81, 1.36, 2.43),
                        ("Antioxidants, men → live birth", 1.43, 1.07, 1.91),
                        ("Antioxidants, men, low-bias trials only", 1.22, 0.85, 1.75),
                        ("CoQ10, low reserve → clinical pregnancy", 1.84, 1.33, 2.53),
                        ("CoQ10, poor responders → live birth", 2.36, 1.07, 5.38),
                        ("DHEA → live birth or ongoing pregnancy", 1.30, 0.95, 1.76),
                        ("Myo-inositol, PCOS before IVF → live birth", 2.42, 0.75, 7.83),
                        ("Melatonin → live birth", 1.23, 0.85, 1.80),
                        ("N-acetylcysteine → clinical pregnancy", 1.55, 0.98, 2.47),
                        ("Vitamin D, PCOS → pregnancy", 1.44, 1.28, 1.62)],
                       0.5, 10, "odds or risk ratio (log scale): above 1, more with the supplement"),
}

OUT_CHARTS = {   # the other charts of outside.md
    "supp": lambda: forest(FORESTS["supplements.md"][0], 0.5, 10, xlabel=FORESTS["supplements.md"][3],
                           ticks=(0.5, 1, 2, 5, 10)),
    "trials": lambda: SUPP_CHARTS["trials"](),
    "riskscore": lambda: forest([("2 points", 0.69, 0.54, 0.88), ("3 points", 0.59, 0.45, 0.78),
                                 ("4 points", 0.46, 0.31, 0.69), ("5 or 6 points", 0.23, 0.07, 0.73)], 0.05, 1.2,
                                xlabel="fecundability ratio against 0 or 1 point (log scale)",
                                ticks=(0.05, 0.1, 0.25, 0.5, 1), label_w=40 * mm),
}

SUPP_CHARTS = {
    "trials": lambda: grouped([("FAZST: folic acid + zinc (2,370 men)", [34, 35]), ("MOXI: antioxidant mix", [15, 24])],
                              [("Supplement", BLUE), ("Placebo", SOFT)], vmax=50),
}

READ_META = {  # what each variant is linked to in the notes, and the gene
    "rs10835638": ("FSHB", "Lower FSH: longer cycle, later menopause, less endometriosis"),
    "rs11031006": ("FSHB", "Twinning, higher FSH, earlier menopause"),
    "rs16991615": ("MCM8", "Higher AMH, later menopause"),
    "rs10417628": ("AMH", "AMH level (may be an assay effect)"),
    "rs314280": ("LIN28B", "Later menarche"),
    "rs555607708": ("CHEK2", "c.1100delC: later menopause; a cancer gene"),
    "rs2305957": ("PLK4", "Embryo aneuploidy of mitotic origin"),
    "rs6166": ("FSHR", "N680S: response to FSH stimulation"),
    "rs6165": ("FSHR", "A307T: response to FSH stimulation"),
    "rs1394205": ("FSHR", "-29G>A: response to FSH stimulation"),
    "rs2293275": ("LHCGR", "N312S: LH response"),
    "rs17293443": ("SMAD3", "Twinning"),
    "rs6025": ("F5", "Factor V Leiden: recurrent pregnancy loss"),
    "rs1799963": ("F2", "Prothrombin G20210A: recurrent pregnancy loss"),
    "rs1801133": ("MTHFR", "C677T: inconsistent link to pregnancy loss"),
    "rs1801131": ("MTHFR", "A1298C: inconsistent link to pregnancy loss"),
    "rs4680": ("COMT", "Val158Met: breaks down dopamine and catechol oestrogens; pain studies"),
    "rs1799971": ("OPRM1", "A118G: the endorphin receptor; pain relief in labour"),
    "rs53576": ("OXTR", "The oxytocin receptor; mostly null in meta-analyses"),
}


def readable_table():
    rows = json.load(open(os.path.join(HERE, "text", "readability.json"), encoding="utf-8"))
    order = list(READ_META)
    rows.sort(key=lambda r: order.index(r["rsid"]))
    out = [["Variant", "Gene", "Linked to", "Minor allele in Europeans", "How the app reads it", "r²"]]
    for r in rows:
        gene, what = READ_META[r["rsid"]]
        f = r["eur_af"]
        f = min(f, 1 - f)
        how = "Measured on the MyHeritage chip" if r["tier"] == "chip" else "Imputed, reliable"
        out.append([r["rsid"], gene, what, f"{f * 100:.1f}%", how, f"{r['r2']:.2f}"])
    return [ab.table(out, widths=[22 * mm, 15 * mm, 58 * mm, 25 * mm, 36 * mm, 14 * mm], size=7.4), Spacer(1, 4),
            Paragraph("r²: the squared correlation between the imputed dosage and the true genotype in held-out "
                      "1000 Genomes people of European ancestry; 1.00 means exact. Chip positions are read, not "
                      "imputed.", S["note"])]


NUMBERS = {
    "headline": [("75% → 44%", "chance that a conception ending in a live birth happens within a year, starting at 30 against 40 (Leridon 2004)"),
                 ("10% → 53%", "miscarriage risk at 25–29 against 45 and over, 421,201 pregnancies (Magnus 2019)"),
                 ("2–6% → 53%", "IVF patients with no chromosomally normal embryo, age 26–37 against 44 (Franasiak 2014)"),
                 ("≈51", "age at which the egg pool falls to about 1,000, the menopause (Faddy 1992)")],
    "arch": [("17.5%", "lifetime prevalence of 12-month infertility, pooled from 37 studies (Cox 2022)"),
             ("12.1%", "women with PCOS by the Rotterdam criteria, 92 studies (Neven 2026)"),
             ("27.5% · 19.1%", "cumulative live birth with letrozole against clomiphene in PCOS (Legro 2014)"),
             ("66.7%", "women with recurrent miscarriage who had a live birth within five years (Lund 2012)")],
    "works": [("0.10 → 0.33", "chance of conception per act, five days before ovulation against the day itself (Wilcox 1995)"),
              ("40% → 16%", "predicted live birth with 15 eggs, at 18–34 against 40 and over (Sunkara 2011)"),
              ("52% · 19%", "live birth from eggs frozen at 35 or younger against 40 or older (Hirsch 2024)"),
              ("77.2% · 81.8%", "cumulative live birth with and without embryo chromosome testing (Yan 2021)")],
    "gen": [("290", "genetic determinants of menopause timing; top 1% equal to FMR1 premutation for POI (Ruth 2021)"),
            ("1,080", "signals for age at first period; 11–14-fold risks at the extremes (Kentistou 2024)"),
            ("34.7×", "venous thrombosis risk with factor V Leiden and the pill together (Vandenbroucke 1994)"),
            ("99.9%", "truncating variants in reported POI genes found in women without POI (Shekari 2023)")],
    "supp": [("1.81", "odds of live birth with antioxidants in subfertile women, 13 RCTs, very low certainty (Showell 2020)"),
             ("34% · 35%", "live birth with folic acid and zinc for men against placebo, 2,370 men (Schisterman 2020)"),
             ("−72%", "recurrence of neural tube defects with folic acid around conception (MRC Vitamin Study 1991)"),
             ("1.7×, n.s.", "absorption of ubiquinol against ubiquinone, interval 0.9–3.1 (Pravst 2020)")],
}


# --- notes -> story --------------------------------------------------------------------------------------------------

MARK = re.compile(r"^\{\{(chart|numbers|table):([\w]+)(?:\|(.*))?\}\}\s*$")


WIDTHS = {  # tables whose automatic widths break words: (first two headers, columns) -> relative widths
    ("Archetype", "How common", 6): [27, 20, 30, 32, 34, 34],
    ("Genetic archetype", "Layer", 5): [30, 22, 34, 30, 34],
    ("Variant", "Gene", 8): [24, 30, 20, 16, 15, 15, 15, 22],
    ("Variant", "Mapped gene", 6): [24, 34, 16, 14, 18, 18],
    ("Variant", "Gene", 5): [26, 16, 18, 64, 44],
}


def split_tables(story):
    """Let long tables break across pages: a heading kept with a whole table moves both to the next page and leaves a
    gap; instead the heading gets a conditional page break and the table may split (its header row repeats). The wide
    six-column profile table gets fixed column widths so no word is broken."""
    from reportlab.platypus import Table
    out = []
    for i, f in enumerate(story):
        nxt = story[i + 1] if i + 1 < len(story) else None
        if isinstance(f, Paragraph) and f.style.name in ("h2", "h3", "h4") and isinstance(nxt, Table):
            out.append(CondPageBreak(38 * mm))
            f.keepWithNext = 0
        if isinstance(f, Table):
            row = f._cellvalues[0]
            head = tuple(getattr(c, "text", "") for c in row[:2])
            w = WIDTHS.get(head + (len(f._argW),))
            if w:
                f._argW = [CW * x / sum(w) for x in w]
        out.append(f)
    return out


# first authors PubMed gives in a form the references would print wrongly
AUTHOR_FIX = {"1677062": "MRC Vitamin Study Research Group", "33589468": "Weedon"}
