"""Version 2 of the outreach PDF: a technical monograph in the manner of Edward Tufte's books. One text column with a wide
margin for sidenotes and small figures, Palatino, one accent colour, full-width figures where a picture carries the
argument, rules only above and below tables, and the methods written out with their formulas. Same facts as the other
versions (outreach_facts.py).
    python docs/outreach/ask_pdf_monograph.py  ->  DNA-Analyzer_Ask_2026-11_2_monograph.pdf"""
import os
import sys

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from outreach_facts import F, KINDS, TECH  # noqa: E402
import outreach_draw  # noqa: E402

V2 = os.path.join(HERE, "img", "v2")
IMG = os.path.join(HERE, "img")
OUT = os.path.join(HERE, "DNA-Analyzer_Ask_2026-11_2_monograph.pdf")

W = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Body", W + r"\pala.ttf"))
pdfmetrics.registerFont(TTFont("Bold", W + r"\palab.ttf"))
pdfmetrics.registerFont(TTFont("Ital", W + r"\palai.ttf"))
pdfmetrics.registerFont(TTFont("BoldItal", W + r"\palabi.ttf"))
pdfmetrics.registerFont(TTFont("Mono", W + r"\consola.ttf"))
registerFontFamily("Body", normal="Body", bold="Bold", italic="Ital", boldItalic="BoldItal")

INK, MUTED, RED, RULE, PAPER = (colors.HexColor(c) for c in ("#111111", "#5e5e5e", "#8b1a1a", "#9a9a9a", "#f5f1ea"))
LEFT, RIGHT = 20 * mm, 17 * mm
FULL = A4[0] - LEFT - RIGHT          # 173 mm
MAIN, GUT = 111 * mm, 7 * mm
SIDE = FULL - MAIN - GUT              # 55 mm

S = {
    "kicker": ParagraphStyle("k", fontName="Body", fontSize=9, leading=12, textColor=MUTED, spaceAfter=10),
    "title": ParagraphStyle("t", fontName="Ital", fontSize=34, leading=40, textColor=INK, spaceAfter=10),
    "sub": ParagraphStyle("s", fontName="Ital", fontSize=15, leading=21, textColor=MUTED, spaceAfter=18),
    "h1": ParagraphStyle("h1", fontName="Ital", fontSize=21, leading=26, textColor=INK, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Ital", fontSize=13.5, leading=18, textColor=INK, spaceBefore=10, spaceAfter=3),
    "p": ParagraphStyle("p", fontName="Body", fontSize=10.6, leading=15.2, textColor=INK, spaceAfter=7, alignment=TA_LEFT),
    "lead": ParagraphStyle("l", fontName="Body", fontSize=12, leading=17.5, textColor=INK, spaceAfter=9),
    "side": ParagraphStyle("sd", fontName="Body", fontSize=8.4, leading=11.4, textColor=MUTED, spaceAfter=5),
    "cap": ParagraphStyle("c", fontName="Ital", fontSize=8.6, leading=11.8, textColor=MUTED, spaceAfter=8),
    "cell": ParagraphStyle("ce", fontName="Body", fontSize=9, leading=12, textColor=INK),
    "cellh": ParagraphStyle("ch", fontName="Ital", fontSize=9, leading=12, textColor=INK),
    "formula": ParagraphStyle("f", fontName="Mono", fontSize=9.4, leading=14, textColor=INK, alignment=TA_LEFT),
    "flabel": ParagraphStyle("fl", fontName="Ital", fontSize=9.4, leading=14, textColor=MUTED, alignment=TA_LEFT),
    "toc": ParagraphStyle("toc", fontName="Body", fontSize=10.4, leading=16, textColor=INK),
    "big": ParagraphStyle("b", fontName="Body", fontSize=25, leading=28, textColor=RED),
}
for k in ("h1", "h2"):
    S[k].keepWithNext = 1


def P(t, s="p"):
    return Paragraph(t, S[s])


def para(text, note=None, style="p"):
    """A paragraph in the main column with its sidenote in the margin."""
    if not note:
        t = Table([[P(text, style), ""]], colWidths=[MAIN, GUT + SIDE])
    else:
        notes = note if isinstance(note, list) else [note]
        t = Table([[P(text, style), [P(n, "side") for n in notes]]], colWidths=[MAIN, GUT + SIDE])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (1, 0), (1, 0), GUT)]))
    return t


