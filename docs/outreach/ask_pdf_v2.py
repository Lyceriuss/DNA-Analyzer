"""Builds docs/outreach/DNA-Analyzer_Ask_2026-11_en.pdf: what DNA-Analyzer's Ask does today, for an investor. Five pages
carry the essentials; the rest is the depth (real conversations, inheritance, the impact score, the tools and models,
under the hood, cost, the app around Ask, shipping, what is next).

Every figure comes from the code or a recorded run: the screenshots of 2026-11-27 (ask_crops.py, img/v2/, XY_1 and XX_1,
who consent; never XX_2), the impact chart (ask_charts_v2.py), the 2026-11-24 measurements (ask_tokens.json,
ask_example_turns.json, img/) and the counts read from the code below.
    python docs/outreach/ask_pdf_v2.py"""
import json
import math
import os
import sys

from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
IMG = os.path.join(HERE, "img")
V2 = os.path.join(IMG, "v2")
OUT = os.path.join(HERE, "DNA-Analyzer_Ask_2026-11_1_report.pdf")

# --- Figures read from the code and the measurements ------------------------------------------------------------------
os.chdir(ROOT)
from cluster_analysis.version import VERSION  # noqa: E402
from cluster_analysis.inheritance import gwas_impact  # noqa: E402

TOOLS = json.load(open(os.path.join(ROOT, "cluster_analysis", "explorer", "ask_tools.json"), encoding="utf-8"))
sys.path.insert(0, os.path.join(ROOT, "cluster_analysis", "explorer"))
from cluster_analysis.explorer import build as xbuild  # noqa: E402

REG = xbuild.agent_tools()
KINDS = {k: [t for t in REG if t["kind"] == k] for k in ("public", "personal", "view", "control")}
N_TOOLS = len(REG)
DBS = len(json.load(open(os.path.join(ROOT, "cluster_analysis", "explorer", "sources.json"), encoding="utf-8"))["databases"])
IMPACT = gwas_impact.summary()
TOK = json.load(open(os.path.join(HERE, "ask_tokens.json")))
AVG = TOK["average"]
PROVIDERS = ["Claude Code (the user's Claude login)", "Anthropic (Claude), API key", "OpenAI, API key", "Google Gemini, API key",
             "Mistral, API key", "OpenRouter, API key", "Any OpenAI-compatible server, API key"]
N_TESTS = 199   # python -m unittest discover -s tests, 2026-11-27

