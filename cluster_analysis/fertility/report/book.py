"""The typesetting of the fertility report: fonts, paragraph styles, inline Markdown, Markdown blocks, tables, figures
with numbered captions, chapters and the page template. Taken from the project's architecture book (its own text left
out), so the report has no dependency outside the repository."""
import html
import json
import os
import re
import sys

import reportlab

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

from cluster_analysis import version

# Segoe UI where Windows has it; otherwise reportlab's own Bitstream Vera (permissive licence), so the report builds
# on Linux and in the desktop app without fonts of its own
_WIN = r"C:\Windows\Fonts"
_VERA = os.path.join(os.path.dirname(reportlab.__file__), "fonts")
for name, f, vera in (("Body", "segoeui.ttf", "Vera.ttf"), ("Bold", "segoeuib.ttf", "VeraBd.ttf"),
                      ("Ital", "segoeuii.ttf", "VeraIt.ttf"), ("Semi", "seguisb.ttf", "VeraBd.ttf"),
                      ("Mono", "consola.ttf", "Vera.ttf"), ("MonoB", "consolab.ttf", "VeraBd.ttf"),
                      ("Light", "segoeuil.ttf", "Vera.ttf")):
    p = os.path.join(_WIN, f)
    pdfmetrics.registerFont(TTFont(name, p if os.path.exists(p) else os.path.join(_VERA, vera)))
registerFontFamily("Body", normal="Body", bold="Bold", italic="Ital", boldItalic="Bold")
registerFontFamily("Mono", normal="Mono", bold="MonoB", italic="Mono", boldItalic="MonoB")

INK, MUTED, BLUE, LINE, PALE = (colors.HexColor(c) for c in ("#14182b", "#5c6378", "#3451c6", "#d8dcea", "#eef1fb"))
CODEBG = colors.HexColor("#f5f6fa")
PAGE = A4
MX, MT, MB = 20 * mm, 22 * mm, 20 * mm
CW = PAGE[0] - 2 * MX

S = {
    "p": ParagraphStyle("p", fontName="Body", fontSize=9.3, leading=13, textColor=INK, spaceAfter=5.5, alignment=TA_LEFT),
    "li": ParagraphStyle("li", fontName="Body", fontSize=9.3, leading=12.8, textColor=INK, spaceAfter=2.5),
    "note": ParagraphStyle("note", fontName="Body", fontSize=8.4, leading=11.4, textColor=MUTED, spaceAfter=4),
    "h1": ParagraphStyle("h1", fontName="Bold", fontSize=24, leading=29, textColor=INK, spaceAfter=6),
    "kicker": ParagraphStyle("k", fontName="Semi", fontSize=9.5, leading=12, textColor=BLUE, spaceAfter=4),
    "lede": ParagraphStyle("lede", fontName="Light", fontSize=12.4, leading=17.4, textColor=INK, spaceAfter=10),
    "h2": ParagraphStyle("h2", keepWithNext=1, fontName="Bold", fontSize=14, leading=18, textColor=INK, spaceBefore=10, spaceAfter=5),
    "h3": ParagraphStyle("h3", keepWithNext=1, fontName="Semi", fontSize=11.2, leading=14.5, textColor=INK, spaceBefore=7, spaceAfter=3.5),
    "h4": ParagraphStyle("h4", keepWithNext=1, fontName="Semi", fontSize=9.8, leading=13, textColor=BLUE, spaceBefore=5, spaceAfter=2.5),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=7.9, leading=10.3, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Semi", fontSize=7.9, leading=10.3, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=7.1, leading=9.2, textColor=INK),
    "cap": ParagraphStyle("cap", fontName="Body", fontSize=8, leading=10.6, textColor=MUTED, spaceBefore=2, spaceAfter=8),
    "toc0": ParagraphStyle("t0", fontName="Semi", fontSize=10.5, leading=15, textColor=INK, leftIndent=0),
    "toc1": ParagraphStyle("t1", fontName="Body", fontSize=9, leading=12.2, textColor=MUTED, leftIndent=14),
    "big": ParagraphStyle("big", fontName="Bold", fontSize=20, leading=22, textColor=BLUE),
    "bigl": ParagraphStyle("bigl", fontName="Body", fontSize=8.4, leading=11, textColor=MUTED),
}


# --- inline Markdown ------------------------------------------------------------------------------------------------

def inline(t):
    """Markdown inline -> ReportLab markup: code, bold, italics, links (their text), escaped."""
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"
    t = re.sub(r"`([^`]+)`", keep, t)
    t = html.escape(t, quote=False)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    t = re.sub(r"(?<![\w_])_(?!\s)([^_]+?)(?<!\s)_(?![\w_])", r"<i>\1</i>", t)
    t = t.replace("&lt;br/&gt;", "<br/>").replace("&lt;br&gt;", "<br/>")

    def put(m):
        c = html.escape(codes[int(m.group(1))], quote=False)
        # long paths and names may break after / _ . so a cell can wrap them
        c = re.sub(r"([/_.])", "\\1\u200b", c)
        return f"<font name='Mono' size='-0.6' color='#2b3a8f'>{c}</font>"
    return re.sub(r"\x00(\d+)\x00", put, t)