def h1(n, title):
    return P(f'<font color="#8b1a1a">{n}</font>&nbsp;&nbsp;{title}', "h1")


def h2(n, title):
    return P(f'<font color="#8b1a1a">{n}</font>&nbsp;&nbsp;{title}', "h2")


def _img(path, width):
    w, h = PILImage.open(path).size
    i = Image(path, width=width, height=width * h / w)
    i.hAlign = "LEFT"
    return i


def fullfig(name, caption, folder=V2, width=FULL, max_h=None):
    path = os.path.join(folder, name)
    w, h = PILImage.open(path).size
    if max_h and width * h / w > max_h:
        width = max_h * w / h
    return KeepTogether([_img(path, width), Spacer(1, 4), P(caption, "cap")])


def marginfig(text, name, caption, folder=V2, side_w=None):
    """A paragraph with a small figure (and its caption) in the margin."""
    side = [_img(os.path.join(folder, name), side_w or SIDE), Spacer(1, 3), P(caption, "side")]
    t = Table([[P(text), side]], colWidths=[MAIN, GUT + SIDE])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("LEFTPADDING", (1, 0), (1, 0), GUT)]))
    return t


def formulas(rows):
    data = [[P(a, "flabel"), P(b, "formula")] for a, b in rows]
    t = Table(data, colWidths=[34 * mm, FULL - 34 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                           ("LINEABOVE", (0, 0), (-1, 0), 0.4, RULE), ("LINEBELOW", (0, -1), (-1, -1), 0.4, RULE)]))
    return KeepTogether([Spacer(1, 2), t, Spacer(1, 8)])


def booktab(rows, widths):
    """A table with rules only above, under the header, and below (booktabs)."""
    data = [[P(c, "cellh" if i == 0 else "cell") for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LINEABOVE", (0, 0), (-1, 0), 0.9, INK),
                           ("LINEBELOW", (0, 0), (-1, 0), 0.5, INK), ("LINEBELOW", (0, -1), (-1, -1), 0.9, INK)]))
    return t


def drawing(d):
    return KeepTogether([d, Spacer(1, 6)])


COL = (INK, MUTED, RED, PAPER, colors.HexColor("#c9c3b8"))
A = F["impact"]["all"]
story = []

# --- Title page ----------------------------------------------------------------------------------------------------------
story += [
    Spacer(1, 18 * mm),
    P(f"DNA-ANALYZER \u00b7 A TECHNICAL MONOGRAPH \u00b7 VERSION {F['version']} \u00b7 NOVEMBER 2026", "kicker"),
    P("Ask your own genome", "title"),
    P("How a desktop application turns a consumer DNA test into answers a person can check, "
      "and why its design is production compatible", "sub"),
    para("A person types a question about their DNA in their own words. The application answers from public research, "
         "through the AI model the person connects, and shows the person's own results beside the studies behind them, how "
         "much each result can say, and what the evidence can't tell. The DNA file never leaves the computer. This "
         "monograph describes what has been built, the methods underneath, and how the same design serves a hosted "
         "platform.", ["Everything described here runs in the application today.",
                       "Every figure is read from the code or a recorded run; the colophon says which."], "lead"),
    Spacer(1, 10),
    booktab([["", "Contents", ""],
             ["1", "What it does", "the interface, and what a person gets"],
             ["2", "What Ask can reach", "sources and tools"],
             ["3", "The application around Ask", "the results Ask reads"],
             ["4", "Architecture", "today, and production compatible"],
             ["5", "The technical foundation", "methods and formulas, ten parts"],
             ["6", "Evidence from use", "three real conversations"],
             ["7", "Economics", "what a question costs, and why"],
             ["8", "Production compatible", "the hosted shape, the clouds, what is built"],
             ["9", "Privacy", "what leaves the computer, and the law"],
             ["10", "Shipping and verification", "installers, signed updates, tests"]],
            [10 * mm, 62 * mm, FULL - 72 * mm]),
    PageBreak()]