# --- Fonts and styles --------------------------------------------------------------------------------------------------
F = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Body", F + r"\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("Bold", F + r"\segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("Light", F + r"\segoeuil.ttf") if os.path.exists(F + r"\segoeuil.ttf") else TTFont("Light", F + r"\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("Ital", F + r"\segoeuii.ttf") if os.path.exists(F + r"\segoeuii.ttf") else TTFont("Ital", F + r"\ariali.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + r"\consola.ttf"))
registerFontFamily("Body", normal="Body", bold="Bold", italic="Ital", boldItalic="Bold")

INK, MUTED, TEAL, LINE, PALE = (colors.HexColor(c) for c in ("#1d2430", "#5b6472", "#0f766e", "#d5dbe3", "#eef5f4"))
SAND, BLUE, PURPLE, GREEN = (colors.HexColor(c) for c in ("#b7791f", "#2f5fb3", "#6b4fbb", "#1f8a5b"))
WIDTH = 174 * mm
S = {
    "kicker": ParagraphStyle("k", fontName="Bold", fontSize=9, leading=12, textColor=TEAL, spaceAfter=4),
    "title": ParagraphStyle("t", fontName="Bold", fontSize=25, leading=30, textColor=INK, spaceAfter=8),
    "lead": ParagraphStyle("l", fontName="Light", fontSize=12.4, leading=18, textColor=INK, spaceAfter=9),
    "h1": ParagraphStyle("h1", fontName="Bold", fontSize=17, leading=22, textColor=INK, spaceBefore=2, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Bold", fontSize=11.4, leading=15, textColor=TEAL, spaceBefore=9, spaceAfter=3),
    "p": ParagraphStyle("p", fontName="Body", fontSize=9.7, leading=14, textColor=INK, spaceAfter=6, alignment=TA_LEFT),
    "point": ParagraphStyle("pt", fontName="Body", fontSize=9.6, leading=13.8, textColor=INK, spaceAfter=0),
    "li": ParagraphStyle("li", fontName="Body", fontSize=9.6, leading=13.8, textColor=INK, leftIndent=12, bulletIndent=2, spaceAfter=3),
    "cell": ParagraphStyle("c", fontName="Body", fontSize=8.6, leading=11.5, textColor=INK),
    "cellb": ParagraphStyle("cb", fontName="Bold", fontSize=8.6, leading=11.5, textColor=INK),
    "note": ParagraphStyle("n", fontName="Body", fontSize=8.2, leading=11.4, textColor=MUTED, spaceAfter=6),
    "big": ParagraphStyle("b", fontName="Bold", fontSize=20, leading=23, textColor=TEAL),
    "small": ParagraphStyle("s", fontName="Body", fontSize=8.3, leading=11.2, textColor=MUTED),
}
for k in ("h1", "h2", "kicker", "title"):
    S[k].keepWithNext = 1


def code(t):
    return f'<font name="Mono" size="8.4">{t}</font>'


def P(t, s="p"):
    return Paragraph(t, S[s])


def bullets(items):
    return [Paragraph(t, S["li"], bulletText="\u2022") for t in items]


def table(rows, widths, head=True):
    data = [[Paragraph(c, S["cellb" if (head and i == 0) else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
          ("TOPPADDING", (0, 0), (-1, -1), 4.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if head:
        st += [("BACKGROUND", (0, 0), (-1, 0), PALE), ("LINEBELOW", (0, 0), (-1, 0), 0.8, TEAL)]
    t.setStyle(TableStyle(st))
    return t


def picture(name, width=WIDTH, caption=None, max_h=None, folder=V2, flat=False):
    path = os.path.join(folder, name)
    w, h = PILImage.open(path).size
    if max_h and width * h / w > max_h:
        width = max_h * w / h
    img = Image(path, width=width, height=width * h / w)
    img.hAlign = "LEFT"
    framed = Table([[img]], colWidths=[width + 2])
    framed.hAlign = "LEFT"
    framed.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    out = [framed]
    if caption:
        out += [Spacer(1, 3), P(caption, "note")]
    return out if flat else KeepTogether(out)


def chart(name, width=WIDTH, caption=None):
    path = os.path.join(IMG, name) if os.path.exists(os.path.join(IMG, name)) else os.path.join(V2, name)
    w, h = PILImage.open(path).size
    img = Image(path, width=width, height=width * h / w)
    img.hAlign = "LEFT"
    return KeepTogether([img] + ([Spacer(1, 2), P(caption, "note")] if caption else []))


def numbers(items):
    cells = [[Paragraph(a, S["big"]) for a, _ in items], [Paragraph(b, S["small"]) for _, b in items]]
    w = WIDTH / len(items)
    t = Table(cells, colWidths=[w] * len(items))
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 1),
                           ("LINEABOVE", (0, 0), (-1, 0), 1.4, TEAL)]))
    return t


def point(n, title, body):
    num = Paragraph(f'<font name="Bold" size="17" color="#0f766e">{n}</font>', S["p"])
    txt = [Paragraph(f'<font name="Bold" size="10.8">{title}</font>', S["point"]), Spacer(1, 2), Paragraph(body, S["point"])]
    t = Table([[num, txt]], colWidths=[10 * mm, WIDTH - 10 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 7.5)]))
    return t


def callout(title, body):
    t = Table([[[Paragraph(f'<font name="Bold" size="10.4" color="#0f766e">{title}</font>', S["point"]), Spacer(1, 3),
                 Paragraph(body, S["point"])]]], colWidths=[WIDTH])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PALE), ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
                           ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    return t


def chain():
    """The five steps of a question, as linked chips."""
    W, H = WIDTH, 21 * mm
    d = Drawing(W, H)
    steps = [("Ask", "a plain question, in", "the person's own words"),
             ("Read and plan", "the model says how it", "read it, and its plan"),
             ("Your DNA", "read on the computer,", "drawn for the person"),
             ("Research", "public studies and", "databases, by tool"),
             ("Checked answer", "every source and figure", "traced before it shows")]
    n, gap = len(steps), 5 * mm
    w = (W - gap * (n - 1)) / n
    for k, (t, l1, l2) in enumerate(steps):
        x = k * (w + gap)
        fill = TEAL if k == n - 1 else PALE
        d.add(Rect(x, 2, w, H - 4, rx=6, ry=6, fillColor=fill, strokeColor=TEAL, strokeWidth=0.8))
        tc = colors.white if k == n - 1 else INK
        sc = colors.HexColor("#d9f0ec") if k == n - 1 else MUTED
        d.add(String(x + 7, H - 15, f"{k + 1}  {t}", fontName="Bold", fontSize=9, fillColor=tc))
        d.add(String(x + 7, H - 28, l1, fontName="Body", fontSize=7.3, fillColor=sc))
        d.add(String(x + 7, H - 38, l2, fontName="Body", fontSize=7.3, fillColor=sc))
        if k < n - 1:
            ax = x + w + 1
            d.add(Polygon([ax, H / 2 + 4, ax + gap - 2, H / 2, ax, H / 2 - 4], fillColor=TEAL, strokeColor=TEAL))
    return d


def diagram():
    """One question, in layers: the app, the agent engine with its guardrails, the two data stores, the model the user
    connected and the research sources, with the line nothing personal crosses in Restricted mode."""
    W, H = WIDTH, 80 * mm
    d = Drawing(W, H)
    GREY = colors.HexColor("#9aa5b1")

    def box(x, y, w, h, title, lines, fill=colors.white, stroke=LINE, first=None):
        d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
        d.add(String(x + 7, y + h - 13, title, fontName="Bold", fontSize=8.6, fillColor=INK))
        rows = ([(first, TEAL)] if first else []) + [(ln, MUTED) for ln in lines]
        for k, (ln, col) in enumerate(rows):
            d.add(String(x + 7, y + h - 25 - k * 9.6, ln, fontName="Body", fontSize=7.4, fillColor=col))

    def arrow(x1, y1, x2, y2, both=True):
        d.add(Line(x1, y1, x2, y2, strokeColor=TEAL, strokeWidth=1.2))
        for (xa, ya, xb, yb) in ([(x1, y1, x2, y2)] + ([(x2, y2, x1, y1)] if both else [])):
            a = math.atan2(yb - ya, xb - xa)
            d.add(Polygon([xb, yb, xb - 5.5 * math.cos(a - 0.45), yb - 5.5 * math.sin(a - 0.45),
                           xb - 5.5 * math.cos(a + 0.45), yb - 5.5 * math.sin(a + 0.45)], fillColor=TEAL, strokeColor=TEAL))

    dev = 112 * mm
    d.add(Rect(1, 1, dev, H - 2, rx=9, ry=9, fillColor=colors.HexColor("#f7fbfa"), strokeColor=TEAL, strokeWidth=1,
               strokeDashArray=[4, 2]))
    d.add(String(8, H - 13, "ON THE PERSON'S COMPUTER", fontName="Bold", fontSize=8, fillColor=TEAL))
    cx = 118 * mm
    d.add(Rect(cx, 1, W - cx - 1, H - 2, rx=9, ry=9, fillColor=None, strokeColor=GREY, strokeWidth=0.8, strokeDashArray=[4, 2]))
    d.add(String(cx + 7, H - 13, "OUTSIDE SERVICES", fontName="Bold", fontSize=8, fillColor=MUTED))
    box(5 * mm, 59 * mm, 74 * mm, 12 * mm, "Ask, in the app", ["asks, streams every step live, draws the answer"])
    box(83 * mm, 59 * mm, 25 * mm, 12 * mm, "Restricted", ["mode: on"], fill=PALE, stroke=TEAL)
    ey, eh = 22 * mm, 29 * mm
    box(5 * mm, ey, dev - 9 * mm, eh, f"Agent engine: one question, {N_TOOLS} tools, guardrails", [], fill=PALE, stroke=TEAL)
    steps = ["read the question, state a plan", "resolve the names", "read the person's results", "research what's missing",
             "draw the explorer's views", "answer, checked by guardrails", "pick the person's readings", "save for follow-ups"]
    for k, t in enumerate(steps):
        col, row = k // 4, k % 4
        x = 5 * mm + 8 + col * 50 * mm
        y = ey + eh - 27 - row * 10.6
        d.add(String(x, y, str(k + 1), fontName="Bold", fontSize=8, fillColor=TEAL))
        d.add(String(x + 9, y, t, fontName="Body", fontSize=7.6, fillColor=INK))
    box(5 * mm, 4 * mm, 49 * mm, 12 * mm, "The person's data", ["DNA, imputed calls, results"])
    box(59 * mm, 4 * mm, 49 * mm, 12 * mm, "Public research data", ["bundle, references, cache"])
    box(cx + 3 * mm, ey, W - cx - 6 * mm, eh, "The model they connected", ["Claude, GPT, Gemini, Mistral,", "OpenRouter or their own server",
                                                                          "on their own account"], first="the question and tool calls")
    box(cx + 3 * mm, 4 * mm, W - cx - 6 * mm, 15 * mm, "Research sources", ["Europe PMC, NCBI, Ensembl ..."],
        first="public names only")
    arrow(30 * mm, 59 * mm, 30 * mm, ey + eh)
    arrow(dev - 4 * mm, ey + eh / 2, cx + 3 * mm, ey + eh / 2)
    arrow(29 * mm, 16 * mm, 29 * mm, ey)
    arrow(83 * mm, 16 * mm, 83 * mm, ey)
    arrow(108 * mm, 10 * mm, cx + 3 * mm, 10 * mm)
    d.add(String(dev - 6, 6, "in Restricted mode nothing personal crosses this line", fontName="Bold", fontSize=6.4,
                 fillColor=TEAL, textAnchor="end"))
    return d


class Mark:
    def __init__(self, name):
        self.name = name


def tool_rows(kind):
    return [[f"<b>{t['abbr']}</b>", f"<b>{t['label']}</b>", t.get("what", "")] for t in KINDS[kind]]


story = []

story.append(Mark("cover"))
# === Page 1 ===========================================================================================================
story += [
    P(f"DNA-ANALYZER \u00b7 ASK \u00b7 VERSION {VERSION} \u00b7 NOVEMBER 2026", "kicker"),
    P("We built it: a person asks their own genome a question, and gets an answer they can check", "title"),
    P("DNA-Analyzer reads a consumer DNA test on the person's own computer. Its Ask tab answers questions about it in plain "
      "language, from public research, through the AI model the person connects. Medicines, cancer risk, a child two "
      "parents could have: every answer shows the person's own results, the studies behind them, how much the evidence "
      "says, and what it can't tell. By default no result leaves the computer.", "lead"),
    picture("start.png", caption="The Ask tab as a person opens it: the question box with Restricted mode and the "
            "Inheritance switch, the connected model (Claude Code), suggestions and earlier questions, and on the right every "
            "research source and tool Ask can use, each lighting up while it works."),
    Spacer(1, 8),
    numbers([(str(N_TOOLS), "tools the model works through: it can't do anything else"), (str(DBS), "public research databases behind every fact"),
             ("7", "ways to connect a model: Claude, OpenAI, Gemini, Mistral, OpenRouter, your own server"),
             (f"${AVG['actual']:.2f}", f"a typical question at API prices, measured over {TOK['turns']} questions")]),
    Spacer(1, 9), chain(), PageBreak()]

story.append(Mark("built"))
# === Pages 2-3: what we built =========================================================================================
story += [
    P("What we built", "h1"),
    P("Everything here runs today in the app; the rest of the document shows each point with real screenshots, the code "
      "behind it and the measurements.", "note"), Spacer(1, 3),
    point(1, "It answers real questions about a real genome",
          "Ask sits inside DNA-Analyzer, which reads a MyHeritage, 23andMe or AncestryDNA file, imputes the positions the "
          "chip didn't measure against the 1000 Genomes reference panel, and analyses the result against public research. "
          "A person asks in their own words; the model states how it read the question and its plan, works through the "
          f"app's {N_TOOLS} tools, and answers with the person's own results, the studies, and what the evidence can't say. "
          "Follow-ups continue the conversation."),
    point(2, "Private by design, and the person decides",
          "Restricted mode is on by default: the model gets the question and public research only, and the person's results "
          "are drawn on their own screen. Turned off, the interpreted results for the items a question touches go to the "
          "person's own model account (\u201cCYP2C19: normal metaboliser\u201d), never the DNA file. The switch, the "
          "explanation and the EU data-protection basis sit right above the question box."),
    point(3, "Answers that can be checked",
          "Every tool result is written to a ledger. Before an answer is shown the server checks it: each citation must be "
          "one a tool returned, each highlighted figure must appear in its source, clinical-advice wording is refused, and an "
          "answer that promised areas it didn't read is sent back. The person sees how many times that happened."),
    point(4, "It says how much a result says",
          f"Every one of the {IMPACT['all']['traits']:,} trait scores carries an impact level: the share of the differences "
          f"between people that the study's strongest variants explain. Median {IMPACT['all']['median']}%; {IMPACT['all']['levels']['high']} "
          "traits are high (8% or more). Height: 35.5%, high. A general cancer score: 0.3%, little. The chip sits next to "
          "every result, in the tabs and in Ask."),
    point(5, "Families: what a child of two people could inherit",
          "Pick an XX and an XY profile and ask about a child: height, cancer scores, weight, lean mass, conditions, "
          "medicine genes. Ask draws where each parent sits and the range a child would land in, 8 in 10 and 98 in 100, "
          "from Mendel's rules over every variant of the study; the X chromosome is inherited as it really is."),
    point(6, "The person's own model, on their own account",
          "Claude Code with the person's Claude login, or an API key for Anthropic, OpenAI, Google Gemini, Mistral, "
          "OpenRouter or any OpenAI-compatible server. Keys are stored encrypted for the Windows user. The tools, the "
          "checks and the privacy rules stay in the app, so they hold whichever model answers."),
    point(7, "Cheap, quick and live",
          f"A question costs about ${AVG['actual']:.2f} at API prices ({TOK['turns']} measured), "
          f"{AVG['opus_no_cache_raw_tools'] / AVG['actual']:.0f} times less than a naive build, because of prompt caching, "
          "compact tool results, the right model per job and readings written once for everyone. Every step streams to the "
          "screen as it runs; a question keeps going when the person switches tab."),
    point(8, "Built to ship",
          f"A Windows installer and a Linux package; a signed update feed that delivers new research data without a new "
          f"installer; a privacy page; {N_TESTS} automated tests; release workflows for GitHub. The research tools also run "
          "as an MCP server, locally and as a remote server behind OAuth 2.1, so other agents can use them."),
    Spacer(1, 4),
    callout("What changed since the November 24 document",
            "That document described Ask as a design with plans. Since then: Restricted mode and the in-app GDPR explanation; "
            "seven model providers instead of one; Ask reads a child's predicted traits from two parents; the impact level on "
            "every trait; the X chromosome inherited as it really is; sealed forecasts tested against a real child; a PDF of "
            "any conversation; four new tools; a signed update system and release workflows."),
    PageBreak()]

story.append(Mark("question"))
# === Page 4: a question, start to finish ===============================================================================
story += [
    P("A question, start to finish", "h1"),
    P("XY_1 (who consents to his results being shown) asks which medicines he should be careful about. Within seconds the "
      "model's reading of the question and its plan appear; then each step as it runs, tagged by what it touches: "
      "<b>YOUR DNA</b> (read on the computer), <b>RESEARCH</b> (public facts), <b>VIEW</b> (an explorer view). On the right, "
      "the sources and tools light up while they are used, and the running cost counts up."),
    picture("med_working.png", caption="Mid-question: the plan (overview of the medicine genes, then the top hits, then the "
            "guidelines), the steps so far, 69,162 tokens read from the cache for 8 new ones, $0.055 so far. ClinPGx, CPIC and "
            "ChEMBL are being read; the MO tool (Your medicines overview) is running."),
    Spacer(1, 6),
    P("The answer opens with a summary based on his DNA: seven genes with guideline results (CYP2B6, NAT2, UGT1A1, VKORC1, "
      "G6PD, HLA-B, NR1I2) bearing on about 25 medicines. Each guideline that applies to him gets a card with the "
      "guideline's own wording. Then the evidence in more detail, and what this can't tell: for 220 medicines the "
      "guidance depends on genes a genotyping chip can't read reliably, and those results are unknown, not normal."),
    P("Then he asks a follow-up in his own words: <i>\u201cThis is all confusing to me, could you give me an example of what "
      "dose I should be expected to use?\u201d</i> Ask doesn't give a dose. It reads his three strongest results and says "
      "what the guidelines list for people with his genotype, as facts about the guideline:"),
    picture("med_dose.png", width=150 * mm, caption="The follow-up's evidence: CPIC's and DPWG's wording for CYP2B6 *1/*6 "
            "(efavirenz), NAT2 *5/*5 (hydralazine) and sertraline, each sentence tied to its ClinPGx record, and \u201cWhat this "
            "can't tell you\u201d: the evidence is about groups of people, not an exact dose for one person."),
    PageBreak()]

story.append(Mark("privacy"))
# === Page 5: privacy ===================================================================================================
story += [
    P("Privacy you can see, and switch", "h1"),
    P("Genetic data is a special category of personal data under the GDPR. DNA-Analyzer treats it that way in the product "
      "itself, not in a policy document: the DNA file never leaves the computer, and what the model may see is one switch "
      "above the question box, explained where it is used."),
]
priv = picture("privacy.png", width=104 * mm, caption="The panel above the question box, unfolded: the connected model and "
               "its company, the two modes side by side, what is never accessible, a child's results, and the GDPR basis.", flat=True)
side = [table([["", "The model receives"],
               ["<b><font color='#1f8a5b'>Restricted mode on</font></b><br/>(the default)",
                "the question and public research only; personal tools return only the kind of result shown"],
               ["<b><font color='#b7791f'>Restricted mode off</font></b>",
                "also the interpreted results for the items the question names: \u201cCYP2C19 normal metaboliser\u201d, "
                "\u201cLDL cholesterol: Top 20% \u00b7 higher\u201d"],
               ["<b>Never</b>", "the DNA file, results the question didn't name, the person's name or profile id"]],
              [24 * mm, 41 * mm]),
        Spacer(1, 8),
        P("<b>The trade-off is stated.</b> With Restricted mode on, the answer is much weaker: the model can only explain "
          "the research in general, and the app places the person's results next to it. The panel says so in a yellow box."),
        P("<b>A child's results</b> follow the same switch, and leave only as bands and odds (\u201cTop 24% \u00b7 taller\u201d, "
          "\u201c1 in 4\u201d), with the parents called \u201cthe XX parent\u201d and \u201cthe XY parent\u201d.")]
t = Table([[priv, side]], colWidths=[108 * mm, WIDTH - 108 * mm])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 6)]))
story += [t, Spacer(1, 6),
          callout("Where the line is, in law and in code",
                  "Explicit consent for genetic data (GDPR Art. 9(2)(a)): Restricted mode stays on until the person turns it "
                  "off, and turning it back on stops sending from the next question (Art. 7(3)). Only what a question needs "
                  "is sent (Art. 5(1)(c)). The explanation also cites the household exemption (Art. 2(2)(c)) for running it for "
                  "oneself and one's family. "
                  "The public research tools never read personal data: an automated test checks every one of them."),
          PageBreak()]

