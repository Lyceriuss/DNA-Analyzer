"""Version 3 of the outreach PDF: a 16:9 deck built on the assertion-evidence model (Michael Alley's design for technical
presentations): every slide's headline is a full-sentence claim, and the body is the evidence for it, a screenshot, a
drawing, a chart, a formula or a table, never a list of topics. One idea per slide; the technical foundation gets a run
of its own. Same facts as the other versions (outreach_facts.py).
    python docs/outreach/ask_pdf_deck.py  ->  DNA-Analyzer_Ask_2026-11_3_deck.pdf"""
import os
import re
import sys

from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepInFrame, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from outreach_facts import F, KINDS, TECH  # noqa: E402
import outreach_draw  # noqa: E402

V2 = os.path.join(HERE, "img", "v2")
IMG = os.path.join(HERE, "img")
OUT = os.path.join(HERE, "DNA-Analyzer_Ask_2026-11_3_deck.pdf")

W = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Body", W + r"\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("Bold", W + r"\segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("Semi", W + r"\seguisb.ttf") if os.path.exists(W + r"\seguisb.ttf") else TTFont("Semi", W + r"\segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("Light", W + r"\segoeuil.ttf") if os.path.exists(W + r"\segoeuil.ttf") else TTFont("Light", W + r"\segoeui.ttf"))
pdfmetrics.registerFont(TTFont("Ital", W + r"\segoeuii.ttf") if os.path.exists(W + r"\segoeuii.ttf") else TTFont("Ital", W + r"\ariali.ttf"))
pdfmetrics.registerFont(TTFont("Mono", W + r"\consola.ttf"))
registerFontFamily("Body", normal="Body", bold="Bold", italic="Ital", boldItalic="Bold")

PAGE = (338.67 * mm, 190.5 * mm)      # 16:9
MX, MT, MB = 16 * mm, 13 * mm, 12 * mm
CW = PAGE[0] - 2 * MX                  # content width
INK, MUTED, BLUE, LINE, PALE = (colors.HexColor(c) for c in ("#14182b", "#5c6378", "#3451c6", "#d8dcea", "#eef1fb"))
S = {
    "label": ParagraphStyle("lb", fontName="Semi", fontSize=9.5, leading=12, textColor=BLUE, spaceAfter=3),
    "claim": ParagraphStyle("cl", fontName="Bold", fontSize=23, leading=28.5, textColor=INK, spaceAfter=10),
    "hero": ParagraphStyle("hr", fontName="Bold", fontSize=40, leading=46, textColor=INK, spaceAfter=12),
    "sub": ParagraphStyle("sb", fontName="Light", fontSize=17, leading=24, textColor=MUTED, spaceAfter=12),
    "p": ParagraphStyle("p", fontName="Body", fontSize=13, leading=18.5, textColor=INK, spaceAfter=8),
    "pt": ParagraphStyle("pt", fontName="Body", fontSize=12.4, leading=17.4, textColor=INK, leftIndent=14, bulletIndent=2, spaceAfter=6),
    "note": ParagraphStyle("n", fontName="Body", fontSize=10.5, leading=14, textColor=MUTED, spaceAfter=4),
    "cell": ParagraphStyle("c", fontName="Body", fontSize=11, leading=14.5, textColor=INK),
    "cellb": ParagraphStyle("cb", fontName="Semi", fontSize=11, leading=14.5, textColor=INK),
    "fl": ParagraphStyle("fl", fontName="Semi", fontSize=12, leading=17, textColor=MUTED),
    "fm": ParagraphStyle("fm", fontName="Mono", fontSize=13.5, leading=19, textColor=INK),
    "big": ParagraphStyle("bg", fontName="Bold", fontSize=44, leading=48, textColor=BLUE),
    "bigl": ParagraphStyle("bgl", fontName="Body", fontSize=12, leading=16, textColor=MUTED),
}
EVIDENCE_H = PAGE[1] - MT - MB - 30 * mm   # under a two-line claim


def P(t, s="p"):
    return Paragraph(t, S[s])