# --- 1 What it does -------------------------------------------------------------------------------------------------------
story += [
    h1(1, "What it does"),
    para("DNA-Analyzer reads a consumer DNA test (MyHeritage, 23andMe or AncestryDNA) on the person's own computer, fills "
         "in the positions the chip didn't measure, and analyses the result against public research: medicines, cancer and "
         "lab-test scores, nutrition, thousands of traits, and what a child of two people could inherit. Its Ask tab turns "
         "that into a conversation.",
         [f"{F['tools']} tools; {F['dbs']} research databases.", "Seven ways to connect a model."]),
    fullfig("start.png", "Figure 1. The Ask tab as a person opens it. The question box with Restricted mode and the "
            "Inheritance switch, the connected model, suggestions and earlier questions; on the right, every research source "
            "and tool Ask can use. A tile lights while it works."),
    para("The model first says how it read the question and what it plans to do. Then it works through the application's "
         "tools, one step at a time, each step streaming to the screen. The answer it writes is checked before the person "
         "sees it: every citation must be one a tool returned, every highlighted figure must appear in its source, and "
         "wording that gives clinical advice is refused.",
         "A check that fails goes back to the model with the reasons; the person sees \u201csent back\u201d in the step list."),
    para("The design choice that matters most: the model is a guest. It can't read files, browse or remember other people; "
         "it can only call the application's tools, and the tools decide what it gets back. The privacy rules and the "
         "checks live in the application, so they hold whichever model answers.",
         "This is also what makes the design production compatible (section 4)."),
    PageBreak()]

# --- 2 What Ask can reach ------------------------------------------------------------------------------------------------
story += [
    h1(2, "What Ask can reach"),
    marginfig(f"The panel beside every question lists {len(F['sources'])} research sources and the model itself, and "
              f"{F['tools']} tools. The tools fall into four kinds, coloured in the panel. {F['public']} look up research: "
              "public facts that are the same for everyone, from genes and variants to drug guidelines, GWAS traits, "
              f"studies by genotype and full-text papers. {F['personal']} read the person's DNA: their medicine results, "
              "scores, trait positions, gene activity calls and a child's predicted traits. "
              f"{F['view']} draw an explorer view into the answer. Two frame every answer: the reading of the question, "
              "shown first, and the answer, checked before it is shown.",
              "tools.png", "Figure 2. The sources and tools panel. Blue looks up research, green reads the person's DNA, "
              "purple draws a view.", side_w=40 * mm),
    Spacer(1, 6),
    booktab([["Kind", "Tools (letter logo and name)"],
             ["Looks up research"] + [", ".join(f"{t['abbr']} {t['label']}" for t in KINDS["public"])],
             ["Reads the person's DNA"] + [", ".join(f"{t['abbr']} {t['label']}" for t in KINDS["personal"])],
             ["Draws a view"] + [", ".join(f"{t['abbr']} {t['label']}" for t in KINDS["view"])],
             ["Frames the answer", "RQ Reading the question, AN The answer"]],
            [34 * mm, FULL - 34 * mm]),
    Spacer(1, 8),
    para("<b>The sources.</b> " + ", ".join(F["sources"]) + f". Behind them the application holds {F['dbs']} public research "
         "databases, each listed with its version in the application's Sources and documentation tab.",
         "A tile stays lit in the finished answer for each source the answer used: the person sees where it came from."),
    PageBreak()]

