"""The hybrid outreach PDF: the deck's design (ask_pdf_deck.py, assertion-evidence, 16:9) with the pages the user picked
from all three versions on 2026-11-27: the deck's cover (retitled), its one-slide summary merged with its architecture,
three technical-foundation slides, the monograph's production-compatible page and the report's privacy and impact pages,
redrawn in the deck's colours. Same facts as the others (outreach_facts.py).
    python docs/outreach/ask_pdf_hybrid.py  ->  DNA-Analyzer_Ask_2026-11_4_hybrid.pdf"""
import os
import sys

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ask_pdf_deck as d  # noqa: E402  (builds the deck's slides on import; they are cleared below)
import outreach_draw  # noqa: E402
from outreach_facts import F, TECH  # noqa: E402

OUT = os.path.join(HERE, "DNA-Analyzer_Ask_2026-11_4_hybrid.pdf")
P, CW, A = d.P, d.CW, F["impact"]["all"]
d.slides.clear()


def captions(items, w=CW, style="note"):
    """A row of short labelled captions under a picture, one column each."""
    t = d.Table([[P(f"<b>{a}</b> {b}", style) for a, b in items]], colWidths=[w / len(items)] * len(items))
    t.setStyle(d.TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("LINEABOVE", (0, 0), (-1, 0), 1.2, d.BLUE),
                             ("TOPPADDING", (0, 0), (-1, -1), 5)]))
    return t


# 1. Cover ---------------------------------------------------------------------------------------------------------------
d.slide(f"DNA-Analyzer · Ask · version {F['version']} · November 2026",
        "Ask: an MCP-agent-agnostic feature in DNA-Analyzer",
        [P("A feature of the desktop app DNA-Analyzer:<br/>public research, through the AI model the person connects.", "sub"),
         d.framed("start.png", CW, 88 * mm)], hero=True)

# 2. In one slide, with the architecture ----------------------------------------------------------------------------------
d.slide("In one slide · architecture",
        "A DNA test becomes a conversation a person can check; the model is a guest, and the data, the privacy rules and "
        "the checks stay in the app.",
        [outreach_draw.local(CW * 0.98, *d.COL, tools=F["tools"], scale=1.08),
         Spacer(1, 7 * mm),
         d.numbers([(str(F["tools"]), "tools the model works through, and nothing else"),
                    (str(F["dbs"]), "public research databases behind every fact"),
                    (f"{A['traits']:,}", "traits scored, each with how much it can say"),
                    ("7", "ways to connect a model, on the person's own account"),
                    (f"${F['q_avg']:.2f}", f"a question if paid at API prices ({F['q_turns']} measured); included in a Claude subscription")], size=30)])

# 3-4. Technical foundation: imputation (with what it adds, and where it runs), trait scores ------------------------------
OF = 3
imp = dict(next(t for t in TECH if t["key"] == "imputation"))
gain, conf = F["xy_imputed"] / F["xy_measured"], F["xy_confident"] / F["xy_measured"]
imp["body"] = [f"<b>What it adds.</b> A chip measures about 600,000 positions ({F['xy_measured']:,} for XY_1). Imputation "
               f"fills in {F['xy_imputed'] / 1e6:.1f} million, {gain:.0f} times as many; "
               f"{F['xy_confident'] / 1e6:.2f} million of them are confident calls, {conf:.0f} times what the chip read. "
               "This runs in the app's analysis pipeline when a person is added, not in Ask: Ask only reads the calls it "
               "produced."] + imp["body"]
imp["notes"] = imp["notes"][1:]
d.EXTRA["imputation"] = lambda: d.numbers([(f"{F['xy_measured'] / 1e3:.0f} k", "positions measured by the chip (XY_1)"),
                                           (f"{F['xy_imputed'] / 1e6:.0f} M", "positions after imputation"),
                                           (f"{F['xy_confident'] / 1e6:.1f} M", "confident calls (high and medium)"),
                                           (f"{F['xy_right']}%", "of hidden test positions right")], CW * 0.54, size=26)
d.tech_slide(1, imp, of=OF)
d.tech_slide(2, next(t for t in TECH if t["key"] == "traits"), of=OF)