def para(t, style="p"):
    return Paragraph(inline(t), S[style])


# --- Mermaid, drawn -------------------------------------------------------------------------------------------------

NODE = re.compile(r'([A-Za-z_][\w]*)\s*(\(\[|\[\(|\(\(|\[\[|\[/|\[|\{\{|\{|\(|>)\s*"?(.*?)"?\s*(\]\)|\)\]|\)\)|\]\]|/\]|\]|\}\}|\}|\))(?=\s*(?:$|-|=|&|\.|:::))')
EDGE = re.compile(r'\s*(--\s*"[^"]*"\s*-->|-\.\s*"[^"]*"\s*\.->|-->|---|-\.->|-\.-|==>|--o|--x|~~~)\s*(?:\|"?([^|]*?)"?\|)?\s*')


def _clean(label):
    label = re.sub(r"<br\s*/?>", "\n", label)
    label = re.sub(r"</?[a-z][^>]*>", "", label)
    return html.unescape(label.replace("#quot;", '"')).strip().strip('"')


def parse_flow(src):
    """flowchart TB|LR -> (direction, nodes {id: (label, shape)}, edges [(a, b, label, dashed)], groups {id: title})."""
    lines = [l.strip() for l in src.strip().splitlines()]
    direction = "TB"
    m = re.match(r"(?:flowchart|graph)\s+(\w+)", lines[0])
    if m:
        direction = "LR" if m.group(1) in ("LR", "RL") else "TB"
    nodes, edges, groups, order = {}, [], {}, []
    group_stack = []

    def node_of(tok):
        tok = tok.strip()
        if tok in groups and not NODE.match(tok):
            return tok
        tok = re.sub(r":::\w+$", "", tok)
        m = NODE.match(tok)
        if m:
            nid, op, label = m.group(1), m.group(2), m.group(3)
            shape = {"{": "dec", "{{": "dec", "([": "stad", "[(": "cyl", "((": "circ", "(": "round"}.get(op, "rect")
            if nid not in nodes or nodes[nid][0] == nid:
                nodes[nid] = (_clean(label), shape)
        else:
            nid = re.match(r"[A-Za-z_][\w]*", tok)
            nid = nid.group(0) if nid else tok
            nodes.setdefault(nid, (nid, "rect"))
        if nid not in order:
            order.append(nid)
        if group_stack:
            groups.setdefault(group_stack[-1], {"title": groups.get(group_stack[-1], {}).get("title", ""), "nodes": []})
            if nid not in groups[group_stack[-1]]["nodes"]:
                groups[group_stack[-1]]["nodes"].append(nid)
        return nid

    for l in lines[1:]:
        if not l or l.startswith("%%") or l.startswith("classDef") or l.startswith("class ") or l.startswith("style ") \
                or l.startswith("linkStyle") or l.startswith("direction"):
            continue
        if l.startswith("subgraph"):
            m = re.match(r'subgraph\s+([\w-]+)\s*(?:\[\s*"?(.*?)"?\s*\])?', l)
            gid = m.group(1) if m else f"g{len(groups)}"
            groups[gid] = {"title": _clean(m.group(2) or gid) if m else gid, "nodes": []}
            group_stack.append(gid)
            continue
        if l == "end":
            if group_stack:
                group_stack.pop()
            continue
        parts = EDGE.split(l)
        # parts: [nodes, op, label, nodes, op, label, nodes ...]
        prev = None
        i = 0
        while i < len(parts):
            chunk = parts[i]
            ids = [node_of(t) for t in re.split(r"\s+&\s+", chunk) if t.strip()]
            if prev is not None:
                op, lab = parts[i - 2], parts[i - 1]
                q = re.search(r'"([^"]*)"', op)
                if q and not lab:
                    lab = q.group(1)
                if op != "~~~":
                    for a in prev:
                        for b in ids:
                            edges.append((a, b, _clean(lab or ""), "." in op))
            prev = ids
            i += 3
    for g in groups:
        nodes.pop(g, None)
        if g in order:
            order.remove(g)
    return direction, nodes, edges, groups, order


