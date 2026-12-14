"""Endometriosis: chapter 7 of the fertility report (fertility_chapter), and the same text as a report of its own.

    python -m cluster_analysis.fertility.report.endometriosis XX_1
      -> data/output/cluster_analysis_GRCh38/profiles/<id>/reports/endometriosis_report.pdf

Every number about the condition is cited where it is used and checked against its study's abstract when the report
is built (verify.py); the person's part comes from endometriosis.json (endometriosis_data.py: GWAS Catalog lead
variants and the person's calls) and the fertility module's PGS Catalog score. The typesetting, the citation numbers,
the language check and the references are the fertility report's (report.py).
"""
import argparse
import html
import json
import math
import os
import re
import sys
from datetime import date

if not __package__:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from cluster_analysis.fertility.report import report as R  # noqa: E402
from cluster_analysis.fertility.report.report import (CW, GREY, GRID, HER, HER_PALE, INK, LINE, MUTED, PALE, POP,  # noqa: E402
                                                      POP_PALE, S, P, _t, bars, chapter, dots100, fig, flow, h2, h3,
                                                      legend, mm, tbl, yours)
from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine, Rect  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.pdfbase.pdfmetrics import stringWidth  # noqa: E402
from reportlab.lib.styles import ParagraphStyle  # noqa: E402
from reportlab.platypus import CondPageBreak, KeepTogether, NextPageTemplate, PageBreak, Paragraph, Spacer  # noqa: E402
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402

from cluster_analysis import sources as CS, version  # noqa: E402
from cluster_analysis.fertility.report.report import you  # noqa: E402

ROOT = R.ROOT

E = R.E
PROFILES = R.PROFILES
INSIDE = 0          # the chapter number when built as a chapter of the fertility report, else 0
K_REPRO = 0.10        # "approximately 10% of women of reproductive age" (Shafrir 2018)
PAIRS = None

# The pathways the studies themselves name for their loci (choice of grouping only; each group cites its study)
GROUPS = [
    ("hormone", "Sex-hormone signalling", "Sapkota 2017; Saunders 2022",
     {"FN1", "CCDC170", "ESR1", "SYNE1", "FSHB", "GREB1", "HOXA10", "WNT4"}),
    ("pain", "Pain perception", "Rahmioglu 2023", {"SRP14", "BMF", "GDAP1", "MLLT10", "BSN", "NGF"}),
    ("immune", "Shared with joint and immune disease", "Shigesi 2025", {"BMPR2", "BSN", "MLLT10", "XKR6"}),
]
GROUP_COL = {"hormone": colors.HexColor("#c4572e"), "pain": colors.HexColor("#7a5bb0"), "immune": colors.HexColor("#3f8a55"),
             None: GREY}


# --- the person's data ------------------------------------------------------------------------------------------------

def load(pid):
    return json.load(open(os.path.join(PROFILES, pid, "endometriosis.json"), encoding="utf-8"))


def group_of(v):
    names = {v["gene"]} | {g.strip() for g in re.split(r"[,;-]", v.get("mapped") or "") if g.strip()}
    for key, _, _, genes in GROUPS:
        if names & genes:
            return key
    return None


def gene_label(v):
    """The gene the study's own mapping names when it is one of the grouped genes, else the nearest gene."""
    names = [g.strip() for g in re.split(r"[,;]", v.get("mapped") or "") if g.strip()]
    for key, _, _, genes in GROUPS:
        for n in names:
            if n in genes:
                return n
    return v["gene"]


def reading(st):
    """The leads the person can be read at, each with its pull: ln(OR) x (copies - 2f), the share of Europeans with
    the same genotype, and the score's z and liability variance (h) from the study's own odds ratios."""
    rows, V = [], 0.0
    for v in st["leads"]:
        if v.get("copies") is None or v.get("eur") is None or not v.get("or"):
            continue
        w, f, c = math.log(v["or"]), v["eur"], v["copies"]
        share = {0: (1 - f) ** 2, 1: 2 * f * (1 - f), 2: f * f}[c]
        V += 2 * f * (1 - f) * w * w
        rows.append(dict(v, w=w, pull=w * (c - 2 * f), share=share, group=group_of(v), label=gene_label(v)))
    sd = math.sqrt(V) if V else None
    z = sum(r["pull"] for r in rows) / sd if sd else None
    h = V / (V + math.pi ** 2 / 3) if V else 0.0     # the variance the leads explain, on the liability scale
    return {"rows": rows, "z": z, "sd": sd, "V": V, "h": h, "n": len(st["leads"]), "used": len(rows)}


def chance(K, h, z, s2=0.0):
    """The share of women with this score who have the condition: liability threshold model, prevalence K, the score
    explaining h of the liability; s2 is the variance of z when z itself is uncertain (a child's)."""
    return E.phi((E.qnorm(K) + math.sqrt(h) * z) / math.sqrt(1 - h + h * s2))


def koller_loci(data):
    return [(v["chrom"], v["pos38"]) for v in data["studies"]["main"]["leads"]]


def in_koller(v, loci):
    return any(c == v["chrom"] and abs(p - v["pos38"]) < 500_000 for c, p in loci)


def partner_of(pid):
    """The other parent named with this person in profiles.json (a child's 'parents'): never the child's own data."""
    prof = json.load(open(os.path.join(ROOT, "cluster_analysis", "profiles.json"), encoding="utf-8"))["profiles"]
    for p in prof:
        par = p.get("parents") or []
        if pid in par:
            other = [x for x in par if x != pid]
            if other and os.path.exists(os.path.join(PROFILES, other[0], "endometriosis.json")):
                return other[0]
    return None


def daughter(mine, theirs):
    """A daughter's score from her two parents' genotypes: each parent passes one of their two copies, at random.
    Mean and variance of her z, on the mother's score scale."""
    by = {r["rsid"]: r for r in theirs["rows"]}
    mean = var = 0.0
    used = 0
    for r in mine["rows"]:
        o = by.get(r["rsid"])
        if not o:
            continue
        used += 1
        f, w = r["eur"], r["w"]
        mean += w * ((r["copies"] + o["copies"]) / 2 - 2 * f)
        var += w * w * (0.25 * (r["copies"] == 1) + 0.25 * (o["copies"] == 1))
    sd = mine["sd"]
    return {"z": mean / sd, "s2": var / sd ** 2, "used": used}


def band(z, more="higher risk", less="lower risk"):
    return R.band(100 * E.phi(z), more, less)


# --- charts -----------------------------------------------------------------------------------------------------------

def strip(rows, width=CW):
    """Scores on one percentile axis: [(name, sub, z)]."""
    rh = 28
    h = len(rows) * rh + 40
    d = Drawing(width, h)
    x0, x1 = 58 * mm, width - 52 * mm
    sx = lambda v: x0 + (x1 - x0) * v / 100
    top = h - 16
    for v in (0, 25, 50, 75, 100):
        d.add(Line(sx(v), 18, sx(v), top + 2, strokeColor=GRID if v != 50 else GREY, strokeWidth=0.6 if v != 50 else 0.9,
                   strokeDashArray=None if v != 50 else [2, 2]))
    _t(d, sx(50), 8, "average", 6.8, "middle")
    for i, (name, sub, z) in enumerate(rows):
        y = top - (i + 1) * rh + 10
        _t(d, x0 - 8, y + 4, name, 7.8, "end", INK, "Semi")
        _t(d, x0 - 8, y - 5, sub, 6.4, "end")
        d.add(Rect(x0, y + 1, x1 - x0, 6, fillColor=PALE, strokeColor=None))
        _t(d, x0 + 2, y - 7, "lower risk", 6.4, "start")
        _t(d, x1 - 2, y - 7, "higher risk", 6.4, "end")
        pct = 100 * E.phi(z)
        d.add(Circle(sx(pct), y + 4, 4.4, fillColor=HER, strokeColor=colors.white, strokeWidth=1))
        b, w = band(z).split(" · ")
        _t(d, x1 + 6, y + 3.5, b, 7.8, "start", HER, "Semi")
        _t(d, x1 + 6, y - 5, w, 6.8, "start", INK)
    legend(d, x1 + 6, 2, [("You", HER, "dot")])
    return d


def pulls(rows, width=CW):
    """The variants that move her score most, as the change in odds each makes against the European average."""
    rh = 14
    h = len(rows) * rh + 30
    d = Drawing(width, h)
    lw = 50 * mm
    x0, x1 = lw + 40, width - 40
    vals = [(math.exp(r["pull"]) - 1) * 100 for r in rows]
    m = max(abs(v) for v in vals) or 1
    mid = (x0 + x1) / 2
    sx = lambda v: mid + (x1 - x0) / 2 * v / m
    d.add(Line(mid, 16, mid, h - 4, strokeColor=GREY, strokeWidth=0.6))
    _t(d, mid - 6, 3, "← lowers your odds", 6.8, "end", POP)
    _t(d, mid + 6, 3, "raises your odds →", 6.8, "start", HER)
    for i, (r, v) in enumerate(zip(rows, vals)):
        y = h - 10 - (i + 1) * rh + 4
        _t(d, lw, y + 1, f"{r['label']} · {r['rsid']}", 7.0, "end", INK)
        d.add(Circle(lw + 8, y + 4, 2.6, fillColor=GROUP_COL[r["group"]], strokeColor=None))
        a, b = sorted((mid, sx(v)))
        d.add(Rect(a, y - 1, max(1, b - a), 9, fillColor=HER if v > 0 else POP, strokeColor=None))
        _t(d, sx(v) + (4 if v >= 0 else -4), y + 1, you(f"{'+' if v >= 0 else '−'}{abs(v):.1f}%"), 6.8,
           "start" if v >= 0 else "end", INK)
    return d


def group_key(width=CW):
    d = Drawing(width, 14)
    legend(d, 0, 3, [(name, GROUP_COL[k], "dot") for k, name, _, _ in GROUPS] + [("Other or not named", GREY, "dot")], size=6.8)
    return d


def family(width=CW, mine=None):
    """Her score, the partner's and a daughter's range (mean ± 1 SD of the random half each parent passes on)."""
    rows = mine
    rh = 26
    h = len(rows) * rh + 34
    d = Drawing(width, h)
    x0, x1 = 46 * mm, width - 46 * mm
    lim = 3.0
    sx = lambda z: x0 + (x1 - x0) * (max(-lim, min(lim, z)) + lim) / (2 * lim)
    top = h - 12
    for z in (-2, -1, 0, 1, 2):
        d.add(Line(sx(z), 18, sx(z), top, strokeColor=GRID if z else GREY, strokeWidth=0.6 if z else 0.9,
                   strokeDashArray=None if z else [2, 2]))
        lab = "average" if z == 0 else you(f"{'Top' if z > 0 else 'Bottom'} {round(100 * (1 - E.phi(abs(z))))}%")
        _t(d, sx(z), 8, lab, 6.4, "middle")
    for i, (name, z, sd, col) in enumerate(rows):
        y = top - (i + 1) * rh + 8
        _t(d, x0 - 8, y + 1, name, 7.8, "end", INK, "Semi")
        d.add(Line(x0, y + 4, x1, y + 4, strokeColor=PALE, strokeWidth=5))
        if sd:
            d.add(Rect(sx(z - sd), y + 0.5, sx(z + sd) - sx(z - sd), 7, fillColor=HER_PALE, strokeColor=None))
        d.add(Circle(sx(z), y + 4, 4.2, fillColor=col, strokeColor=colors.white, strokeWidth=1))
        _t(d, x1 + 6, y + 1, you(band(z).split(" · ")[0]), 7.4, "start", col, "Semi")
    _t(d, x0, top + 4, "← lower risk", 6.4, "start", MUTED)
    _t(d, x1, top + 4, "higher risk →", 6.4, "end", MUTED)
    return d


# --- text helpers -----------------------------------------------------------------------------------------------------

def pct(x, d=1):
    return f"{you(f'{x * 100:.{d}f}')}%"


def share_words(s):
    return f"{you(f'{s * 100:.0f}')}% of Europeans" if s >= 0.01 else "under 1% of Europeans"


def cases(sample):
    """The European cases and controls of a GWAS Catalog sample description ("99,407 European ancestry cases, ...")."""
    c = re.search(r"([\d,]+) European ancestry cases", sample or "")
    k = re.search(r"([\d,]+) European ancestry controls", sample or "")
    return (int(c.group(1).replace(",", "")) if c else None, int(k.group(1).replace(",", "")) if k else None)


KOLLER = {}     # the main study's sample, from the person's endometriosis.json (the GWAS Catalog's description)


def copies_text(c, allele):
    return {0: f"{you('no')} copy of {allele}", 1: f"{you('one')} copy of {allele}", 2: f"{you('two')} copies of {allele}"}[c]