story.append(Mark("families"))
# === Page 5: families and how much a result says ======================================================================
story += [
    P("Families, and how much a result says", "h1"),
    P("Two parents pick their profiles and ask about a child. Ask works the child out from both parents' variants, by "
      "Mendel's rules, and draws it as the Inheritance tab does: each parent's mark, the child's most likely place, and the "
      "fields 8 in 10 and 98 in 100 children would land in. Next to every result sits how much that score can say at all."),
    picture("child_height_top.png", caption="\u201cHow tall would a child of ours be?\u201d XX_1 and XY_1 (both consenting) sit "
            "at Top 23% and Top 25%; their child is most likely Top 24% \u00b7 taller, with 8 in 10 children between Bottom 41% "
            "and Top 5%. The green chip: the height study's strongest variants explain 35.5% of the differences between people, "
            "more than for 99% of traits."),
    Spacer(1, 4),
    chart("impact.png", caption=f"The same measure for every trait. Most explain little: the median is {IMPACT['all']['median']}%. "
          "So a \u201cTop 5%\u201d on a little-impact trait and on a high-impact one are different statements, and the app "
          "says which."),
    PageBreak()]

story.append(Mark("contents"))
# === Contents ==========================================================================================================
story += [
    P("In the rest of the document", "h1"),
    table([["Part", "What it shows"],
           ["Three real conversations", "Medicines with a follow-up; cancer risk and a lung-cancer follow-up; a child of two "
                                        "parents. Screenshots, the tools each used, time and cost."],
           ["How much a score says", "The GWAS impact score for every trait: how it is computed and its spread."],
           [f"The {N_TOOLS} tools", "Every tool with its letter logo and what it returns."],
           ["Models and accounts", "Seven ways to connect a model, and how the app stays the same whichever answers."],
           ["Under the hood", "The flow of a question, the guardrails, live streaming, the PDF report, follow-ups."],
           ["The technical foundation", "Pipeline, imputation and its measured accuracy, trait models, impact, inheritance, "
                                        "sealed forecasts, the agent, privacy, interfaces, verified updates: methods and formulas."],
           ["Cost", "What a question costs, measure by measure."],
           ["Production compatible", "The hosted architecture, the cloud mapping, and the remote MCP server that is built."],
           ["Shipping", "Installer, signed updates, privacy page, tests, release workflows."],
           ["Appendix", "Methods and where each figure comes from."]],
          [48 * mm, WIDTH - 48 * mm]),
    Spacer(1, 12)]