def _wrap(text, font, size, width):
    out = []
    for raw in text.split("\n"):
        words, line = raw.split(" "), ""
        for w in words:
            t = (line + " " + w).strip()
            if stringWidth(t, font, size) <= width or not line:
                line = t
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def _ranks(nodes, edges, order):
    """Longest-path layers, back edges (found by DFS in source order) left out."""
    succ = {n: [] for n in nodes}
    for a, b, *_ in edges:
        if a != b:
            succ[a].append(b)
    state, back = {}, set()

    def dfs(u):
        state[u] = 1
        for v in succ[u]:
            if state.get(v) == 1:
                back.add((u, v))
            elif not state.get(v):
                dfs(v)
        state[u] = 2
    for n in order:
        if not state.get(n):
            dfs(n)
    rank = {n: 0 for n in nodes}
    changed = True
    guard = 0
    while changed and guard < 200:
        changed, guard = False, guard + 1
        for a, b, *_ in edges:
            if a != b and (a, b) not in back and rank[b] < rank[a] + 1:
                rank[b] = rank[a] + 1
                changed = True
    return rank, back


def group_drawing(nodes, edges, groups, width=CW):
    """Edges between whole subgraphs: each group a band of its nodes (up to five a row), bands ranked by those edges."""
    gids = list(groups)
    gedges = [(a, b, lab, dash) for a, b, lab, dash in edges if a in groups and b in groups]
    rank, back = _ranks({g: 1 for g in gids}, gedges, gids)
    order = gids
    size, per = 7.0, 5
    nw = (width - 30 * mm - (per - 1) * 4 * mm) / per
    bands, y = {}, 0
    for g in order:
        ns = [n for n in groups[g]["nodes"] if n in nodes]
        rows = [ns[i:i + per] for i in range(0, max(len(ns), 1), per)]
        boxes = {n: _wrap(nodes[n][0], "Body", size, nw - 6) for n in ns}
        rh = [max((len(boxes[n]) for n in r), default=1) * (size + 2) + 8 for r in rows]
        h = 14 + sum(rh) + 4 * (len(rows) - 1) + 6
        bands[g] = (h, rows, rh, boxes)
        y += h + 10 * mm
    H = y - 10 * mm + 4
    d = Drawing(width, H)
    top = H - 2
    pos = {}
    bx, bw = 10 * mm, width - 30 * mm
    for g in order:
        h, rows, rh, boxes = bands[g]
        d.add(Rect(bx, top - h, bw, h, rx=5, ry=5, fillColor=colors.HexColor("#f7f8fc"), strokeColor=LINE, strokeWidth=0.7))
        d.add(String(bx + 6, top - 10, groups[g]["title"], fontName="Semi", fontSize=7.4, fillColor=BLUE))
        yy = top - 16
        for r, hh in zip(rows, rh):
            tot = len(r) * nw + (len(r) - 1) * 4 * mm
            x0 = bx + (bw - tot) / 2
            for i, n in enumerate(r):
                x = x0 + i * (nw + 4 * mm)
                d.add(Rect(x, yy - hh, nw, hh, rx=3, ry=3, fillColor=colors.white, strokeColor=colors.HexColor("#9aa3c4"), strokeWidth=0.8))
                ls = boxes[n]
                for k, t in enumerate(ls):
                    d.add(String(x + nw / 2, yy - 9 - k * (size + 2), t, fontName="Semi" if k == 0 else "Body", fontSize=size,
                                 fillColor=INK, textAnchor="middle"))
            yy -= hh + 4
        pos[g] = (top - h, top)
        top -= h + 10 * mm
    import math
    lane = {}
    for a, b, lab, dash in gedges:
        if a not in pos or b not in pos:
            continue
        down = pos[a][0] > pos[b][1]
        col = colors.HexColor("#7d86a3")
        ya, yb = (pos[a][0] + pos[a][1]) / 2 + 3, (pos[b][0] + pos[b][1]) / 2 - 3
        side = "L" if down else "R"
        k = lane[side] = lane.get(side, 0) + 1
        if down:   # forward: a bracket on the left, one lane per edge
            xe, xl = bx, bx - 3 - 2.4 * k
            arrow = [xe, yb, xe - 4.5, yb + 2.4, xe - 4.5, yb - 2.4]
        else:      # back: a bracket on the right
            xe, xl = bx + bw, bx + bw + 3 + 2.4 * k
            arrow = [xe, yb, xe + 4.5, yb + 2.4, xe + 4.5, yb - 2.4]
        da = None if (down and not dash) else [2.5, 2]
        for x1, y1_, x2, y2_ in ((xe, ya, xl, ya), (xl, ya, xl, yb), (xl, yb, xe, yb)):
            d.add(Line(x1, y1_, x2, y2_, strokeColor=col, strokeWidth=0.8, strokeDashArray=da))
        d.add(Polygon(arrow, fillColor=col, strokeColor=col))
        x, y1, y2 = xl, ya, yb
        if lab:   # in the gap under the upper band of the two
            gy = (pos[a][0] if down else pos[b][0]) - 5 * mm - 2
            if down:
                d.add(String(bx + 4, gy, lab, fontName="Body", fontSize=6.4, fillColor=MUTED))
            else:
                d.add(String(bx + bw - 4, gy, lab, fontName="Body", fontSize=6.4, fillColor=MUTED, textAnchor="end"))
    return d