# --- 3 The application around Ask ----------------------------------------------------------------------------------------
story += [
    h1(3, "The application around Ask"),
    para("Ask answers from results the application has already worked out on the computer. Each tab is a view of the same "
         "person, and each is something Ask can read with one tool.",
         "The tabs and Ask share one set of results; nothing is computed twice."),
    booktab([["Tab", "What it shows", "Ask reads it with"],
             ["Home", f"the file, the imputation and its own accuracy check (for XY_1: {F['xy_measured']:,} measured positions, "
                      f"{F['xy_confident'] / 1e6:.1f} million confident imputed calls, {F['xy_right']}% of hidden test "
                      "positions right)", "\u2014"],
             ["Clusters", "health themes as networks of genes (cancer, fertility, muscle, nutrition), coloured by the person's "
                          "calls; lab-test and fitness scores", "YC, YS, CF"],
             ["Medicines", "CPIC and DPWG guidelines, ClinPGx annotations, drug labels, star alleles", "MO, YM, DG"],
             ["Gene pathway", "a gene's chemical lifecycle from Reactome, the person's variants on its steps", "GP, PF"],
             ["Biomarkers", f"the person's place on {A['traits']:,}+ GWAS traits, each with its impact level", "YT, SBT"],
             ["Inheritance", "a child of any XX and XY pair: traits, conditions, single-gene traits and medicine genes as "
                             "odds; predicted against actual for a real child", "CSO, IR"],
             ["Sources and documentation", f"the {F['dbs']} databases with versions, Ask's tools, what leaves the computer",
              "\u2014"]],
            [34 * mm, 106 * mm, FULL - 140 * mm]),
    PageBreak()]

# --- 4 Architecture --------------------------------------------------------------------------------------------------------
story += [
    h1(4, "Architecture"),
    para("Today Ask runs entirely on the person's computer, the strongest privacy promise a product can make. The design "
         "underneath is the one a hosted, multi-client platform uses, so each pattern below is production compatible: the "
         "same code paths serve one person on a laptop or many clients behind a gateway.",
         "Figure 3 shows one question; section 8 the hosted shape."),
    drawing(outreach_draw.local(FULL, *COL, tools=F["tools"])),
    P("Figure 3. One question on the person's computer.", "cap"),
    booktab([["Pattern", "In Ask today", "Production compatible"],
             ["Agentic loop", f"plan, call tools, read, decide; at most {F['max_turns']} steps, a budget of {F['budget']} "
                              f"lookups ({F['deep_budget']} for research)", "the same loop, run by any client or agent "
                                                                             "framework against our tools"],
             ["MCP-native tools", f"{F['tools']} tools as an MCP server on the computer; the {F['public']} public ones also "
                                  "as a remote MCP server with OAuth 2.1, built and tested",
              "the remote server behind a gateway with metering; research data as MCP resources"],
             ["Tiered inference", "rules, a small and a mid-size model, the large one for deep research",
              "a router picks the tier per job and plan"],
             ["Context engineering", "prompt caching, compact tool results, a lookup budget, short follow-up context",
              "plus caches shared across clients"],
             ["Grounding and verification", "a ledger of every tool result; deterministic checks before anything is shown",
              "a verification layer every model passes through"],
             ["Local-first privacy", "personal tools on the computer; public tools see public names only",
              "personal MCP server on the device, public servers in the cloud"],
             ["Bring your own model", "Claude Code, or a key for Anthropic, OpenAI, Gemini, Mistral, OpenRouter, any "
                                      "compatible server", "plus managed, metered model access"],
             ["Observability", "tokens and cost per question, step traces, run logs, a PDF of any conversation",
              "per-client metering and billing from the same records"]],
            [32 * mm, 72 * mm, FULL - 104 * mm]),
    PageBreak()]

# --- 5 The technical foundation ------------------------------------------------------------------------------------------
story += [h1(5, "The technical foundation"),
          para("Ask is only as good as the layer underneath. This section describes that layer as the code implements it: "
               "the method in plain words first, then the formulas.",
               "Each part names the constants the code uses, so the description can be checked against the source.")]