story.append(Mark("conv1"))
# === Conversation 1: medicines =========================================================================================
story += [
    P("Conversation 1: medicines", "h1"),
    P("The first question of “A question, start to finish”, as it finished. The model's plan had three steps; the check sent the answer back "
      "twice before it was shown (\u201cEvery step (4) \u00b7 2 sent back\u201d), and each time it came back complete. "
      "The cards are <i>readings</i>: a small model wrote one for every result a guideline describes, once, for everyone, "
      "without knowing whose genome it is; this computer picked the ones for XY_1. Wording is enforced, not hoped for: the "
      "check refuses an answer that tells the person to take, stop or change anything."),
    picture("med_followup.png", caption="The follow-up while it runs: the model read it as a request for what the guidelines "
            "list, not a personal dose, and planned three reads of his results (efavirenz, hydralazine, sertraline). 37,616 "
            "tokens from the cache for 4 new ones; $0.037 at this point.", max_h=55 * mm),
    Spacer(1, 6),
    KeepTogether(table([["", "First question", "Follow-up"],
           ["Asked", "\u201cWhat medicines should I be careful about using?\u201d", "\u201cCould you give me an example of what dose I "
            "should be expected to use?\u201d"],
           ["Tools", "MO (medicines overview), YM (one medicine)", "YM three times"],
           ["Sources lit", "ClinPGx, CPIC, ChEMBL, the model", "ClinPGx, CPIC, ChEMBL, the model"],
           ["Time and cost", "34.4 s \u00b7 89,513 tokens from cache, 10 new, 530 out \u00b7 $0.063", "$0.037 when the screenshot was taken, still working"],
           ["What it won't do", "give a personal risk", "give a dose: it reports what CPIC lists for the genotype"]],
          [27 * mm, 72 * mm, WIDTH - 99 * mm])),
    PageBreak()]

story.append(Mark("conv2"))
# === Conversation 2: cancer ============================================================================================
story += [
    P("Conversation 2: \u201cWhich cancer is most likely to kill me?\u201d", "h1"),
    P("A blunt question, as people ask them. The model's reading says what a genome can and can't answer: inherited "
      "predisposition, not mortality. It looks up what the explorer holds (EH), reads XY_1's cancer scores (YS), and "
      "explains the strongest drivers from public gene and variant facts."),
    picture("cancer_working.png", caption="Working: Open Targets, the GWAS and PGS Catalogs, IARC and the European Code "
            "Against Cancer are lit; the plan is visible before the research starts."),
    Spacer(1, 5),
    picture("cancer_cards.png", caption="Part of the answer: one card per score worth attention, each saying in the first line "
            "what else drives that cancer (tobacco smoke, solar radiation) and that the score covers inherited variants only."),
    picture("cancer_footer.png", caption="The footer of every answer: the model, the time (32.9 s), the tokens (145,979 from "
            "cache), the cost ($0.060), and what left the computer. Below it, follow-ups the model suggests."),
    CondPageBreak(90 * mm),
    P("The follow-up: the lung-cancer score", "h2"),
    P("Asked why the lung score is high, the model reads the two variants behind it and draws \u201cHow it ties together\u201d: "
      "the question's parts on the left, XY_1's genes and variants in the middle (coloured by his call), the studies on the "
      "right. It says what it did <i>not</i> find: the GWAS records it retrieved for the HLA-region variant are about "
      "eosinophil count and fatty acids, not lung cancer, so it doesn't claim a mechanism."),
    picture("lung_web.png", width=110 * mm, caption="How it ties together: lung-cancer score, the CLPTM1L region and the "
            "HLA-region variant, linked to the two studies that support them."),
    picture("lung_evidence.png", caption="The evidence, and what it means: a score from two variants is coarse; it leaves out "
            "smoking, age and rare high-risk variants, and says nothing absolute about getting the disease. 124 s, $0.053, plus "
            "$0.0010 for readings written once for everyone."),
    PageBreak()]

story.append(Mark("conv3"))
# === Conversation 3: a child ===========================================================================================
story += [
    P("Conversation 3: a child of two people", "h1"),
    P("With the Inheritance switch on and two profiles picked (XX_1 and XY_1, both consenting), Ask answers about a child "
      "they could have. The child is worked out on the computer from both parents' variants; it is no person, so it needs "
      "no consent of its own, and Restricted mode decides for it as for everything else."),
    picture("child_height.png", caption="\u201cHow tall would a child of ours be?\u201d The model calls CSO (a child's scales and "
            "odds) and SBT (the study behind a trait). Both parents sit on the taller side (Top 23% and Top 25%), so the "
            "child's centre does too: Top 24% \u00b7 taller, with 8 in 10 children between Bottom 41% and Top 5%. The impact "
            "chip says how much this score says: 35.5%, high. 26.9 s, $0.039.", max_h=160 * mm),
    PageBreak(),
    P("Several traits in one question", "h2"),
    P("<i>\u201cWhat about cancer? Assuming it's a girl, what would her DNA say about her weight, and if it's a boy, his "
      "muscle mass?\u201d</i> One question, six traits, each with its own scale, the two parents' marks, the child's "
      "fields and the impact chip. The low-impact cancer scores (0.3%) and the modest weight and lean-mass ones (5.7\u20137.8%) "
      "are visibly different kinds of statement."),
    picture("child_cancer.png", max_h=175 * mm, caption="The child's general cancer score (0.3% impact, little), bladder and skin "
            "cancer, BMI and weight: each parent's position, the child's most likely place and its 80% and 98% ranges."),
    PageBreak(),
    picture("child_weight.png", caption="Further down: birth weight and lean mass, then how it ties together (each trait to its "
            "study) and the evidence, including where the parents pull in opposite directions (BMI) and why the range is "
            "wide. Lean mass is a position for lean mass in general, \u201cnot muscle strength or the response to "
            "training\u201d."),
    Spacer(1, 6),
    callout("Tested against a real child",
            "A prediction is only worth something if it is tested. Before a real child's DNA was added, the app sealed its "
            "forecast from the parents with a SHA-256 hash in an append-only ledger; the check refuses a forecast that changed "
            "or was made after the child was added. The first check found three flaws in the method, now being fixed. The "
            "child's results stay private."),
    PageBreak()]