def banded(nodes, edges, layers, back, width):
    """A long left-to-right chain in bands of five columns; within a band the ranks run left to right."""
    R = sorted(layers)
    per = 5
    size, gap_x, gap_y = 7.0, 6 * mm, 7 * mm
    nw = (width - (per - 1) * gap_x) / per
    box = {n: _wrap(nodes[n][0], "Body", size, nw - 6) for n in nodes}
    hh = {n: len(box[n]) * (size + 2) + 7 for n in nodes}
    bands = [R[i:i + per] for i in range(0, len(R), per)]
    band_h = [max(sum(hh[n] for n in layers[r]) + 3 * mm * (len(layers[r]) - 1) for r in b) for b in bands]
    H = sum(band_h) + gap_y * (len(bands) - 1) + 10
    d = Drawing(width, H)
    xy = {}
    top = H - 5
    for b, bh in zip(bands, band_h):
        for c, r in enumerate(b):
            col_h = sum(hh[n] for n in layers[r]) + 3 * mm * (len(layers[r]) - 1)
            y = top - (bh - col_h) / 2
            for n in layers[r]:
                xy[n] = (c * (nw + gap_x) + nw / 2, y - hh[n] / 2)
                y -= hh[n] + 3 * mm
        top -= bh + gap_y
    _draw(d, nodes, edges, back, xy, {n: (nw, hh[n], box[n]) for n in nodes}, size)
    return d


def _draw(d, nodes, edges, back, xy, box, size):
    import math

    def anchor(n, toward):
        x, y = xy[n]
        w, h = box[n][0], box[n][1]
        dx, dy = toward[0] - x, toward[1] - y
        if dx == 0 and dy == 0:
            return x, y
        sx = (w / 2) / abs(dx) if dx else 1e9
        sy = (h / 2) / abs(dy) if dy else 1e9
        s_ = min(sx, sy)
        return x + dx * s_, y + dy * s_
    for a, b, lab, dashed in edges:
        if a == b or a not in xy or b not in xy:
            continue
        p1, p2 = anchor(a, xy[b]), anchor(b, xy[a])
        col = MUTED if (a, b) in back else colors.HexColor("#7d86a3")
        d.add(Line(p1[0], p1[1], p2[0], p2[1], strokeColor=col, strokeWidth=0.8,
                   strokeDashArray=[2.5, 2] if dashed or (a, b) in back else None))
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        hl = 4.2
        d.add(Polygon([p2[0], p2[1], p2[0] - hl * math.cos(ang - 0.42), p2[1] - hl * math.sin(ang - 0.42),
                       p2[0] - hl * math.cos(ang + 0.42), p2[1] - hl * math.sin(ang + 0.42)],
                      fillColor=col, strokeColor=col, strokeWidth=0.3))
        if lab:
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            ls = _wrap(lab, "Body", 6, 34 * mm)
            lw = max(stringWidth(t, "Body", 6) for t in ls) + 4
            lh = len(ls) * 7 + 2
            d.add(Rect(mx - lw / 2, my - lh / 2, lw, lh, fillColor=colors.white, strokeColor=None))
            for k, t in enumerate(ls):
                d.add(String(mx, my + lh / 2 - 7 * (k + 1) + 1.5, t, fontName="Body", fontSize=6, fillColor=MUTED,
                             textAnchor="middle"))
    for n in nodes:
        if n not in xy:
            continue
        x, y = xy[n]
        w, h, lines = box[n]
        shape = nodes[n][1]
        fill, stroke = (PALE, BLUE) if shape == "dec" else (colors.white, colors.HexColor("#9aa3c4"))
        if shape == "cyl":
            fill = colors.HexColor("#f1f4ec")
        r = h / 2 if shape in ("stad", "circ") else (5 if shape == "round" else 3)
        d.add(Rect(x - w / 2, y - h / 2, w, h, rx=r, ry=r, fillColor=fill, strokeColor=stroke,
                   strokeWidth=1.1 if shape == "dec" else 0.8))
        top = y + (len(lines) * (size + 2)) / 2 - size + 0.5
        for k, t in enumerate(lines):
            d.add(String(x, top - k * (size + 2), t, fontName="Semi" if k == 0 else "Body", fontSize=size,
                         fillColor=INK, textAnchor="middle"))