# 5. What a trait looks like in the app: the whole card, as large as the slide allows ------------------------------------
d.slide("What a trait is", "A trait is anything a study measured across many people; the app places the person on it.",
        d.two([d.framed("height_trait.png", CW * 0.8, 134 * mm)],
              [P("<b>The trait.</b> Height, as one study measured it: Schoeler 2025, 405,540 people. Biomarkers shows "
                 f"{A['traits']:,} such traits.", "note"),
               P("<b>The place.</b> \u201cTop 25% \u00b7 taller\u201d: the dot is XY_1, the middle line the European average. "
                 "1,092 of the study's 1,304 strongest variants were read.", "note"),
               P("<b>How much it says.</b> High impact, 35.5%: these variants explain about a third of why people differ "
                 "in height, more than for 99% of traits.", "note"),
               P("<b>The genes.</b> The ten variants that move XY_1 most: the letter that pushes, XY_1's copies against "
                 "the average European, and which way it moves.", "note")], CW * 0.81))

# 6. How much a score says: the formula and the levels ------------------------------------------------------------------
ipc = next(t for t in TECH if t["key"] == "impact")
d.slide(f"Technical foundation \u00b7 3 of {OF} \u00b7 {ipc['title']}",
        "A score can rank someone in the top 5% and still say almost nothing, so every trait carries its impact.",
        d.two([P("The variants behind a polygenic score can explain little of why people differ. The <b>impact</b> score is the "
                 "share of those differences the study's strongest (lead) variants explain, computed the same way for every "
                 "trait from each variant's p-value and the study's size: a p-value gives a chi-square statistic, and for a "
                 "variant in a study of N people \u03c7\u00b2/N approximates the share of variance it explains."),
               d.table([["Level", "Impact", "Traits", "Examples"],
                        ["High", "8% and over", f"{A['levels']['high']}", "height (35.5%), lean mass is close (7.8%)"],
                        ["Modest", "3 to 8%", f"{A['levels']['modest']:,}", "BMI (6.3%), weight (5.7%)"],
                        ["Little", "under 3%", f"{A['levels']['little']:,}",
                         "general cancer (0.3%), bladder cancer (0.3%), birth weight (1.7%)"]],
                       [20 * mm, 26 * mm, 18 * mm, CW * 0.46 - 64 * mm - 10 * mm], size=10.5),
               Spacer(1, 6),
               P(f"Measurements (height, blood values) have a median of {F['impact']['measurements']['median']}%; case-control "
                 f"studies (diseases) {F['impact']['case_control']['median']}%. For the familiar traits the app also quotes what "
                 "the study's own paper says, kept only when the quote and the figure are in the paper. The level orders what "
                 "to care about first, in Biomarkers, Inheritance and Ask alike.", "note")],
              [d.img("impact.png", CW * 0.52, 82 * mm),
               P(f"{A['traits']:,} traits scored (44 left without a figure: brain-scan maps, multi-trait analyses, sums past "
                 f"50%). Median {A['median']}%, mean {A['mean']}%; half fall between {A['p25']}% and {A['p75']}%.", "note"),
               Spacer(1, 4), d.formulas(ipc["formulas"], CW * 0.52)], CW * 0.46))

# 7. Production compatible (the monograph's page 17) ---------------------------------------------------------------------
LW = CW * 0.6
d.slide("Production compatible",
        "Hosted, the same design adds a gateway, shared caches and a model router; the personal half never moves.",
        d.two([outreach_draw.hosted(LW - 8 * mm, *d.COL, scale=1.1)],
              [P("The client keeps a local MCP server for everything personal. Public tool calls go through an MCP gateway "
                 "(OAuth 2.1, rate limits, metering) to hosted MCP servers that share one cache across every client; a model "
                 "router places each job on its tier. The checks stay in the servers.", "note"),
               P("Hosting the public half puts no genetic data on anyone's servers.", "note"),
               Spacer(1, 4),
               d.table([["Component", "AWS", "Microsoft Azure", "Google Cloud"],
                        ["MCP gateway, OAuth 2.1", "API Gateway, Cognito", "API Management, Entra ID", "Apigee, Identity Platform"],
                        ["Hosted MCP servers", "Fargate or Lambda", "Container Apps or Functions", "Cloud Run"],
                        ["Research data", "S3, CloudFront", "Blob Storage, Front Door", "Cloud Storage, Cloud CDN"],
                        ["Shared caches", "ElastiCache, DynamoDB", "Cache for Redis, Cosmos DB", "Memorystore, Firestore"],
                        ["Model tiers (Claude)", "Bedrock", "Foundry", "Vertex AI"],
                        ["Secrets and keys", "Secrets Manager, KMS", "Key Vault", "Secret Manager, Cloud KMS"],
                        ["A Nordic region", "eu-north-1 (Stockholm)", "Sweden Central", "europe-north1 (Finland)"]],
                       [30 * mm] + [(CW - LW - 30 * mm) / 3] * 3, size=8.8)], LW))