def img(name, w, h, folder=V2):
    path = os.path.join(folder, name)
    iw, ih = PILImage.open(path).size
    scale = min(w / iw, h / ih)
    i = Image(path, width=iw * scale, height=ih * scale)
    i.hAlign = "LEFT"
    return i


def framed(name, w, h, folder=V2):
    i = img(name, w, h, folder)
    t = Table([[i]], colWidths=[i.drawWidth + 2])
    t.hAlign = "LEFT"
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.7, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return t


def table(rows, widths, head=True, size=None):
    st_c, st_b = S["cell"], S["cellb"]
    if size:
        st_c = ParagraphStyle("cs", parent=S["cell"], fontSize=size, leading=size * 1.32)
        st_b = ParagraphStyle("cbs", parent=S["cellb"], fontSize=size, leading=size * 1.32)
    data = [[Paragraph(c, st_b if (head and i == 0) or j == 0 else st_c) for j, c in enumerate(r)] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE),
          ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("LEFTPADDING", (0, 0), (-1, -1), 6)]
    if head:
        st += [("BACKGROUND", (0, 0), (-1, 0), PALE), ("LINEBELOW", (0, 0), (-1, 0), 1, BLUE)]
    t.setStyle(TableStyle(st))
    return t


def two(left, right, lw):
    t = Table([[left, right]], colWidths=[lw, CW - lw])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, -1), 10 * mm)]))
    return t


def numbers(items, w=None, size=None):
    w = w or CW
    big = S["big"] if not size else ParagraphStyle("bgs", parent=S["big"], fontSize=size, leading=size * 1.1)
    cells = [[Paragraph(a, big) for a, _ in items], [P(b, "bigl") for _, b in items]]
    t = Table(cells, colWidths=[w / len(items)] * len(items))
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("LINEABOVE", (0, 0), (-1, 0), 2, BLUE)]))
    return t