def flow_drawing(src, width=CW):
    direction, nodes, edges, groups, order = parse_flow(src)
    if not nodes:
        return None
    if any(a in groups or b in groups for a, b, *_ in edges):
        return group_drawing(nodes, edges, groups, width)
    rank, back = _ranks(nodes, edges, order)
    layers = {}
    for n in order:
        layers.setdefault(rank[n], []).append(n)
    if direction == "LR" and len(layers) > 6:   # a long chain: in bands of five columns, top to bottom
        return banded(nodes, edges, layers, back, width)
    if direction == "TB":   # a wide row wraps into rows of six
        wrapped, r2 = {}, 0
        for r in sorted(layers):
            ns = layers[r]
            for i in range(0, len(ns), 6):
                wrapped[r2] = ns[i:i + 6]
                r2 += 1
        layers = wrapped
        rank = {n: r for r, ns in layers.items() for n in ns}
    # barycentre ordering, a few sweeps
    pos = {n: i for r in layers for i, n in enumerate(layers[r])}
    preds = {n: [a for a, b, *_ in edges if b == n and a != b] for n in nodes}
    for _ in range(4):
        for r in sorted(layers)[1:]:
            layers[r].sort(key=lambda n: (sum(pos[p] for p in preds[n]) / len(preds[n])) if preds[n] else pos[n])
            for i, n in enumerate(layers[r]):
                pos[n] = i
    R = len(layers)
    font, size = "Body", 7.2
    gap_x, gap_y = 5 * mm, 9 * mm
    if direction == "TB":
        maxn = max(len(v) for v in layers.values())
        nw = min(56 * mm, (width - (maxn - 1) * gap_x) / maxn)
        if nw < 26 * mm:
            size = 6.2
        box = {}
        for r in sorted(layers):
            for n in layers[r]:
                lines = _wrap(nodes[n][0], font, size, nw - 6)
                box[n] = (nw, len(lines) * (size + 2) + 7, lines)
        row_h = {r: max(box[n][1] for n in layers[r]) for r in layers}
        H = sum(row_h.values()) + gap_y * (R - 1) + 14
        xy = {}
        y = H - 7
        for r in sorted(layers):
            ns = layers[r]
            tot = len(ns) * nw + (len(ns) - 1) * gap_x
            x0 = (width - tot) / 2
            for i, n in enumerate(ns):
                h = box[n][1]
                xy[n] = (x0 + i * (nw + gap_x) + nw / 2, y - row_h[r] / 2)
            y -= row_h[r] + gap_y
    else:
        gap_x = 7 * mm
        nw = min(48 * mm, (width - (R - 1) * gap_x) / R)
        if nw < 27 * mm:
            size = 6.4
        box = {}
        for r in sorted(layers):
            for n in layers[r]:
                lines = _wrap(nodes[n][0], font, size, nw - 6)
                box[n] = (nw, len(lines) * (size + 2) + 7, lines)
        col_h = {r: sum(box[n][1] for n in layers[r]) + (len(layers[r]) - 1) * 4 * mm for r in layers}
        H = max(col_h.values()) + 14
        tot = R * nw + (R - 1) * gap_x
        x0 = (width - tot) / 2
        xy = {}
        for r in sorted(layers):
            y = H / 2 + col_h[r] / 2
            for n in layers[r]:
                h = box[n][1]
                xy[n] = (x0 + r * (nw + gap_x) + nw / 2, y - h / 2)
                y -= h + 4 * mm
    d = Drawing(width, H)
    # groups: a pale band behind their nodes
    for g in groups.values():
        ns = [n for n in g["nodes"] if n in xy]
        if len(ns) < 1:
            continue
        x1 = min(xy[n][0] - box[n][0] / 2 for n in ns) - 4
        x2 = max(xy[n][0] + box[n][0] / 2 for n in ns) + 4
        y1 = min(xy[n][1] - box[n][1] / 2 for n in ns) - 4
        y2 = max(xy[n][1] + box[n][1] / 2 for n in ns) + 11
        d.add(Rect(x1, y1, x2 - x1, y2 - y1, rx=5, ry=5, fillColor=colors.HexColor("#f7f8fc"),
                   strokeColor=LINE, strokeWidth=0.6, strokeDashArray=[2, 2]))
        d.add(String(x1 + 4, y2 - 8, g["title"][:60], fontName="Semi", fontSize=6.4, fillColor=MUTED))

    def anchor(n, toward):
        x, y = xy[n]
        w, h = box[n][0], box[n][1]
        tx, ty = toward
        dx, dy = tx - x, ty - y
        if dx == 0 and dy == 0:
            return x, y
        sx = (w / 2) / abs(dx) if dx else 1e9
        sy = (h / 2) / abs(dy) if dy else 1e9
        s = min(sx, sy)
        return x + dx * s, y + dy * s
    for a, b, lab, dashed in edges:
        if a == b or a not in xy or b not in xy:
            continue
        p1, p2 = anchor(a, xy[b]), anchor(b, xy[a])
        col = MUTED if (a, b) in back else colors.HexColor("#7d86a3")
        d.add(Line(p1[0], p1[1], p2[0], p2[1], strokeColor=col, strokeWidth=0.8,
                   strokeDashArray=[2.5, 2] if dashed or (a, b) in back else None))
        import math
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        hl = 4.2
        d.add(Polygon([p2[0], p2[1], p2[0] - hl * math.cos(ang - 0.42), p2[1] - hl * math.sin(ang - 0.42),
                       p2[0] - hl * math.cos(ang + 0.42), p2[1] - hl * math.sin(ang + 0.42)],
                      fillColor=col, strokeColor=col, strokeWidth=0.3))
        if lab:
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            ls = _wrap(lab, "Body", 6, 34 * mm)
            lw = max(stringWidth(t, "Body", 6) for t in ls) + 4
            lh = len(ls) * 7 + 2
            d.add(Rect(mx - lw / 2, my - lh / 2, lw, lh, fillColor=colors.white, strokeColor=None))
            for k, t in enumerate(ls):
                d.add(String(mx, my + lh / 2 - 7 * (k + 1) + 1.5, t, fontName="Body", fontSize=6, fillColor=MUTED,
                             textAnchor="middle"))
    for n in nodes:
        if n not in xy:
            continue
        x, y = xy[n]
        w, h, lines = box[n]
        shape = nodes[n][1]
        fill, stroke = (PALE, BLUE) if shape in ("dec",) else (colors.white, colors.HexColor("#9aa3c4"))
        if shape == "cyl":
            fill = colors.HexColor("#f1f4ec")
        r = h / 2 if shape in ("stad", "circ") else (5 if shape == "round" else 3)
        d.add(Rect(x - w / 2, y - h / 2, w, h, rx=r, ry=r, fillColor=fill, strokeColor=stroke,
                   strokeWidth=1.1 if shape == "dec" else 0.8))
        top = y + (len(lines) * (size + 2)) / 2 - size + 0.5
        for k, t in enumerate(lines):
            d.add(String(x, top - k * (size + 2), t, fontName="Semi" if k == 0 else "Body", fontSize=size,
                         fillColor=INK, textAnchor="middle"))
    return d