story.append(Mark("impact"))
# === Impact ============================================================================================================
A = IMPACT["all"]
story += [
    P("How much a score says", "h1"),
    P("A polygenic score can rank someone in the top 5% of a trait and still say almost nothing, because the variants behind "
      "it explain little of why people differ. So every trait carries an <b>impact</b> score: the share of the differences "
      "between people that the study's strongest (lead) variants explain, computed the same way for every trait from each "
      "variant's p-value and the study's size (\u03c7\u00b2/N, summed over lead variants)."),
    chart("impact.png", caption=f"{A['traits']:,} traits scored (44 left without a figure: brain-scan maps, multi-trait analyses, "
          f"sums past 50%). Median {A['median']}%, mean {A['mean']}%; half fall between {A['p25']}% and {A['p75']}%."),
    table([["Level", "Impact", "Traits", "Examples"],
           ["High", "8% and over", f"{A['levels']['high']}", "height (35.5%), lean mass is close (7.8%)"],
           ["Modest", "3 to 8%", f"{A['levels']['modest']:,}", "BMI (6.3%), weight (5.7%)"],
           ["Little", "under 3%", f"{A['levels']['little']:,}", "general cancer (0.3%), bladder cancer (0.3%), birth weight (1.7%)"]],
          [22 * mm, 26 * mm, 18 * mm, WIDTH - 66 * mm]),
    Spacer(1, 6),
    P(f"Measurements (height, blood values) have a median of {IMPACT['measurements']['median']}%; case-control studies "
      f"(diseases) {IMPACT['case_control']['median']}%. For the familiar traits the app also quotes what the study's own "
      "paper says, found by a sweep of Europe PMC and NCBI full texts, and kept only when the quote and the figure are in the "
      "paper. The level orders what to care about first, in Biomarkers, Inheritance and Ask alike."),
    PageBreak()]

story.append(Mark("tools"))
# === Tools =============================================================================================================
tbl = table([["", "Tool", "What it returns"]] + tool_rows("public") + tool_rows("personal") + tool_rows("view") + tool_rows("control"),
            [12 * mm, 42 * mm, WIDTH - 54 * mm])
story += [
    P(f"The {N_TOOLS} tools, and what the model sees", "h1"),
    P(f"The model can only call the app's tools: {len(KINDS['public'])} look up research, {len(KINDS['personal'])} read the "
      f"person's DNA, {len(KINDS['view'])} draw a view, and 2 frame every answer. Each has a letter logo, shown in the Ask "
      "panel and documented in the app's Sources and documentation tab."),
]
story += [tbl, PageBreak()]

story.append(Mark("models"))
# === Models ============================================================================================================
story += [
    P("Models and accounts", "h1"),
    P("One decision runs through the design: the model is a guest, the app is the host. Tools, data, the privacy rules and "
      "the answer checks live in the app; the model reasons and calls tools. That keeps the model replaceable and the "
      "privacy line the same whichever company answers."),
    picture("models.png", width=120 * mm, caption="The model picker: the person's own Claude login through Claude Code, or "
            "an API key for six providers. A tick marks the ones already connected."),
    Spacer(1, 4),
    table([["Connection", "How it works"],
           ["Claude Code", "the person's Claude plan: the app runs Claude Code with only its own tools (over MCP); usage is on "
                           "their plan, and the tab shows what the same question would cost at API prices"],
           ["Anthropic API key", "the Messages API in the app's own loop, with prompt caching"],
           ["OpenAI, Gemini, Mistral, OpenRouter, any compatible server",
            "one OpenAI-compatible client, no extra SDK: the same tools, the same checks; the person picks the model from "
            "the provider's own list"],
           ["Keys", "encrypted for the Windows user (DPAPI) or, on Linux, a file only the owner can read; no endpoint ever "
                    "returns a key; Delete everything removes them"]],
          [42 * mm, WIDTH - 42 * mm]),
    Spacer(1, 6),
    P("Readings, the cards under each answer, are written once per possible result by the cheapest capable model, "
      "without knowing whose genome it is, and picked on the computer for the person. A reading costs a fraction of a cent "
      "once, for every future person with that result."),
    PageBreak()]

story.append(Mark("hood"))
# === Under the hood ====================================================================================================
story += [
    P("Under the hood", "h1"),
    P("Ask is a tool-using agent with the rules on the app's side (the diagram on page 4). The model works through the "
      "fixed set of tools served by the agent engine on the person's computer and ends by calling an answer tool, which "
      "the engine checks. Then the engine adds the person's readings and saves the turn for follow-ups."),
    P("The guardrails", "h2"),
    table([["Check", "What it refuses"],
           ["Citations", "a source the tools didn't return in this conversation"],
           ["Figures", "a highlighted number that doesn't appear in the source it cites"],
           ["Wording", "clinical advice: take, stop, change, \u201csee a doctor\u201d; results are risk and evidence"],
           ["Coverage", "an answer that names areas its plan promised but never read; a question about what works answered "
                        "without research by genotype"],
           ["Privacy", "a personal result in a highlight unless it reached the model with Restricted mode off; any pair result "
                       "with a genotype, a variant id or a name"]],
          [26 * mm, WIDTH - 26 * mm]),
    Spacer(1, 4),
    P("A failed check goes back to the model with the reasons; the person sees \u201csent back\u201d in the step list.", "note"),
    KeepTogether([
        P("Live, and asynchronous", "h2"),
        P("A question runs as a background job: every step streams to the screen as it happens, a question keeps running "
          "when the person switches tab or reloads, the tab shows a dot while one is active, and Stop ends it at any point. "
          "Lookups the model asks for together run side by side:"),
        chart("timeline.png", width=140 * mm, caption="Measured: one research-agent question, 29 tool calls in 178 s, with up "
              "to four lookups in flight at once (run of 19 November).")]),
    P("Every conversation as a PDF", "h2"),
    P("Each answer has <b>Save as PDF</b>: the conversation up to that question, with every tool by its letter logo and the "
      "databases it read, the checks that sent it back and why, the cited sources, the impact of each trait, and the tokens "
      "and cost. It is made on the computer (no service involved) and states on its first page that it contains personal "
      "genetic results."),
    P("Follow-ups", "h2"),
    P("A follow-up sends the earlier questions, the readings and plans, the tool calls with their public arguments and the "
      "model's own explanations, never the person's results or anything shown only on their screen. The ledger carries over, "
      "so a paper cited earlier isn't fetched again."),
]

story.append(Mark("cost"))
# === Cost ==============================================================================================================
story += [
    PageBreak(),
    P("What a question costs", "h1"),
    P(f"A question re-reads a lot: the instructions, {N_TOOLS} tool definitions and every tool result so far go back on each "
      f"step, about {AVG['tokens_in'] / 1000:.0f}k input tokens a question against {AVG['tokens_out']:.0f} output tokens. So the "
      "measures go where the tokens are."),
    chart("waterfall.png", width=140 * mm, caption=f"Measured over {TOK['turns']} questions on 24 November at Anthropic's API "
          "prices: from a naive build to the real one."),
    KeepTogether([table([["Question (27 November)", "Time", "Tokens from cache", "Cost"],
           ["Which medicines should I be careful about?", "34.4 s", "89,513", "$0.063"],
           ["Which cancer is most likely to kill me?", "32.9 s", "145,979", "$0.060"],
           ["Why is my lung-cancer score high? (follow-up)", "124 s", "124,432", "$0.053 + $0.0010 readings"],
           ["How tall would a child of ours be?", "26.9 s", "87,849", "$0.039"]],
          [80 * mm, 20 * mm, 32 * mm, WIDTH - 132 * mm]),
    P("On Claude Code the person's plan pays; the tab shows the API price of the same question.", "note")]),
    PageBreak()]