for k, sec in enumerate(TECH, 1):
    block = [CondPageBreak(60 * mm), h2(f"5.{k}", sec["title"]), para(f"<i>{sec['claim']}</i>")]
    for i, b in enumerate(sec["body"]):
        block.append(para(b, sec["notes"][i] if i < len(sec["notes"]) else None))
    if sec["formulas"]:
        block.append(formulas(sec["formulas"]))
    if sec["key"] == "impact":
        block += [fullfig("impact.png", f"Figure 4. How much each of {A['traits']:,} trait scores says. Median "
                          f"{A['median']}%; most traits explain little, and a few explain a lot.")]
    story += block
story += [PageBreak()]

# --- 6 Evidence from use -------------------------------------------------------------------------------------------------
story += [
    h1(6, "Evidence from use"),
    para("Three conversations from 27 November, on Claude Code with the user's own Claude plan. XY_1 and XX_1 consent to "
         "their results being shown.", "Costs are the API price of the same question, as the footer of each answer states."),
    h2("6.1", "Medicines"),
    para("\u201cWhat medicines should I be careful about using?\u201d The model planned an overview of the medicine genes, then "
         "the strongest results, then the guidelines. The answer names seven genes with guideline results bearing on about "
         "25 medicines, one card per guideline that applies, and what the genome can't tell: for 220 medicines the guidance "
         "depends on genes a chip can't read reliably, and those results are unknown, not normal.",
         ["34.4 s; 89,513 tokens read from cache; $0.063.", "The check sent the answer back twice before it was shown."]),
    fullfig("med_answer.png", "Figure 5. The answer: the reading of the question, a summary based on XY_1's DNA, the "
            "guideline cards, and the sources and tools the answer used, lit."),
    para("The follow-up, in his own words, asked for a dose. Ask doesn't give one. It read his three strongest results and "
         "reported what the guidelines list for people with his genotype, each sentence tied to its ClinPGx record, and "
         "said what this can't tell: the evidence is about groups of people, not one person's dose.",
         "Risk and evidence, never clinical advice: a rule the answer check enforces."),
    fullfig("med_dose.png", "Figure 6. The follow-up's evidence for efavirenz (CYP2B6 *1/*6), hydralazine (NAT2 *5/*5) and "
            "sertraline.", width=150 * mm),
    CondPageBreak(90 * mm),
    h2("6.2", "Cancer"),
    para("\u201cWhich cancer is most likely to kill me?\u201d The model's reading states what a genome can answer: inherited "
         "predisposition, not mortality. It looks up what the application holds, reads the cancer scores, and explains the "
         "strongest drivers from public gene and variant facts.",
         ["32.9 s; 145,979 tokens from cache; $0.060."]),
    fullfig("cancer_cards.png", "Figure 7. Part of the answer: each card's first line says what else drives that cancer, and "
            "that the score covers inherited variants only."),
    para("Asked why his lung score is high, the model reads the two variants behind it and draws how they tie to the studies. "
         "It says what it didn't find: the records retrieved for one variant concern eosinophil count and fatty acids, not "
         "lung cancer, so it claims no mechanism.", ["124 s; $0.053, plus $0.0010 for readings written once for everyone."]),
    fullfig("lung_evidence.png", "Figure 8. The evidence and what it means: a score from two variants is coarse, and leaves out "
            "smoking, age and rare high-risk variants."),
    PageBreak(),
    h2("6.3", "A child of two people"),
    para("With the Inheritance switch on and XX_1 and XY_1 picked, \u201cHow tall would a child of ours be?\u201d Both parents "
         "sit on the taller side, so the child's centre does too: Top 24% \u00b7 taller, with 8 in 10 children between Bottom "
         "41% and Top 5%. The chip says how much this score can say: 35.5%, high.",
         ["26.9 s; $0.039.", "The child is computed by the rules in 5.5, not simulated."]),
    fullfig("child_height.png", "Figure 9. A child's height: each parent's mark, the child's most likely place and its fields, "
            "how the answer ties to its study, and the evidence.", max_h=150 * mm),
    PageBreak(),
    para("One question can cover several traits at once. Here: cancer scores, weight if a girl, lean mass if a boy. The "
         "low-impact cancer scores (0.3%) and the modest weight and lean-mass scores (5.7 to 7.8%) read as the different kinds "
         "of statement they are.", "Each trait carries its own impact chip."),
    fullfig("child_cancer.png", "Figure 10. Six traits of a child of XX_1 and XY_1, each with both parents' positions and the "
            "child's 80% and 98% fields.", max_h=175 * mm),
    PageBreak()]