def seq_drawing(src, width=CW):
    """sequenceDiagram: participants as columns, each message a row."""
    parts, alias, msgs = [], {}, []
    for l in src.strip().splitlines()[1:]:
        l = l.strip()
        m = re.match(r"(participant|actor)\s+(\S+)(?:\s+as\s+(.*))?$", l)
        if m:
            parts.append(m.group(2))
            alias[m.group(2)] = _clean(m.group(3) or m.group(2))
            continue
        m = re.match(r"(\S+?)\s*(-?->>|-->>|->>|-->|->|-x|--x)\s*(\S+?)\s*:\s*(.*)$", l)
        if m:
            for p in (m.group(1), m.group(3)):
                if p not in alias:
                    parts.append(p)
                    alias[p] = p
            msgs.append((m.group(1), m.group(3), _clean(m.group(4)), "--" in m.group(2)))
        m = re.match(r"Note\s+(?:over|right of|left of)\s+([^:]+):\s*(.*)$", l)
        if m:
            msgs.append((m.group(1).split(",")[0].strip(), None, _clean(m.group(2)), False))
    if not parts:
        return None
    n = len(parts)
    colw = width / n
    xs = {p: colw * (i + 0.5) for i, p in enumerate(parts)}
    rows = []
    for a, b, t, dash in msgs:
        span = abs(xs[a] - xs[b]) if b else colw * 1.6
        ls = _wrap(t, "Body", 6.6, max(span - 8, 30 * mm))
        rows.append((a, b, ls, dash))
    head = 22
    H = head + sum(len(r[2]) * 8 + 9 for r in rows) + 10
    d = Drawing(width, H)
    for p in parts:
        x = xs[p]
        lbl = _wrap(alias[p], "Semi", 6.8, colw - 8)
        d.add(Rect(x - (colw - 8) / 2, H - head, colw - 8, head - 3, rx=3, ry=3, fillColor=PALE, strokeColor=BLUE, strokeWidth=0.7))
        for k, t in enumerate(lbl[:2]):
            d.add(String(x, H - 10 - k * 8, t, fontName="Semi", fontSize=6.8, fillColor=INK, textAnchor="middle"))
        d.add(Line(x, H - head, x, 4, strokeColor=LINE, strokeWidth=0.8, strokeDashArray=[2, 2]))
    y = H - head - 4
    for a, b, ls, dash in rows:
        h = len(ls) * 8 + 9
        ym = y - h + 4
        if b is None:
            w = max(stringWidth(t, "Body", 6.6) for t in ls) + 8
            d.add(Rect(xs[a] - w / 2, ym - 2, w, h - 5, fillColor=colors.HexColor("#fff8e6"), strokeColor=colors.HexColor("#e0c27a"), strokeWidth=0.5))
            for k, t in enumerate(ls):
                d.add(String(xs[a], y - 8 - k * 8, t, fontName="Body", fontSize=6.6, fillColor=INK, textAnchor="middle"))
        else:
            x1, x2 = xs[a], xs[b]
            col = colors.HexColor("#7d86a3")
            if a == b:
                x2 = x1 + 14
            d.add(Line(x1, ym, x2, ym, strokeColor=col, strokeWidth=0.8, strokeDashArray=[2.5, 2] if dash else None))
            sgn = 1 if x2 >= x1 else -1
            d.add(Polygon([x2, ym, x2 - sgn * 4.2, ym + 2, x2 - sgn * 4.2, ym - 2], fillColor=col, strokeColor=col))
            cx = (x1 + x2) / 2
            for k, t in enumerate(ls):
                d.add(String(cx, ym + 3 + (len(ls) - 1 - k) * 8, t, fontName="Body", fontSize=6.6, fillColor=INK, textAnchor="middle"))
        y -= h
    return d