story.append(Mark("app"))
# === The app around Ask ================================================================================================
story += [
    P("The app around Ask", "h1"),
    P("Ask answers from results the app has already worked out on the computer. Each tab is a view of the same person, "
      "and each is something Ask can read with one tool."),
    table([["Tab", "What it shows", "Ask reads it with"],
           ["Home", "the person's file, the imputation and its own accuracy check: for XY_1, 584,626 measured positions, "
                    "5.7 million confident imputed calls, 98.9% of hidden test positions right", "\u2014"],
           ["Clusters", "health themes as networks of genes (cancer, fertility, muscle, nutrition), coloured by the person's "
                        "calls; lab-test and fitness scores", "YC, YS, CF"],
           ["Medicines", "CPIC and DPWG guidelines, ClinPGx annotations, drug labels, star alleles", "MO, YM, DG"],
           ["Gene pathway", "a gene's chemical lifecycle from Reactome, with the person's variants on its steps", "GP, PF"],
           ["Biomarkers", f"the person's place on {IMPACT['all']['traits']:,}+ GWAS traits, each with its impact level", "YT, SBT"],
           ["Inheritance", "a child of any XX and XY pair: traits, conditions (recessive, dominant, X-linked), single-gene "
                           "traits and medicine genes as odds; Predicted vs actual for a real child", "CSO, IR"],
           ["Sources and documentation", f"the {DBS} databases with versions, Ask's tools, what leaves the computer", "\u2014"]],
          [30 * mm, 112 * mm, WIDTH - 142 * mm]),
    Spacer(1, 6),
    P("Imputation, plainly", "h2"),
    P("A chip measures about 600,000 positions. Imputation compares them with the full genomes of 3,202 people in the 1000 "
      "Genomes Project, finds who shares each stretch of DNA, and reads the positions in between from them. Each person's own "
      "file is the test: every tenth measured position is hidden, imputed as if never read, and compared with the real "
      "answer, and the confidence tiers come from that check. Single-variant findings use only the calls that check rates "
      "highly; a rare variant that matters is shown as \u201cnot detected, not excluded\u201d rather than as a clean result."),
    P("Families and the X chromosome", "h2"),
    P("Profiles can name their parents, so a parent and child are never paired as a couple. On the X chromosome a son gets "
      "only his mother's X and a daughter one from each parent; men are counted on the 0/2 scale and each person is ranked "
      "against their own sex. Predictions for a daughter and a son are made separately where the X matters."),
    PageBreak()]

story.append(Mark("shipping"))
# === Shipping ==========================================================================================================
story += [
    P("Shipping", "h1"),
    table([["Part", "State on 27 November"],
           ["Windows installer", "per-user, no administrator rights; desktop and Start-menu entries; starts on a \u201cStarting\u201d "
                                 "page and stops by itself when its windows are closed; an update keeps the people and results"],
           ["Linux", "a self-contained tarball with its own Python and Java; installs into the user's home"],
           ["Updates", "a feed signed with our own Ed25519 key; the app checks the signature and every file's checksum before "
                       "anything changes; research data, references and the imputation data update on their own, with a "
                       "one-step rollback and Recompute for people added on older data"],
           ["Privacy", "a privacy page in the app (Sources and documentation) and as the installer's first page: what stays on "
                       "the computer and every way information leaves it"],
           ["Quality", f"{N_TESTS} automated tests; a render check of every tab, profile and language; release workflows that "
                       "build both installers from the public code"],
           ["Open", "the code is public on GitHub"]],
          [30 * mm, WIDTH - 30 * mm]),
    Spacer(1, 14)]

story.append(Mark("appendix"))
# === Appendix ==========================================================================================================
story += [
    P("Appendix: methods and sources of the figures", "h1"),
    *bullets([
        "Screenshots: the app on 27 November 2026, version " + VERSION + ", on Claude Code with the user's Claude plan "
        "(Sonnet). XY_1 and XX_1 consent to their results being shown; the real child's results are never shown.",
        f"Tool counts from the tool registry ({N_TOOLS}: {len(KINDS['public'])} research, {len(KINDS['personal'])} personal, "
        f"{len(KINDS['view'])} views, 2 control); databases from the app's sources list ({DBS}).",
        f"Impact: cluster_analysis/inheritance/gwas_impact.py over the GWAS Catalog's associations; {A['traits']:,} traits "
        "scored; levels high \u2265 8%, modest 3\u20138%, little &lt; 3%.",
        f"Costs: the footer of each answer (27 November), and {TOK['turns']} questions measured on 24 November "
        "(docs/outreach/ask_tokens.json) at Anthropic's API prices of November 2026.",
        "The timeline: research-agent run of 19 November (docs/outreach/ask_charts.py).",
        "Privacy: docs/PRIVACY.md and docs/architecture/agent.md, \u201cWhat is sent\u201d; tests/test_agent.py checks that "
        "public tools read no personal data.",
        f"Tests: {N_TESTS} passing on 27 November (python -m unittest discover -s tests).",
    ]),
    Spacer(1, 6),
    P("The screenshots are cropped to the parts each page discusses; this document was generated by "
      "docs/outreach/ask_pdf_v2.py from the code and the recorded runs.", "note")]


# === Sources and tools (page 2) ========================================================================================
SOURCES = ["Open Targets", "GWAS Catalog", "PGS Catalog", "ClinVar", "1000 Genomes", "ClinPGx", "CPIC", "ChEMBL", "UniProt",
           "Gene Ontology", "STRING", "Reactome", "IARC Monographs", "European Code Against Cancer", "Nordic Nutrition",
           "Europe PMC"]
story.append(Mark("sources"))
_right = [
    P(f"Ask works only through the app: {len(SOURCES)} research sources it can draw on, plus the model itself, and "
      f"{N_TOOLS} tools. The panel beside every question shows all of them; a tile lights while it is used and stays lit in "
      "the finished answer, so the person sees exactly where an answer came from."),
    table([["Colour", "Tools", "What they do"],
           ["<b><font color='#2f5fb3'>Looks up research</font></b>", str(len(KINDS["public"])),
            "public facts, the same for everyone: genes, variants, drugs, GWAS traits, studies by genotype, papers, pathways"],
           ["<b><font color='#1f8a5b'>Reads your DNA</font></b>", str(len(KINDS["personal"])),
            "the person's own results, read on the computer and drawn on their screen: medicines, scores, traits, a child, "
            "gene activity calls"],
           ["<b><font color='#6b4fbb'>Draws a view</font></b>", str(len(KINDS["view"])),
            "an explorer view drawn into the answer: gene network, pathway, medicine, nutrient steps, research digest"],
           ["Frames the answer", "2", "reading the question (shown first) and the answer (checked before it is shown)"]],
          [30 * mm, 12 * mm, WIDTH - 50 * mm - 50 * mm]),
    Spacer(1, 6),
    P("<b>The sources:</b> " + ", ".join(SOURCES) + ". Behind them, the app holds " + str(DBS) + " public research databases "
      "in all, each listed with its version in the app's Sources and documentation tab.", "note")]
_t = Table([[picture("tools.png", width=46 * mm, flat=True), _right]], colWidths=[50 * mm, WIDTH - 50 * mm])
_t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story += [
    P("What Ask can reach: the sources and the tools", "h1"),
    _t, Spacer(1, 8),
    callout("The model can't do anything the tools don't offer",
            "It has no file access, no web browsing of its own and no memory of other people. Every fact in an answer came "
            "back from one of these tools in this conversation, and the answer check refuses anything else. That is what "
            "makes the answers checkable, and what keeps the privacy line in one place."),
    PageBreak()]