def gene_note(r, ctx, loci):
    info, fns, calls = ctx
    role, src = R.gene_role(r["label"], fns, info)
    role = re.sub(r"^\*([^*]+)\*\.", r"<i>\1</i>.", role)
    odds = (math.exp(r["pull"]) - 1) * 100
    gk = next((g for g in GROUPS if g[0] == r["group"]), None)
    bits = [f"<b>{r['label']}</b> ({r['rsid']}). " + (f"{role} " if role else "") + (f"({src})" if src else "")]
    bits.append(f"You carry {copies_text(r['copies'], r['fwd'])} ({r['genotype']}), the risk allele in Rahmioglu 2023 "
                f"(odds ratio {you(format(r['or'], '.2f'))} per copy, GWAS Catalog); {share_words(r['share'])} "
                f"have the same genotype. Against the European average this {'raises' if odds > 0 else 'lowers'} your "
                f"odds by {you(f'{abs(odds):.1f}')}%.")
    if gk:
        bits.append(f"The study that found it groups it with {gk[1].lower()} ({gk[2]}).")
    n = KOLLER.get("cases")
    bits.append((f"Koller 2026, with {you(f'{n:,}')} European cases, found the same region again." if n else
                 "Koller 2026 found the same region again.") if in_koller(r, loci) else
                "Koller 2026 did not list a lead variant in this region.")
    c = calls.get(r["label"]) or {}
    word = R.CALL_WORD.get(R.gene_call(c) or "")
    if word and R.gene_call(c) in ("GoF", "LoF"):
        bits.append(f"The app's fertility theme calls your {r['label']} {word} ({you(R.lc(c.get('fn_evidence') or '').rstrip('.'))})."
                    if c.get("fn_evidence") else f"The app's fertility theme calls your {r['label']} {word}.")
    return P(" ".join(bits), R.GENE_P)


# --- chapters ---------------------------------------------------------------------------------------------------------

PART = ParagraphStyle("part", parent=S["h2"], fontSize=17, leading=21, spaceBefore=16, spaceAfter=3, textColor=HER)
PART_LEDE = ParagraphStyle("partlede", parent=S["lede"], fontSize=10.6, leading=15, spaceAfter=6)
H4 = ParagraphStyle("h4", parent=S["h3"], fontSize=9.8, leading=13, spaceBefore=5, spaceAfter=2, textColor=MUTED)


def X(alone, inside):
    """The words for the standalone report, or for its chapter in the fertility report."""
    return inside if INSIDE else alone


def part(title, lede):
    """A section of a chapter, listed in the contents: the old chapters of the background."""
    R.USED_TEXT.append(lede)
    p = Paragraph(html.escape(title), PART)
    p._bookmark = (title, 1)
    return [CondPageBreak(70 * mm), Spacer(1, 4), p, Paragraph(lede, PART_LEDE)]


def h4(t):
    return [Paragraph(html.escape(t), H4)]


def chapter_chips(width=CW):
    """What is inside: the two chapters as tiles, each with its sections."""
    rows = [("1", "Background information", ["How it works · Where it grows · The genes",
                                             "Fertility and pregnancy · Health across life · Outside the genes"]),
            ("2", "Your DNA", ["Your three readings · Your risk regions one by one",
                               "The extensive stages · Children"])]
    gap, bh = 6, 40
    bw = (width - gap) / 2
    d = Drawing(width, bh + 2)
    for i, (num, name, subs) in enumerate(rows):
        x = i * (bw + gap)
        mine = num == "2"
        d.add(Rect(x, 1, bw, bh, fillColor=HER_PALE if mine else PALE, strokeColor=None, rx=4, ry=4))
        _t(d, x + 10, 22, num, 15, "start", HER if mine else POP, "Bold")
        _t(d, x + 28, 26, name, 8.6, "start", INK, "Semi")
        for k, ln in enumerate(subs):
            _t(d, x + 28, 15 - k * 8.5, ln, 6.4, "start", MUTED)
    return d


def front(p, me):
    toc = TableOfContents()
    toc.levelStyles = [S["toc0"], S["toc1"]]
    lead, pgs, stage = me["lead"], p.score["endometriosis"], me["stage"]
    a = chance(K_REPRO, lead["h"], lead["z"])
    story = [Spacer(1, 6 * mm), Paragraph(f"DNA-Analyzer · personal report · draft · {date.today():%d %B %Y}", S["kicker"]),
             Paragraph("Endometriosis, in depth", ParagraphStyle("t", parent=S["h1"], fontSize=32, leading=38)),
             Paragraph(f"Profile {p.id}", ParagraphStyle("st", parent=S["lede"], fontSize=15, leading=21, textColor=HER)),
             Spacer(1, 4),
             Paragraph("What the condition is, how it starts, how much of it is in the genes, what your DNA carries at "
                       "every known risk region, and what the studies show about fertility, pregnancy, health across "
                       "life and children.", ParagraphStyle("st2", parent=S["lede"], fontSize=12, leading=17)),
             Spacer(1, 8), Paragraph("Your DNA on three readings", S["h3"]),
             strip([("Risk variants", f"{lead['used']} of {lead['n']} lead variants", lead["z"]),
                    ("Genome-wide score", f"PGS002077, {pgs['variants']:,} variants", pgs["z"]),
                    ("Stages 3 and 4", f"{stage['used']} lead variants", stage["z"])]),
             Spacer(1, 4), Paragraph("What that means in women", S["h3"]),
             dots100([("Women of reproductive age", K_REPRO, POP), ("With your risk variants", a, HER, True)]),
             Spacer(1, 6)]
    lines = [f"Among 100 women of reproductive age about {K_REPRO * 100:.0f} have endometriosis (Shafrir 2018); among "
             f"100 with your risk variants (Rahmioglu 2023), about {you(format(a * 100, '.1f'))}. A difference of a few women in 100: "
             "twin studies put about half of the differences between women in the genes (Treloar 1999; Saha 2015), "
             "and the variants found so far explain a small part of that half."]
    story += yours("In short", lines)
    story += [chapter_chips(), Spacer(1, 6),
              Paragraph(f"Version {version.VERSION} · genome build GRCh38 · 1000 Genomes reference panel. Every number "
                        "about the condition comes from a cited study; your results come from your DNA file, the GWAS "
                        "Catalog and the PGS Catalog (Privé 2022). The same text is chapter 7 of the fertility report.", S["note"]),
              NextPageTemplate("body"), PageBreak(), Paragraph("Contents", S["h1"]), Spacer(1, 4), toc]
    return story


# --- chapter 1 charts -------------------------------------------------------------------------------------------------

def tiles(items, width=CW):
    """Key numbers in a row of boxes: [(big, line1, line2)]."""
    n, gap = len(items), 8
    bw = (width - gap * (n - 1)) / n
    d = Drawing(width, 64)
    for i, (big, a, b) in enumerate(items):
        x = i * (bw + gap)
        d.add(Rect(x, 2, bw, 60, fillColor=colors.HexColor("#fdf4f0"), strokeColor=None, rx=5, ry=5))
        d.add(Rect(x, 2, 2.4, 60, fillColor=HER, strokeColor=None))
        _t(d, x + bw / 2, 36, big, 17, "middle", HER, "Semi")
        _t(d, x + bw / 2, 22, a, 7.0, "middle", INK)
        _t(d, x + bw / 2, 12, b, 7.0, "middle", MUTED)
    return d


def form_cards(rows, width=CW):
    """The three surgical forms side by side: [(name, where, share, seen on imaging)]."""
    n, gap = len(rows), 10
    bw = (width - gap * (n - 1)) / n
    d = Drawing(width, 112)
    for i, (name, where, share, img) in enumerate(rows):
        x = i * (bw + gap)
        d.add(Rect(x, 2, bw, 108, fillColor=PALE, strokeColor=LINE, strokeWidth=0.6, rx=5, ry=5))
        _t(d, x + 8, 96, name, 8.4, "start", INK, "Semi")
        for k, ln in enumerate(where.split("\n")):
            _t(d, x + 8, 84 - k * 9, ln, 6.8, "start", MUTED)
        d.add(Rect(x + 8, 40, bw - 16, 7, fillColor=colors.HexColor("#e4e6ee"), strokeColor=None))
        d.add(Rect(x + 8, 40, (bw - 16) * share / 20, 7, fillColor=HER, strokeColor=None))
        _t(d, x + 8, 52, f"{share:.0f}%", 9, "start", HER, "Semi")
        _t(d, x + 8 + stringWidth(f"{share:.0f}%", "Semi", 9) + 4, 52, "of women studied for it", 6.4, "start", MUTED)
        _t(d, x + 8, 30, "scale 0 to 20%", 5.8, "start", GREY)
        for k, ln in enumerate(img.split("\n")):
            _t(d, x + 8, 16 - k * 8.5, ln, 6.6, "start", INK)
    return d


def paired(rows, width=CW, names=("Sensitivity: finds it when it is there", "Specificity: clear when it is not")):
    """Two bars per row on a 0-100% axis: [(label, a, b)]."""
    bh, gap = 7, 10
    h = len(rows) * (2 * bh + gap) + 30
    d = Drawing(width, h)
    x0, x1 = 52 * mm, width - 30
    sx = lambda v: x0 + (x1 - x0) * v / 100
    for t in (0, 25, 50, 75, 100):
        d.add(Line(sx(t), 22, sx(t), h - 4, strokeColor=GRID, strokeWidth=0.6))
        _t(d, sx(t), 13, f"{t}%", 6.6, "middle")
    for i, (lab, a, b) in enumerate(rows):
        y = h - 6 - (i + 1) * (2 * bh + gap) + gap
        _t(d, x0 - 6, y + bh - 3, lab, 7.6, "end", INK)
        d.add(Rect(x0, y + bh, sx(a) - x0, bh - 1, fillColor=HER, strokeColor=None))
        d.add(Rect(x0, y, sx(b) - x0, bh - 1, fillColor=POP, strokeColor=None))
        _t(d, sx(a) + 3, y + bh + 0.5, f"{a:.0f}%", 6.6, "start", INK)
        _t(d, sx(b) + 3, y + 0.5, f"{b:.0f}%", 6.6, "start", INK)
    legend(d, x0, 1, [(names[0], HER, "box"), (names[1], POP, "box")], size=6.8)
    return d


def ranges(rows, lo, hi, unit, width=CW, label_w=62 * mm):
    """Points and ranges on one axis: [(label, value or None, (lo, hi) or None, colour)]."""
    rh = 17
    h = len(rows) * rh + 24
    d = Drawing(width, h)
    x0, x1 = label_w, width - 34
    sx = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    for t in range(int(lo), int(hi) + 1, 2):
        d.add(Line(sx(t), 14, sx(t), h - 4, strokeColor=GRID, strokeWidth=0.6))
        _t(d, sx(t), 4, f"{t}", 6.6, "middle")
    _t(d, x1 + 12, 4, unit.strip(), 6.6, "start")
    for i, (lab, v, rg, col) in enumerate(rows):
        y = h - 8 - (i + 1) * rh + 6
        _t(d, x0 - 6, y + 1, lab, 7.4, "end", INK)
        if rg:
            d.add(Rect(sx(rg[0]), y + 0.5, sx(rg[1]) - sx(rg[0]), 6, fillColor=HER_PALE, strokeColor=None))
            _t(d, sx(rg[1]) + 4, y + 1, f"{rg[0]:g} to {rg[1]:g}{unit}", 6.8, "start", INK, "Semi")
        if v is not None:
            d.add(Circle(sx(v), y + 3.5, 3.8, fillColor=col, strokeColor=colors.white, strokeWidth=0.8))
            _t(d, sx(v) + 7, y + 1, f"{v:g}{unit}", 6.8, "start", INK, "Semi")
    return d


