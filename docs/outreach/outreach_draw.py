"""The architecture drawings shared by the monograph and the deck (ask_pdf_monograph.py, ask_pdf_deck.py): one question
on the person's computer, and the production-compatible hosted shape. Fonts are the caller's registered "Body" and
"Bold"; colours and width come in as arguments, so each document keeps its own look."""
import math

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors


def _arrow(d, x1, y1, x2, y2, col, both=True, w=1.1, head=5.2):
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=w))
    for (xa, ya, xb, yb) in ([(x1, y1, x2, y2)] + ([(x2, y2, x1, y1)] if both else [])):
        a = math.atan2(yb - ya, xb - xa)
        d.add(Polygon([xb, yb, xb - head * math.cos(a - 0.45), yb - head * math.sin(a - 0.45),
                       xb - head * math.cos(a + 0.45), yb - head * math.sin(a + 0.45)], fillColor=col, strokeColor=col))


def local(W, ink, muted, accent, pale, line, tools=31, scale=1.0):
    """One question on the person's computer: the app, the agent engine with its checks, the two data stores, the model
    the person connected and the research sources, with the line nothing personal crosses in Restricted mode."""
    s = scale
    H = 228 * s
    d = Drawing(W, H)
    grey = colors.HexColor("#9aa5b1")
    fs = 7.4 * s

    def box(x, y, w, h, title, lines, fill=colors.white, stroke=line, first=None):
        d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
        d.add(String(x + 7 * s, y + h - 13 * s, title, fontName="Bold", fontSize=8.6 * s, fillColor=ink))
        rows = ([(first, accent)] if first else []) + [(ln, muted) for ln in lines]
        for k, (ln, col) in enumerate(rows):
            d.add(String(x + 7 * s, y + h - (25 + k * 9.6) * s, ln, fontName="Body", fontSize=fs, fillColor=col))

    dev = W * 0.64
    d.add(Rect(1, 1, dev, H - 2, rx=9, ry=9, fillColor=colors.HexColor("#f8faf9"), strokeColor=accent, strokeWidth=1,
               strokeDashArray=[4, 2]))
    d.add(String(8 * s, H - 13 * s, "ON THE PERSON'S COMPUTER", fontName="Bold", fontSize=8 * s, fillColor=accent))
    cx = W * 0.675
    d.add(Rect(cx, 1, W - cx - 1, H - 2, rx=9, ry=9, fillColor=None, strokeColor=grey, strokeWidth=0.8, strokeDashArray=[4, 2]))
    d.add(String(cx + 7 * s, H - 13 * s, "OUTSIDE SERVICES", fontName="Bold", fontSize=8 * s, fillColor=muted))
    u = W / 174.0   # one millimetre of the original 174 mm layout
    box(5 * u * 2.83, H - 72 * s, dev * 0.66, 34 * s, "Ask, in the app", ["asks, streams every step live, draws the answer"])
    box(dev * 0.74, H - 72 * s, dev * 0.22, 34 * s, "Restricted", ["mode: on"], fill=pale, stroke=accent)
    ey, eh = 62 * s, 82 * s
    box(14 * s, ey, dev - 26 * s, eh, f"Agent engine: one question, {tools} tools, checks", [], fill=pale, stroke=accent)
    steps = ["understand the question, state a plan", "resolve the names", "read the person's results", "research what's missing",
             "draw the explorer's views", "answer, checked", "pick the person's readings", "save for follow-ups"]
    for k, t in enumerate(steps):
        col, row = k // 4, k % 4
        x = 22 * s + col * (dev - 26 * s) / 2
        y = ey + eh - (27 + row * 10.6) * s
        d.add(String(x, y, str(k + 1), fontName="Bold", fontSize=8 * s, fillColor=accent))
        d.add(String(x + 9 * s, y, t, fontName="Body", fontSize=7.6 * s, fillColor=ink))
    half = (dev - 30 * s) / 2
    box(14 * s, 11 * s, half, 34 * s, "The person's data", ["DNA, imputed calls, results"])
    box(22 * s + half, 11 * s, half, 34 * s, "Public research data", ["bundle, references, cache"])
    box(cx + 8 * s, ey, W - cx - 16 * s, eh, "The model they connected", ["Claude, GPT, Gemini, Mistral,",
                                                                           "OpenRouter or their own server", "on their own account"],
        first="the question and tool calls")
    box(cx + 8 * s, 11 * s, W - cx - 16 * s, 42 * s, "Research sources", ["Europe PMC, NCBI, Ensembl ..."], first="public names only")
    _arrow(d, dev * 0.3, H - 72 * s, dev * 0.3, ey + eh, accent)
    _arrow(d, dev - 12 * s, ey + eh / 2, cx + 8 * s, ey + eh / 2, accent)
    _arrow(d, 14 * s + half / 2, 45 * s, 14 * s + half / 2, ey, accent)
    _arrow(d, 22 * s + half * 1.5, 45 * s, 22 * s + half * 1.5, ey, accent)
    _arrow(d, dev - 8 * s, 28 * s, cx + 8 * s, 28 * s, accent)
    d.add(String(dev - 6, 4 * s, "in Restricted mode nothing personal crosses this line", fontName="Bold", fontSize=6.4 * s,
                 fillColor=accent, textAnchor="end"))
    return d