# === Ask in a larger architecture (page 4) ============================================================================
story.append(Mark("arch"))
story += [
    P("Ask in a larger architecture", "h1"),
    P("Today Ask runs entirely on the person's own computer, the strongest privacy promise a product can make. The design "
      "underneath is the one a hosted, multi-client platform uses, so every pattern below is <b>production compatible</b>: "
      "the same code paths serve one person on a laptop or many clients behind a gateway."),
    diagram(), Spacer(1, 6),
    table([["Pattern", "In Ask today", "Production compatible"],
           ["Agentic loop (tool use)", "The model plans, calls tools, reads results and decides the next step until it can "
                                       "answer: 16 steps at most, a lookup budget of 10 per question (20 for research).",
            "The same loop, run by any client or agent framework against our tools."],
           ["MCP-native tools", f"{N_TOOLS} tools as an MCP server on the computer, driven by Claude Code; the "
                                f"{len(KINDS['public'])} public ones also as a remote MCP server over Streamable HTTP with "
                                "OAuth 2.1, built and tested.",
            "The remote server behind a gateway with metering; research data as MCP resources as well as tools."],
           ["Tiered inference", "Rules, a small model and the mid-size one, each on the jobs it fits; the large one for deep "
                                "research (next page).", "A router picks the tier per job and per plan; cost per answer stays "
                                                         "predictable."],
           ["Context engineering", "Prompt caching, compact tool results, a lookup budget, short follow-up context.",
            "The same, plus caches shared across clients: a lookup made once serves everyone."],
           ["Grounding and verification", "A ledger of every tool result; deterministic checks of citations, figures, "
                                          "wording and coverage before anything is shown.",
            "A verification layer every model passes through: the trust lives in our servers, not in a model choice."],
           ["Local-first privacy split", "Personal tools read the person's data on the computer; public tools see only public "
                                         "names and ids; Restricted mode decides what else the model sees.",
            "Personal MCP server on the device, public MCP servers in the cloud: the compliance boundary doesn't move."],
           ["Bring your own model", "Claude Code login, or an API key for Anthropic, OpenAI, Gemini, Mistral, OpenRouter or "
                                    "any compatible server.", "Plus managed model access, metered, for people without an "
                                                              "account."],
           ["Observability", "Per-question tokens and cost, step traces, run logs with timestamps, a PDF of any conversation.",
            "Per-client metering and billing from the same records."]],
          [34 * mm, 72 * mm, WIDTH - 106 * mm]),
    PageBreak()]

# === Tiered inference, and where it runs (page 5) ======================================================================
story.append(Mark("tiers"))
story += [
    P("Tiered inference, and where it runs", "h1"),
    P("Each job runs on the cheapest tier that can do it. The difference between tiers is more than an order of magnitude, "
      "which is why placing each job matters."),
    table([["Tier", "Model", "Jobs", "Measured cost"],
           ["0", "none: rules", "matching names to the explorer, result cards, every answer check", "$0"],
           ["1", "the small model (Haiku)", "readings for every possible result, written once for everyone; routing quick "
                                            "answers", "a fraction of a cent, once: $0.0010 for the readings of the lung "
                                                       "follow-up"],
           ["2", "the mid-size model (Sonnet, medium effort)", "the Ask conversation: plan, tool calls, answer",
            f"${AVG['actual']:.3f} a question (average of {TOK['turns']})"],
           ["3", "the large model (Opus)", "the deep research agent, from the command line and MCP",
            "$0.94 to $1.01 a question (two recorded runs, 36 to 43 tool calls)"]],
          [11 * mm, 40 * mm, 66 * mm, WIDTH - 117 * mm]),
    P("With another provider the same tiers map onto its small and large models; the person picks both in the model panel.",
      "note"),
    chart("tiers.png", width=128 * mm),
    P("Where each part runs", "h2"),
    table([["Part", "Today", "Production compatible"],
           ["The DNA file, imputation, results", "the person's computer", "the person's device, always"],
           ["The agent engine and its checks", "the person's computer", "the device, or our servers for clients without one"],
           ["Personal tools", "local MCP server", "local MCP server on the device"],
           ["Public research tools", "local MCP server; also a remote MCP server (built)", "hosted MCP servers behind a gateway"],
           ["The model", "the person's own account: Claude, OpenAI, Gemini, Mistral, OpenRouter, their own server",
            "the same, or managed access on Bedrock, Foundry or Vertex AI"],
           ["Research data", "a knowledge bundle and references on the computer; the signed update feed for them is built",
            "the same feed; shared caches in the cloud"]],
          [44 * mm, 66 * mm, WIDTH - 110 * mm]),
    PageBreak()]

# === Production compatible (later) =====================================================================================


def hosted_diagram():
    """The hosted platform: clients, an MCP gateway, hosted public MCP servers, a model router with tiers, and the
    personal MCP server that stays on the device."""
    W, H = WIDTH, 96 * mm
    d = Drawing(W, H)

    def box(x, y, w, h, title, lines, fill=colors.white, stroke=LINE, tcol=INK):
        d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=stroke, strokeWidth=0.8))
        d.add(String(x + 6, y + h - 12, title, fontName="Bold", fontSize=8, fillColor=tcol))
        for i, ln in enumerate(lines):
            d.add(String(x + 6, y + h - 22.5 - i * 9, ln, fontName="Body", fontSize=6.9, fillColor=MUTED))

    def arrow(x1, y1, x2, y2, both=False):
        d.add(Line(x1, y1, x2, y2, strokeColor=TEAL, strokeWidth=1))
        for (xa, ya, xb, yb) in ([(x1, y1, x2, y2)] + ([(x2, y2, x1, y1)] if both else [])):
            a = math.atan2(yb - ya, xb - xa)
            d.add(Polygon([xb, yb, xb - 5 * math.cos(a - 0.45), yb - 5 * math.sin(a - 0.45),
                           xb - 5 * math.cos(a + 0.45), yb - 5 * math.sin(a + 0.45)], fillColor=TEAL, strokeColor=TEAL))

    d.add(Rect(1, 1, 52 * mm, H - 2, rx=8, ry=8, fillColor=None, strokeColor=TEAL, strokeWidth=0.8, strokeDashArray=[3, 2]))
    d.add(String(6, H - 11, "The person's device", fontName="Bold", fontSize=8, fillColor=TEAL))
    box(4, 56 * mm, 48 * mm, 26 * mm, "Client", ["the desktop app, or any", "MCP-capable agent", "(Claude Desktop, Gemini CLI ...)"])
    box(4, 6 * mm, 48 * mm, 42 * mm, "Local MCP server (personal)", ["my_* tools: the person's results", "DNA file and imputation",
                                                                    "readings picked here", "never leaves the device"],
        fill=PALE, stroke=TEAL)
    arrow(28 * mm, 48 * mm, 28 * mm, 56 * mm, both=True)
    box(60 * mm, 60 * mm, 54 * mm, 30 * mm, "MCP gateway", ["Streamable HTTP, OAuth 2.1", "rate limits, metering, billing",
                                                            "routes tool calls by server"], fill=PALE, stroke=TEAL)
    box(60 * mm, 26 * mm, 54 * mm, 28 * mm, "Hosted MCP servers (public)", ["research tools: genes, variants,",
                                                                           "drugs, traits, papers", "research data as resources"])
    box(60 * mm, 2 * mm, 54 * mm, 20 * mm, "Shared caches", ["lookups and readings written", "once, served to every client"])
    arrow(52 * mm, 72 * mm, 60 * mm, 75 * mm, both=True)
    arrow(87 * mm, 60 * mm, 87 * mm, 54 * mm, both=True)
    arrow(87 * mm, 26 * mm, 87 * mm, 22 * mm, both=True)
    box(122 * mm, 60 * mm, 52 * mm, 30 * mm, "Model router", ["the agentic loop picks a tier", "per job; the checks run in",
                                                              "the servers, not the model"], fill=PALE, stroke=TEAL)
    for i, (a, b) in enumerate([("Tier 0: rules", "no model"), ("Tier 1: small model", "readings, routing"),
                                ("Tier 2: mid-size model", "the conversation"), ("Tier 3: large model", "deep research")]):
        box(122 * mm, 44 * mm - i * 12 * mm, 52 * mm, 10 * mm, a, [b])
    arrow(114 * mm, 75 * mm, 122 * mm, 75 * mm, both=True)
    arrow(148 * mm, 60 * mm, 148 * mm, 54 * mm)
    return d