def ch_what(p, me):
    if INSIDE:
        st = chapter(INSIDE, "Endometriosis", "Tissue like the womb's lining, growing outside the womb: how it works, "
                     "where it grows and how it shows, how much of it is in the genes, and what it means for "
                     "fertility, pregnancy and health across life. The chapter ends with your own DNA: read three "
                     "ways, region by region, and for a daughter.")
    else:
        st = chapter(1, "Background information", "What endometriosis is and how it works, where it grows and how it "
                     "shows, how much of it is in the genes, and what it means for fertility, pregnancy and health "
                     "across life: what the studies show, for any woman.")
    st += part("What it is and how it works", "Tissue like the womb's lining, growing where it does not belong: "
                 "how common it is, where the cells come from, and the hormones, immune cells and nerves that keep the "
                 "lesions alive.")
    st += fig(tiles([("1 in 10", "women of reproductive age", "Shafrir 2018"),
                     ("176 million", "women worldwide", "Zondervan 2018"),
                     ("38 in 100", "women examined for infertility", "Wang 2025, 68 studies"),
                     ("42 in 100", "women with chronic pelvic pain", "Moradi 2021")]),
              "How common it is, in four numbers (Shafrir 2018; Zondervan 2018; Wang 2025, PMID 41257733; Moradi "
              "2021). \"How common it is\", further on, shows how the figures depend on how a case is counted.")
    st += R.beside("endometriosis_blausen.png", 82 * mm, [
        P("Each month the lining of the womb, the endometrium, thickens and is shed as a period. In endometriosis, "
          "tissue that resembles this lining grows outside the womb, mostly on the organs and surfaces of the "
          "pelvis, and keeps an inflammation going there. Its main signs are pelvic pain and difficulty getting "
          "pregnant (Zondervan 2018)."),
        P("The patches respond to the same hormones as the lining inside the womb, but the tissue and blood they "
          "make have no way out. The result is inflammation, scar tissue and adhesions, bands that can bind organs "
          "together: in 1,101 women operated on in France, 600 (54%) had adhesions, most often around the "
          "ovaries and tubes (Audebert 2018).")],
        "Where endometriosis grows: patches of tissue like the womb's lining on the ovaries, the tubes, the outer "
        "surface of the womb and the bowel.")
    st += fig(lanes([("Inside\nthe womb", POP, [("Lining thickens", "hormones build it up"),
                                                 ("Lining is shed", "as a period"),
                                                 ("Blood leaves", "through the vagina")]),
                     ("In a lesion", HER, [("Tissue thickens", "the same hormones"),
                                           ("Tissue bleeds", "at the same time"),
                                           ("No way out", "blood stays put"),
                                           ("Inflammation", "and scar tissue"),
                                           ("Adhesions", "organs bound together")])]),
              "One monthly cycle, inside the womb and in a lesion outside it: the same hormonal signals, but the "
              "blood and tissue have nowhere to go (Zondervan 2018; Audebert 2018). A schematic, not a measurement.")
    st += fig(dots100([("Women with adhesions", 0.544, HER)]),
              "Adhesions in 1,101 women diagnosed with endometriosis at surgery in France: 600, about 54 in 100 "
              "(Audebert 2018).")
    return st + how_it_works()


def prevalence():
    st = h3("How common it is")
    st.append(P("It is common. Reviews put it at about 5 to 10 in 100 women of reproductive age, some 176 million women "
                "worldwide (Zondervan 2018), and at about 10 in 100 (Shafrir 2018). A 2025 review of 68 studies found 5% "
                "in the general population (Wang 2025, PMID 41257733)."))
    st.append(P("The figures differ with how a case is counted. Studies that ask women gave 5%, national health records "
                "1%, because the records count only women who have been diagnosed (Sarria-Santamera 2020). Some women "
                "have it without knowing: among women having their tubes tied, a planned operation for another reason, "
                "about 4 in 100 had endometriosis, mostly without symptoms (Cramer 2002)."))
    st += fig(bars([("Studies that ask women", 5, "5%", HER),
                    ("Studies of other designs", 4, "4%", HER),
                    ("National health records", 1, "1%", GREY),
                    ("Women having their tubes tied", 4, "about 4%", POP)], unit="%", vmax=8),
              "The share of women with endometriosis, by how a case is counted. Records count only diagnosed women "
              "(Sarria-Santamera 2020); the women having their tubes tied were examined during the operation "
              "(Cramer 2002).")
    st.append(P("New diagnoses run at 1.4 to 3.5 per 1,000 women a year, depending on the source: 1.4 in hospital "
                "records, 1.9 in national health systems and 3.5 in cohort studies that follow women over time "
                "(Sarria-Santamera 2020)."))
    st.append(P("Among women who are examined because something is wrong, the share is far higher: about a third of "
                "women examined for infertility and two in five with chronic pelvic pain have it (Moradi 2021; Wang "
                "2025, PMID 41257733)."))
    rows = [("General population", 0.05, "5%", POP),
            ("Women with infertility", 0.31, "31%", HER),
            ("Women with infertility, newer review", 0.38, "38%", HER),
            ("Women with chronic pelvic pain", 0.42, "42%", HER)]
    st += fig(bars([(a, b * 100, c, d) for a, b, c, d in rows], unit="%", vmax=50),
              "How often endometriosis is found: in all women, and in women who are examined for infertility or pelvic "
              "pain (Wang 2025, PMID 41257733; Moradi 2021).")
    st += fig(dots100([("All women of reproductive age", 0.10, POP), ("Women examined for infertility", 0.38, HER),
                       ("Women with chronic pelvic pain", 0.42, HER)]),
              "The same figures as 100 women each: about 10 in all women (Shafrir 2018), 38 among women examined for "
              "infertility (Wang 2025, PMID 41257733), 42 among women with chronic pelvic pain (Moradi 2021).")
    return st


def ch_signs(p, me):
    st = part("Where it grows and how it shows", "Where the lesions lie, the forms they take, what they feel "
                 "like, how they are found, why that takes years, and how common the condition is.")
    st += h3("Where it grows")
    st.append(P("Most lesions lie low in the pelvis, where shed lining collects. In 1,101 women diagnosed at surgery "
                "in France between 1989 and 2009, the ovary was the most common site, in two thirds of them, followed "
                "by the ligaments that hold the womb from behind (the uterosacral ligaments), the hollow beside the "
                "ovary, the pouch between womb and bowel (the pouch of Douglas) and the bladder (Audebert 2018)."))
    st += fig(bars([("Ovary", 66.94, "67%", HER), ("Uterosacral ligaments", 45.51, "46%", HER),
                    ("Hollow beside the ovary", 32.15, "32%", HER), ("Pouch of Douglas", 29.52, "30%", HER),
                    ("Bladder", 21.25, "21%", HER)], unit="%", vmax=80),
              "Where the lesions were found, in 1,101 women diagnosed at surgery; a woman can have lesions at "
              "several sites (Audebert 2018).")
    st.append(P("The deep form follows the same pattern. Of 759 deep lesions removed from 426 women in Paris, more "
                "than half were on the uterosacral ligaments, a fifth on the bowel and a sixth in the vagina; 93% lay "
                "in the back half of the pelvis, and of the lesions on one side, two thirds were on the left "
                "(Chapron 2006). The left-side excess fits the retrograde-flow explanation above: the authors "
                "see it as a sign of how shed lining moves through the pelvis (Chapron 2006)."))
    st += fig(bars([("Uterosacral ligaments", 52.7, "53%", HER), ("Bowel", 22.7, "23%", HER),
                    ("Vagina", 16.2, "16%", HER), ("Bladder", 6.3, "6%", HER), ("Ureter", 2.1, "2%", HER)],
                   unit="%", vmax=60),
              "Where 759 deep lesions lay, in 426 women operated on for deep endometriosis (Chapron 2006).")
    st.append(P("Rarely it grows outside the pelvis. A review of 179 reports found it in the abdominal wall, the "
                "groin and, most often, the chest: on the diaphragm, the pleura and the lung, mostly on the right "
                "side, where it can cause pain, a collapsed lung and coughing blood at the time of a period "
                "(Andres 2020)."))

    st += h3("Its forms")
    st.append(P("Surgeons describe three forms (Zondervan 2018). They differ in where they lie, how often they are "
                "found and whether a scan can show them."))
    st += fig(form_cards([("Superficial peritoneal", "flat patches on the lining\nof the pelvis", 6,
                           "Hard to see on a scan;\nfound at an operation"),
                          ("Ovarian endometrioma", "a cyst of the tissue\ninside an ovary", 13,
                           "Seen reliably on\nultrasound"),
                          ("Deep endometriosis", "grows into the tissue below,\ne.g. between womb and bowel", 10,
                           "Often seen on ultrasound\nor MRI")]),
              "The three forms, and how often each was found in the women studied for it (Wang 2025, PMID 41257733). "
              "What a scan can show comes from two reviews (Avery 2024; Nisenblat 2016).")
    st += R.stock("endometriosis_laparoscopy.png", 118 * mm,
                  "What a surgeon sees through the camera: four examples each of lesions on the lining of the pelvis (a), "
                  "on the ovary (b), on the womb (c) and of deep endometriosis (d), outlined in green.")
    st.append(P("Surgeons also grade the extent in four stages; among women studied for endometriosis, stage 1 was "
                "found in 20 in 100 and stage 4 in 2 (Moradi 2021). The genes matter most for the extensive stages 3 "
                "and 4, driven by the ovarian form (Rahmioglu 2023)."))
    st.append(P("A close relative, <b>adenomyosis</b>, is the same kind of tissue growing into the muscle wall of the "
                "womb (Chapron 2020). It is found in 1 in 100 women in the general population (Wang 2025, PMID "
                "41257733). It often occurs together with endometriosis, and some of the pregnancy risks first linked "
                "to endometriosis belong to the adenomyosis that comes with it (Vercellini 2023). Five of the 37 risk "
                "regions first found in 2026 are also linked to adenomyosis (Koller 2026)."))

    st += h3("What it feels like")
    st.append(P("Pain is the best known sign: painful periods, pain during or after sex, and pelvic pain outside "
                "periods. In 1,378 women with endometriosis from Spain and Latin America, answering a standard "
                "questionnaire, 97% had pelvic pain during their periods, severe in 79%; 86% had pain during sex, 85% "
                "back or leg pain and 81% fatigue (Flores-Caldera 2021). They were reached through patient "
                "associations, so they may be women with more symptoms than average."))
    st += fig(bars([("Pelvic pain during periods", 97.0, "97%", HER), ("Pain during sex", 86.4, "86%", HER),
                    ("Back or leg pain", 85.4, "85%", HER), ("Fatigue", 80.7, "81%", HER),
                    ("Severe period pain", 78.7, "79%", HER), ("Migraine", 24.1, "24%", GREY),
                    ("Irritable bowel syndrome", 21.1, "21%", GREY)], unit="%", vmax=100),
              "Symptoms and other conditions reported by 1,378 women with endometriosis, reached through patient "
              "associations in Spain and 11 Latin American countries (Flores-Caldera 2021).")
    st.append(P("In 4,083 women treated in Italy, chronic fatigue, pain during sex and bowel complaints were among the "
                "most common symptoms, and symptoms became more common from the ages of 25 to 29 up to 40 to 44 "
                "(Signorile 2022). Migraine is more common too: 35% of women with endometriosis against 17% of women "
                "without it, in a French study of women having surgery (Maitrot-Mantelet 2020)."))
    st.append(P("As described above, the pain does not follow the size of the lesions closely: nerves near the "
                "lesions and in the spinal cord become oversensitive (McKinnon 2015)."))
    st += h4("Daily life and work")
    st.append(P("In 1,418 women having a laparoscopy in 16 centres across ten countries, those found to have "
                "endometriosis had poorer physical quality of life than women with the same symptoms and no "
                "endometriosis, and lost on average 10.8 hours of work a week, mostly by working less effectively "
                "(Nnoaham 2011). A review of 27 studies from Europe and the United States found the pain lowers "
                "mental health, sexual life, work and everyday activities, in teenagers as well as older women "
                "(As-Sanie 2024). For society the condition costs about as much as type 2 diabetes, Crohn's disease "
                "or rheumatoid arthritis (Zondervan 2018)."))

    st += h3("How it is found")
    st.append(P("For a long time only an operation could show it: a surgeon looks inside the pelvis with a camera "
                "(laparoscopy) and a pathologist confirms the tissue (Zondervan 2018). Ovarian endometriomas and deep "
                "lesions can be seen on ultrasound and MRI (Zondervan 2018), and the 2022 ESHRE guideline no longer "
                "treats laparoscopy as the only reference test (Becker 2022). A Cochrane review found no imaging test "
                "accurate enough for the superficial form (Nisenblat 2016)."))
    st.append(P("For the deep form the scans do well. A review of 30 studies with 4,565 women compared each test "
                "with what surgery found: an ultrasound through the vagina found 76% of deep endometriosis and was "
                "clear in 94% of women without it; MRI found 82% and was clear in 87%; an examination by hand found "
                "71% and was clear in 69% (Zhang 2020)."))
    st += fig(paired([("Examination by hand", 71, 69), ("Ultrasound through the vagina", 76, 94),
                      ("Ultrasound through the rectum", 91, 80), ("MRI", 82, 87)]),
              "How well each test finds deep endometriosis, against what surgery found, in 30 studies with 4,565 "
              "women (Zhang 2020).")
    st += h4("Why it takes years")
    st.append(P("Diagnosis is often late. In the ten-country study the delay from first symptoms to a surgical "
                "diagnosis was 6.7 years, mostly in primary care, and longer where care was mainly state-funded: 8.3 "
                "against 5.5 years (Nnoaham 2011). In Austria and Germany the median was 10.4 years, and 74% of women "
                "had received at least one wrong diagnosis first (Hudelist 2012). A 2025 review of 17 studies found "
                "times between 0.3 and 12 years, depending on how the delay was counted and the country (De Corte "
                "2025)."))
    st += fig(ranges([("Ten countries, all centres", 6.7, None, HER),
                      ("Ten countries, mainly state-funded care", 8.3, None, HER),
                      ("Ten countries, other centres", 5.5, None, HER),
                      ("Austria and Germany", 10.4, None, HER),
                      ("Spain and Latin America", 6.6, None, HER),
                      ("Studies since 2018", None, (0.3, 12), HER)], 0, 14, " years"),
              "Years from first symptoms to diagnosis, in each study (Nnoaham 2011; Hudelist 2012; Flores-Caldera "
              "2021; De Corte 2025).")
    st.append(P("One reason is that painful periods are common anyway: a review of 336 studies in 70 countries found "
                "period pain in 71% of women (de Arruda 2026). Women and doctors alike treat the pain as normal, the "
                "symptoms vary and overlap with other conditions, and there was no test short of surgery: these were "
                "the barriers a review of 13 interview studies found (Davenport 2023). In Austria and Germany, being "
                "misdiagnosed and seeing period pain as normal made the delay longer (Hudelist 2012)."))
    return st + prevalence()