def er_table(src):
    rows = [["Entity", "Fields"]]
    cur, fields = None, []
    rels = []
    for l in src.strip().splitlines()[1:]:
        l = l.strip()
        m = re.match(r"(\w+)\s*\{", l)
        if m:
            cur, fields = m.group(1), []
            continue
        if l == "}" and cur:
            rows.append([cur, ", ".join(fields)])
            cur = None
            continue
        if cur and l:
            fields.append(" ".join(l.split()[:2][::-1]))
            continue
        m = re.match(r"(\w+)\s+\S+\s+(\w+)\s*:\s*(.*)", l)
        if m:
            rels.append(f"{m.group(1)} \u2192 {m.group(2)}: {_clean(m.group(3))}")
    out = [table(rows)]
    if rels:
        out.append(Paragraph(html.escape("; ".join(rels)), S["cap"]))
    return out


# --- Markdown blocks ------------------------------------------------------------------------------------------------

def table(rows, widths=None, size=None):
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    if widths is None:
        # width by content length, bounded
        lens = [max(min(len(re.sub(r"<[^>]+>", "", str(r[i]))), 90) for r in rows) + 6 for i in range(n)]
        tot = sum(lens)
        widths = [CW * l / tot for l in lens]
        widths = [max(w, 17 * mm) for w in widths]
        scale = CW / sum(widths)
        widths = [w * scale for w in widths]
    st_c, st_b = S["cell"], S["cellb"]
    if size:
        st_c = ParagraphStyle("c2", parent=st_c, fontSize=size, leading=size * 1.3)
        st_b = ParagraphStyle("b2", parent=st_b, fontSize=size, leading=size * 1.3)
    data = [[Paragraph(inline(c) if isinstance(c, str) else c, st_b if i == 0 else st_c) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
                           ("BACKGROUND", (0, 0), (-1, 0), PALE), ("LINEBELOW", (0, 0), (-1, 0), 0.9, BLUE),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    return t


def code_block(text):
    lines = []
    for l in text.rstrip("\n").split("\n"):
        while len(l) > 118:
            cut = l.rfind(" ", 0, 118)
            cut = cut if cut > 40 else 118
            lines.append(l[:cut])
            l = "    " + l[cut:].lstrip()
        lines.append(l)
    pre = Preformatted("\n".join(lines), S["code"])
    t = Table([[pre]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CODEBG), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                           ("LINEBEFORE", (0, 0), (0, -1), 1.6, LINE)]))
    return [t, Spacer(1, 5)]


FIGN = [0]


def figure(d, caption=None):
    if d is None:
        return []
    FIGN[0] += 1
    out = [Spacer(1, 3), d]
    if caption:
        out.append(Paragraph(f"<b>Figure {FIGN[0]}.</b> {html.escape(caption)}", S["cap"]))
    else:
        out.append(Spacer(1, 7))
    return [KeepTogether(out)]