def hosted(W, ink, muted, accent, pale, line, scale=1.0):
    """The production-compatible hosted shape: client and local MCP server on the device, an MCP gateway, hosted public
    MCP servers with shared caches, a model router with four tiers."""
    s = scale
    H = 272 * s
    d = Drawing(W, H)
    c = W / 174.0   # columns proportional to the 174-unit layout

    def box(x, y, w, h, title, lines, fill=colors.white, stroke=line):
        d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=stroke, strokeWidth=0.8))
        d.add(String(x + 6 * s, y + h - 12 * s, title, fontName="Bold", fontSize=8 * s, fillColor=ink))
        for i, ln in enumerate(lines):
            d.add(String(x + 6 * s, y + h - (22.5 + i * 9) * s, ln, fontName="Body", fontSize=6.9 * s, fillColor=muted))

    mm = 2.835 * s
    d.add(Rect(1, 1, 52 * c, H - 2, rx=8, ry=8, fillColor=None, strokeColor=accent, strokeWidth=0.8, strokeDashArray=[3, 2]))
    d.add(String(6, H - 11 * s, "The person's device", fontName="Bold", fontSize=8 * s, fillColor=accent))
    box(4, 158 * s, 48 * c, 74 * s, "Client", ["the desktop app, or any", "MCP-capable agent", "(Claude Desktop, Gemini CLI ...)"])
    box(4, 17 * s, 48 * c, 119 * s, "Local MCP server (personal)", ["my_* tools: the person's results", "DNA file and imputation",
                                                                    "readings picked here", "never leaves the device"],
        fill=pale, stroke=accent)
    _arrow(d, 28 * c, 136 * s, 28 * c, 158 * s, accent, w=1, head=5)
    box(60 * c, 170 * s, 54 * c, 85 * s, "MCP gateway", ["Streamable HTTP, OAuth 2.1", "rate limits, metering, billing",
                                                         "routes tool calls by server"], fill=pale, stroke=accent)
    box(60 * c, 74 * s, 54 * c, 79 * s, "Hosted MCP servers (public)", ["research tools: genes, variants,",
                                                                       "drugs, traits, papers", "research data as resources"])
    box(60 * c, 6 * s, 54 * c, 57 * s, "Shared caches", ["lookups and readings written", "once, served to every client"])
    _arrow(d, 52 * c, 204 * s, 60 * c, 212 * s, accent, w=1, head=5)
    _arrow(d, 87 * c, 170 * s, 87 * c, 153 * s, accent, w=1, head=5)
    _arrow(d, 87 * c, 74 * s, 87 * c, 63 * s, accent, w=1, head=5)
    box(122 * c, 170 * s, 52 * c - 2, 85 * s, "Model router", ["the agentic loop picks a tier", "per job; the checks run in",
                                                               "the servers, not the model"], fill=pale, stroke=accent)
    for i, (a, b) in enumerate([("Tier 0: rules", "no model"), ("Tier 1: small model", "readings, routing"),
                                ("Tier 2: mid-size model", "the conversation"), ("Tier 3: large model", "deep research")]):
        box(122 * c, (125 - i * 34) * s, 52 * c - 2, 28 * s, a, [b])
    _arrow(d, 114 * c, 212 * s, 122 * c, 212 * s, accent, w=1, head=5)
    _arrow(d, 148 * c, 170 * s, 148 * c, 153 * s, accent, both=False, w=1, head=5)
    return d