# --- chapter 2 charts -------------------------------------------------------------------------------------------------

def lanes(rows, width=CW, label_w=24 * mm):
    """Two or more chains of boxes, one per row, aligned on a common grid: [(label, colour, [(title, sub)])]."""
    from reportlab.graphics.shapes import Polygon
    n = max(len(steps) for _, _, steps in rows)
    gap, rh = 10, 50
    bw = (width - label_w - gap * (n - 1)) / n
    h = len(rows) * rh + 10
    d = Drawing(width, h)
    for r, (lab, col, steps) in enumerate(rows):
        y = h - 10 - (r + 1) * rh + 20
        for k, ln in enumerate(lab.split("\n")):
            _t(d, 0, y + 17 - k * 9, ln, 7.6, "start", col, "Semi")
        for i, (title, sub) in enumerate(steps):
            x = label_w + i * (bw + gap)
            d.add(Rect(x, y, bw, 26, fillColor=HER_PALE if col == HER else PALE, strokeColor=LINE, strokeWidth=0.6,
                       rx=4, ry=4))
            _t(d, x + bw / 2, y + 15, title, 7.4, "middle", INK, "Semi")
            _t(d, x + bw / 2, y + 6, sub, 6.2, "middle", MUTED)
            if i < len(steps) - 1:
                ax = x + bw + 1
                d.add(Line(ax, y + 13, ax + gap - 2, y + 13, strokeColor=col, strokeWidth=1))
                d.add(Polygon([ax + gap - 2, y + 13, ax + gap - 6, y + 15.5, ax + gap - 6, y + 10.5], fillColor=col,
                              strokeColor=None))
    _t(d, width, h - 6, "schematic", 6.4, "end", GREY)
    return d


def _arrow(d, x0, y0, x1, y1, col, w=1.0, dash=None):
    """A straight arrow from (x0, y0) to (x1, y1)."""
    from reportlab.graphics.shapes import Polygon
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    d.add(Line(x0, y0, x1 - ux * 4, y1 - uy * 4, strokeColor=col, strokeWidth=w, strokeDashArray=dash))
    d.add(Polygon([x1, y1, x1 - ux * 6 - uy * 3, y1 - uy * 6 + ux * 3, x1 - ux * 6 + uy * 3, y1 - uy * 6 - ux * 3],
                  fillColor=col, strokeColor=None))


def stromal_cell(width=CW):
    """One supporting (stromal) cell of a lesion: the oestrogen steps, the PGE2 loop and the receptors."""
    from reportlab.graphics.shapes import Ellipse
    h = 206
    d = Drawing(width, h)
    cx1 = width - 82                       # right edge of the cell
    d.add(Rect(4, 10, cx1 - 4, 176, fillColor=colors.HexColor("#f6f2ee"), strokeColor=HER, strokeWidth=1.2,
               rx=46, ry=46))
    _t(d, 18, 192, "A supporting (stromal) cell in a lesion", 7.6, "start", HER, "Semi")
    nx, ny = cx1 - 58, 98                  # nucleus
    d.add(Ellipse(nx, ny, 48, 46, fillColor=HER_PALE, strokeColor=HER, strokeWidth=0.7))
    _t(d, nx, ny + 28, "Nucleus", 7.4, "middle", INK, "Semi")
    _t(d, nx, ny + 8, "more oestrogen", 6.6, "middle", INK)
    _t(d, nx, ny - 1, "receptor beta", 6.6, "middle", INK)
    _t(d, nx, ny - 16, "less progesterone", 6.6, "middle", INK)
    _t(d, nx, ny - 25, "receptor", 6.6, "middle", INK)

    def box(x, y, t, sub=None, col=PALE, w=64):
        d.add(Rect(x, y, w, 24, fillColor=col, strokeColor=LINE, strokeWidth=0.6, rx=4, ry=4))
        _t(d, x + w / 2, y + (13 if sub else 9), t, 7.2, "middle", INK, "Semi")
        if sub:
            _t(d, x + w / 2, y + 4, sub, 5.8, "middle", MUTED)

    y1, y2 = 136, 40
    box(22, y1, "Cholesterol")
    box(124, y1, "Androgens")
    box(226, y1, "Oestradiol", "the main oestrogen", HER_PALE)
    _arrow(d, 88, y1 + 12, 122, y1 + 12, INK)
    _t(d, 105, y1 + 24, "StAR", 6.6, "middle", HER, "Semi")
    _t(d, 105, y1 + 16, "and more steps", 5.4, "middle", MUTED)
    _arrow(d, 190, y1 + 12, 224, y1 + 12, INK)
    _t(d, 207, y1 + 17, "aromatase", 6.6, "middle", HER, "Semi")
    _arrow(d, 292, y1 + 10, nx - 40, ny + 26, HER)
    box(226, y2, "COX-2", "the enzyme")
    box(110, y2, "Prostaglandin E2", "PGE2", HER_PALE, w=78)
    _arrow(d, 258, y1, 258, y2 + 26, HER)
    _t(d, 262, 96, "switches", 6.0, "start", MUTED)
    _t(d, 262, 88, "on", 6.0, "start", MUTED)
    _arrow(d, 224, y2 + 12, 190, y2 + 12, HER)
    _arrow(d, 132, y2 + 24, 105, y1 - 2, HER, dash=[2, 2])
    _arrow(d, 168, y2 + 24, 207, y1 - 2, HER, dash=[2, 2])
    _t(d, 150, 100, "switches on StAR", 6.0, "middle", MUTED)
    _t(d, 150, 92, "and aromatase", 6.0, "middle", MUTED)
    _arrow(d, 108, y2 + 12, 22, y2 + 12, HER)
    _t(d, 24, y2 + 30, "out of the cell:", 6.0, "start", MUTED)
    _t(d, 24, y2 + 22, "inflammation, pain", 6.0, "start", MUTED)
    # progesterone outside, weak docking
    _t(d, width - 2, ny + 34, "Progesterone", 7.4, "end", POP, "Semi")
    _t(d, width - 2, ny + 25, "from the ovary", 6.0, "end", MUTED)
    _arrow(d, width - 30, ny + 18, cx1 + 2, ny + 2, POP, dash=[2, 2])
    _t(d, width - 2, ny - 14, "few receptors:", 6.0, "end", MUTED)
    _t(d, width - 2, ny - 22, "a weak answer", 6.0, "end", MUTED)
    _t(d, width, 0, "schematic", 6.4, "end", GREY)
    return d


def pain_path(width=CW):
    """From the lesion to the brain: where the pain signal is turned up."""
    from reportlab.graphics.shapes import Ellipse
    h = 150
    d = Drawing(width, h)
    ya = 104
    xs = [44, 168, 300, 424]
    # lesion
    d.add(Ellipse(xs[0], ya, 30, 18, fillColor=HER_PALE, strokeColor=HER, strokeWidth=0.8))
    for dx, dy in ((-12, 3), (0, -5), (10, 6), (14, -4), (-4, 8)):
        d.add(Circle(xs[0] + dx, ya + dy, 2.4, fillColor=HER, strokeColor=None))
    # nerve fibre: a wavy line from lesion to cord
    pts = []
    for i in range(41):
        x = xs[0] + 30 + (xs[2] - 22 - xs[0] - 30) * i / 40
        pts += [x, ya + 3.5 * math.sin(i / 40 * math.pi * 8)]
    d.add(PolyLine(pts, strokeColor=colors.HexColor("#c9a227"), strokeWidth=1.4))
    for bx in (xs[0] + 26, xs[0] + 34):
        d.add(Line(bx, ya, bx - 8, ya + 10, strokeColor=colors.HexColor("#c9a227"), strokeWidth=1))
    _t(d, xs[1], ya + 12, "nerve fibre", 6.6, "middle", MUTED)
    # spinal cord: rounded column with a grey-matter mark
    d.add(Rect(xs[2] - 22, ya - 26, 44, 52, fillColor=PALE, strokeColor=POP, strokeWidth=0.8, rx=14, ry=14))
    d.add(Ellipse(xs[2], ya, 10, 14, fillColor=colors.HexColor("#d9dcea"), strokeColor=None))
    # up to the brain
    _arrow(d, xs[2] + 22, ya, xs[3] - 34, ya, POP)
    d.add(Ellipse(xs[3], ya, 32, 24, fillColor=PALE, strokeColor=POP, strokeWidth=0.8))
    for k in (-10, 0, 10):
        d.add(Line(xs[3] - 18, ya + k, xs[3] + 18, ya + k * 0.6, strokeColor=colors.HexColor("#c8cbe0"), strokeWidth=0.8))
    names = [("The lesion", "nerve fibres grow in;", "mast cells release", "histamine and FGF2"),
             ("The nerve", "oversensitive to pressure", "over the painful area", "(peripheral sensitisation)"),
             ("The spinal cord", "nerve cells in the dorsal", "horn answer more strongly", ""),
             ("The brain", "pain felt sooner,", "more so the longer it", "lasts (central sensitisation)")]
    for x, (t, a, b, c) in zip(xs, names):
        _t(d, x, 56, t, 7.6, "middle", INK, "Semi")
        for k, ln in enumerate((a, b, c)):
            _t(d, x, 45 - k * 8.5, ln, 6.3, "middle", MUTED)
    _t(d, width, h - 8, "schematic", 6.4, "end", GREY)
    return d


def cards(rows, width=CW, h=92, cols=None):
    """Boxes side by side, each a title and a few lines: [(title, text with \\n, colour)]."""
    n = cols or len(rows)
    gap = 8
    bw = (width - gap * (n - 1)) / n
    d = Drawing(width, h + 4)
    for i, (title, text, col) in enumerate(rows):
        x = i * (bw + gap)
        d.add(Rect(x, 2, bw, h, fillColor=PALE, strokeColor=LINE, strokeWidth=0.6, rx=5, ry=5))
        d.add(Rect(x, h - 1, bw, 3, fillColor=col, strokeColor=None))
        _t(d, x + 7, h - 15, title, 7.8, "start", INK, "Semi")
        for k, ln in enumerate(text.split("\n")):
            _t(d, x + 7, h - 29 - k * 9, ln, 6.6, "start", MUTED)
    return d