def md_blocks(text, skip_h1=True, demote=0, captions=None, skip_title=None):
    """A Markdown page -> flowables. Headings: ## h2, ### h3, #### h4 (demote shifts them down)."""
    lines = text.split("\n")
    out, i = [], 0
    caps = list(captions or [])
    lastheading = ""
    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            lang = s[3:].strip()
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].strip().startswith("```"):
                buf.append(lines[j])
                j += 1
            src = "\n".join(buf)
            if lang == "mermaid":
                kind = src.strip().split()[0] if src.strip() else ""
                cap = lastheading
                # a heading right before the figure goes with it, so it can't be left at the foot of a page
                lead = [out.pop()] if out and isinstance(out[-1], Paragraph) and out[-1].style.name in ("h2", "h3", "h4") else []
                fig = []
                if kind in ("flowchart", "graph"):
                    fig = figure(flow_drawing(src), cap)
                elif kind == "sequenceDiagram":
                    fig = figure(seq_drawing(src), cap)
                elif kind == "erDiagram":
                    fig = er_table(src)
                if fig and kind != "erDiagram":
                    out.append(KeepTogether(lead + fig[0]._content))
                else:
                    out += lead + fig
            elif lang not in ("bash", "sh", "shell", "powershell"):   # run commands are for developers; formats stay
                out += code_block(src)
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lvl = len(m.group(1)) + demote
            title = m.group(2).strip()
            if lvl == 1:
                if not skip_h1:
                    out.append(Paragraph(inline(title), S["h2"]))
            else:
                st = "h2" if lvl == 2 else "h3" if lvl == 3 else "h4"
                if title.strip().lower() == (skip_title or "").lower():
                    i += 1
                    continue
                if st == "h2":
                    out.append(CondPageBreak(42 * mm))
                p = Paragraph(inline(title), S[st])
                p._bookmark = (re.sub(r"[`*]", "", title), 1) if st == "h2" else None
                out.append(p)
                lastheading = re.sub(r"[`*]", "", title)
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.match(r"^:?-{2,}:?$", c) for c in row if c):
                    rows.append(row)
                i += 1
            out += [table(rows), Spacer(1, 6)]
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", l):
            items = []
            while i < len(lines) and (re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]) or
                                      (lines[i].startswith("  ") and lines[i].strip() and items)):
                li = lines[i]
                m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", li)
                if m:
                    items.append([len(m.group(1)), m.group(2), m.group(3)])
                else:
                    items[-1][2] += " " + li.strip()
                i += 1
            for ind, mark, body in items:
                lvl = min(ind // 2, 3)
                bullet = mark if mark[0].isdigit() else ("\u2022" if lvl == 0 else "\u2013")
                st = ParagraphStyle("lx", parent=S["li"], leftIndent=12 + lvl * 12, bulletIndent=2 + lvl * 12)
                out.append(Paragraph(inline(body), st, bulletText=bullet))
            out.append(Spacer(1, 4))
            continue
        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            t = Table([[Paragraph(inline(" ".join(buf)), S["p"])]], colWidths=[CW])
            t.setStyle(TableStyle([("LINEBEFORE", (0, 0), (0, -1), 2, BLUE), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                                   ("BACKGROUND", (0, 0), (-1, -1), PALE)]))
            out += [t, Spacer(1, 5)]
            continue
        if s.startswith("<"):   # raw HTML (the README's logo)
            i += 1
            continue
        buf = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||```|>|\s*([-*]|\d+\.)\s)", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append(para(" ".join(buf)))
    return out


# --- chapters ------------------------------------------------------------------------------------------------------

class Chapter(Paragraph):
    pass


class HR(Table):
    def __init__(self):
        super().__init__([[""]], colWidths=[CW], rowHeights=[4])
        self.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 2, BLUE)]))


def chapter(n, title, lede):
    p = Chapter(title, S["h1"])
    p._bookmark = (f"{n}. {title}" if n else title, 0)
    p._chapter = title
    # a new page only when less than about half of one is left; a rule marks the start otherwise
    return [NextPageTemplate("body"), CondPageBreak(135 * mm), Spacer(1, 6), HR(),
            Paragraph(f"Chapter {n}" if n else "Appendix", S["kicker"]), p,
            Paragraph(lede, S["lede"])]


def numbers(items):
    cells = [[Paragraph(a, S["big"]), Paragraph(b, S["bigl"])] for a, b in items]
    t = Table([[Table([[c[0]], [c[1]]], colWidths=[CW / len(items) - 6]) for c in cells]], colWidths=[CW / len(items)] * len(items))
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.2, BLUE), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return [t, Spacer(1, 10)]


class Book(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(path, pagesize=PAGE, leftMargin=MX, rightMargin=MX, topMargin=MT, bottomMargin=MB,
                         title="DNA-Analyzer: how it works", author="DNA-Analyzer")
        frame = Frame(MX, MB, CW, PAGE[1] - MT - MB, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [frame], onPage=self.cover_page),
                               PageTemplate("body", [frame], onPageEnd=self.body_page)])
        self.chap = ""

    def beforeDocument(self):
        self.chap = ""

    def afterFlowable(self, f):
        bm = getattr(f, "_bookmark", None)
        if bm:
            text, level = bm
            key = f"k{id(f)}"
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=level, closed=level == 0)
            self.notify("TOCEntry", (level, text, self.page, key))
        if isinstance(f, Chapter):
            self.chap = f._chapter

    def cover_page(self, c, doc):
        c.saveState()
        c.setFillColor(BLUE)
        c.rect(0, PAGE[1] - 6, PAGE[0], 6, fill=1, stroke=0)
        c.restoreState()

    def body_page(self, c, doc):
        c.saveState()
        c.setFillColor(BLUE)
        c.rect(0, PAGE[1] - 3, PAGE[0], 3, fill=1, stroke=0)
        c.setFont("Body", 7.6)
        c.setFillColor(MUTED)
        c.drawString(MX, PAGE[1] - 13 * mm, "DNA-Analyzer \u00b7 how it works")
        c.drawRightString(PAGE[0] - MX, PAGE[1] - 13 * mm, self.chap)
        c.drawString(MX, 11 * mm, f"Version {version.VERSION} \u00b7 November 2026")
        c.drawRightString(PAGE[0] - MX, 11 * mm, str(doc.page))
        c.restoreState()