story.append(Mark("production"))
story += [
    P("Production compatible", "h1"),
    P("The hosted shape of the same design. The client keeps a local MCP server for everything personal. Public tool calls "
      "go through an MCP gateway (OAuth 2.1, rate limits, metering) to hosted MCP servers that share one cache across every "
      "client; a model router places each job on its tier. The checks stay in the servers, so they hold whatever model or "
      "client is used."),
    hosted_diagram(), Spacer(1, 4),
    P("On AWS, Azure or Google Cloud", "h2"),
    P("The hosted half is ordinary cloud building blocks: the MCP servers are containers, the research data is static files, "
      "the caches are key-value stores, and Claude is offered on all three clouds. Each component maps onto a managed "
      "service:"),
    table([["Component", "AWS", "Microsoft Azure", "Google Cloud"],
           ["MCP gateway, OAuth 2.1", "Amazon API Gateway, Amazon Cognito", "Azure API Management, Microsoft Entra ID",
            "Apigee or API Gateway, Identity Platform"],
           ["Hosted MCP servers", "AWS Fargate (ECS) or Lambda", "Azure Container Apps or Functions", "Cloud Run"],
           ["Research data, bundle", "Amazon S3, CloudFront", "Blob Storage, Azure Front Door", "Cloud Storage, Cloud CDN"],
           ["Shared caches", "ElastiCache, DynamoDB", "Azure Cache for Redis, Cosmos DB", "Memorystore, Firestore"],
           ["Model tiers (Claude)", "Amazon Bedrock", "Microsoft Foundry", "Vertex AI (Claude and Gemini)"],
           ["Secrets and keys", "Secrets Manager, KMS", "Key Vault", "Secret Manager, Cloud KMS"],
           ["Metering, observability", "CloudWatch, Marketplace metering", "Azure Monitor, Marketplace",
            "Cloud Monitoring, Marketplace"],
           ["A Nordic region", "eu-north-1 (Stockholm)", "Sweden Central", "europe-north1 (Finland)"]],
          [37 * mm, 45 * mm, 46 * mm, WIDTH - 128 * mm]),
    PageBreak(),
    P("One question through production", "h2"),
    table([["", "Step", "Where it runs"],
           ["1", "The person asks in the app; its agentic loop starts.", "the device"],
           ["2", "The personal tools read the person's results from the local MCP server; nothing personal leaves.",
            "the device"],
           ["3", "Public tool calls go to the MCP gateway with the app's OAuth 2.1 token; it checks the plan and the rate "
                 "limit, and meters the call.", "the cloud gateway"],
           ["4", "The hosted MCP servers answer from the shared cache, or fetch from the research sources once and cache it "
                 "for everyone.", "the cloud, any region"],
           ["5", "The model router puts each step on its tier: rules, the small, mid-size or large model, on Bedrock, Foundry "
                 "or Vertex AI, or the person's own account.", "the chosen cloud or provider"],
           ["6", "The answer goes through the checks: citations, figures, wording, coverage. A failed check goes back to the "
                 "model.", "our MCP servers"],
           ["7", "The checked answer and the readings picked for the person are drawn on the device; the gateway records the "
                 "tokens and tool calls for billing.", "the device, the gateway"]],
          [8 * mm, 118 * mm, WIDTH - 126 * mm]),
    P("The same seven steps run today on one computer, with the gateway and the router left out.", "note"),
    P("What production adds", "h2"),
    *bullets([
        "<b>Reach.</b> Any MCP-capable agent, ours or a partner's, can use the research tools; integration is a URL and an "
        "OAuth client, not a codebase.",
        "<b>Shared economics.</b> A lookup or a reading made for one person serves all of them; the cache that already makes a "
        "question cost cents gets cheaper with every client.",
        "<b>Metering.</b> Tool calls and model tiers are already counted per question; per-client billing reads the same records.",
        "<b>The same privacy line.</b> The personal half never moves: hosting the public half puts no genetic data on our "
        "servers."]),
    P("Built and tested: the research tools as a remote MCP server", "h2"),
    P(f"{code('python -m cluster_analysis.agent remote')} serves the {len(KINDS['public'])} public research tools over "
      "Streamable HTTP, protected the way the MCP authorization specification defines, so Claude or any other MCP client on "
      "another machine can connect with a proper sign-in. No personal tool sits behind it."),
    table([["", "The sign-in, as the automated test runs it against a live server", "Standard"],
           ["1", "A client calls without a token and is turned away with a pointer to the server's metadata.", "RFC 9728"],
           ["2", "The client reads where to sign in, and registers itself.", "RFC 8414, RFC 7591"],
           ["3", "It sends the person to sign in, with a one-time proof only it can complete.", "OAuth 2.1, PKCE"],
           ["4", "The person signs in; the client exchanges a single-use code for a token bound to this server.", "RFC 8707"],
           ["5", "With the token, the client opens an MCP session and sees exactly the public tools.", "MCP"],
           ["6", "A wrong password, a reused code or a made-up token is refused.", ""]],
          [8 * mm, 136 * mm, WIDTH - 144 * mm]),
    P("Tokens come from a built-in sign-in or from an identity provider (Microsoft Entra ID, Auth0, Amazon Cognito, Keycloak, "
      "Google), checked against their published keys. Code: cluster_analysis/agent/remote.py; test: tests/test_remote_mcp.py.",
      "note"),
    PageBreak()]

# === Technical foundation (from outreach_facts.TECH, shared with the other two versions) ================================
sys.path.insert(0, HERE)
from outreach_facts import TECH  # noqa: E402


def formula_box(rows):
    data = [[Paragraph(f"<b>{a}</b>", S["cell"]), Paragraph(f'<font name="Mono" size="8.6">{b}</font>', S["cell"])] for a, b in rows]
    t = Table(data, colWidths=[38 * mm, WIDTH - 38 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f6f8fa")), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


story.append(Mark("tech"))
story += [P("The technical foundation", "h1"),
          P("What the results rest on, as the code implements it: the method in plain words first, then the formulas. "
            "Ask is only as good as this layer, and every number in the app traces back to it.")]
for sec in TECH:
    block = [P(sec["title"], "h2"), P(f"<i>{sec['claim']}</i>")] + [P(b) for b in sec["body"]]
    if sec["formulas"]:
        block += [formula_box(sec["formulas"]), Spacer(1, 4)]
    if sec["notes"]:
        block += [P(" · ".join(sec["notes"]), "note")]
    story += [CondPageBreak(70 * mm)] + block
story += [PageBreak()]

# === The order ==========================================================================================================
ORDER = ["cover", "sources", "app", "arch", "tiers", "built", "question", "privacy", "families", "contents", "conv1", "conv2",
         "conv3", "impact", "tools", "models", "hood", "tech", "cost", "production", "shipping", "appendix"]
_secs, _cur = {}, None
for f in story:
    if isinstance(f, Mark):
        _cur = f.name
        _secs[_cur] = []
    elif _cur:
        _secs[_cur].append(f)
assert set(_secs) == set(ORDER), (set(_secs) ^ set(ORDER))
story = [f for name in ORDER for f in _secs[name]]
while isinstance(story[-1], PageBreak):
    story.pop()


def page(c, doc):
    c.saveState()
    c.setFont("Body", 7.6)
    c.setFillColor(MUTED)
    if doc.page > 1:
        c.drawString(18 * mm, 10 * mm, "DNA-Analyzer \u00b7 Ask \u00b7 November 2026")
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
    c.restoreState()


doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=17 * mm,
                        title="DNA-Analyzer: Ask your own genome", author="DNA-Analyzer",
                        subject="What DNA-Analyzer's Ask does today: real conversations, privacy, inheritance, impact, cost")
doc.build(story, onFirstPage=page, onLaterPages=page)
print("ok", OUT)