def formulas(rows, w=CW):
    t = Table([[P(a, "fl"), P(b, "fm")] for a, b in rows], colWidths=[46 * mm, w - 46 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f5f7fc")), ("BOX", (0, 0), (-1, -1), 0.6, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


def bullets(items, style="pt"):
    return [Paragraph(t, S[style], bulletText="\u2022") for t in items]


def chain(w):
    H = 26 * mm
    d = Drawing(w, H)
    steps = [("Ask", "in the person's own words"), ("Read and plan", "shown before research"),
             ("Your DNA", "read on the computer"), ("Research", "public sources, by tool"), ("Checked answer", "sources and figures traced")]
    n, gap = len(steps), 6 * mm
    bw = (w - gap * (n - 1)) / n
    for k, (t, l1) in enumerate(steps):
        x = k * (bw + gap)
        last = k == n - 1
        d.add(Rect(x, 2, bw, H - 4, rx=8, ry=8, fillColor=BLUE if last else PALE, strokeColor=BLUE, strokeWidth=1))
        d.add(String(x + 9, H - 22, f"{k + 1}  {t}", fontName="Bold", fontSize=12.5, fillColor=colors.white if last else INK))
        d.add(String(x + 9, H - 40, l1, fontName="Body", fontSize=10, fillColor=colors.HexColor("#dfe6ff") if last else MUTED))
        if k < n - 1:
            ax = x + bw + 1.5
            d.add(Polygon([ax, H / 2 + 5, ax + gap - 3, H / 2, ax, H / 2 - 5], fillColor=BLUE, strokeColor=BLUE))
    return d


slides = []


def slide(label, claim, evidence, hero=False):
    """One slide: a section label, the claim (one sentence), and the evidence shrunk to fit what is left."""
    head = [P(label.upper(), "label"), P(claim, "hero" if hero else "claim")]
    used = 46 * mm if hero else 28 * mm + (10 * mm if len(claim) > 95 else 0)
    box = KeepInFrame(CW, PAGE[1] - MT - MB - used, evidence if isinstance(evidence, list) else [evidence], mode="shrink")
    slides.extend(head + [box, PageBreak()])


def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return m.group(1) if m else t


A = F["impact"]["all"]
COL = (INK, MUTED, BLUE, PALE, LINE)

# --- Opening -------------------------------------------------------------------------------------------------------------
slide(f"DNA-Analyzer \u00b7 Ask \u00b7 version {F['version']} \u00b7 November 2026",
      "Ask your own genome, and check every answer.",
      [P("A desktop app that reads a consumer DNA test on the person's own computer and answers questions about it from "
         "public research, through the AI model the person connects.", "sub"),
       framed("start.png", CW, 92 * mm)], hero=True)
slide("In one slide", "A DNA test becomes a conversation a person can check, and the DNA never leaves their computer.",
      [numbers([(str(F["tools"]), "tools the model works through, and nothing else"),
                (str(F["dbs"]), "public research databases behind every fact"),
                (f"{A['traits']:,}", "traits scored, each with how much it can say"),
                ("7", "ways to connect a model, on the person's own account"),
                (f"${F['q_avg']:.2f}", f"a question at API prices ({F['q_turns']} measured)")]),
       Spacer(1, 14 * mm), chain(CW)])
slide("What a person needs", "A raw DNA file is only useful if someone reads it against the research, privately and honestly.",
      two([P("<b>What the file is.</b> About 600,000 measured positions on a chip, in a format few people can read. The "
             "research that gives them meaning is public but spread over dozens of databases and papers."),
           P("<b>What a person asks.</b> Which medicines to be careful with; what their cancer scores mean; what a child "
             "could inherit; how much any of it really says.")],
          [P("<b>What an answer must be.</b>"),
           *bullets(["tied to the person's own results, not generic",
                     "traceable to the study or guideline it rests on",
                     "honest about how much a score can say, and what it can't tell",
                     "private: genetic data is a special category under the GDPR",
                     "risk and evidence, never clinical advice"])], CW * 0.5))
slide("The answer", "Ask answers from tools over public research, and checks the answer before the person sees it.",
      two([framed("med_answer.png", CW * 0.62, 112 * mm)],
          [P("\u201cWhat medicines should I be careful about using?\u201d"),
           P("Seven genes with guideline results bearing on about 25 medicines; one card per guideline that applies; what "
             "the genome can't tell.", "note"),
           P("The check sent the first two drafts back before this was shown: every citation must be one a tool returned, "
             "every figure must be in its source.", "note"),
           P("34.4 s \u00b7 $0.063", "fl")], CW * 0.64))
slide("What Ask can reach", f"Every source and tool Ask can use is on screen, and lights up when it is used.",
      two([img("tools.png", 62 * mm, 122 * mm)],
          [table([["Kind", "Tools", "What they do"],
                  ["Looks up research", str(F["public"]), "public facts the same for everyone: genes, variants, drugs, GWAS "
                                                          "traits, studies by genotype, papers, pathways"],
                  ["Reads your DNA", str(F["personal"]), "the person's results, read and drawn on the computer"],
                  ["Draws a view", str(F["view"]), "an explorer view drawn into the answer"],
                  ["Frames the answer", "2", "the reading of the question (shown first) and the answer (checked)"]],
                 [44 * mm, 18 * mm, CW - 62 * mm - 10 * mm - 62 * mm]),
           Spacer(1, 8),
           P("Sources: " + ", ".join(F["sources"]) + ".", "note")], 70 * mm))
slide("The app around Ask", "Ask reads results the app has already computed on the computer, one tool per view.",
      table([["Tab", "What it shows", "Ask reads it with"],
             ["Home", f"the file and its imputation, with accuracy measured on the person's own file ({F['xy_right']}% for XY_1)", "\u2014"],
             ["Clusters", "health themes as gene networks; lab-test and fitness scores", "YC, YS, CF"],
             ["Medicines", "CPIC and DPWG guidelines, ClinPGx annotations, star alleles", "MO, YM, DG"],
             ["Gene pathway", "a gene's Reactome lifecycle, with the person's variants on its steps", "GP, PF"],
             ["Biomarkers", f"the person's place on {A['traits']:,}+ GWAS traits, each with its impact", "YT, SBT"],
             ["Inheritance", "a child of any XX and XY pair: traits, conditions, medicine genes", "CSO, IR"]],
            [44 * mm, CW - 44 * mm - 46 * mm, 46 * mm], size=14))

# --- Architecture -----------------------------------------------------------------------------------------------------
slide("Architecture", "The model is a guest: the data, the privacy rules and the checks stay in the app.",
      outreach_draw.local(CW * 0.98, *COL, tools=F["tools"], scale=1.45))
slide("Architecture \u00b7 production compatible", "Every pattern in Ask is production compatible: the same code serves one laptop or many clients.",
      table([["Pattern", "In Ask today", "Production compatible"],
             ["Agentic loop", f"plan, call tools, decide; \u2264 {F['max_turns']} steps, {F['budget']} lookups ({F['deep_budget']} for research)", "any client or agent framework runs it against our tools"],
             ["MCP-native tools", f"{F['tools']} tools as an MCP server; {F['public']} public ones also remote, OAuth 2.1, tested", "the remote server behind a metering gateway"],
             ["Tiered inference", "rules, small, mid-size, large model by job", "a router picks the tier per job and plan"],
             ["Context engineering", "prompt caching, compact results, lookup budget", "plus caches shared across clients"],
             ["Verification", "a ledger of tool results; checks before anything is shown", "a layer every model passes through"],
             ["Privacy split", "personal tools local; public tools see public names only", "personal server on the device, public in the cloud"],
             ["Any model", "Claude Code or a key for six providers", "plus managed, metered access"]],
            [44 * mm, (CW - 44 * mm) / 2, (CW - 44 * mm) / 2], size=11))
slide("Tiered inference", "Each job runs on the cheapest model that can do it, an order of magnitude apart.",
      two([img("tiers.png", CW * 0.5, 100 * mm, folder=IMG)],
          [table([["Tier", "Jobs", "Cost"],
                  ["0 rules", "matching, cards, every check", "$0"],
                  ["1 small", "readings, once for everyone", "$0.0010 for one answer"],
                  ["2 mid-size", "the conversation", f"${F['q_avg']:.3f} a question"],
                  ["3 large", "deep research", "$0.94\u2013$1.01"]],
                 [30 * mm, 62 * mm, CW * 0.5 - 92 * mm - 6 * mm]),
           Spacer(1, 6), P("With another provider the tiers map onto its own small and large models.", "note")], CW * 0.5))
slide("Where it runs", "Today everything runs on the person's computer; each part has a production home.",
      table([["Part", "Today", "Production compatible"],
             ["DNA file, imputation, results", "the person's computer", "the person's device, always"],
             ["Agent engine and its checks", "the person's computer", "the device, or our servers for clients without one"],
             ["Personal tools", "local MCP server", "local MCP server on the device"],
             ["Public research tools", "local; also a remote MCP server (built)", "hosted MCP servers behind a gateway"],
             ["The model", "the person's own account, seven options", "the same, or managed on Bedrock, Foundry, Vertex AI"],
             ["Research data", "bundle and references on the computer", "the signed feed; shared caches in the cloud"]],
            [60 * mm, (CW - 60 * mm) / 2, (CW - 60 * mm) / 2], size=14))

# --- The technical foundation ---------------------------------------------------------------------------------------
EXTRA = {"impact": lambda: img("impact.png", CW * 0.55, 70 * mm),
         "inheritance": lambda: framed("child_height_top.png", CW * 0.5, 70 * mm),
         "imputation": lambda: numbers([(f"{F['xy_imputed'] / 1e6:.0f} M", "positions imputed for XY_1"),
                                        (f"{F['xy_confident'] / 1e6:.1f} M", "confident calls (high and medium)"),
                                        (f"{F['xy_right']}%", "of hidden test positions right")], CW * 0.54, size=30),
         "traits": lambda: numbers([(f"{F['models']:,}", "trait models"), (f"{F['model_variants']:,}", "variants"),
                                    (str(F["x_models"]), "with X-chromosome variants")], CW * 0.54, size=30)}
TP = ParagraphStyle("tp", parent=S["p"], fontSize=11.6, leading=16.2, spaceAfter=7)


def tech_slide(k, sec, of=None):
    """Technical foundation slide k (of `of`, default all of TECH): the method, its notes, and its figure or formulas."""
    paras = [Paragraph(b, TP) for b in sec["body"]]
    notes = [P(n, "note") for n in sec["notes"]]
    right = []
    if sec["key"] in EXTRA:
        right += [EXTRA[sec["key"]](), Spacer(1, 6)]
    if sec["formulas"]:
        right.append(formulas(sec["formulas"], CW * 0.54))
    if right:
        body = two(paras + notes, right, CW * 0.44)
    else:                       # no figure: the method in two columns
        half = (len(paras) + 1) // 2
        body = two(paras[:half], paras[half:] + notes, CW * 0.5)
    slide(f"Technical foundation · {k} of {of or len(TECH)} · {sec['title']}", sec["claim"], body)


for k, sec in enumerate(TECH, 1):
    tech_slide(k, sec)

# --- Evidence from use --------------------------------------------------------------------------------------------------
slide("Evidence from use \u00b7 medicines", "Asked for a dose, Ask reports what the guidelines list for the genotype, and says what it can't tell.",
      two([framed("med_dose.png", CW * 0.66, 118 * mm)],
          [P("Follow-up: \u201cCould you give me an example of what dose I should be expected to use?\u201d"),
           P("CPIC and DPWG wording for CYP2B6 *1/*6, NAT2 *5/*5 and sertraline, each tied to its ClinPGx record.", "note"),
           P("Risk and evidence, never clinical advice: the check refuses advice wording.", "note")], CW * 0.68))
slide("Evidence from use \u00b7 cancer", "A blunt question gets an honest answer: inherited predisposition, never mortality.",
      [framed("cancer_cards.png", CW, 84 * mm), Spacer(1, 4),
       P("\u201cWhich cancer is most likely to kill me?\u201d \u00b7 each card names what else drives that cancer and that the score "
         "covers inherited variants only \u00b7 32.9 s \u00b7 $0.060", "note")])
slide("Evidence from use \u00b7 a child", "Two parents can see what a child could inherit, with every result's weight shown.",
      two([framed("child_cancer.png", CW * 0.5, 124 * mm)],
          [P("\u201cWhat about cancer? If it's a girl, her weight; if a boy, his muscle mass?\u201d"),
           P("Six traits in one answer: each parent's mark, the child's most likely place, the fields 8 in 10 and 98 in 100 "
             "children land in.", "note"),
           P("The impact chips separate a 0.3% cancer score from a 7.8% lean-mass score at a glance.", "note"),
           Spacer(1, 6), framed("child_height_top.png", CW * 0.44, 50 * mm)], CW * 0.52))

# --- Economics, privacy, production, state ---------------------------------------------------------------------------
slide("Economics", f"A question costs about ${F['q_avg']:.2f}, {F['q_naive'] / F['q_avg']:.0f} times less than a naive build.",
      two([img("waterfall.png", CW * 0.56, 110 * mm, folder=IMG)],
          [table([["Question, 27 November", "Cost"]] + [[t[0], t[3]] for t in F["turns"]], [CW * 0.42 - 44 * mm, 44 * mm], size=10.5),
           Spacer(1, 6),
           P(f"About {F['q_tokens_in'] / 1000:.0f} thousand input tokens a question, nearly all re-read from the prompt cache.", "note")],
          CW * 0.58))
slide("Privacy", "What the model may see is one switch, on by default, explained where it is used.",
      two([framed("privacy.png", CW * 0.42, 128 * mm)],
          [table([["Mode", "The model receives"],
                  ["Restricted (default)", "the question and public research only"],
                  ["Off", "also the interpreted results for the items the question names"],
                  ["Never", "the DNA file, results not asked about, a name or profile id"]],
                 [44 * mm, CW * 0.56 - 44 * mm - 10 * mm]),
           Spacer(1, 8),
           P("The explanation cites GDPR Art. 9(2)(a) explicit consent, Art. 7(3) withdrawal, Art. 5(1)(c) data minimisation "
             "and Art. 2(2)(c) the household exemption. Public tools read no personal data: a test checks each one.", "note")],
          CW * 0.44))
slide("Production compatible", "Hosted, the same design adds a gateway, shared caches and a model router; the personal half never moves.",
      outreach_draw.hosted(CW * 0.98, *COL, scale=1.25))
slide("Production compatible \u00b7 the clouds", "Each hosted component maps onto a managed service on AWS, Azure and Google Cloud.",
      table([["Component", "AWS", "Microsoft Azure", "Google Cloud"],
             ["MCP gateway, OAuth 2.1", "API Gateway, Cognito", "API Management, Entra ID", "Apigee, Identity Platform"],
             ["Hosted MCP servers", "Fargate or Lambda", "Container Apps or Functions", "Cloud Run"],
             ["Research data", "S3, CloudFront", "Blob Storage, Front Door", "Cloud Storage, Cloud CDN"],
             ["Shared caches", "ElastiCache, DynamoDB", "Cache for Redis, Cosmos DB", "Memorystore, Firestore"],
             ["Model tiers (Claude)", "Bedrock", "Foundry", "Vertex AI"],
             ["A Nordic region", "eu-north-1 (Stockholm)", "Sweden Central", "europe-north1 (Finland)"]],
            [56 * mm] + [(CW - 56 * mm) / 3] * 3, size=14))
slide("Built and tested", "The first hosted piece exists: the research tools as a remote MCP server with OAuth 2.1.",
      two(bullets([f"{F['public']} public research tools over Streamable HTTP; no personal tool behind it",
                   "RFC 9728 metadata, RFC 8414 discovery, RFC 7591 registration",
                   "OAuth 2.1 with PKCE; tokens bound to the server (RFC 8707)",
                   "an automated test runs the whole sign-in against a live server; a wrong password, reused code or made-up "
                   "token is refused"]),
          [table([["State on 27 November", ""],
                  ["Installers", "Windows (per-user) and Linux"],
                  ["Updates", "Ed25519-signed feed; every file SHA-256 checked; rollback"],
                  ["Tests", f"{F['tests']} automated; a render check of every tab"],
                  ["Releases", "workflows build both installers from the public code"],
                  ["Privacy page", "in the app and on the installer's first page"]],
                 [40 * mm, CW * 0.5 - 40 * mm - 10 * mm])], CW * 0.5))
slide("DNA-Analyzer \u00b7 Ask", "Private by default, checkable by design, production compatible.",
      [P("Checked answers about a person's own DNA, from public research, on their own computer and their own model "
         "account, built on a foundation of measured imputation, published-study models, exact inheritance math and "
         "verified updates.", "sub"),
       numbers([(str(F["tools"]), "tools"), (f"{A['traits']:,}", "trait scores with impact"), (str(F["tests"]), "tests"),
                (f"${F['q_avg']:.2f}", "a question")])], hero=True)

def page(c, doc):
    c.saveState()
    c.setFillColor(BLUE)
    c.rect(0, PAGE[1] - 4, PAGE[0], 4, stroke=0, fill=1)
    c.setFont("Body", 9)
    c.setFillColor(MUTED)
    c.drawString(MX, 6.5 * mm, "DNA-Analyzer \u00b7 Ask \u00b7 November 2026")
    c.drawRightString(PAGE[0] - MX, 6.5 * mm, str(doc.page))
    c.restoreState()


def build(story, out, title):
    if isinstance(story[-1], PageBreak):
        story.pop()
    doc = SimpleDocTemplate(out, pagesize=PAGE, leftMargin=MX, rightMargin=MX, topMargin=MT, bottomMargin=MB,
                            title=title, author="DNA-Analyzer")
    doc.build(story, onFirstPage=page, onLaterPages=page)
    print("ok", out)


if __name__ == "__main__":
    build(slides, OUT, "Ask your own genome: the deck")