# 8. Privacy (the report's page 8) ---------------------------------------------------------------------------------------
RW = CW * 0.4
SEG = "How Ask works \u00b7 {} of 5 \u00b7 {}"
d.slide(SEG.format(1, "Privacy"),
        "Privacy you can see, and switch: what the model may see is one switch above the question box, on by default.",
        d.two([d.framed("privacy.png", RW - 10 * mm, 122 * mm)],
              [P("Genetic data is a special category of personal data under the GDPR. DNA-Analyzer treats it that way in the "
                 "product itself, not in a policy document: the DNA file never leaves the computer."),
               d.table([["Mode", "The model receives"],
                        ["<font color='#1f8a5b'>Restricted mode on</font> (the default)",
                         "the question and public research only; personal tools return only the kind of result shown"],
                        ["<font color='#b7791f'>Restricted mode off</font>",
                         "also the interpreted results for the items the question names: “CYP2C19 normal metaboliser”, "
                         "“LDL cholesterol: Top 20% · higher”"],
                        ["Never", "the DNA file, results the question didn't name, the person's name or profile id"]],
                       [50 * mm, CW - RW - 50 * mm], size=10.5),
               Spacer(1, 6),
               P("<b>The trade-off is stated.</b> With Restricted mode on, the answer is much weaker: the model can only explain "
                 "the research in general, and the app places the person's results next to it. The panel says so."),
               P("<b>A child's results</b> follow the same switch, and leave only as bands and odds (“Top 24% · "
                 "taller”, “1 in 4”), with the parents called “the XX parent” and “the XY parent”."),
               P("<b>In law and in code.</b> Explicit consent for genetic data (GDPR Art. 9(2)(a)): Restricted mode stays on "
                 "until the person turns it off, and turning it back on stops sending from the next question (Art. 7(3)). Only "
                 "what a question needs is sent (Art. 5(1)(c)); the household exemption (Art. 2(2)(c)) covers running it for "
                 "oneself and one's family. The public research tools never read personal data: an automated test checks "
                 "every one of them.", "note")], RW))

# 9. A question being handled ------------------------------------------------------------------------------------------
d.slide(SEG.format(2, "A question at work"),
        "While a question is handled, the plan is shown first, then every step, and each source and tool lights up as it "
        "is used.",
        [d.framed("med_working.png", CW, 100 * mm), Spacer(1, 4 * mm),
         captions([("How the question was understood.", "The model's interpretation and its plan, shown before any research."),
                   ("Every step.", "Each tool call as it happens; YOUR DNA marks steps that read the person's results."),
                   ("Reading now.", "The sources in use light up (ClinPGx, CPIC, ChEMBL), and the connected model."),
                   ("Tools \u00b7 calling now.", "The tool in use, coloured by kind: research, your DNA, a view."),
                   ("Cost, estimated.", "Tokens and what they would cost at API prices; run on a Claude subscription, as here, nothing extra is paid.")])])

# 10-12. A badly framed question, understood: the two screenshots whole, with numbered markers ---------------------------
def numbered(items, style="note"):
    """Captions keyed to the numbered markers drawn on a screenshot (ask_crops.MARKS)."""
    return [P(f"<font color='#3451c6'><b>{k}</b></font>&nbsp;&nbsp;<b>{a}</b> {b}", style) for k, (a, b) in enumerate(items, 1)]


d.slide(SEG.format(3, "Cancer: the question"),
        "A badly framed question, understood: Ask understood the worry behind it, said what a genome can't tell, and set out "
        "to answer the rest.",
        [d.framed("cancer_working_marked.png", CW, 94 * mm), Spacer(1, 4 * mm),
         captions([("1 The question as asked.", "\u201cI'm worried about my risk of cancer? Which cancer is most likely "
                                                "to kill me?\u201d A worry and a question about death, which no genome can "
                                                "answer."),
                   ("2 How it was understood.", "\u201cWhich cancer your inherited genetics point to as the biggest risk\u201d, "
                                          "and the limit said up front: predisposition only, not mortality."),
                   ("3 The plan, then every step.", "Find the cancer traits, score XY_1 on all of them, explain the "
                                                    "top drivers with public facts; each step shown as it runs."),
                   ("4 At work.", "Open Targets, GWAS and PGS Catalog, IARC and the European Code Against Cancer light "
                                  "up; EH looks up research, YS reads XY_1's scores.")])])