# --- 7 Economics ---------------------------------------------------------------------------------------------------------
story += [
    h1(7, "Economics"),
    para(f"A question re-reads a lot: the instructions, {F['tools']} tool definitions and every tool result so far go back on "
         f"each step, about {F['q_tokens_in'] / 1000:.0f} thousand input tokens against {F['q_tokens_out']:.0f} output tokens. "
         "So the measures go where the tokens are: the repeated input (prompt caching), the size of what tools return, and "
         "which model reads it.",
         [f"Measured over {F['q_turns']} questions on 24 November: ${F['q_avg']:.3f} a question.",
          f"{F['q_naive'] / F['q_avg']:.0f} times less than a naive build."]),
    fullfig("waterfall.png", "Figure 11. What one question costs, measure by measure, from a naive build to the real one.",
            folder=IMG, width=140 * mm),
    booktab([["Tier", "Model", "Jobs", "Measured cost"],
             ["0", "none: rules", "matching names, result cards, every answer check", "$0"],
             ["1", "small (Haiku)", "readings for every possible result, written once for everyone", "$0.0010 for one answer's readings"],
             ["2", "mid-size (Sonnet)", "the conversation: plan, tool calls, answer", f"${F['q_avg']:.3f} a question"],
             ["3", "large (Opus)", "the deep research agent", "$0.94 to $1.01 a question"]],
            [12 * mm, 32 * mm, 80 * mm, FULL - 124 * mm]),
    Spacer(1, 8),
    booktab([["Question, 27 November", "Time", "Tokens from cache", "Cost"]] + [list(t) for t in F["turns"]],
            [80 * mm, 20 * mm, 32 * mm, FULL - 132 * mm]),
    PageBreak()]

# --- 8 Production compatible ---------------------------------------------------------------------------------------------
story += [
    h1(8, "Production compatible"),
    para("The hosted shape of the same design. The client keeps a local MCP server for everything personal. Public tool calls "
         "go through an MCP gateway (OAuth 2.1, rate limits, metering) to hosted MCP servers that share one cache across every "
         "client; a model router places each job on its tier. The checks stay in the servers.",
         "The personal half never moves: hosting the public half puts no genetic data on anyone's servers."),
    drawing(outreach_draw.hosted(FULL, *COL)),
    P("Figure 12. The hosted shape.", "cap"),
    booktab([["Component", "AWS", "Microsoft Azure", "Google Cloud"],
             ["MCP gateway, OAuth 2.1", "API Gateway, Cognito", "API Management, Entra ID", "Apigee, Identity Platform"],
             ["Hosted MCP servers", "Fargate or Lambda", "Container Apps or Functions", "Cloud Run"],
             ["Research data", "S3, CloudFront", "Blob Storage, Front Door", "Cloud Storage, Cloud CDN"],
             ["Shared caches", "ElastiCache, DynamoDB", "Cache for Redis, Cosmos DB", "Memorystore, Firestore"],
             ["Model tiers (Claude)", "Bedrock", "Foundry", "Vertex AI"],
             ["Secrets and keys", "Secrets Manager, KMS", "Key Vault", "Secret Manager, Cloud KMS"],
             ["A Nordic region", "eu-north-1 (Stockholm)", "Sweden Central", "europe-north1 (Finland)"]],
            [36 * mm, 43 * mm, 47 * mm, FULL - 126 * mm]),
    Spacer(1, 8),
    h2("8.1", "Built and tested: the research tools as a remote MCP server"),
    para(f"The {F['public']} public research tools are served over Streamable HTTP, protected as the MCP authorization "
         "specification defines. An automated test runs the whole sign-in against a live server: a client without a token is "
         "turned away with a pointer to the server's metadata (RFC 9728), reads where to sign in (RFC 8414), registers itself "
         "(RFC 7591), signs in with a one-time proof (OAuth 2.1, PKCE), and receives a token bound to this server (RFC 8707). "
         "A wrong password, a reused code or a made-up token is refused.",
         ["cluster_analysis/agent/remote.py", "tests/test_remote_mcp.py", "No personal tool sits behind it."]),
    PageBreak()]