def loop(nodes, width=CW, col=HER):
    """A closed circle of steps, each feeding the next: [(title, sub)]."""
    from reportlab.graphics.shapes import Polygon
    n = len(nodes)
    h = 150
    d = Drawing(width, h)
    cx, cy, rx, ry = width / 2, h / 2 - 2, 150, 52
    pos = [(cx + rx * math.sin(2 * math.pi * i / n), cy + ry * math.cos(2 * math.pi * i / n)) for i in range(n)]
    bw, bh = 118, 30
    for i in range(n):
        (x0, y0), (x1, y1) = pos[i], pos[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        # trim each arrow to the box edges
        t0 = min(bw / 2 / abs(ux) if ux else 1e9, bh / 2 / abs(uy) if uy else 1e9) + 3
        ax, ay, bx, by = x0 + ux * t0, y0 + uy * t0, x1 - ux * t0, y1 - uy * t0
        d.add(Line(ax, ay, bx, by, strokeColor=col, strokeWidth=1.1))
        d.add(Polygon([bx, by, bx - ux * 6 - uy * 3, by - uy * 6 + ux * 3, bx - ux * 6 + uy * 3, by - uy * 6 - ux * 3],
                      fillColor=col, strokeColor=None))
    for (x, y), (title, sub) in zip(pos, nodes):
        d.add(Rect(x - bw / 2, y - bh / 2, bw, bh, fillColor=HER_PALE, strokeColor=col, strokeWidth=0.6, rx=4, ry=4))
        _t(d, x, y + 2, title, 7.6, "middle", INK, "Semi")
        _t(d, x, y - 8, sub, 6.3, "middle", MUTED)
    _t(d, width, h - 8, "schematic", 6.4, "end", GREY)
    return d


def updown(rows, width=CW):
    """Immune cells and what changes in them: [(cell, change, more?)]."""
    from reportlab.graphics.shapes import Polygon
    rh = 19
    h = len(rows) * rh + 8
    d = Drawing(width, h)
    for i, (cell, what, up) in enumerate(rows):
        y = h - (i + 1) * rh + 4
        d.add(Rect(0, y - 3, width, rh - 3, fillColor=PALE if i % 2 == 0 else colors.white, strokeColor=None))
        _t(d, 8, y + 3, cell, 7.8, "start", INK, "Semi")
        x = 54 * mm
        col = HER if up else POP
        if up:
            d.add(Polygon([x, y, x + 9, y, x + 4.5, y + 9], fillColor=col, strokeColor=None))
        else:
            d.add(Polygon([x, y + 9, x + 9, y + 9, x + 4.5, y], fillColor=col, strokeColor=None))
        _t(d, x + 16, y + 3, what, 7.4, "start", INK)
    return d


def stacked(rows, parts, width=CW, label_w=62 * mm):
    """100% bars split in parts: rows [(label, [values])], parts [(name, colour)]."""
    bh, gap = 13, 9
    h = len(rows) * (bh + gap) + 22
    d = Drawing(width, h)
    x0, x1 = label_w, width - 8
    for i, (lab, vals) in enumerate(rows):
        y = h - 4 - (i + 1) * (bh + gap) + gap
        _t(d, x0 - 6, y + 3.5, lab, 7.4, "end", INK)
        x = x0
        tot = sum(vals)
        for v, (name, col) in zip(vals, parts):
            w = (x1 - x0) * v / tot
            d.add(Rect(x, y, w, bh, fillColor=col, strokeColor=colors.white, strokeWidth=0.8))
            if w > 22:
                _t(d, x + w / 2, y + 3.5, f"{v:.0f}%", 7.0, "middle", colors.white, "Semi")
            x += w
    legend(d, x0, 2, [(n, c, "box") for n, c in parts], size=6.8)
    return d


def how_it_works():
    st = h3("How it starts and why it lasts")
    st.append(P("No single cause explains endometriosis. The reviews describe a chain: tissue from the womb reaches the "
                "pelvis, survives there because of how it responds to hormones and how the immune system treats it, "
                "and then causes inflammation, scarring and pain (Zondervan 2018). Each link in the chain has its own "
                "section below."))
    st += fig(flow([("Shed lining", "flows back through\nthe tubes"), ("Cells attach", "on the pelvis and\novaries"),
                    ("Oestrogen", "made inside the\nlesion itself"), ("Progesterone", "its brake is\nweakened"),
                    ("Inflammation", "immune cells, new\nblood vessels"), ("Nerves and pain", "nerve fibres grow,\npain is amplified")], col=HER),
              "The chain the reviews describe, from shed lining to pain (Bulun 2025; Kitawaki 2002; Zhang 2023; "
              "Riccio 2018; McKinnon 2015). A schematic, not a measurement.")

    st += h3("Where the cells come from")
    st.append(P("During a period most of the shed lining leaves the body, but some flows backwards through the "
                "fallopian tubes into the pelvis. This <b>retrograde menstruation</b> is regarded as an important origin "
                "of the lesions: the shed cells attach and survive (Zondervan 2018). It is not rare. When surgeons "
                "looked into the pelvis around the time of a period, they found blood in the fluid there in 90% of "
                "women whose tubes were open, in 90% of women with endometriosis and in eight of nine women taking the "
                "pill; with the tubes blocked, in only 15% (Halme 1984)."))
    st += fig(bars([("Tubes open", 90, "90%", HER), ("Women with endometriosis", 90, "90%", HER),
                    ("Women taking the pill", 8 / 9 * 100, "8 of 9", HER),
                    ("Tubes blocked", 15, "15%", POP)], unit="%", vmax=100),
              "Blood in the fluid of the pelvis around the time of a period, seen at surgery (Halme 1984). Backward "
              "flow needs open tubes, and it is common in women with and without endometriosis.")
    st += fig(dots100([("Backward flow during a period", 0.90, GREY), ("Endometriosis", 0.10, HER)]),
              "Nearly every woman has some backward flow of period blood into the pelvis (Halme 1984); about 10 in 100 "
              "develop endometriosis (Shafrir 2018). What decides which women do is the subject of the rest of this "
              "chapter.")
    st.append(P("So backward flow alone does not explain who develops it. A favourable hormone and metabolic "
                "environment, cells that change type, and an altered immune response in genetically susceptible women "
                "all play a part (Zondervan 2018). Where the flow is blocked lower down, the pattern fits: in 186 women "
                "with a malformed womb, endometriosis was no more common overall (20% against 19%), but it was more "
                "common when the malformation blocked the outflow of period blood (Uğur 1995)."))
    st += fig(bars([("Women with a malformed womb", 37 / 186 * 100, "37 of 186, 19.8%", GREY),
                    ("Women without", 619 / 3240 * 100, "619 of 3,240, 19.1%", POP)], unit="%", vmax=30),
              "Endometriosis in women with and without a malformed womb, at one fertility clinic (Uğur 1995). The "
              "malformations that blocked the outflow of period blood went with more endometriosis than those that did "
              "not; the study gives no separate shares for them.")
    st.append(P("Backward flow is not the only route the reviews describe. Cells lining the pelvis might turn into "
                "womb-like tissue themselves (coelomic metaplasia); stem cells from the womb's lining might seed the "
                "lesions; cells might travel through blood or lymph vessels (Mariadas 2025). One review finds "
                "that none of these routes explains every observation on its own (Koninckx 2019). The same group argues that a set of inherited and "
                "acquired genetic and epigenetic changes in a cell is what turns it into a lesion, whatever its route "
                "(Koninckx 2019)."))
    st += fig(cards([("Backward flow", "Shed lining flows through\nthe tubes and attaches\nin the pelvis.\nThe leading explanation.", HER),
                     ("Cells change type", "Cells lining the pelvis\nturn into womb-like\ntissue (coelomic\nmetaplasia).", GREY),
                     ("Stem cells", "Stem cells from the\nwomb's lining seed\nnew lesions.", GREY),
                     ("Blood and lymph", "Cells travel in blood\nor lymph vessels to\nthe pelvis and beyond.", GREY),
                     ("Genetic changes", "Inherited and acquired\nchanges in one cell\nmake it a lesion.", GREY)], h=66),
              "The explanations the reviews discuss; they are not mutually exclusive (Zondervan 2018; Mariadas 2025; "
              "Koninckx 2019).")
    st += h4("Inside a lesion")
    st += R.beside("endometriosis_lesion_cells.png", 92 * mm, [
        P("Under the microscope a lesion looks like the womb's lining: small glands and the tissue that supports them "
          "(Kitawaki 2002). Each part has its own role."),
        P("<b>Gland cells</b> line the glands; they carry the mutations described below (Anglesio 2017). "
          "<b>Supporting cells</b> around them make too much aromatase and oestrogen receptor beta and too little "
          "progesterone receptor (Bulun 2025). <b>Blood vessels</b> grow in to feed the lesion (Riccio 2018), and "
          "<b>nerve fibres</b> run through it (Tokushige 2009). <b>Macrophages</b> are the most numerous immune cells "
          "there (Tran 2009).")],
        "A lesion on the outside of the womb, enlarged: gland cells, supporting cells, blood vessels and nerves.")
    st += R.stock("endometriosis_ovary_micrograph.png", 70 * mm,
                  "Endometriosis in an ovary under the microscope, stained: the round glands and the dense supporting "
                  "tissue around them, the two parts that define it (Kitawaki 2002).")
    st += h4("The lesions carry their own mutations")
    st.append(P("DNA from the lesions shows that they come from the womb's own lining (Bulun 2025). When deep lesions "
                "from 24 women were sequenced, 19 (79%) carried mutations that had arisen in the tissue itself, not "
                "inherited ones; in 5 they were in genes known from cancer, such as KRAS, ARID1A and PIK3CA, even "
                "though deep endometriosis almost never turns into cancer. The mutations sat in the gland cells, not "
                "in the supporting cells (Anglesio 2017)."))
    st.append(P("The normal lining of the womb carries such mutations too: each of 109 single glands from the womb had "
                "its own set. In ovarian lesions the same mutations made up a much larger share of the cells, which "
                "suggests that cells already carrying them flowed backwards and had an advantage once outside the womb "
                "(Suda 2018). The supporting cells around them are mostly free of mutations but have their genes "
                "switched differently, as the next section describes (Bulun 2025)."))
    st += fig(flow([("Womb lining", "each gland carries\nits own mutations"), ("A period", "cells are shed, some\nflow backwards"),
                    ("Outside the womb", "cells with some mutations\nhave an advantage"),
                    ("A lesion", "the mutated cells make\nup more of it")], col=HER),
              "How mutations already present in the womb's lining could end up dominating a lesion, as one study "
              "reads its sequencing (Suda 2018). A schematic, not a measurement.")
    st += fig(bars([("Deep lesions with acquired mutations", 79, "19 of 24 women", HER),
                    ("Deep lesions with a known cancer-gene mutation", 21, "5 of 24 women", HER),
                    ("Lesions with a cancer-gene mutation, all methods", 10 / 39 * 100, "10 of 39 lesions", HER)],
                   unit="%", vmax=100),
              "Mutations that arose in the lesion tissue itself, in deep endometriosis: 24 women by sequencing all "
              "genes, 39 lesions by all methods together. These are changes in the tissue, not the inherited variants "
              + X("of chapter 2", "of Your DNA, at the end of this chapter") + " (Anglesio 2017).")

    st += h3("Oestrogen feeds it, progesterone loses its grip")
    st.append(P("Endometriosis mostly appears in the reproductive years and shrinks after the menopause or removal of "
                "the ovaries: it depends on oestrogen. The lesions carry oestrogen receptors and aromatase, the enzyme "
                "that turns androgens into oestrogen, so they make some of their own (Kitawaki 2002). In paired samples "
                "from 35 women, aromatase was found in the lesions of 32, and was higher in the lesion than in the "
                "same woman's womb lining in 25. It was also present in the womb lining of women with endometriosis "
                "far more often than in women without it, while the enzyme that inactivates oestrogen was unchanged "
                "(Hudelist 2007)."))
    st += fig(bars([("Lesions with aromatase", 32 / 35 * 100, "32 of 35", HER),
                    ("Lesion higher than own womb lining", 25 / 35 * 100, "25 of 35", HER),
                    ("Womb lining, women without endometriosis", 8 / 33 * 100, "8 of 33", POP)], unit="%", vmax=100),
              "Aromatase, the enzyme that makes oestrogen, in endometriosis lesions and in the womb lining of women "
              "without endometriosis (Hudelist 2007).")
    st.append(P("Their supporting cells make too much aromatase and oestrogen receptor beta and too little "
                "progesterone receptor (Bulun 2025). Oestrogen and prostaglandin E2, an inflammatory signal, feed each "
                "other: prostaglandin E2 is the strongest known stimulus of aromatase, and the enzyme that makes "
                "prostaglandin E2, COX-2, is itself switched on by oestrogen, by inflammation and by prostaglandin E2, "
                "a loop that keeps both high (Attar 2006). High COX-2 goes with more cell growth, less cell death, "
                "invasion, new blood vessels and pain (Lai 2019)."))
    st += fig(stromal_cell(),
              "Inside one supporting cell of a lesion: StAR and aromatase make oestradiol, oestradiol switches on "
              "COX-2, its prostaglandin E2 switches StAR and aromatase on again, and the nucleus carries more "
              "oestrogen receptor and less progesterone receptor (Attar 2006; Bulun 2025; Lai 2019). A schematic, "
              "not a measurement.")
    st.append(P("Progesterone normally calms the lining in the second half of the cycle; in endometriosis the tissue "
                "responds poorly to it, called progesterone resistance, through faulty receptor signalling, chronic "
                "inflammation, changed gene activity and environmental toxins (Zhang 2023)."))
    st += fig(cards([("Receptor signalling", "The progesterone\nreceptor signals\npoorly.", HER),
                     ("Inflammation", "Chronic inflammation\ndulls the response.", HER),
                     ("Gene activity", "Genes that answer\nprogesterone are\nswitched differently.", HER),
                     ("Epigenetic marks", "Chemical marks on the\nDNA change how genes\nare read.", HER),
                     ("Toxins", "Environmental\ntoxins add to it.", GREY)], h=66),
              "The causes of progesterone resistance one review lists (Zhang 2023).")

    st += h3("The immune system lets it stay")
    st.append(P("Shed cells in the pelvis should be cleared by immune cells. In endometriosis they escape, and almost "
                "every kind of immune cell works differently (Riccio 2018). Macrophages, the scavenger cells, are the "
                "most numerous immune cells in the lesions; they were denser both in the lesions and in the healthy-"
                "looking lining of the pelvis of women with endometriosis than in women without it, and more nerve "
                "fibres were found where they gathered (Tran 2009)."))
    st += fig(updown([("Macrophages", "more of them, more active; feed growth, new vessels and nerves", True),
                      ("Natural killer cells", "kill less: shed cells are not cleared", False),
                      ("T cells", "react less", False),
                      ("B cells", "make more antibodies", True),
                      ("Inflammatory signals", "more cytokines, growth factors and new blood vessels", True)]),
              "How the immune cells in the pelvis differ in women with endometriosis (Riccio 2018; Tran 2009).")
    st.append(P("Signals that normally calm inflammation, such as interleukin-10 and TGF-beta, are also raised, and in "
                "the lesions they help the tissue survive, grow and hide from the immune system (Zhou 2019). This "
                "altered immune response is one reason the condition is linked to immune diseases elsewhere in the "
                "body (see Health across life, below)."))

    st += h3("Nerves and pain")
    st.append(P("The pain does not follow the size of the lesions closely. Nerve fibres grow close to the lesions, "
                "inflammation makes them more sensitive, and women with endometriosis pain develop a nervous system "
                "that amplifies pain, called central sensitisation (McKinnon 2015). The nerve fibres in peritoneal "
                "lesions are as dense in every phase of the cycle, which fits pain that is not limited to periods "
                "(Wang 2011). In women taking progestogens or the combined pill, lesions had fewer nerve fibres: 10.6 "
                "against 16.3 per square millimetre (Tokushige 2009)."))
    st += fig(bars([("Lesions, no hormone treatment", 16.3, "16.3 per mm²", HER),
                    ("Lesions, progestogen or combined pill", 10.6, "10.6 per mm²", POP)], vmax=20),
              "Nerve fibres per square millimetre in peritoneal lesions (Tokushige 2009).")
    st.append(P("Nerve growth factor, a signal that makes nerves grow, was higher in deep lesions of women with pain "
                "during sex than in women without it, and it switched on COX-2 and prostaglandin E2 in lesion cells "
                "(Peng 2018). Mast cells, immune cells that oestrogen activates, release signals that sensitise nerves "
                "in the lesions and in the spinal cord (Wang 2025, PMID 41079937)."))
    st += fig(flow([("Oestrogen", "grows the lesion,\nactivates mast cells"), ("Mast cells", "release histamine\nand FGF2"),
                    ("Nerve fibres", "in the lesion become\nmore sensitive"),
                    ("Spinal cord", "nerve cells answer\nmore strongly"),
                    ("More pain", "nerves and mast cells\nkeep each other going")], col=HER),
              "How oestrogen and mast cells amplify pain, as one review describes it, a loop between mast cells and "
              "nerve fibres (Wang 2025, PMID 41079937). A schematic, not a measurement.")
    st.append(P("Measured pain thresholds tell the same story. Women with persistent pelvic pain felt heat, cold and "
                "pressure as painful sooner than women without pain, whether or not endometriosis was found, and the "
                "longer the pain had lasted, the lower the thresholds (Grundström 2019). In another study every woman "
                "with endometriosis was oversensitive to pressure over the painful area; the pattern pointed more to "
                "sensitised nerves at the site than in the brain and spinal cord (Dückelmann 2025)."))
    st += fig(pain_path(),
              "Where the pain signal is turned up, from the lesion to the brain (Tokushige 2009; Wang 2025, PMID "
              "41079937; Dückelmann 2025; Grundström 2019; McKinnon 2015). A schematic, not a measurement.")

    st += h3("Ovulation matters")
    st.append(P("The lesions are built up by repeated episodes of retrograde flow after ovulatory cycles, and the "
                "oestrogen-rich fluid released at ovulation may feed them (Bulun 2025). This fits the risk factors under "
                "Outside the genes, below: short cycles go with more risk, pregnancies and breastfeeding with less (Missmer 2004)."))
    st += fig(flow([("Ovulation", "fluid rich in oestrogen\nreaches the pelvis"),
                    ("The period after it", "sheds cells from deep\nin the lining"),
                    ("Backward flow", "through the tubes"),
                    ("Implants", "on the ovary and the\nlining of the pelvis"),
                    ("Cycle after cycle", "repeated episodes\nbuild the lesions")], col=HER),
              "Why ovulation matters, as one review describes it: the period after an ovulation sheds cells from "
              "deep in the lining, the cells that carry the mutations, and the fluid released at ovulation may feed "
              "the implants (Bulun 2025). A schematic, not a measurement.")

    st += h3("Does it get worse with time?")
    st.append(P("Not always. In women whose endometriosis was left untreated and who were looked at again by surgery "
                "after about a year, it had grown in some, stayed the same in some and shrunk in others: 29%, 42% and "
                "29% in one trial (Sutton 1997); 64%, 9% and 27% in a smaller study of 11 women (Mahmood 1990)."))
    st += fig(stacked([("Trial, 24 women", [29, 42, 29]), ("Study, 11 women", [64, 9, 27])],
                      [("Worse", HER), ("Unchanged", GREY), ("Better", POP)]),
              "What happened to untreated endometriosis, seen again at a second operation after about a year (Sutton "
              "1997; Mahmood 1990). Small groups: the shares are rough.")
    st.append(P("One group describes the lesions as wounds that are injured and repaired again with every cycle; each "
                "round lays down more scar tissue, and the stiffer, more scarred the lesion, the more severe the "
                "symptoms tend to be (Guo 2026, PMID 41864757). As the scarring grows, the lesions respond less to "
                "oestrogen and prostaglandin signals (Guo 2026, PMID 43108365)."))
    st += fig(loop([("Bleeding", "in the lesion, each cycle"), ("Injury", "the tissue is damaged"),
                    ("Repair", "healing lays down fibres"), ("Scar tissue", "the lesion grows stiffer")]),
              "Repeated injury and repair: each cycle adds scar tissue to the lesion (Guo 2026, PMID 41864757; Guo "
              "2026, PMID 43108365).")
    return st


def ch_genes(p, me):
    st = part("How much is in the genes", "Twins, families and the genome-wide studies: what is known about "
                 "inherited risk.")
    st.append(P("Endometriosis runs in families. In 3,096 Australian twins, identical twins resembled each other more "
                "than non-identical twins; the study attributed 51% of the differences in the underlying risk to genes "
                "(Treloar 1999). In 28,370 Swedish twins the figure was 47%, the rest coming from each woman's own "
                "environment, not the family's shared one (Saha 2015)."))
    rows = [("Cousins (Iceland)", 1.56, "1.56×  (Stefansson 2002)", POP),
            ("Daughters of an affected mother (Denmark)", 2.12, "2.12×  (Dalsgaard 2013)", HER),
            ("Sisters (Iceland)", 5.20, "5.2×  (Stefansson 2002)", HER),
            ("Mothers and sisters (Norway)", 7.2, "7.2×  (Moen 1993)", HER)]
    st += fig(bars(rows, unit="×", vmax=8),
              "How much more often relatives of a woman with endometriosis have it themselves, against relatives of "
              "women without it (Stefansson 2002; Dalsgaard 2013; Moen 1993).")
    st.append(P("In Norway, the mothers and sisters of women with endometriosis had it 7.2 times as often as those of "
                "women without, and women with an affected relative more often had a severe form, 26% against 12% (Moen "
                "1993). Iceland's genealogy found the risk raised 5.2 times in sisters and 1.56 times in cousins, passed "
                "through both the mother's and the father's side (Stefansson 2002). In Denmark, daughters of women with "
                "endometriosis were diagnosed 2.12 times as often over 33 years, with the same chance of children as "
                "other daughters (Dalsgaard 2013)."))
    st += h3("The genome-wide studies")
    st.append(P("Genome-wide association studies compare the DNA of many women with and without the condition, "
                "position by position, and keep the variants that differ far beyond chance. Each finding is a small "
                "nudge, a few percent on the odds, and most sit between genes, where they change how much of a gene is "
                "made rather than the gene itself (Holdsworth-Carson 2016)."))
    rows = [("Sapkota 2017 · 17,045 cases", 19, "19 independent variants", GREY),
            ("Rahmioglu 2023 · 60,674 cases", 42, "42 regions, 49 signals", HER),
            ("Koller 2026 · 105,869 cases", 80, "80 regions, 37 of them new", POP)]
    st += fig(bars(rows, vmax=90), "Risk regions found as the studies grew (Sapkota 2017; Rahmioglu 2023; Koller 2026).")
    st.append(P("In 2017, 17,045 cases gave 19 independent variants, together explaining up to 5.19% of the "
                "differences; its five new regions lie near genes of the sex-hormone pathways: FN1, CCDC170, ESR1, SYNE1 and "
                "FSHB (Sapkota 2017). "
                "In 2023, 60,674 cases gave 42 regions with 49 signals, explaining up to 5.01%; the effects were largest "
                "for stages 3 and 4, driven by the ovarian form. Several of the genes they regulate in the womb's lining "
                "and in blood are known for pain perception and its upkeep: SRP14/BMF, GDAP1, MLLT10, BSN and NGF "
                "(Rahmioglu 2023). In 2026, about 1.4 million women with 105,869 cases gave 80 regions, 37 of them new, "
                "pointing to cell differentiation, immune and hormone regulation, tissue remodelling and inflammation "
                "(Koller 2026). Replicated regions near ESR1 (the oestrogen receptor), GREB1, HOXA10 and WNT4 tie the "
                "risk to oestrogen and other steroid pathways, some of which may act early in life (Saunders 2022)."))
    st += h3("Shared with pain, joints and immunity")
    st.append(P("The genes behind endometriosis overlap with those of 11 pain conditions, among them migraine, back pain "
                "and pain in many places of the body, and with asthma and osteoarthritis (Rahmioglu 2023). In UK Biobank, "
                "the genetic correlation was 0.28 with osteoarthritis, 0.27 with rheumatoid arthritis and 0.09 with "
                "multiple sclerosis, with shared regions at BMPR2, BSN and MLLT10 (osteoarthritis) and XKR6 (rheumatoid "
                "arthritis) (Shigesi 2025). Genetic links also run to depression, fibroids, and endometrial and ovarian "
                "cancer (Saunders 2022). In the 2026 study, a higher genetic risk went with more abdominal pain, anxiety, "
                "migraine and nausea among women with endometriosis (Koller 2026)."))
    rows = [("Osteoarthritis", 0.28, "0.28", HER), ("Rheumatoid arthritis", 0.27, "0.27", HER),
            ("Multiple sclerosis", 0.09, "0.09", HER)]
    st += fig(bars(rows, vmax=0.35), "Genetic correlation of endometriosis with three immune and joint conditions, 0 for "
              "none and 1 for the same genes (Shigesi 2025).")
    st += h3("What a genetic score can and cannot say")
    st.append(P("A polygenic score adds up a woman's risk variants. In Danish women, each standard deviation of a score "
                "built from 14 variants raised the odds of surgically confirmed endometriosis 1.57 times, and 1.28 "
                "times in UK Biobank; the score did not predict adenomyosis (Kloeve-Mogensen 2021). Among women who "
                "have endometriosis, a score did not tell its spread or form with useful accuracy (Svensson 2022). The "
                "variants found so far explain about 5 in 100 of the differences between women (Rahmioglu 2023), "
                "against about 50 in 100 for all genes together (Treloar 1999; Saha 2015): most of the inherited part "
                "is still unmapped."))
    return st


def ch_yours(p, me):
    lead, stage, pgs = me["lead"], me["stage"], p.score["endometriosis"]
    loci = me["loci"]
    lede = (f"Where your genes place you, read three ways, the {lead['used']} risk regions one by one, and what "
            "passes to a daughter.")
    st = part("Your DNA", lede) if INSIDE else chapter(2, "Your DNA", lede)
    st.append(P(f"Your DNA can be read in three ways. The first counts your copies at the risk variants of the largest "
                f"study with odds ratios: of its {you(lead['n'])} lead variants in the GWAS Catalog, your file can be "
                f"read at {you(lead['used'])} (Rahmioglu 2023). The second is the app's genome-wide score from the PGS "
                f"Catalog, which weighs {you(format(pgs['variants'], ','))} "
                f"variants, {you(format(pgs['used'], ','))} of them in your file (Privé 2022). "
                f"A third reading takes only the {you(stage['used'])} variants the 2023 study found for stages 3 and 4."))
    nv = f"{pgs['variants']:,}"
    st += fig(strip([("Risk variants", f"{you(lead['used'])} lead variants, Rahmioglu 2023", lead["z"]),
                     ("Genome-wide score", f"PGS002077, {you(nv)} variants", pgs["z"]),
                     ("Stages 3 and 4", f"{you(stage['used'])} lead variants, Rahmioglu 2023", stage["z"])]),
              "Your place among European women on each reading. The share is that of women on your side of the "
              "average, from your exact percentile.")
    a, b = chance(K_REPRO, lead["h"], lead["z"]), chance(K_REPRO, pgs["r2"], pgs["z"])
    st.append(P(f"In numbers: of 100 women of reproductive age, about {K_REPRO * 100:.0f} have endometriosis (Shafrir "
                f"2018). Among 100 women with your risk variants the model gives {you(f'{a * 100:.1f}')}, and with your "
                f"genome-wide score {you(f'{b * 100:.1f}')}. The risk variants explain {you(format(lead['h'] * 100, '.1f'))}% "
                f"of the differences in risk, the genome-wide score {you(format(pgs['r2'] * 100, '.1f'))}%, so "
                f"neither moves the figure far from {K_REPRO * 100:.0f}."))
    st += fig(dots100([("Women of reproductive age", K_REPRO, POP), ("With your risk variants", a, HER, True),
                       ("With your genome-wide score", b, HER, True)]),
              "Of 100 women: the share with endometriosis, on average (Shafrir 2018) and with your DNA readings. "
              "The model is the technical section's.")
    agree = "point the same way" if (lead["z"] > 0) == (pgs["z"] > 0) else "point in opposite directions"
    st.append(P(f"The two readings {agree}. They come from different studies and weigh different variants: the risk "
                "variants are few, large and confirmed, the genome-wide score is many small effects fitted in one "
                "biobank. Where they differ, the risk variants rest on the larger number of cases."))
    st += h2("Your risk regions, one by one")
    rows = sorted(lead["rows"], key=lambda r: -abs(r["pull"]))
    up = [r for r in rows if r["pull"] > 0]
    dn = [r for r in rows if r["pull"] < 0]
    st.append(P(f"At each region you carry none, one or two copies of the risk allele. Against the European average, "
                f"{len(up)} of your {len(rows)} readable regions raise your odds and {len(dn)} lower them. The chart "
                "shows the 16 that move them most."))
    st += fig(pulls(rows[:16]), "The variants that move your odds most, against a European woman with the average "
              "number of copies (Rahmioglu 2023). The dot's colour is the pathway the studies name.")
    st.append(group_key())
    st.append(Spacer(1, 6))
    ctx = (CS.mygene_info(sorted({r["label"] for r in rows})), {r["gene"]: r for r in p.L("fd_genes")}, R.theme_calls(p.id))
    st += h3("The regions that move you most")
    st.append(P("Each region is named by the gene the study names or the nearest gene. The variant often acts on a gene "
                "further away, by changing how much of it is made, and a gene's general role (from NCBI Gene or "
                "UniProt) is not its role in endometriosis (Holdsworth-Carson 2016).", "note"))
    for r in rows[:6]:
        st.append(gene_note(r, ctx, loci))
    st += h2("Every region")
    st.append(P("All the risk regions your file can be read at, ordered by how much each moves your odds. "
                "\"Shared by\" is the share of European women with your genotype; \"Koller\" says whether the 2026 study "
                "found the region again."))
    head = ["Gene", "Variant", "Risk allele", "You", "Shared by", "Odds ratio", "Moves your odds", "Pathway", "Koller"]
    body = []
    for r in rows:
        g = next((x[1] for x in GROUPS if x[0] == r["group"]), "")
        odds = (math.exp(r["pull"]) - 1) * 100
        body.append([r["label"], r["rsid"], r["fwd"], f"{r['genotype']} ({r['copies']})",
                     share_words(r["share"]).replace(" of Europeans", ""), f"{r['or']:.2f}",
                     f"{'+' if odds >= 0 else '−'}{abs(odds):.1f}%", g, "yes" if in_koller(r, loci) else "no"])
    st += tbl([head] + body, widths=[19 * mm, 19 * mm, 13 * mm, 14 * mm, 15 * mm, 14 * mm, 18 * mm, 40 * mm, 12 * mm], size=7)
    miss = [v for v in me["data"]["studies"]["rahmioglu"]["leads"] if v["rsid"] not in {r["rsid"] for r in rows}]
    if miss:
        st.append(P(f"Not read: {', '.join(gene_label(v) + ' (' + v['rsid'] + ')' for v in miss)}. These are either "
                    "absent from your file and its imputation, or variants whose strand cannot be settled (an A/T or C/G "
                    "pair without a frequency in the study). They count as average.", "note"))
    st += h2("The variants of the extensive stages")
    ors = [v["or"] for v in me["data"]["studies"]["stage34"]["leads"] if v.get("or")]
    st.append(P(f"For stages 3 and 4 alone, the 2023 study found {you(stage['n'])} lead variants, with odds ratios of "
                f"{you(f'{min(ors):.2f}')} to {you(f'{max(ors):.2f}')} per copy in the GWAS Catalog (Rahmioglu 2023). "
                f"Your reading on these: {band(stage['z'])}."))
    body = []
    for r in sorted(stage["rows"], key=lambda r: -abs(r["pull"])):
        odds = (math.exp(r["pull"]) - 1) * 100
        body.append([r["label"], r["rsid"], r["fwd"], f"{r['genotype']} ({r['copies']})",
                     share_words(r["share"]).replace(" of Europeans", ""), f"{r['or']:.2f}",
                     f"{'+' if odds >= 0 else '−'}{abs(odds):.1f}%"])
    st += tbl([["Gene", "Variant", "Risk allele", "You", "Shared by", "Odds ratio", "Moves your odds"]] + body,
              widths=[26 * mm, 24 * mm, 18 * mm, 20 * mm, 22 * mm, 20 * mm, 24 * mm], size=7.4)
    hg = {k: [r for r in rows if r["group"] == k] for k, _, _, _ in GROUPS}
    lines = [f"<b>Risk variants</b>: {band(lead['z'])}; about {you(f'{a * 100:.1f}')} in 100 against "
             f"{K_REPRO * 100:.0f}.",
             f"<b>Genome-wide score</b>: {pgs['band']}; about {you(f'{b * 100:.1f}')} in 100.",
             f"<b>Stages 3 and 4</b>: {band(stage['z'])}; these are the forms tied to the ovaries and to placenta "
             "praevia (" + X("chapter 1, Fertility and pregnancy", "Fertility and pregnancy, above") + ")."]
    for k, name, src, _ in GROUPS:
        if hg[k]:
            s = sum(r["pull"] for r in hg[k])
            lines.append(f"<b>{name}</b> ({src}): {you(len(hg[k]))} region{'s' if len(hg[k]) > 1 else ''}, together "
                         f"{'raising' if s > 0 else 'lowering'} your odds by {you(f'{abs(math.exp(s) - 1) * 100:.1f}')}%.")
    lines.append(X("Your reproductive report gives your egg-reserve and menopause estimates; this report does not "
                   "change them.", "Your egg-reserve and menopause estimates are in chapter 5; this chapter does not "
                   "change them."))
    st += yours("In your DNA", lines)
    return st


def ch_children(p, me):
    st = part("Fertility and pregnancy", "What the cohorts show about conceiving, the egg reserve, IVF and the "
                 "course of a pregnancy in women with endometriosis.")
    st.append(P("Endometriosis is found in about a third of women examined for infertility (Moradi 2021; Wang 2025, PMID 41257733). "
                "Following 58,427 nurses over 16 years, women with endometriosis confirmed by surgery became infertile "
                "(trying for over a year without a pregnancy) about twice as often, but only under 35: the risk was "
                "1.77 times under 35 and not clearly raised at 35 to 39. By 40, 83% of the women with endometriosis "
                "had children (Prescott 2016)."))
    st += h3("The egg reserve")
    st.append(P("An endometrioma sits inside the ovary. Removing it lowers the egg reserve: the blood level of "
                "anti-Müllerian hormone (AMH), the usual measure of the reserve, fell by 1.13 ng/ml on average after the "
                "operation (Raffi 2012). The fall was larger with cysts on both ovaries and cysts over 7 cm, and had not "
                "recovered a year later (Moreno-Sepulveda 2022). Over a lifetime, endometriosis confirmed by surgery went "
                "with a 28% higher risk of natural menopause before 45, after allowing for other reproductive factors "
                "(Thombre Kulkarni 2022, PMID 35061039)."))
    st += h3("IVF")
    st.append(P("In 70 studies of IVF and ICSI, women with endometriosis had fewer eggs collected and a lower "
                "implantation rate, but the other main outcomes, live birth included, were similar to those of women "
                "without it (Qu 2022)."))
    st += h3("Pregnancy")
    rows = [("Placenta praevia", 3.03, "3.03", HER), ("Miscarriage", 1.75, "1.75", HER), ("Preterm birth", 1.63, "1.63", HER),
            ("Caesarean delivery", 1.57, "1.57", HER), ("Small for gestational age", 1.27, "1.27", HER),
            ("Pre-eclampsia, gestational hypertension", 1.0, "no difference", GREY)]
    st += fig(bars(rows, unit="×", vmax=3.5), "Odds of each outcome in women with endometriosis against women without, "
              "24 studies with 1,924,114 women (Zullo 2017).")
    st.append(P("Across 24 studies with almost two million women, those with endometriosis had more preterm births, "
                "miscarriages, a low-lying placenta (placenta praevia), smaller babies and caesarean deliveries, and no "
                "more pre-eclampsia (Zullo 2017). The form matters: superficial and ovarian endometriosis did not raise "
                "the major complications much, while severe endometriosis raised the risk of placenta praevia several "
                "times, and some of the excess may belong to the adenomyosis that often comes with it (Vercellini 2023). "
                "Pregnancy was long thought to calm the condition; the lesions do change in pregnancy, and rare acute "
                "events such as bleeding into the abdomen have been described (Maggiore 2016, PMID 26450609)."))
    return st


def ch_body(p, me):
    st = part("Health across life", "The other conditions that come more often with endometriosis, from the large "
                 "cohorts.")
    rows = [("Clear-cell ovarian cancer", 3.05, "3.05×  (Pearce 2012)", HER),
            ("Anxiety", 2.82, "2.82×  (Li 2025)", HER), ("Depression", 2.93, "2.93×  (Li 2025)", HER),
            ("Low-grade serous ovarian cancer", 2.11, "2.11×  (Pearce 2012)", HER),
            ("Endometrioid ovarian cancer", 2.04, "2.04×  (Pearce 2012)", HER),
            ("Coronary heart disease", 1.62, "1.62×  (Mu 2016)", HER),
            ("Stroke", 1.34, "1.34×  (Farland 2022)", HER),
            ("Ovarian cancer, all types", 1.27, "1.27×  (Kim 2014)", HER),
            ("High-grade serous, mucinous ovarian cancer", 1.0, "no difference  (Pearce 2012)", GREY)]
    st += fig(bars(rows, unit="×", vmax=3.6, label_w=62 * mm), "How much more often each condition occurs in women with "
              "endometriosis than in women without (Pearce 2012; Li 2025; Mu 2016; Farland 2022; Kim 2014).")
    st += h3("Ovarian cancer")
    st.append(P("Ovarian cancer is rare, so a doubled risk stays small in absolute terms. In 13 pooled studies, women "
                "with endometriosis had three specific types more often: clear-cell (odds ratio 3.05), low-grade serous "
                "(2.11) and endometrioid (2.04); the commonest type, high-grade serous, and the mucinous and borderline "
                "tumours were not raised (Pearce 2012). Across 35 studies the risk of ovarian cancer overall was 1.27 "
                "times, and the cancers found with endometriosis were more often at an early stage (Kim 2014)."))
    st += h3("Heart and blood vessels")
    st.append(P("Following 116,430 nurses for 20 years, endometriosis confirmed by surgery went with 1.62 times the "
                "risk of coronary heart disease, highest at 40 or younger (3.08 times); 42% of the link came from the "
                "removal of the womb or ovaries, and earlier surgery, after the diagnosis (Mu 2016). In the same cohort "
                "the risk of stroke was 1.34 times, again largely through hysterectomy and hormone therapy (Farland 2022)."))
    st += h3("Immune and joint conditions")
    st.append(P("In UK Biobank, women with endometriosis had a 30% to 80% higher risk of rheumatoid arthritis, multiple "
                "sclerosis, coeliac disease, osteoarthritis and psoriasis; for rheumatoid arthritis, the genetic "
                "analysis points to endometriosis as a cause (odds ratio 1.16) (Shigesi 2025). An earlier review of "
                "population studies found the same direction (Shigesi 2019)."))
    st += h3("Mood")
    st.append(P("In 9 studies, anxiety was 2.82 times and depression 2.93 times as common in women with endometriosis "
                "(Li 2025). Some of this overlap is in the genes: depression and migraine share genetic risk with "
                "endometriosis (Saunders 2022; Rahmioglu 2023)."))
    return st


def ch_outside(p, me):
    st = part("Outside the genes", "The risk factors the cohorts found, beside the genes.")
    st.append(P("Half of the differences between women lie outside the genes (Saha 2015). The factors with the most "
                "consistent evidence are an early first period, short cycles and a lean body, which go with more risk, "
                "and more pregnancies, which go with less (Shafrir 2018). They fit the picture of how it works, above: more "
                "cycles, more retrograde flow, more oestrogen (Cramer 2002)."))
    rows = [["Factor", "Compared", "Risk", "Study"],
            ["First period before 10", "against at 12", "1.3×", "Missmer 2004"],
            ["Cycles under 26 days in late adolescence", "against 26 to 31 days", "1.3×", "Missmer 2004"],
            ["More than 3 children", "against 2", "0.5×", "Missmer 2004"],
            ["Breastfeeding over 23 months in total", "against never, within 5 years of a birth", "0.2×", "Missmer 2004"],
            ["Body mass index, each 5 kg/m² higher", "per step", "0.67×", "Liu 2017"]]
    st += tbl(rows, widths=[58 * mm, 56 * mm, 18 * mm, 38 * mm], size=7.8)
    st.append(P("These come from 116,678 nurses followed for 10 years (Missmer 2004) and 11 studies of body size (Liu "
                "2017). Some may be partly results of the condition rather than causes: having no children can be a "
                "consequence of endometriosis as well as a cause (Cramer 2002), and studies have to allow for who gets "
                "diagnosed and for cause and effect running backwards (Shafrir 2018). This report reads none of them for you; it uses your DNA only."))
    return st


def ch_offspring(p, me):
    st = h2("Children")
    st.append(P("Each child receives one of your two copies at every position, at random, and one of the other "
                "parent's. A daughter's genetic risk is therefore centred halfway between her parents', with a spread "
                "from the random draw. In the Danish registry, daughters of women with endometriosis were diagnosed "
                "2.12 times as often as other daughters, and had children, miscarriages and ectopic pregnancies as "
                "often (Dalsgaard 2013). A study of 232,476 births found more neurological diagnoses in the children of "
                "mothers with endometriosis (hazard ratio 1.34), from only 224 exposed births (Zadka 2026)."))
    d = me.get("daughter")
    if d:
        lead = me["lead"]
        rows = [("You", lead["z"], None, HER), (f"The other parent ({d['partner']})", d["pz"], None, POP),
                ("A daughter", d["z"], math.sqrt(d["s2"]), HER)]
        st += fig(family(mine=rows), f"Your risk-variant reading, the other parent's on the same {d['used']} variants, "
                  "and a daughter's: the dot her expected place, the pale band the range two in three daughters fall "
                  "in.")
        cd = chance(K_REPRO, lead["h"], d["z"], d["s2"])
        st += [KeepTogether(yours("For a daughter", [
            f"Expected place: {band(d['z'])}; two in three daughters between "
            f"{band(d['z'] - math.sqrt(d['s2'])).split(' · ')[0]} and {band(d['z'] + math.sqrt(d['s2'])).split(' · ')[0]} "
            "on the same scale.",
            f"About {you(format(cd * 100, '.1f'))} in 100 daughters with this pair of parents would have endometriosis, by the model, "
            f"against {K_REPRO * 100:.0f} in 100 women (Shafrir 2018).",
            "A son receives the same mix of variants and passes them on to his children in the same way."]))]
    else:
        st.append(P("No other parent is linked to this profile in the app, so a daughter's range is not shown.", "note"))
    return st


def ch_tech(p, me):
    lead, pgs = me["lead"], p.score["endometriosis"]
    c, k = KOLLER.get("cases"), KOLLER.get("controls")
    mix = (f"about {you(format(100 * c / (c + k), '.0f'))} cases in 100" if c and k else "a minority of cases")
    if INSIDE:
        st = h2("Endometriosis: how the numbers were made")
    else:
        st = chapter("Technical", "How the numbers were made", "The data, the formulas and what they leave out.")
    st.append(P(f"<b>Risk variants.</b> The GWAS Catalog's associations of study GCST90258638 (Rahmioglu 2023, all "
                f"stages, European and East Asian) at p &lt; 5×10<super>-8</super>, one per {you('500')} kb: {you(lead['n'])} lead "
                f"variants with odds ratios. Each risk allele is placed on the forward strand against the 1000 Genomes "
                f"site list, which also gives its European frequency f; an A/T or C/G variant without a study frequency "
                f"is left out. Your copies c come from your imputed GRCh38 calls. Pull of a variant: ln(OR)·(c − 2f); "
                f"score z = Σ pull / √(Σ 2f(1 − f)·ln(OR)²). The stages 3 and 4 reading uses GCST90258639 the same way. "
                f"Koller 2026 (GCST90841385) is used only to say whether a region was found again: its Catalog rows "
                f"give effects without a stated scale."))
    st.append(P(f"<b>Share of risk explained.</b> On the liability scale, h = V / (V + π²/3) with V = Σ 2f(1 − f)·ln(OR)², "
                f"for your readable variants: h = {you(format(lead['h'] * 100, '.2f'))}%. The study itself reports up to 5.01% for its "
                f"signals (Rahmioglu 2023). For the genome-wide score h is the PGS Catalog's reported "
                f"{you(format(pgs['r2'] * 100, '.2f'))}% (PGS002077, Privé 2022)."))
    st.append(P(f"<b>Chance.</b> A threshold model with prevalence K = {you(format(K_REPRO, '.2f'))}, the share in chapter " + X("1", str(INSIDE)) + ": "
                "chance = Φ((Φ⁻¹(K) + √h·z) / √(1 − h)). For a daughter, z is uncertain with mean μ and variance s²: "
                "chance = Φ((Φ⁻¹(K) + √h·μ) / √(1 − h + h·s²)), where μ is the mean of the two parents' copies at each "
                "variant and s² adds " + you("0.25") + "·ln(OR)² for each parent heterozygous at it, on your score's scale."))
    st.append(P(f"<b>The app's impact measure.</b> The fertility module ranks traits by the summed χ²/N of a study's "
                f"lead variants. For endometriosis that is {you(format(pgs['impact'], '.2f'))}% (Koller 2026), under the {you('3')}% the "
                + X("fertility report shows; on that rule the trait is left out of the fertility report. ",
                    "rest of this report shows; endometriosis has its own chapter all the same. ")
                + "For a case-control "
                f"study the measure is on the scale of the study's mix of cases and controls, {mix} in "
                "Koller 2026, which makes it small; Rahmioglu 2023 reports up to 5.01% on the liability scale (Rahmioglu 2023)."))
    st.append(P("<b>Left out.</b> Rare variants, which a DNA chip and imputation do not read; variants found only in "
                "East Asian women; the subtypes (ovarian, deep, superficial), for which there are no separate scores; "
                "and everything outside the genes, which this report does not ask about."))
    return st


# --- references and document ------------------------------------------------------------------------------------------

def references(p):
    text = "\n".join(R.USED_TEXT)
    pmids = list(dict.fromkeys(list(R.CITES) + re.findall(r"PMID (\d+)", text) + ["34995502"]))
    recs = R.sources()
    out = []
    from cluster_analysis.fertility import module
    for pm in pmids:
        r = recs.get(pm)
        if r:
            title = re.sub(r"\s*\S+@\S+", "", r.get("title") or "")   # an e-mail address PubMed left in a title
            out.append((r.get("first_author") or "", r.get("year") or "", title, r.get("journal") or "", pm))
        else:
            a = module.abstract(pm)
            out.append((a["study"].rsplit(" ", 1)[0], a["study"].rsplit(" ", 1)[-1], a["title"] or "", a["journal"] or "", pm))
    numbered = sorted((x for x in out if x[4] in R.CITES), key=lambda x: R.CITES[x[4]])
    rest = [x for x in out if x[4] not in R.CITES]
    st = chapter("Appendix", "References", f"The {len(out)} studies this report draws on, from their saved records.")
    # small print, as in the fertility report's list
    sty = ParagraphStyle("ref", parent=S["note"], fontSize=6.6, leading=8.2, spaceAfter=1.2, leftIndent=14, firstLineIndent=-14)
    for au, yr, ti, jo, pm in numbered:
        st.append(Paragraph(f"{R.CITES[pm]}.&nbsp;&nbsp;<b>{html.escape(au)} {yr}.</b> {html.escape(ti)} "
                            f"<i>{html.escape(jo)}</i>. PMID {pm}.", sty))
    for au, yr, ti, jo, pm in rest:
        st.append(Paragraph(f"<b>{html.escape(au)} {yr}.</b> {html.escape(ti)} <i>{html.escape(jo)}</i>. PMID {pm}.", sty))
    return st, len(out)


class Doc(R.Doc):
    def __init__(self, path, p):
        super().__init__(path, p)
        self.title = f"Endometriosis report · {p.id}"

    def body_page(self, c, doc):
        c.saveState()
        c.setFillColor(HER)
        c.rect(0, R.ab.PAGE[1] - 3, R.ab.PAGE[0], 3, fill=1, stroke=0)
        c.setFont("Body", 7.6)
        c.setFillColor(MUTED)
        c.drawString(R.ab.MX, R.ab.PAGE[1] - 13 * mm, f"Endometriosis · {self.p.id} · draft")
        c.drawRightString(R.ab.PAGE[0] - R.ab.MX, R.ab.PAGE[1] - 13 * mm, self.chap)
        c.drawString(R.ab.MX, 11 * mm, f"DNA-Analyzer {version.VERSION} · personal, not for distribution")
        c.drawRightString(R.ab.PAGE[0] - R.ab.MX, 11 * mm, str(doc.page))
        c.restoreState()


def person(pid, p=None):
    p = p or R.Person(pid)
    data = load(pid)
    me = {"data": data, "lead": reading(data["studies"]["rahmioglu"]), "stage": reading(data["studies"]["stage34"]),
          "loci": koller_loci(data)}
    c, k = cases(data["studies"]["main"].get("sample"))
    KOLLER.clear()
    if c:
        KOLLER.update(cases=c, controls=k)
    other = partner_of(pid)
    if other:
        theirs = reading(load(other)["studies"]["rahmioglu"])
        d = daughter(me["lead"], theirs)
        by = {r["rsid"]: r for r in theirs["rows"]}
        pz = sum(by[r["rsid"]]["pull"] for r in me["lead"]["rows"] if r["rsid"] in by) / me["lead"]["sd"]
        me["daughter"] = dict(d, partner=other, pz=pz)
    return p, me


def own_names():
    """This chapter's citations (citations.json 'endometriosis') win over the rest of the report's while it is written:
    'Wang 2025' and 'Zhang 2023' are other papers there."""
    names = R._byname()
    for k, pm in R.CITATIONS["endometriosis"].items():
        sur, yr = k.split("|")
        names[(sur, yr)] = pm
    for k in ("wang|2025", "guo|2026"):   # two papers of this chapter each: only an explicit PMID may cite them
        names.pop(tuple(k.split("|")), None)


def lifetime(pid):
    """Her lifetime chance of endometriosis from the risk variants, as chapter 7 gives it (None without
    endometriosis.json): for chapter 4's starting ages, which come before this chapter."""
    if not os.path.exists(os.path.join(PROFILES, pid, "endometriosis.json")):
        return None
    lead = reading(load(pid)["studies"]["rahmioglu"])
    return chance(K_REPRO, lead["h"], lead["z"])


def fertility_chapter(p, n):
    """Endometriosis as chapter n of the fertility report (report_v2.build): the background sections and Your DNA,
    and the technical notes for its appendix -> (chapter, technical), or ([], []) without endometriosis.json."""
    global INSIDE, h2, h3
    if not os.path.exists(os.path.join(PROFILES, p.id, "endometriosis.json")):
        return [], []
    names = dict(R._byname())
    own_names()     # this chapter's records win while it is written; the rest of the report keeps its own
    INSIDE = n
    t0, f0 = len(R.USED_TEXT), len(R.FIGS)
    try:
        _, me = person(p.id, p)
        st = []
        for f in (ch_what, ch_signs, ch_genes, ch_children, ch_body, ch_outside):
            st += f(p, me)
        h2, h3 = (lambda t, bookmark=True: [CondPageBreak(40 * mm)] + R.h3(t)), h4     # Your DNA is one section here
        try:
            st += ch_yours(p, me) + ch_offspring(p, me)
        finally:
            h2, h3 = R.h2, R.h3
        tech = ch_tech(p, me)
        p.endo_line = (f"Risk variants: {band(me['lead']['z'])}; genome-wide score: "
                       f"{p.score['endometriosis']['band']}")
        # the number check runs after the build, when this chapter's names no longer apply: each of its texts
        # carries the PMIDs it cites, read now
        for i in range(t0, len(R.USED_TEXT)):
            R.USED_TEXT[i] = R.pin(R.USED_TEXT[i])
        for i in range(f0, len(R.FIGS)):
            R.FIGS[i] = (R.pin(R.FIGS[i][0]), R.FIGS[i][1])
    finally:
        INSIDE = 0
        R._byname().clear()
        R._byname().update(names)
    return st, tech


def build(pid):
    own_names()
    R.USED_TEXT.clear()
    R.FIGS.clear()
    R.CITES.clear()
    R.ab.FIGN[0] = 0
    p, me = person(pid)
    story = front(p, me)
    for f in (ch_what, ch_signs, ch_genes, ch_children, ch_body, ch_outside, ch_yours, ch_offspring, ch_tech):
        story += f(p, me)
    refs, n = references(p)
    story += refs
    bad = R.check_language()
    if bad:
        for s, h in bad:
            print("  language:", h, "|", s)
        raise SystemExit(f"{len(bad)} sentences break the language rule")
    R.numbers_check(p, name="endometriosis_report_check.json")
    out = os.path.join(p.out, "endometriosis_report.pdf")
    doc = Doc(out, p)
    doc.multiBuild(story)
    print(f"{out}: {doc.page} pages, {R.ab.FIGN[0]} figures, {n} references")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profiles", nargs="+")
    a = ap.parse_args()
    for pid in a.profiles:
        why = R.refuse(pid)
        if why:
            raise SystemExit(f"{pid}: {why}")
        build(pid)


if __name__ == "__main__":
    main()