d.slide(SEG.format(4, "Cancer: the answer"),
        "The answer gives the person what they were after: where their inherited risk is highest, and why.",
        d.two([d.framed("cancer_answer_marked.png", CW * 0.66, 134 * mm)],
              numbered([("What the scores show.", "Prostate, lung, pancreas and basal cell carcinoma stand out, each with "
                                                  "the variants behind it, the copies XY_1 carries and the study it comes "
                                                  "from (PubMed ids from the tools)."),
                        ("Beyond the scores.", "It points to what else moves real risk (diet, smoking, medicines, age, "
                                               "rare variants such as BRCA, how early a cancer is found), so the person "
                                               "knows what to look at, in wording that stays within what the evidence "
                                               "shows."),
                        ("XY_1's genetic scores.", "Eight cancers drawn from the explorer, each with its place on the "
                                                   "scale and the variants that move it."),
                        ("Sources and tools used.", "What lit up during the answer stays lit: Open Targets, GWAS and PGS "
                                                    "Catalog, ClinVar, 1000 Genomes, ClinPGx, IARC, the European Code "
                                                    "Against Cancer.")], "p"),
              CW * 0.68))

d.slide(SEG.format(5, "Cancer: the digest"),
        "In one answer: where XY_1's inherited cancer risk is highest, what drives it, and what else moves it.",
        [d.two([d.img("cancer_digest.png", CW * 0.56, 104 * mm)],
               numbered([("Where it is highest.", "Lung and prostate cancer in the top 10% of Europeans; pancreatic cancer "
                                                  "and basal cell carcinoma in the top quarter. Kidney cancer sits on the "
                                                  "lower side."),
                         ("What drives it.", "The variants behind each score by name and copy count, such as two copies "
                                             "of G at rs6983267 (POU5F1B) for prostate cancer, each tied to its study."),
                         ("What else moves it.", "Known causes stated as facts beside the scores: tobacco for lung and "
                                                 "pancreatic cancer, the sun for basal cell carcinoma; age, weight and "
                                                 "medicines for all."),
                         ("What it rests on.", "Eight published scores from the PGS Catalog, 15 to 137 variants each, "
                                               "nearly all read in XY_1's file.")], "p"),
               CW * 0.58),
         Spacer(1, 4 * mm),
         d.numbers([("8", "cancers scored"), ("4", "worth attention"), ("2", "papers cited"), ("32.9 s", "to the answer"),
                    ("$0", "paid on a Claude subscription (\u2248 $0.06 at API prices)")], size=26)])

# 13-17. Inheritance: what a child of two profiles could inherit ---------------------------------------------------------
INH = "How Ask works \u00b7 inheritance \u00b7 {} of 5 \u00b7 {}"
d.slide(INH.format(1, "Two parents"),
        "Switch on Inheritance and pick two profiles: Ask then answers about a child the two could have, worked out "
        "by Mendel's rules.",
        d.two([d.framed("inh_toggle.png", CW * 0.6, 30 * mm), Spacer(1, 5 * mm),
               P("Under the question box, <b>Inheritance</b> takes an XX and an XY profile. Every question is then about "
                 "their child: at each variant the child gets one copy from each parent, so some results are settled and "
                 "some left to chance, and the app adds them up into a place and a range."),
               P("<b>The card on the right is from the Inheritance tab, not from Ask.</b> The Inheritance module works out, "
                 "for any XX and XY profile on the computer, what their child could inherit: "
                 "2,125 trait scales like this one, conditions, and "
                 "medicine genes. Ask reads it through its <i>my_child</i> tool (CSO), and that is what lets it answer "
                 "questions about a hypothetical child: the module computes the results, Ask explains them."),
               Spacer(1, 2 * mm)] +
              numbered([("The child's most likely place.", "Bottom 28% \u00b7 lower LDL cholesterol."),
                        ("The scale.", "\u25bc XX_1 and \u25b2 XY_1, the dot the child, and the fields 8 in 10 and 98 in 100 "
                                       "children land in."),
                        ("Each parent.", "XX_1 Bottom 8% \u00b7 lower, XY_1 Top 40% \u00b7 higher."),
                        ("Settled or chance.", "Of the study's 368 variants, 136 are settled (both parents pass on the same), "
                                               "145 are left to chance, 87 couldn't be read."),
                        ("Who pushes.", "84.5% of the push comes from XX_1, towards lower; 15.5% from XY_1, towards "
                                        "higher. Graham 2021, 1,320,016 people.")]),
              [d.framed("inh_ldl_marked.png", CW * 0.3, 126 * mm),
               P("From the Inheritance tab: a child of XX_1 and XY_1, LDL cholesterol.", "note")], CW * 0.64))