# --- 9 Privacy -----------------------------------------------------------------------------------------------------------
story += [
    h1(9, "Privacy"),
    marginfig("Genetic data is a special category of personal data under the GDPR. The application treats it that way in the "
              "product itself: the DNA file never leaves the computer, and what the model may see is one switch above the "
              "question box, explained where it is used. Restricted mode is on by default: the model gets the question and "
              "public research only. Turned off, it also gets the interpreted results for the items the question names "
              "(\u201cCYP2C19 normal metaboliser\u201d), never the DNA file, a name or a profile id. The panel says plainly "
              "that answers are much weaker with Restricted mode on. The explanation cites explicit consent (Art. 9(2)(a)), "
              "withdrawal at any time (Art. 7(3)), data minimisation (Art. 5(1)(c)) and the household exemption "
              "(Art. 2(2)(c)).",
              "privacy.png", "Figure 13. The panel above the question box, unfolded.", side_w=SIDE),
    Spacer(1, 10), CondPageBreak(90 * mm)]

# --- 10 Shipping ---------------------------------------------------------------------------------------------------------
story += [
    h1(10, "Shipping and verification"),
    booktab([["Part", "State on 27 November"],
             ["Windows installer", "per-user, no administrator rights; starts on a page that waits for the app and stops by "
                                   "itself when its windows close; an update keeps the people and results"],
             ["Linux", "a self-contained tarball with its own Python and Java"],
             ["Updates", "a feed signed with Ed25519; every file checked by SHA-256 before anything changes; research data, "
                         "references and imputation data update on their own, with rollback and Recompute"],
             ["Privacy", "a privacy page in the application and as the installer's first page"],
             ["Quality", f"{F['tests']} automated tests; a render check of every tab, profile and language; release workflows "
                         "that build both installers from the public code"]],
            [32 * mm, FULL - 32 * mm]),
    Spacer(1, 14),
    P("Colophon", "h2"),
    para(f"Set in Palatino. Figures from the application on 27 November 2026 (version {F['version']}); costs from each answer's "
         f"footer and from {F['q_turns']} questions measured on 24 November at Anthropic's API prices; counts read from the "
         "code (outreach_facts.py). The real child's results are never shown. Generated by "
         "docs/outreach/ask_pdf_monograph.py.", "The layout follows Edward Tufte's books: one column, notes in the margin.")]


def page(c, doc):
    c.saveState()
    c.setFont("Ital", 8.4)
    c.setFillColor(MUTED)
    if doc.page > 1:
        c.drawRightString(A4[0] - RIGHT, 11 * mm, f"Ask your own genome \u00b7 {doc.page}")
    c.restoreState()


doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT, topMargin=18 * mm, bottomMargin=18 * mm,
                        title="Ask your own genome: a technical monograph", author="DNA-Analyzer")
doc.build(story, onFirstPage=page, onLaterPages=page)
print("ok", OUT)
