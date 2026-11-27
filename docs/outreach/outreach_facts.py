"""Everything the three outreach PDFs state, in one place: the figures (read from the code and the recorded runs) and the
technical foundation (the methods as the code implements them). The builders (ask_pdf_v2.py, ask_pdf_monograph.py,
ask_pdf_deck.py) only lay this out, so the three versions can't disagree.

Person-derived figures are XY_1's and XX_1's (both consent, CLAUDE.md); never XX_2's."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "cluster_analysis", "explorer"))
_cwd = os.getcwd()
os.chdir(ROOT)
from cluster_analysis.version import VERSION  # noqa: E402
from cluster_analysis.inheritance import gwas_impact, predict  # noqa: E402
from cluster_analysis.explorer import build as xbuild  # noqa: E402
from cluster_analysis.agent import converse, tools as agent_tools  # noqa: E402
from genome import impute  # noqa: E402

REG = xbuild.agent_tools()
KINDS = {k: [t for t in REG if t["kind"] == k] for k in ("public", "personal", "view", "control")}
_models = predict.load_models()
TOK = json.load(open(os.path.join(HERE, "ask_tokens.json")))
os.chdir(_cwd)

F = {
    "version": VERSION,
    "tools": len(REG), "public": len(KINDS["public"]), "personal": len(KINDS["personal"]), "view": len(KINDS["view"]),
    "dbs": len(json.load(open(os.path.join(ROOT, "cluster_analysis", "explorer", "sources.json"), encoding="utf-8"))["databases"]),
    "impact": gwas_impact.summary(),
    "models": len(_models), "model_variants": sum(len(m["variants"]) for m in _models),
    "x_models": sum(1 for m in _models if any(v.get("x") for v in m["variants"])),
    "q_avg": TOK["average"]["actual"], "q_naive": TOK["average"]["opus_no_cache_raw_tools"], "q_turns": TOK["turns"],
    "q_tokens_in": TOK["average"]["tokens_in"], "q_tokens_out": TOK["average"]["tokens_out"],
    "max_turns": converse.MAX_TURNS, "budget": agent_tools.CALL_BUDGET, "deep_budget": agent_tools.DEEP_BUDGET,
    "max_rejections": agent_tools.MAX_REJECTIONS,
    "tier_high": impute.HIGH, "tier_medium": impute.MEDIUM, "min_sensitivity": impute.MIN_SENSITIVITY, "min_n": impute.MIN_N,
    "gws": predict.GWS, "locus_kb": predict.LOCUS // 1000, "min_study_n": predict.MIN_N, "min_variants": predict.MIN_VARIANTS,
    "tests": 199,                     # python -m unittest discover -s tests, 2026-11-27
    "panel_people": 3202, "bundle_lookups": 46364, "bundle_mb": 362,
    # XY_1's imputation (data/output/imputation/XY_1/1kgp_hc/summary.json; shown on his Home page; he consents)
    "xy_measured": 584626, "xy_imputed": 63317226, "xy_confident": 5655392, "xy_right": 98.9,
    # this machine's pipeline timings (data/output/pipeline/timings.json): Intel i7-7700K
    "t_impute_min": 40, "t_analyse_min": 24,
    "providers": ["Claude Code (the user's Claude login)", "Anthropic API key", "OpenAI", "Google Gemini", "Mistral",
                  "OpenRouter", "any OpenAI-compatible server"],
    "sources": ["Open Targets", "GWAS Catalog", "PGS Catalog", "ClinVar", "1000 Genomes", "ClinPGx", "CPIC", "ChEMBL",
                "UniProt", "Gene Ontology", "STRING", "Reactome", "IARC Monographs", "European Code Against Cancer",
                "Nordic Nutrition", "Europe PMC"],
    # the footers of the 27 November answers
    "turns": [("Which medicines should I be careful about?", "34.4 s", "89,513", "$0.063"),
              ("Which cancer is most likely to kill me?", "32.9 s", "145,979", "$0.060"),
              ("Why is my lung-cancer score high? (follow-up)", "124 s", "124,432", "$0.053 + $0.0010 readings"),
              ("How tall would a child of ours be?", "26.9 s", "87,849", "$0.039")],
}
A = F["impact"]["all"]

# --- The technical foundation ------------------------------------------------------------------------------------------
# Each section: title, one-line claim, paragraphs (plain language first, detail after), formulas [(label, text)], and
# margin notes (short facts for sidenotes). The formulas are plain text with Unicode, readable in any layout.
TECH = [
    {"key": "pipeline", "title": "From a DNA file to results, on one computer",
     "claim": "Every step runs locally, each one a separate package that meets the others only through files.",
     "body": [
         "A consumer test (MyHeritage, 23andMe or AncestryDNA) gives about 600,000 measured positions on the older genome "
         "build, GRCh37. The pipeline reads the file's own format, lifts each position to GRCh38 with UCSC's chain file, "
         "imputes the positions the chip didn't measure, and then runs every analysis over the imputed calls: health "
         "themes, gene function calls, medicines, nutrition, lab-test, fitness and cancer scores, trait scores and "
         "inheritance.",
         "The packages meet only through files: the person's calls, each package's outputs, the explorer's datasets. Any "
         "one of them can be rebuilt or replaced without touching the others, and every output is written whole or not at "
         "all (a temporary name, renamed when complete), so a stopped run never leaves a half file that looks finished."],
     "formulas": [],
     "notes": [f"{F['xy_measured']:,} positions measured in XY_1's file.",
               f"About {F['t_impute_min']} minutes to impute and {F['t_analyse_min']} to analyse, on a 2017 desktop "
               "processor (Intel i7-7700K)."]},
    {"key": "imputation", "title": "Imputation, with its accuracy measured on each person",
     "claim": "The app doesn't trust imputation on faith: it tests it on every person's own file, and the tiers come from that test.",
     "body": [
         f"Imputation compares the measured positions with the full genomes of the {F['panel_people']:,} people of the "
         "1000 Genomes high-coverage panel, finds who shares each stretch of DNA, and reads the positions in between from "
         "them (Beagle 5.5, GRCh38 genetic maps).",
         "To know how far to trust it, every tenth measured position is hidden, imputed as if it had never been read, and "
         "compared with the real answer. The hidden calls are sorted into cells by how common the variant is (common 5% "
         "and over, uncommon 1 to 5%, rare under 1%), by Beagle's own probability for the call, and by whether the call "
         f"says the person carries the less common allele. A cell's measured accuracy sets the tier of every imputed call "
         f"like it: high at {F['tier_high'] * 100:.0f}% and over, medium at {F['tier_medium'] * 100:.0f}%, and a cell needs "
         f"{F['min_n']} hidden calls before it counts.",
         "A “doesn't carry it” call needs more: imputation must have found at least "
         f"{F['min_sensitivity'] * 100:.0f}% of the real carriers in that frequency band. Where it didn't, a rare variant "
         "that matters (a drug gene, a disease variant) is shown as “not detected, not excluded”, never as a clean "
         "result."],
     "formulas": [("tier of a call", "accuracy of its cell (frequency band × probability band × carrier or not), "
                                     "measured on the person's own hidden positions"),
                  ("a “doesn't carry it” call counts", "only if real carriers found / real carriers ≥ "
                                                                   f"{F['min_sensitivity']:.2f} in its band")],
     "notes": [f"XY_1: {F['xy_imputed'] / 1e6:.1f} million positions imputed; {F['xy_confident'] / 1e6:.2f} million "
               f"confident calls; {F['xy_right']}% of hidden test positions right.",
               "Most of the 63 million are variants no European in the panel carries: there the answer is the default."]},
    {"key": "traits", "title": "Trait scores from the GWAS Catalog",
     "claim": f"{F['models']:,} trait models, built from the published studies by one rule, with no hand-tuning.",
     "body": [
         "For each trait the app takes the GWAS Catalog's genome-wide significant associations (p below "
         f"{F['gws']:g}) that report an effect size and an effect allele. One study anchors the model: a European-only "
         f"sample where there is one, then the most independent lead variants, then the largest, with at least "
         f"{F['min_study_n']:,} people. Lead variants closer than {F['locus_kb']} kb are clumped to the strongest, and a "
         f"model needs at least {F['min_variants']}. Each variant's weight is the study's beta, or the logarithm of its odds "
         "ratio; each is aligned to the 1000 Genomes site list, which gives its European frequency.",
         "A person's score adds up their copies of each effect allele times its weight, and is placed against the "
         "population the same weights would produce under Hardy-Weinberg equilibrium. The result is a percentile, shown "
         "as “Top 24% · taller”, never rounded into bands. A variant that can't be read counts as the "
         "average, so missing data pulls a score toward the middle, never away from it.",
         "On the X chromosome a man carries one copy. Men are counted on the 0/2 scale (the coding genome-wide studies use "
         "for dosage compensation), and each person is ranked against their own sex."],
     "formulas": [("score", "S = Σ wᵢ dᵢ    (dᵢ: copies of the effect allele, 0 to 2)"),
                  ("population mean", "μ = Σ 2fᵢ wᵢ"),
                  ("population variance", "σ² = Σ 2fᵢ(1 − fᵢ) wᵢ²    (a man's X: "
                                          "4fᵢ(1 − fᵢ) wᵢ²)"),
                  ("place", "z = (S − μ) / σ,   percentile = Φ(z)")],
     "notes": [f"{F['models']:,} models, {F['model_variants']:,} variants; {F['x_models']} models include X-chromosome variants.",
               "Weights and frequencies come from the studies and the panel; nothing is fitted to anyone's results."]},
    {"key": "impact", "title": "How much a score can say",
     "claim": "Every score carries the share of human variation its variants explain, so a result's weight is visible.",
     "body": [
         "A score can put someone in the top 5% and still say little, if its variants explain little of why people differ. "
         "Each trait therefore carries its impact: the variance its lead variants explain, estimated the same way for every "
         "study from each variant's p-value and the study's size. A p-value gives a chi-square statistic; for a variant in "
         "a study of N people, χ²/N approximates the share of variance it explains; the shares add up across "
         "independent lead variants.",
         f"Across {A['traits']:,} traits the median is {A['median']}% and the mean {A['mean']}%. Levels: high at 8% and over "
         f"({A['levels']['high']} traits), modest 3 to 8% ({A['levels']['modest']:,}), little under 3% "
         f"({A['levels']['little']:,}). Diseases studied as cases and controls sit far lower (median "
         f"{F['impact']['case_control']['median']}%) than measurements ({F['impact']['measurements']['median']}%). For the "
         "familiar traits the app also quotes the study's own paper, kept only when the quote and its figure are found in "
         "the paper's text."],
     "formulas": [("impact", "R² ≈ Σ χ²ᵢ / N    over the lead variants, χ²ᵢ from "
                             "−log₁₀ pᵢ (1 degree of freedom)")],
     "notes": ["Height: 35.5%, high. A general cancer score: 0.3%, little.",
               f"{F['impact']['flagged']} studies get no figure (brain-scan maps, multi-trait analyses, sums past 50%)."]},
    {"key": "inheritance", "title": "A child of two people, by Mendel's rules",
     "claim": "Each parent passes one of two copies at every variant; the child's place follows exactly, with its spread.",
     "body": [
         "At each variant a parent with d copies of the effect allele passes it with probability q = d/2. The child's "
         "expected score and its variance follow in closed form, so the most likely place and the fields that 8 in 10 and "
         "98 in 100 children would land in are exact for the model, not simulated.",
         "A daughter gets one X from each parent (her father's for certain); a son gets only his mother's, counted 0 or 2. "
         "Predictions for a daughter and a son are made separately where the X matters. Profiles can name their parents, "
         "so a parent and child, or siblings, are never paired as a couple.",
         "The same rules give odds for single-gene traits, carrier states for recessive, dominant and X-linked conditions "
         "(ClinVar's reviewed pathogenic variants) and a child's medicine-gene types."],
     "formulas": [("child mean", "Σ (q₁ + q₂) wᵢ    q₁, q₂ = d/2 for each parent"),
                  ("child variance", "Σ [q₁(1 − q₁) + q₂(1 − q₂)] wᵢ²"),
                  ("a son's X", "mean 2q₁ wᵢ, variance 4q₁(1 − q₁) wᵢ²    (q₁: his mother)"),
                  ("fields", "z ± 1.2816 σ (8 in 10), z ± 2.3263 σ (98 in 100)")],
     "notes": ["The child is computed, not a person: it needs no consent of its own; Restricted mode decides for it."]},
    {"key": "forecast", "title": "Predictions sealed before they are tested",
     "claim": "A forecast is locked with a hash before the child's DNA is read, so the test can't be bent afterwards.",
     "body": [
         "Before a real child's DNA is added, the app writes everything it predicts for a child of the pair, from the "
         "parents alone: the odds at every variant, the place on every trait, and the predicted child as one vector over "
         "all traits. The file is sealed with a SHA-256 hash of its content, recorded in an append-only ledger. The check "
         "refuses a forecast whose content changed, or one made after the child was added.",
         "The check measures, from the most basic to the most derived: Mendel errors by call tier; information per variant "
         "over knowing only population frequencies; how often settled variants came out as settled; whether the child's "
         "own scores fall inside the 80% and 98% fields as often as they should; and where the child lands among 500 "
         "simulated siblings and 500 strangers.",
         "It has been run once on a real family. The child's results stay private; the method's flaws it exposed are being "
         "fixed, and a re-test follows."],
     "formulas": [("seal", "sha256(canonical JSON of the forecast), appended to the ledger"),
                  ("calibration", "(actual − predicted) / spread should be standard normal: 80% inside ±1.28, "
                                  "98% inside ±2.33")],
     "notes": ["The public demo uses a 1000 Genomes parent-child trio instead, so anyone can repeat it."]},
    {"key": "agent", "title": "The agent: a loop with the rules on the app's side",
     "claim": "The model plans and calls tools; the app holds the data, the privacy rules and the checks.",
     "body": [
         f"Ask is a tool-using loop. The model first states how it read the question and its plan; then it calls tools, "
         f"reads what they return and decides the next step, at most {F['max_turns']} steps, with a budget of "
         f"{F['budget']} lookups a question ({F['deep_budget']} for research questions). It ends by calling an answer tool.",
         "Every tool result goes into a ledger. The answer is checked against it before anything is shown: each citation "
         "must be one a tool returned in this conversation, each highlighted figure must appear in the source it cites, "
         "clinical-advice wording is refused, an answer must cover the areas its plan named, and a question about what "
         "works needs research by genotype. A failed check goes back to the model with the reasons; after "
         f"{F['max_rejections']} rejections the next answer is accepted without what it couldn't support.",
         "Readings, the cards under each answer, are written once per possible result by the small model, without knowing "
         "whose genome it is, and picked on the computer for the person."],
     "formulas": [],
     "notes": [f"{F['tools']} tools: {F['public']} research, {F['personal']} personal, {F['view']} views, 2 that frame the answer."]},
    {"key": "privacy", "title": "Privacy engineered into the tools",
     "claim": "What the model may see is decided by the kind of tool, not by trust in the model.",
     "body": [
         "Public tools return research facts and read no personal data; an automated test checks every one of them. "
         "Personal tools draw the person's results on their screen; with Restricted mode on (the default) the model gets "
         "only the kind of result shown, and with it off, the interpreted results for the items the question named. The "
         "DNA file, raw genotypes outside those items, and the person's name or profile id are never sent. Searches are "
         "built from public names only.",
         "The app serves its page on 127.0.0.1 only; every request must name this machine, and every write must carry a "
         "header another site's page can't send. API keys are encrypted for the Windows user (DPAPI) or kept in a file only "
         "the owner can read on Linux, and no endpoint returns them."],
     "formulas": [],
     "notes": ["A child's results leave only as bands and odds, with the parents called “the XX parent” and "
               "“the XY parent”."]},
    {"key": "interfaces", "title": "Standard interfaces: MCP, OAuth 2.1, any model",
     "claim": "The tools speak the Model Context Protocol, so other agents can use them; the model is replaceable.",
     "body": [
         f"The {F['tools']} tools are an MCP server on the computer; Claude Code runs it with only these tools "
         f"(strict MCP configuration). The {F['public']} public tools also run as a remote MCP server over Streamable HTTP, "
         "protected as the MCP authorization specification defines (OAuth 2.1 with PKCE, protected-resource metadata, "
         "dynamic client registration, tokens bound to the server); an automated test runs the whole sign-in against a "
         "live server.",
         "Models: the person's Claude login through Claude Code, the Anthropic API with prompt caching, or one "
         "OpenAI-compatible client for OpenAI, Gemini, Mistral, OpenRouter or any compatible server, with no extra SDK."],
     "formulas": [],
     "notes": ["RFC 9728, RFC 8414, RFC 7591, RFC 8707, OAuth 2.1 with PKCE."]},
    {"key": "integrity", "title": "Updates and releases that can be verified",
     "claim": "Nothing changes on a person's computer unless it carries our signature and every checksum matches.",
     "body": [
         "An install is four things that change at different speeds: the program, the knowledge bundle of public lookups "
         f"({F['bundle_lookups']:,} of them, {F['bundle_mb']} MB), the analysis references and the imputation data. Each has "
         "its own version. A feed lists them, signed with an Ed25519 key that never leaves the maintainer's machine; the "
         "app holds only the public key. Every download must match the feed's SHA-256, every file in a pack its own "
         "manifest, and nothing outside the pack's folder is accepted.",
         "A pack is unpacked and checked beside the old files, then switched in; what it replaced is kept for a one-step "
         "rollback, and the people's results are marked for Recompute. Release workflows build both installers from the "
         f"public code; {F['tests']} automated tests and a render check of every tab run before a release."],
     "formulas": [("trust chain", "Ed25519(feed) → sha256(pack) → sha256(each file in the pack)")],
     "notes": ["The research tools' cache is the knowledge bundle: a full run of the pipeline made no live lookup."]},
]