d.slide(INH.format(2, "How tall?"),
        "Asked how tall a child would be, Ask gives a place and a range, not centimetres, and how much the score can say.",
        d.two([d.framed("child_height_marked.png", CW * 0.66, 134 * mm)],
              numbered([("The question.", "\u201cHow tall would a child of ours be?\u201d"),
                        ("How it was understood.", "A polygenic estimate from the two selected profiles, not an exact "
                                                   "height; the plan is three steps."),
                        ("The answer.", "Top 24% \u00b7 taller, with the middle 80% from Bottom 41% to Top 5%; both "
                                        "parents sit on the taller side."),
                        ("The scale.", "Both parents, the child's most likely place and its fields, with the impact: "
                                       "high, 35.5%."),
                        ("How it ties together.", "The areas the question needs, each parent behind them, and the "
                                                  "study."),
                        ("The detail.", "1,304 lead variants: 458 settled in the pair, 566 left to chance, 280 not read. "
                                        "26.9 s; nothing paid on a Claude subscription.")], "p"), CW * 0.68))

d.slide(INH.format(3, "Cancer, weight, muscle"),
        "A question in three parts, with conditions, is split into its parts, and each result says how much it can say.",
        d.two([d.framed("child_cancer_marked.png", CW * 0.66, 134 * mm)],
              numbered([("The question.", "Cancer; and if a girl, her weight; if a boy, his muscle mass."),
                        ("How it was understood.", "Three aims, cancer, body weight and muscle mass, as polygenic "
                                                   "positions, not outcomes."),
                        ("The answer.", "Cancer Top 26% \u00b7 higher, mostly from XY_1; a girl's weight Bottom 23% "
                                        "\u00b7 lower; a boy's lean mass Top 23% \u00b7 more lean mass."),
                        ("Little impact, shown.", "The general cancer score explains 0.3% of the differences between "
                                                  "people, and the chip says so beside the result."),
                        ("Parents pulling apart.", "BMI: XX_1 Top 13% \u00b7 higher, XY_1 Bottom 14% \u00b7 lower, so "
                                                   "the child centres near the middle with a wide range.")], "p"),
              CW * 0.68))

d.slide(INH.format(4, "The evidence"),
        "Each part rests on its own study, and the answer explains where the results differ and why.",
        d.two([d.framed("child_weight_marked.png", CW * 0.66, 134 * mm)],
              numbered([("Lean mass.", "Both parents Top 23%, so the child centres there too; impact 7.8%, modest."),
                        ("How it ties together.", "Six areas, each with its study: cancer, bladder and skin cancer, a "
                                                  "girl's weight and BMI, a boy's lean body mass."),
                        ("The evidence in detail.", "Study sizes and variant counts; why weight and BMI differ (weight "
                                                    "also tracks height and build); what lean mass is and isn't."),
                        ("The child's scores.", "Each result as a card: the most likely place and the middle 80%.")],
                       "p"), CW * 0.68))

d.slide(INH.format(5, "The digest"),
        "For a child of XX_1 and XY_1: each trait's likely place, its range, and how much the score can say, side by side.",
        [d.two([d.img("child_digest.png", CW * 0.6, 112 * mm)],
               numbered([("Height carries the most.", "Its score explains 35.5% of the differences between people: the "
                                                      "child's Top 24% \u00b7 taller is the firmest result here."),
                         ("Where parents agree, the child follows.", "Height and lean mass: both parents near Top 23%, the "
                                                                     "child too."),
                         ("Where they disagree, the range widens.", "BMI and birth weight: the parents sit on opposite "
                                                                     "sides, the child near the middle, the field wide."),
                         ("Cancer scores are shown, and weighed.", "Bladder cancer Top 10% \u00b7 higher, but its score "
                                                                   "explains 0.3%: the impact says how far to lean on it.")],
                        "p"), CW * 0.62),
         Spacer(1, 3 * mm),
         d.numbers([("2,125", "traits predicted for the pair"), ("2", "questions asked"), ("26.9 s", "for the height "
                                                                                                    "answer"),
                    ("$0", "paid on a Claude subscription (\u2248 $0.04 at API prices)")], size=24)])

# 18-19. In depth: privacy and the law; the PDF to take along ----------------------------------------------------------
d.pdfmetrics.registerFont(d.TTFont("Sym", r"C:\Windows\Fonts\seguisym.ttf"))
OK = "<font name='Sym' color='#1f8a5b'>\u2714</font>"
LAW = [("Art. 9", "Genetic data is a special category", "Analysed only on the person's computer; the DNA file never leaves it."),
       ("Art. 9(2)(a), 7(3)", "Explicit consent, withdrawable", "External access to results is off until the person turns it on; "
                                                                 "turned off, sending stops from the next question."),
       ("Art. 5(1)(c)", "Data minimisation", "Only the interpreted results a question names; never the DNA file, genotypes, "
                                            "name or profile id."),
       ("Art. 25", "Privacy by design and by default", "Restricted mode on by default; the app is served on 127.0.0.1 only, "
                                                      "unreachable from the network."),
       ("Art. 32", "Security of processing", "API keys encrypted for the user (Windows DPAPI); updates signed, every file "
                                             "checksummed."),
       ("Art. 17", "Right to erasure", "Delete a person, or everything, from the App menu; uninstalling asks about the data."),
       ("Art. 12\u201315", "Transparency", "A privacy page lists every way data leaves; each answer's PDF records the model, "
                                         "the mode and every tool call."),
       ("Ch. V", "Transfers outside the EU", "None by us. With Restricted mode on, no personal result reaches the chosen "
                                             "model, wherever it runs."),
       ("Art. 2(2)(c)", "Household exemption", "Run by a person for themselves and their family; we hold no data, so there "
                                               "is none of ours to breach.")]
LT = d.table([["", "GDPR", "The rule", "How DNA-Analyzer meets it"]] +
             [[OK, a, b, c] for a, b, c in LAW], [8 * mm, 27 * mm, 46 * mm, CW * 0.62 - 91 * mm], size=9.4)
d.slide("In depth \u00b7 Privacy and the law",
        "Genetic data is the most protected kind of personal data in Europe: DNA-Analyzer meets each rule in its design, "
        "not in a policy.",
        d.two([LT],
              [P("<b>Nothing of ours to breach.</b> No account, no login, no server that holds data: the DNA file, the "
                 "imputation, every result and every Ask conversation stay in the app's data folder."),
               P("<b>What leaves, and only then:</b>"),
               d.table([["When", "What it carries"],
                        ["A question in Ask", "the question and public research; with Restricted mode off, also the "
                                              "interpreted results it names"],
                        ["A research lookup", "public names only: a gene, a drug, a condition"],
                        ["An update check", "the app's name and version, nothing else"]],
                       [30 * mm, CW * 0.38 - 30 * mm], size=9.4),
               Spacer(1, 4),
               P("<b>Restricted mode off is still secure, just less private.</b> The DNA file and the genotypes still "
                 "stay on the computer; only the interpreted results a question names go, over an encrypted connection, "
                 "to the model the person chose, under their own key or login. One switch turns it back on."),
               P("<b>Tested, not promised.</b> An automated test checks that no public research tool can read personal "
                 "data, on every build."),
               P("Checked by us against the GDPR's text; not a certification.", "note")], CW * 0.62))

d.slide("In depth \u00b7 Save as PDF, and take it to go",
        "Every Ask conversation can leave with the person as a PDF: the answer, its evidence and every step behind it, "
        "made on the computer.",
        d.two([d.img("report_fan.png", CW * 0.5, 136 * mm)],
               numbered([("What's in it.", "The question, how it was understood, the answer, the person's readings and the "
                                           "results shown on screen."),
                         ("The whole chain.", "Every tool, in order: what it was called with, what came back, and which "
                                              "database it read; the sources with links."),
                         ("Checks shown, not hidden.", "When the answer check sent a draft back, for a figure not in the "
                                                       "cited paper, the report says so, in red."),
                         ("Made offline.", "From the saved conversation: no model is called, nothing is sent, and the file "
                                           "is written only where the person saves it."),
                         ("Take it to go: next.", "The PDF as the format a person carries: on a phone, printed, or filed "
                                                  "with their own records; a full record of what was asked, what the "
                                                  "evidence said, and where it came from.")], "p"),
               CW * 0.52))

d.build(d.slides, OUT, "Ask: an MCP-agent-agnostic feature in DNA-Analyzer")
