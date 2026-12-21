# Changelog

What changed in each version and why, newest first. Every iteration adds its entry here (the version is in
`cluster_analysis/version.py`); the design behind each change is in `docs/architecture/`.

## 0.1.52

**Automatic updates** (the user: "It should do a check for updates and do it automatically"; chosen: fully
automatic, recompute automatically, the panel only where installed).
- **The server asks the signed feed by itself** two minutes after it starts and every six hours
  (`explorer/server.py` `AutoUpdate`), in a copy with a feed (the installer build); `DNA_AUTO_UPDATE=0` turns it off.
  Before, the feed was asked only when the page opened App → Updates, and every install was a click.
- **Newer data packs install as soon as nothing else is working** (no person being added, no question being
  researched, no other update): knowledge, references and the imputation pack; the 14 GB panel only where one is
  installed, since it is a download the person chose (`updates.auto_plan`). The people's results are then made again
  (Recompute) in the same round; a recompute that fails waits for the next install instead of rerunning every round.
  Adding a person or Resume waits while an update runs.
- **A newer app installs when the app closes.** Its installer is downloaded in the background into
  `data/packs/app/`, resumed if interrupted and checked against the signed feed's sha256, then run silently
  (`/VERYSILENT`) as the app stops by itself or by Quit: a running server holds the program's files, so it can't
  replace them while open. It is started through `cmd /c start` so it is in no process tree of the server's (its
  first step stops the server, tree and all). The next start reads the outcome (`updates.after_install`): done, the
  1.9 GB installer is deleted; failed, it is retried once, and after two failures the page offers the download link.
- **Opening the app during the install** shows an "Updating" page instead of starting a server over the files being
  replaced (`launch.py updating()`, from the installer's process); the installer then starts the app
  (`--after-update`, its new `[Run]` entry with `Check: OpenAfter`), and the page moves to it.
- **The page says what is happening:** the header reads "Downloading version X…" and then "Version X installs when
  you close the app" instead of the link; App → Updates says updates install by themselves and shows the last
  outcome. Swedish wording added.
- **Only Windows installs itself;** the Linux tarball keeps the link. Installs from 0.1.51 and earlier don't have this
  code, so they show "Version X is out" once and need that one installer by hand; from 0.1.52 on, updates come by
  themselves.
- Tests: the plan, the installer's download, check and detached start, the outcome at the next start, a round's
  order and its waiting (`tests/test_updates.py`), the "Updating" page (`tests/test_launch.py`). The new `[Run]` and
  `[Code]` lines compile with Inno Setup 6. 223 tests pass; `explorer check`: 120 views, no errors. Not yet run: a
  real silent update from one installed version to the next.
- Docs: `docs/architecture/updates.md`, "Automatic updates".

## 0.1.51

**The installer brought up to date for launch** (the user: get the installer working and pack everything; no
installer had been built since 0.1.17).
- **Two packages the code imports were missing from `requirements.txt`, so the installed app lacked them:** scipy
  (the fertility estimates and report, the inheritance forecast, GWAS impact) and psutil (the pipeline's machine check
  and stopping a run). Both are pinned now.
- **The references pack now carries the `built` tier** (`scripts/release.py`): the Inheritance tab's trait models
  and impact tables, ClinVar's pathogenic conditions and the imputability summary. They are derived from public files
  and were left out, so an install built from the packs, as CI builds it, had none of them.
- **"Add a person" now runs the fertility step** (`cluster_analysis/pipeline.py`): its analysis listed eight of
  `profiles run`'s nine steps and left out `fertility`, so a person added in the app had no `fer_*` files (the
  Fertility tab's estimates, the cycle and menopause views, the endometriosis variants) and the fertility report
  failed for lack of `fer_tests.json`; the failure was logged and the person added all the same. Found by running the
  public trio through a built install and comparing it with the development server.
- **`knowledge fill` runs the public trio's samples** (`XX_NA12878` and `XY_NA12891`, one of each sex, so the
  fertility steps and the male themes make their lookups too) and then builds the fertility report for the woman,
  which reads its PubMed records through the cache: the bundle then holds them and the report builds offline.
  HG00096, the sample it ran before, is no longer in `profiles.json`.
- **CI was red on every branch since 0.1.16** (the user saw 0/2 checks on GitHub): the same missing psutil and scipy;
  `tests/test_remote_mcp.py` imported httpx, which mcp 2.x no longer brings (it brings `httpx2`, now the fallback);
  and on Linux the launcher's `alive()` took a stopped server for running, because a child that has exited stays a
  zombie until reaped and `kill(pid, 0)` still finds it (`scripts/launch.py` now reaps its own child first).
- **The release workflow's Windows build set up Java 17,** but the jlink call that trims Beagle's runtime uses
  `--compress=zip-6`, which needs Java 21 (`Invalid compression level zip-6` on the v0.1.51 tag). It sets up 21 now;
  local builds already used a JDK 21.

**The README rewritten for regular users, and a full Ask guide** (the user: as impressive as possible, with videos and
figures, using the sample family; no code change, so the version stays 0.1.51).
- **README:** what the app is and why ("Why this?" with a questions figure), figures for what imputation adds (grey:
  what the chip measured, blue: what imputation kept, red: what was thrown away) and for the research behind it (one
  figure with the source logos, marked as public API calls), the Introduction tab as a demo, installing from the
  setup.exe with no console commands and getting the raw file, and each tab enriched from its architecture page
  (fertility in depth; gene colours; medicine grades; nutrients; inheritance's trust, impact and the X). Developer
  material moved to "For developers".
- **`docs/ASK.md`:** Ask for users: what to ask, a recorded NA12878 question step by step, the answer check, what the
  model receives, the GDPR, costs, the 31 tools. CLAUDE.md's exception for the public trio is widened to it.
- **Clips and figures** (`scripts/readme_media.py`): headless Chrome records the explorer from an install holding only
  the public CEU trio (it refuses any other profile), hides the add-a-person ready chip and blurs the computer's specs;
  `--figures` renders `docs/media/src/*.html` in GitHub's dark and light themes.
- **Ask's tool counts corrected:** 14 public, 10 personal, 5 views, 2 control (`tools.KIND`); `agent.md` and the
  figure said 13 and 7, leaving out `trait_model`, `my_traits`, `my_child` and `my_genes_by_function`.
- **Release:** v0.1.51 published on GitHub with the setup.exe, and the signed update feed with the 2026-12-17 data
  packs on the `data` release. No code signing (the user, 2026-12-18).

**The architecture pages filled out, Ask first** (the user, 2026-12-21: the pages were short for months of work, and
three Ask documents overlapped).
- **`docs/architecture/agent.md` rewritten from the code** (306 to about 760 lines), as the developers' page for Ask;
  `docs/ASK.md` stays the user guide and `ask-decisions.md` the history. New: a turn step by step with a diagram, what
  the system prompt says, every tool with its arguments, sources and returns, the result card's shape, how
  `tools.call` budgets, records and clips, the ledger, each answer check with how it decides, the language and rank
  rules, how readings are written once for everyone and picked locally, function calls and the DNA strip, the three
  engines side by side (Claude Code's command line and turn file in full), the events and every `/api/agent` route,
  sessions, the price table, the page's parts, tests, files, environment variables and every limit. The research
  agent and the quick answer, which the tab no longer uses, moved to "Older flows".
- **`lifecycles.md` (Gene pathway) rewritten from the code** (60 to about 260 lines): the coverage (219 genes, 207
  with Reactome reactions, 491 roles, by area), the chain step by step (roles, the walk and its scoring, the
  extension and every way a chain can end, hub and currency molecules, cofactors and regulators), how the person's
  calls go on (the evidence call's order of bases), the three datasets' columns, the tab and its gene panel (evidence
  tiers, the genotype ladder's capacity formula), where else the chains appear, rebuilding, and what it can't show.

## 0.1.50

**The introduction's Ask step shows Ask working, and any step opens directly** (the user: the slides show no pictures of the actual service; make people understand what Ask does, how it works and what is new about it; and let me pick the slide instead of clicking Next six times)

- Step 6 replays a recorded Ask conversation with the Ask tab's own parts: the question, how it was understood, every step as it ran, the Sources and Tools grid lighting each database and tool as it is called, then the whole answer as the Ask tab shows it (summary, highlights, the evidence in more detail, the scores, the sources, the run's cost), with a Replay button. The recording is one turn for NA12878, a public 1000 Genomes sample (profile `XX_NA12878`), asked "What cancers do I have to be watchful for?" on Claude Code with Sonnet (170 s, $0.12, accepted by the check on the first draft). It is `explorer/ask_demo.json`, built into the page as `window.GX_ASK_DEMO`, so every viewer sees it with no model, key or server (the user: a live hook can't work, people set up their own engine; record it on NA12878 with the same question, the whole answer). CLAUDE.md records the user's exception for it. The recorded turn is drawn without the views (a cluster or areas view reads the selected person's datasets, not the recorded one's).
- The step is the replay only: the cards on what is new, the pipeline drawing, the Restricted mode section and the PDF note are gone (the user: keep only the cancer search result).
- The replay is framed as the feature itself, so it doesn't blend into the slide's text (the user: make the Ask box more distinct): an app window with a green border and glow, a title bar with "Ask" and a "Recorded demo" badge, Replay at its right, and a panel background behind the Ask tab's parts.
- The replay waits to be started (the user: show the question first, give a button to start it, slow it down, then focus on the answer): the window opens on the question and an "Ask it and watch it work" button. A click scrolls the window into view, types the question in, sends it, and shows each step about 1.7 s apart (the reading 2.6 s), so each can be read. When the answer arrives it is scrolled into view and outlined for a moment. Replay starts it again; with reduced motion the pauses are short and nothing blinks.
- The window is a preview, not a full-size tab (the user: make it smaller, the full size made it harder to understand): drawn at 84% (CSS `zoom`), at most 1,120 px wide, with its own height of 700 px that scrolls inside; when the answer arrives the window scrolls to it, not the page.
- The fertility report's step (step 7 since 0.1.49) is removed (the user: remove the seventh slide, the Ask step will suffice), with its styles and the Swedish texts only it used. "Your DNA and EU law" is step 7 of 7.
- What Ask is, said the user's way (the user: it is not a research assistant; it helps people navigate their genome as the app represents it, and it is an API-hook hub; otherwise they could ask GPT or Claude directly and get hallucinations; use the term "Anti-hallucination"): the step opens by calling Ask a hub that connects the model the person already uses (Claude Code login or own API key) to the explorer's tools, to find their way around their genome as the explorer shows it. Under it, a box headed "Anti-hallucination": a general chatbot answers from memory and can invent effects, figures and studies; in Ask the model only uses what the tools return, and the answer check (sources a tool returned, figures in their source) sends a failing answer back.
- `ask.js` draws a turn's answer in `answerBox` (used by the Ask tab's turns and by the introduction); `rec` leaves out the views.
- `ask.js` gives the introduction its parts as `window.GX_ASK` (`strip`, `readBox`, `heroBox`, `tilesBox`, `answerBox`, `prose`, `api`, `TOOL_SRC`, `STEP`); `strip` takes a state object, the Ask tab's by default, so the replay lights its own.
- The step menu: the step counter is now a menu of all the steps, and each segment of the progress bar opens its step. `#intro=6` opens step 6, and the address follows the step, so a reload stays on it. While the introduction is compulsory, only the steps already seen can be opened.
- In Ask, the model's own words (the question, its reading and plan, the summary and explanation) are no longer run through the Swedish layer, which translated single words inside English sentences; a model asked in Swedish answers in Swedish. A model's markdown escapes (`\*1/\*28`) show as the star alleles they are. "Based on {}'s DNA" has its Swedish version.

## 0.1.49

**The introduction: the tab is called Introduction, and Ask and the fertility report have steps of their own** (the user: the Home tab is the introduction and should be called so; the new features belong in it, Ask and the PDF report, after "Reading a cluster")

- The tab is labelled Introduction (Swedish: Introduktion); its id stays `home`, so links and the lock are unchanged. The page's opening line says "The Introduction explains how."
- Step 6, "Ask: questions in your own words": the connected model and this computer's tools, counted by kind from Ask's registry (14 research tools, 10 that read the person's results), the answer check, what the model gets with Restricted mode on and off (the Ask tab's own wording), and the answer and conversation PDFs. "Open Ask".
- Step 7, "The fertility report": its seven chapters, and the checks. Language and numbers are checked on every build and stop it; citations are checked as a whole by `citecheck.py`, which is a command and not a build step (the build stays offline), so the step says so rather than counting it among what stops a build. For an XY profile the step says the report is written for XX profiles.
- "Reading a cluster" stays step 5 and "Your DNA and EU law" is now step 8 of 8. A step's "Open" button can carry a short name (`open`). Every new text has its Swedish version in `i18n_sv.json`. Checked with `explorer check` (120 views, no errors) and headless screenshots of steps 6 and 7 in English and Swedish, for an XX and an XY profile. Docs: `architecture/explorer.md`, "The introduction".

## 0.1.48 (branch `fertility`, committed 3f4b06e)

**Ask: fewer tokens a turn, and its cost counted as billed** (the user: start the launch work on Ask by getting the token count down, with the architecture docs to back it up)

- The cost was undercounted: Claude Code's stream gives each message's usage once per content block, and the engine kept the first, so output showed as about 130 tokens for 4,500-character answers. It now keeps the latest per message and takes the closing `result` event's totals. `cost.of` prices Claude Code's hour-long cache writes at twice the input price (`WRITE_1H`), not 1.25 times; checked against Claude Code's own figure for a 15,263-token prefix ($0.0611).
- The MCP server no longer sends the system prompt as its `instructions` in the Ask tab, where Claude Code already has it as `--system-prompt`: it went in twice on every step.
- The MCP server and the remote MCP server hand out `tools.py`'s own schemas. The ones the SDK derived from the Python signatures had no parameter descriptions, so on Claude Code the model never saw the format of `links` or `highlights`; a missing `links` list was the most common reason an answer was sent back.
- The system prompt is rewritten without what the tool descriptions already say (7,906 characters to 4,740, every rule kept), and the tool descriptions are shortened (14,923 to 12,237).
- `understand` replies with what the answer check will ask: every area read in one `my_cluster` call, every strategy searched, a link per area and strategy.
- `read_paper` gives the first author and no MeSH terms; abstracts and paragraphs are unchanged.
- Measured on Claude Code with XY_1, one run per question: the prefix every step resends fell from 15,263 to 12,550 tokens; the headache question from $0.154 to $0.121, the muscle question from $0.289 to $0.214, the medicines question from $0.164 to $0.150, with the answers keeping their strategies, genes, links and citations. Details and the open levers: `architecture/ask-decisions.md` D30. Tests: `tests/test_ask_cost.py` (the hour-long write, the stream's usage, the MCP schemas and instructions, what `understand` asks for).

## 0.1.47 (branch `fertility`, committed 2a440fe)

**Chapter 5's endometriosis starting ages at 80%, not 90%** (the user: use an 80% chance for endometriosis instead of 90%)

- At 90% the model with endometriosis gave 19.3 for two children and no age at all for three; at 80% every family size has an age (33.2, 28.2 and 23.4 for XX_1, against 36.6, 33.6 and 30.8 without). `endo_family_part` computes the 80% and 75% ages, and `ladder` takes the dot's chance as `sure` (90% elsewhere, as before), its key and "not reached" label following it.

## 0.1.46 (branch `fertility`, committed 3834478)

**Chapter 6's box for women: SHBG, the brain's signals, mood, then testosterone and the waist** (the user: the box held only testosterone, "the least interesting one for a woman to know about out of context"; the order chosen: SHBG, the dopamine, endorphin and oxytocin genes, mood, testosterone, the waist-to-hip ratio; SHBG explained so it is clear what it does)

- An SHBG score from the women-only GWAS of Ruth 2020 (GCST90012106, 188,908 women, 285 leads, impact 18.4%). The PGS Catalog's four SHBG scores are all both sexes, so `scores.py` gains rule 4: a trait with a `sample` pattern is scored only from GWAS Catalog studies whose sample matches it, and `nutrition.py` reads only that sample's leads. `scores.py --only shbg` re-selects one trait and leaves the others as they were (checked byte-identical).
- A `signals` track of three variants in `module.json`: COMT rs4680, OPRM1 rs1799971 and OXTR rs53576, each with its study sentences, the null and small findings included (Bakermans-Kranenburg 2014 found no effect of rs53576). Their readability rows come from the public held-out panel (two on the chip, rs53576 imputed at r² 0.87). DRD2 and DBH were left out: their studies are psychiatric, not about women's hormones or sex.
- The box (`sex_box`) now runs SHBG, the three genotypes with what each gene does, a mood line (depression, anxiety, neuroticism, wellbeing and mood swings are scored but their largest study explains at most 1.5%, under the 3% rule, so none is shown), testosterone and the waist-to-hip ratio. The PCOS, first-period and endometriosis lines are gone from it.
- `text/sex.md` gains "SHBG: the hormone carrier": only free hormone acts, SHBG sets how much is free (Hammond 2016, 2011), low SHBG with PCOS features and insulin resistance (Qu 2020), the diabetes link tested with SHBG genes (Ding 2009, Muka 2017), and where the score comes from (Ruth 2020).
- Endometriosis is no longer repeated in chapter 5 (the user: touched on briefly, the whole chapter 7 is about it): the part keeps one paragraph, the start-age ladder and its box; the reserve, growth, the shrinking ratio and its demo figure, surgery, IVF and frozen eggs are left to chapter 7. Chapter 6's opening no longer ends on endometriosis pain.
- The BMI entry is gone from Hormone genetics (the user: unnecessary): the "Obesity and the reproductive conditions" paragraph and the BMI, childhood size and body fat rows of the PCOS forest; fasting insulin and testosterone stay.
- The marker-by-gene dot chart draws a column only for a gene with a dot, so the new genes do not add empty columns.
- The Fertility tab shows the new track as its own group; its name has a Swedish string in `explorer/i18n_sv.json`.

## 0.1.45 (branch `fertility`, committed f2f3644)

**The docs for the work before launch** (the user: make sure the .md files are enough to work off and are where they should be; Ask, the introduction slides and the installer are next)

- `docs/TODO.md`, the tracked engineering to-do list the convention asked for but which did not exist: the three areas before launch, and a table pointing at each area's own open questions instead of repeating them. Marketing and the release narrative stay in the git-ignored `docs/outreach/TODO.md`, so until now nothing another developer needs was tracked in the repo. Linked from `docs/architecture/README.md`.
- `docs/architecture/explorer.md` gains "The introduction (Home tab)": the six steps, the parts (`in.html`, `in.css`, `in.js`, `intro.py` and the `intro_stats` dataset), the `intro_required` and `intro_min_seconds` settings that make it compulsory once per browser, and the tab lock. The introduction was described only in a table row of `cluster_analysis/explorer/README.md`, with nothing in the architecture pages.
- `docs/architecture/README.md` indexes `ask-decisions.md`, the Ask decision log, which had 812 lines and no entry in the index; it was reachable only through one link in `production.md`.

## 0.1.44 (branch `fertility`, committed a1efae8)

**The citation check: every PMID is the paper it is cited as** (the user: check each claim and source to ensure we don't have hallucinations)

- `citecheck.py` (`python -m cluster_analysis.fertility.report.citecheck`) reads both places a paper is named — `citations.json`'s "surname|year" to PMID map and every "Author Year, PMID n" written out in `text/*.md` and the modules — and compares each PMID's PubMed record with the name and year it is cited under. The number check (`verify.py`) asks whether a study gives the number it is cited for; it cannot tell whether the PMID beside a name is that author's paper, so a citation invented wholesale passes it as long as its numbers happen to sit in whatever abstract that PMID holds. This closes that gap. Run on the report as it stands: **1422 citations, 1408 matching outright, 14 allowed with a written reason, 0 wrong.**
- `cite_exceptions.json` lists the mismatches that are right anyway, each with its reason, so anything else fails: papers written by a body and left without a first author by PubMed (ACOG, three ASRM practice committees, the MRC Vitamin Study, the ESHRE Capri Workshop, two Collaborative Group on Hormonal Factors in Breast Cancer reanalyses), compound surnames keyed on their last word (Vander Borght, de Bruin, Del Forno, Le Gouez, van der Ham, Ganer Herman, Perez Mayorga, Puga Molina, de Mouzon, Sundström Poromaa, Von Woon, de Arruda, De Corte, Thombre Kulkarni, Leone Roberti Maggiore), and the two records whose own author field PubMed holds wrong (Direkvand-Moghadam 2014 as "A", Weedon 2021 as "Mn"). It is a command, not a build step: the build stays offline.
- One imprecision found by the reading and corrected: the vitamin D paragraph said "a trial of 682 pregnant women given vitamin D", where 331 of the 682 were given cholecalciferol and 351 a placebo, and the supplement-response finding is within the supplemented group (Moon 2017). It now reads "682 pregnant women, 331 of them given vitamin D".
- Claims read against their abstracts alongside the identity check, none found wrong: the whole nutrient-genetics section (Fohr 2002, Prinz-Langenohl 2009, Hekmatdoost 2015, Moon 2017, Chavarro 2006, Hahn 2019, Zhang 2025, Liu 2024, Guo 2024), the alcohol paragraph including the new light-drinking row (Fan 2017, Mikkelsen 2016, Juhl 2001), a random sample of 17 single-citation claim sentences across the chapters and the endometriosis chapter, and all 28 places the text names a study's design against the record's publication types.

## 0.1.43 (branch `fertility`, committed a1efae8)

**A vine down the margin of every page** (the user: an aesthetic element, leaves at the side, running down the page beside the content, not part of it)

- `charts.margin_vine` (with `_vine_leaf`), drawn by `Doc.body_page` before the page's own furniture: one stem down the outer margin, leaves alternating, in the report's sage and olive at 0.42 to 0.45 opacity. It is decoration only: no content moves, and nothing is added to the text, the figures or the number check. The stem's wave and the leaves follow a measure taken from the page number, so the stem leaves the foot of one page at the very place it meets the head of the next: scrolled through, one plant grows the length of the report. It keeps to the same side for that reason (the user: mirroring to the outer edge broke the line at every page boundary and read as a jump). Geometry: the stem sits 11 mm in from the edge and waves 2.1 mm, the leaves are 12 to 15 pt, so the vine stays clear of both the page edge and the text column, which starts at the 20 mm margin. PDF has no animation that viewers honour (its own animation features are ignored almost everywhere), so this is still art.

## 0.1.42 (branch `fertility`, committed 3861b93)

**The reference list in small print** (the user: 600 sources is a lot; start by making the font smaller, and keep every source, as every fact must be backed)

- A count of the list in one profile's report: about 650 different papers, none listed twice; 596 cited in the text, 55 behind the scores and tables; 344 cited once. The count follows from the rule that every number has its study, over 144 pages. No source is cut: the list's style (`references`, "ref") goes from 8.4 pt on 11.4 to 6.6 pt on 8.2 with less space between entries, and the list takes 12 pages instead of 22.
- The endometriosis report's own list (`endometriosis.py`, 80 studies) is set the same way (the user), on two pages.

## 0.1.41 (branch `fertility`, committed 5dcb654)

**The Estimations matrix: every scenario against every estimate in one table** (the user: one matrix with all of it combined, like a confusion matrix, called the "Estimations matrix")

- `est_matrix` (`est_panel`, `est_axis`, `est_ratio`, `est_band`): two panels with stacking axes, each about one outcome so a number always reads one way (the user: a cell like "high stress + smoking now = x1.80" in a pairwise grid with an early-menopause triangle and a monthly-chance triangle could not be read as good or bad, and a pairwise grid cannot put several factors together). Each "+" row or column keeps every factor before it; a cell is every factor of its row and column at once, the studies' ratios multiplied (no chances of the report's making: the user, "we can't say the real percentage").
  - The chance of conceiving each month (higher better): rows moderate exercise 5+ h a week x1.18 (Wise 2012) on its own, the reference women, then + 7 or more sugary drinks a week x0.81 (Hatch 2018), + little folate in the diet x0.80 (Cueto 2022), + 14 or more drinks x0.82 (Mikkelsen 2016), + smoking now x0.90 (Wesselink 2019), + obesity x0.72 (Boxem 2024); columns + high stress x0.87 (Wesselink 2018), + trouble sleeping x0.87 (Willis 2019), + endometriosis (the monthly ratio that makes infertility 1.77 times as common, Prescott 2016).
  - The risk of a menopause before 45 (higher worse): rows overweight x0.87, the reference, former smoker x1.15, smoking now x1.80, + underweight x2.15, 10+ a day x1.95 with underweight (Zhu 2018, both); columns the studies' women, her DNA (her risk against the average woman's), + no children x1.32 (Mishra 2017), + endometriosis x1.28 (Thombre Kulkarni 2022).
  - Colour bands the user set: x2 or more blue, x1.25 to 2 bright green, x1.05 to 1.25 light green, about x1 white, x0.8 to 0.95 pale amber, x0.6 to 0.8 orange, x0.5 to 0.6 red, under x0.5 dark red; the menopause risk is coloured by 1 / the ratio, so green and blue always mean better. A key and a worked example (smoking now x0.90 with high stress x0.87 = x0.78) sit under the panels.
  - Split into two figures (the user: the positive and the negative aspects were not caught; one with only positives, one with only negatives), `EST_SIDES`, each with a monthly-chance and a menopause panel and a coloured title bar. The positives: for conceiving, moderate exercise 5+ h a week x1.18 (Wise 2012), a folate-rich diet x1.25 (the inverse of Cueto 2022's lowest against highest band, in derived.json), vitamin D of 50 ng/ml or more x1.35, imprecise (Jukic 2019), losing weight with overweight or obesity x1.47 for conceptions without treatment in trials (Michalopoulou 2025); for a menopause before 45, two children x0.84 and exclusive breastfeeding 7 to 12 months x0.72 (Langton 2020, PMID 31968114, Nurses' Health Study II), the most vitamin D from food x0.83 (Purdue-Smithe 2017, PMID 28490509) and the most vegetable protein x0.84 (a 16% lower risk, Boutot 2018, PMID 28992246), with her DNA as a column. Iron supplements were left out: the two cohorts gave 1.01 and 1.19 (Hahn 2019). Overweight stays out of the positives: it goes with a later menopause but a lower monthly chance. The negatives keep the factors above.
  - Replaced by a ladder (`est_ladder`, `EST_POS`, `EST_NEG`, `est_odds`, `est_base`; the user: the grids made no sense; follow one template woman, a normal weight and her DNA, with the negatives on one side and the positives on the other, taking inspiration from the study that measured negative factors cumulatively). She sits in the middle; positives are added one at a time above her and negatives below, strongest first, each bar the estimation with every factor up to its row on a log scale, with the ratio to her baseline and the estimated chance. The estimation multiplies the studies' ratios on the odds of her chance (the monthly chance of the studies' women at their most fertile, or her own risk of a menopause before 45 from her DNA), so no chance passes 100%. Loy 2023 (PMID 36749588: fecundability 0.69, 0.59, 0.46 and 0.23 with 2, 3, 4 and 5 or 6 of six risk factors) is drawn as measured diamonds beside the negatives. Weight moves her both ways (the user: a little overweight helps, underweight harms): a little overweight is a positive for the menopause (x0.87), underweight a negative (x2.15), obesity a negative for conceiving (x0.72); weight loss is dropped (she starts at a normal weight). Of seafood and omega-3, only omega-3 is kept (the user's choice). Factors: for conceiving, + tracking the fertile window 1.48 (Stanford 2019), omega-3 1.40, vitamin D 1.35, a folate-rich diet 1.25, an anti-inflammatory diet 1.22 (Willis 2022), moderate exercise 1.18, folic acid 1.15 (Cueto 2016); - endometriosis, vigorous exercise 0.68, obesity 0.72, heavy smoking 0.77, little folate 0.80, sugary drinks 0.81, 14+ drinks 0.82, an inflammatory diet 0.82, trans fats 0.86 (Wise 2018), stress 0.87, poor sleep 0.87. For the menopause, + breastfeeding 0.72, vitamin D from food 0.83, two children 0.84, vegetable protein 0.84, calcium 0.87, a little overweight 0.87; - underweight 2.15, smoking now 1.80, no children 1.32, a first period at 11 or younger 1.31, endometriosis 1.28.
  - Two starting ages and sex (the user: does regular sex up to ovulation not raise the chance, and at what age is the baseline?): `est_bases` gives the monthly chance for couples having regular unprotected sex at the most fertile ages (under 31) and at 35, from the model's decline (Habbema 2015); the ladder draws a bar and a value column for each. Regular sex is part of the starting chance, not a step; the step is its timing, renamed "Sex timed to the fertile window" (Stanford 2019, x1.48), and the notes add the six-day window (Dunson 1999), the trial of urine ovulation tests (live births x1.36, Gibbons 2023, Cochrane), the weight of intercourse frequency in time-to-pregnancy models (Stanford 2007) and the 22% more frequent sex among the highest seafood eaters (Gaskins 2018). The menopause ladder says its risk is the same whatever age she starts trying.
  - Folate once (the user: folic acid supplements and a folate-rich diet are the same thing twice): the positives keep folic acid supplements (x1.15, Cueto 2016, measured against non-use) and drop the folate-rich diet (x1.25, an inversion of Cueto 2022, whose authors note dietary folate may mark a healthy diet overall); little folate in the diet stays among the negatives.
  - More positives and clearer names (the user): + no fast food x1.32 and fruit 3+ times a day x1.19 (Grieger 2018, PMID 29733398, time ratios read as monthly ratios; 1.32 in derived.json); - iodine deficiency x0.54 (Mills 2018, PMID 29340704). Renamed: overtraining (vigorous exercise 5+ h a week), folate deficiency (the lowest intake), high inflammation (a pro-inflammatory diet), disturbed sleep (trouble sleeping; the same study found no link with shift work, so not "irregular sleep"). Stress is now the measured one, salivary alpha-amylase x0.71 (Lynch 2014), in place of perceived stress x0.87; the user asked for high cortisol, but cortisol showed no association in that study, so the label says what was measured. Trans fats left out: they add to the same inflammatory score.
  - Three monthly ladders and evidence grades (the user: separate diet from exercise, habits and stress so more fit; fast food and fruit were random; moderate exercise and overtraining had the same hours; regular sex was missing from the positives; many factors were of lower quality). `EST_KINDS`: diet, exercise/habits/stress, weight and health, plus the menopause; rows are sorted strongest first at run time. Each monthly factor carries three dots (`est_dots`, `EST_GRADE`), read from its abstract: strong = the same in two or more cohorts or a meta-analysis, moderate = one cohort of 1,000+ women with a CI clear of 1, weak = a CI reaching 1 or a small study. Dropped: no fast food and fruit (Grieger 2018: diet asked in early pregnancy, time ratios). Added: + a healthful plant-based diet x1.46 (Lim 2022, PMID 34626169, weak), + sex more than 4 times a week x1.16 (Dreias 2026, PMID 42776935, 64 193 women, moderate: asked after conception); alcohol now from a meta-analysis, >12.5 g a day x0.77 (Fan 2017, PMID 29062133, strong), replacing 14+ drinks a week (Mikkelsen 2016: 0.82, CI 0.60-1.12). Overtraining is renamed "Hard exercise 5+ h a week (overtraining)": both exercise rows are 5+ h, the difference is intensity (Wise 2012), and McKinnon 2016 (PMID 27125230) adds the replication of moderate exercise (1.26) and that hard exercise went with higher fecundability in overweight women. Iodine deficiency stays, graded weak (501 women, CI 0.31-0.94); it is not rare: 44.3% of the LIFE women's samples were in the deficiency range (Mills 2018). Graded weak as well: vitamin D, moderate exercise, salivary stress, heavy smoking (CI 0.53-1.10). Loy 2023 is no longer drawn (its six factors span the groups) and stays in the text. The axis is x0.25 to x4 again, and the bar key moved into the subtitle.
  - Sex and smoking now (the user, with a list of sources on regular sex): the monthly estimation now multiplies the chance itself (`est_chance`), as the studies' proportional probabilities models do (a fecundability ratio of 1.48 is a chance 1.48 times as high), and uses the odds only past 90%, which no ladder reaches; on the odds the positives were squeezed (x1.48 showed as x1.33). The menopause, from relative risks, stays on the odds. Sex rows renamed "Sex timed to ovulation (tracked three ways)" (Stanford 2019, adjusted for frequency) and "Sex 4+ times a week (against 1 to 2)" (Dreias 2026). The notes add Wilcox 1995 (PMID 7477165: conception only from sex in the six days ending on ovulation, 0.10 to 0.33 by day) and Wilcox 2000 (PMID 11082086: the window fully within days 10 to 17 in only about 30% of women), and as findings without a pregnancy outcome, not on the ladder, Lorenz 2015 and 2018 (PMIDs 26385401, 29161177: immune shifts in about thirty sexually active against abstinent women) and Levitas 2005 (PMID 15950636: semen after short abstinence). Checked against PubMed, the list's "daily intercourse ~37% per cycle" is not in Wilcox 1995's abstract and PMID 24163414 does not exist, so neither is used. "Smoking now" (x0.90, Wesselink 2019, weak: CI 0.77-1.07) replaces smoking 10+ a day for 10+ years (`plan_smoking` key).
  - More positive habits and regrading (the user: more positive habit factors, more on moderate exercise, and the opposite of stress). Added: + a partner's love and affection all the time x1.49 (Hoffman 2026, PMID 43081970, 9182 women; sex frequency mediated <6%), + the greenest surroundings at home x1.33 (Willis 2023, PMID 37098782), - severe depressive symptoms x0.62 (Nillni 2016, PMID 27131586; replicated by Liao 2024, PMID 38840940: strong). No study measured calm or relaxation against fecundability in the general population; support is the nearest. Regraded with a new weak criterion, studies that disagree: hard exercise weak (Russo 2018, PMID 29648647: >4 h/wk vigorous x1.69 in women with a prior loss), disturbed sleep weak (Christensen 2025, PMID 40139814: 0.95, not associated in 10 475 Danish women); moderate exercise stays weak (two of three cohorts point up, both CIs reach 1; Russo null). Upgraded to strong: timed sex (Pedersen 2024, PMID 39109606, Danish replication) and folic acid (Ku 2022, PMID 36501137, 1.26). `est_chance` now applies the product as a hazard ratio on the chance of not conceiving, 1 - (1 - p)^r, the discrete-time form: the direct product with an odds switch past 90% made the top row fall (80% to 55%) when five positives stacked.
  - Vitamins and minerals, not diet scores (the user: the plant-based row was a sweeping, weak claim; focus on vitamins, minerals and deficiencies; the partner and greenery names were awful and needed explaining). The diet ladder is now "vitamins, minerals and diet": dropped the healthful plant-based diet (Lim 2022) and the pro-inflammatory diet score (Willis 2022), as whole-diet scores; added + iodine supplements x1.28 (Ku 2022, weak), + iron supplements x1.19 (Hahn 2019, PMID 31152673: PRESTO 1.19, Denmark 1.01, weak), - vitamin D deficiency under 20 ng/ml x0.55 (Jukic 2019, weak). Omega-3 regraded weak: no association in Danish women (Wise 2018) or with omega-3 in the blood (Mumford 2018, PMID 30124893), against 1.51 for supplements (Stanhiser 2022, PMID 35147198). No zinc, selenium, magnesium or vitamin C study against fecundability turned up. Renamed "A loving partner (affection all the time)" and "Lots of greenery around the home", each explained in the notes (who was asked what, the comparison against never or rarely, satellite plant cover within 50 m); greenery regraded weak (1.33, 1.19 and 0.98 by three measures).
  - Sunlight (the user: could greenery stand for sunlight, and is there a study of sunlight?): the notes say Willis 2023 did not test sunlight as a path, and add the only sunlight findings: county-level conceptions rose 0.6% (white) and 1% (black mothers) per extra kWh of daily sunshine (Conway 2019, PMID 30665057, ecological), and in 14 331 women trying to conceive the monthly chance peaked in late fall and early winter (peak/low 1.16 North America, 1.08 Denmark; Wesselink 2020, PMID 32003426). Neither gives a per-woman ratio, so sunlight gets no row; vitamin D in the blood stands for its measured path.
  - Renamed (the user): "Touch and emotional support" (Hoffman 2026: love and affection, and emotional support, from a partner) and "Exposure to greenery (forest/nature)" (Willis 2023: plant cover within 50 m of the home); the notes keep what each study measured.
  - The egg reserve told once (the user: the egg-reserve conversation comes up a lot). A sweep found four repeats; chapter 5's copy of Faddy's follicle chart is gone (the curve stays in chapter 1, Across a lifetime; chapter 5 keeps the two rates and what early loss does); "Your egg reserve by age" is dropped and its counts at 30 and 40 move onto "Your reproductive lifespan" (`timeline`, the 40 mark left out where it would sit on the end of fertility); AMH by age (Du 2016 chart, Tehrani, Machtinger, AFC nomograms), Maheshwari 2009 and Nelson 2023's undetectable-AMH finding move from chapter 2's "Reading the reserve and the cycle" into chapter 5's "Measuring the reserve", and chapter 2 keeps AMH for stimulation, PCOS and dosing with a pointer; in the IVF box, an FSHR variant already among "What stands out in your DNA" gets a pointer instead of the same sentence. The endometrioma-surgery AMH drop stays in both places: the endometriosis chapter stands on its own and uses other studies.
  - An estimation, not a finding (the user: say it is an estimation, not fact or scientifically proven): a grey box (`caveat`) under the Estimations matrix heading says the ladders are built for the report, stack ratios from separate, mostly observational studies as if independent, and show size and direction, not a woman's chance. Light drinking joins the habits positives (the user): "Light drinking, wine only (against none)" x1.05 (Mikkelsen 2016, PMID 27581754, 6120 women, CI 0.91-1.21, weak); the notes add Juhl 2001 (PMID 11726599: non-drinkers waited slightly longer than moderate drinkers) and that Fan 2017's meta-analysis put light drinking at 0.89, so the studies disagree on direction.
  - No "You: a normal weight" row label (the user: redundant): the middle row reads "Start" ("Start: your DNA" on the menopause ladder) and the subtitle gives the BMI, 18.5 to 24.9, cited to Zhu 2018 (PMID 29460096), which defines normal weight so.
  - Your DNA and the nutrients on the ladder (the user: use the DNA for the supplements; is the folic acid form genetic, and vitamin D and iron?): after the vitamins and minerals ladder, a notes section and an "In your DNA" box (`nut_box`) read the nutrition package's scores (`nut_nutrients.json`, now loaded as `p.nut_scores`) for blood folate, homocysteine, vitamin D, iron stores and omega-3, with MTHFR C677T and the trial result for her genotype. The evidence: folic acid lowered homocysteine in all three MTHFR genotypes, most in TT (20%), and more than methylfolate in CT and CC (Fohr 2002, PMID 11815318); methylfolate raised blood folate faster in TT and CC, with unmetabolised folic acid after folic acid (Prinz-Langenohl 2009, PMID 19917061); no difference in miscarriage by form or genotype (Hekmatdoost 2015, PMID 26630680). Vitamin D: GC and CYP2R1 variants changed the rise on supplements in 682 pregnant women (Moon 2017, PMID 28575224); the box names them when they pull her score down. Iron: Chavarro 2006 (PMID 17077236, 0.60 for ovulatory infertility with iron supplements), Hahn 2019, and three Mendelian randomisation studies that disagree (Zhang 2025, PMID 41169787, 0.89; Liu 2024, PMID 39470534; Guo 2024, PMID 39104757); Zhang 2025 found no genetic link for folate, vitamin D, B12, zinc or iodine. No form or dose is suggested: the box gives what the trials found.
  - Earlier versions the same day (scenario rows, a pairwise grid as chances, a pairwise grid as ratios with two triangles) were replaced.
- It replaces the pairwise matrices of 0.1.40 (`factor_matrix` removed) under "The Estimations matrix" in `text/start_age.md`, and goes into the Summary after the chapter table.

## 0.1.40 (, branch `fertility`)

**How the good and the harmful meet: interaction matrices on her baseline** (the user: a co-occurrence matrix showing how the positives interact with the negatives, from her baseline and the ratios research gives)

- `factor_matrix`: rows by columns of factor levels, one panel per third factor. Each cell is her value with that combination and its distance in points from her baseline (her DNA alone), coloured green where better and red where worse, with a scale under it. The headings carry the study's ratio for each level.
  - Menopause before 45: smoking (never, former ×1.15, now ×1.80) against weight (normal, over and obese with their late-menopause ratios, under ×2.15), in panels for two or more, one and no children (×1.32). Sources: Zhu 2018 (both pooled analyses), Mishra 2017.
  - A baby within four years when trying starts at 35, without IVF: smoking (never, former ×0.89, now ×0.90, 10 or more a day for 10 or more years ×0.77) against weight (over ×0.88, obese ×0.72), without and with 14 or more drinks a week (×0.82). Sources: Wesselink 2019, Boxem 2024, Mikkelsen 2016.
- The notes, "How the good and the harmful meet" (`text/start_age.md`), explain how to read the matrices, and that weight pulls two ways: overweight goes with a later menopause but a lower monthly chance. They sit in `stack_part` after "Factors add up in the studies" (`matrix_part`).

## 0.1.39 (in progress, branch `fertility`)

**From the baseline: healthier living against harmful factors** (the user: an X/Y graph where her current baseline is moved by healthy against unhealthy living; a late-leaning score is more than a buffer, though the word helps)

- `shift_chart`: her DNA as it is (the baseline, solid) with the same DNA under healthier living (never smoking, normal weight, two or more children) and under harmful factors (smoking 20 or more a day, BMI under 18.5, no children). The band between them is shaded, and the average woman is dashed. Arrows along a reference line show how far each moves her from the baseline, labelled in years, and a key gives each curve's values. It comes in two versions: the chance that the menopause has come by each age (arrows at 50%), and the chance of a baby within four years by starting age (arrows at 75%; the children are left out, since they are what the trying is for). Both are in chapter 5 under "From your baseline". The menopause version is also in the Summary's key-finding card. `living_data` and `living_curves` build them; `LIVING` names the factors.
- The box says how far each moves her. Her baseline already counts the typical woman's habits, so there is little to gain and much to lose.
- Wording: a score that leans late gives more time on its own, and with harmful factors also works as a buffer. A score that leans early moves her earlier on its own and amplifies harmful factors. The gap chart's green band is now "your margin".

## 0.1.38 (in progress, branch `fertility`)

**The sensitivity finding, drawn and put in the summary** (the user: this is the key insight, so it should be visually appealing, get the message across, and be in the summary too)

- Chapter 5, "Your genes as a sensitivity", now leads with two figures:
  - `tail_panels`: one small panel per added factor, showing her menopause curve with its share before 45 filled and in large type, the average woman's curve dashed beside it.
  - `gap_chart`: her chance of a menopause before 45 against the average woman's as the factors add up, with the space between them filled (warm when hers is higher, green "your buffer" when lower) and the gap labelled at the start and the end.
  - The box names the score an amplifier or a buffer. The studies come next under "Factors add up in the studies", then the table.
- The Summary opens with a "Key finding: your genes as a sensitivity" card (`insight_card`): the amplifier or buffer sentence with her gap, and the gap chart. It also gains a table row "Genes as a sensitivity". `stack_data` computes the factor stack once for both.

## 0.1.37 (in progress, branch `fertility`)

**The menopause score as a sensitivity** (the user: a genetic shift that looks small matters more combined with harmful outside factors, which push the menopause and the end of fertility earlier still)

- Chapter 5, new part "Your genes as a sensitivity" (`stack_part`, notes in `text/start_age.md`), after the single-factor table of the menopause estimate.
  - The text explains the score as the starting line that every outside factor moves from: near the line of an early menopause, each step tips more women over it.
  - It cites studies of factors adding up: a first period at 11 or younger plus no children gives 5.64 times the risk of a menopause before 40, against 1.80 and 2.26 apart (Mishra 2017). Also smoking by dose (Zhu 2018, PLoS Med), underweight (Zhu 2018, Eur J Epidemiol), and infertility and recurrent miscarriage (Liang 2023).
- `STACK` adds the factors one by one to her DNA and to the studies' women: smoking 20 or more a day, then BMI under 18.5, then no children. A table gives the middle of the estimate, before 45 and before 40, and the latest start for a 90% chance of a baby within four years. A grouped bar chart shows before 45.
- Her box gives the gap before 45 with her DNA alone and with all three factors. It calls the score an amplifier when it leans early and a buffer when it leans late.

## 0.1.36 (in progress, branch `fertility`)

**Frozen eggs as they turn out, children's health effects drawn plainly, and the endometriosis ratio read right** (the user: frozen eggs are no solution, so show why instead of presenting them as one; the mother's health chart seemed to say the opposite of its point; a smaller endometriosis ratio at older ages marks a closing window, not a smaller problem)

- Chapter 5, new part "Why frozen eggs are not the fallback they seem", at the end of the family starting ages (`text/start_age.md`). It covers:
  - Most women freeze late (Hirsch 2024, Fitzgerald 2026).
  - Most eggs never become a child: 6.4% of warmed eggs did, 21.5% of the women who came back had no usable embryo, and about 28% had a baby (Doyle 2016, Lee 2026, Blakemore 2021).
  - The age at freezing decides the outcome (Hirsch 2024, Cobo 2016).
  - Few women come back: 5.7–27.9% (Hirsch 2024, Lee 2026, Fitzgerald 2026). The cost per live birth (Devine 2015).
  - Regret both ways (Greenwood 2018, Jaswa 2023).
  - Against all this, Habbema's 90% chance of one child when starting at 32.
  - The new `freezing` chart shows return rates, live births and egg-to-child efficiency. The IVF part's section is now "Fertility preservation before medical treatment", and its planned-freezing paragraph points to the new part.
- The mother's-health forest is replaced by `effect_bars` (`mother` chart): plain "N% less" and "N% more" in two blocks. Less with children and breastfeeding (nine effects) comes first; the rises (for some years after a birth, with later births, and for the heart) come below. The ratio-to-percent conversions are in `derived.json`, and the chart's study names are in `citations.json`, so its numbers are now checked.
- Endometriosis: "Why the extra risk looks smaller with age" explains that Prescott's ratio falling from 1.77 to 1.20 means everyone else catching up, not endometriosis mattering less. `endo_ratio_demo` shows it with the model: the same handicap at every age gives a ratio of 1.78 at 30 and 1.39 at 40, while the gap in the four-year chance of a baby widens from 11 to 19 points. A chart goes with it. "Eggs frozen earlier" is now "Frozen eggs with endometriosis" (fewer than half had a baby).

## 0.1.35 (in progress, branch `fertility`)

**What children do for the mother's own health** (the user: the long-term health effects of having children, such as cancer risk, immune diseases and endometriosis, were missing from the part about having children)

- Chapter 5, new part "Children and the mother's long-term health" (`mother_part`, notes in `text/start_age.md`), between the family starting ages and the endometriosis part, with a forest of twelve effects (`FORESTS["start_age.md"]`). It covers:
  - Breast cancer: a rise for some years after a birth, then protection; each birth and year of breastfeeding; age at first and last birth (Collaborative Group 2002, Nichols 2019, Sisti 2016, Mao 2023, Wu 2020).
  - Ovarian cancer (Gaitskell 2018, Babic 2020, Fu 2023).
  - Endometrial cancer (Wu 2015).
  - Endometriosis: less common with each child and long breastfeeding, but pregnancy does not reliably shrink existing disease (Missmer 2004, Leeners 2018).
  - Multiple sclerosis and rheumatoid arthritis (Ponsonby 2012, Ren 2017).
  - The heart, which is mixed: more cardiovascular disease with births, less with breastfeeding, more after pre-eclampsia (Li 2019, Tschiderer 2022, Wu 2017).
  - Death from all causes (Zeng 2016).
  - Where the age at the births matters.
- Her box gives her own scores for the conditions children move, under the 3% impact rule: breast, ovarian and endometrial cancer, multiple sclerosis and rheumatoid arthritis (`MOTHER_TRAITS`, new `OUT_TRAITS` entries), plus her lifetime chance of endometriosis.

## 0.1.34 (in progress, branch `fertility`)

**How late to start trying, for one, two or three children, and with endometriosis** (the user: go into detail on the age to have a child, with a separate part for endometriosis, since starting earlier helps the odds a lot)

- `estimates.Plan.family`: the chance model run as a family. After each conception that ends in a birth the couple tries again 15 months later, and keeps trying without IVF until it becomes sterile or the woman is 50. Sterility is now a state the couple enters, so one child within four years gives exactly `baby()`. `family_ages` gives the latest starting ages for 90/75/50% and one, two or three children. For the studies' women at 90% that is 34.0/29.8/25.7, 2–3 years later than Habbema 2015's 32/27/23, with the same steps between family sizes. The report shows both, and uses the model for what the DNA and endometriosis change.
- Chapter 5, new part "How late to start for a family" (`family_part`, notes in the new `text/start_age.md`): Habbema's three levels of how much the family matters, his ages with and without IVF, and Leridon's finding that IVF makes up only part of a delay. Then a ladder figure of the latest starting ages (90% dot, 75% ring) for her, the studies' women and Habbema, the chance curves by family size, a table, and her box with her chance of each family size when starting at 30, 35 and 40. The Habbema paragraph moved here from the age section, so it isn't told twice.
- New part "The age to start with endometriosis" (`endo_family_part`):
  - The extra risk is largest when young (Prescott 2016).
  - Endometriomas wear the reserve down faster (Kasapoglu 2018, Aslan 2025, Nieweglowska 2015).
  - Deep disease grows in about one in five women when untreated (Bandini 2024).
  - Surgery and IVF by age (Hui 2020, Feng 2026, Alson 2025).
  - Eggs frozen earlier (Cobo 2020), and the French guideline (Courbiere 2021).
  - The model with endometriosis against her DNA alone: ladder, curves, table, and her box with her lifetime chance of endometriosis.
  - The text names what the model leaves out (the faster loss of reserve).

## 0.1.33 (in progress, branch `fertility`)

**Results that mean something: the archetype map, "What stands out", and body, skin and hair** (the user: the results that "stand out" barely did; what does Top 27% testosterone even tell us? Keep the results, explain what they mean, and make the report interesting to read, not only factual; use a word like propensity for what a person tends towards without saying they are like this).

- "What stands out" (chapter 3): each result now has its place on a labelled scale (scores) and a "What it means" passage from the new `text/meaning.md`, chosen by result and direction: for testosterone, desire (Maseroli 2022), lean mass and stamina (Hirschberg 2020 trial), and the genetic risks for women (PCOS, type 2 diabetes, breast and endometrial cancer, Ruth 2020); for the menopause, the clock of the fertile years and what its timing means for heart disease and breast cancer (Muka 2016; Collaborative Group 2012); for FSHR N680S, the IVF meta-analysis (Tang 2015); PLK4, MCM8, FSHB, factor V and prothrombin in plain words. Scores are worded as a **propensity**: a tendency the genes lean towards, which life can follow or override.
- The archetype map is redrawn (`lean_map`): taller, quadrants tinted towards risk, the names beside their circles where they collide least, the average woman marked with a dashed line out to her lean, and the nearest archetype in the warm colour and named in the caption (`lean_nearest`).
- Sex life and hormonal health: a new part, Body shape, skin and hair (`text/sex.md`), with the waist and the hips (attractiveness across cultures, hip and thigh fat and PCOS), the face (oestrogen and femininity; MC1R and looking older), skin (oestrogen and collagen; freckles; tanning) and height; the old waist-to-hip section is merged into it. Her propensities for waist-to-hip ratio, hip size, trunk fat, body fat, height and freckles are on one scale (`score_strip` now takes rows) and in a box, from `trait_scores.json` over the 3% impact rule. Skin colour, tanning, hair colour and face shape are scored too but left out: their studies do not say in words which end is which.
- Chapter 1 now says how the cycle can feel, woven into its phases rather than a new section (the user): the period as the low point of mood, with more irritability, anger and broken sleep (Sander 2026; Meers 2024) and the worst days for women who already struggle (Owens 2023); the lift as oestradiol climbs before ovulation; desire peaking at ovulation (Roney 2013; Schleifenbaum 2024); progesterone's calming by-product allopregnanolone and the women whose brains respond poorly to its rise and fall (Hantsoo 2020); and the hormone withdrawal at the turn of the cycle. The prevalence of PMS and PMDD stays in "Mood, sleep and pain".

## 0.1.32 (in progress, branch `fertility`)

**Chapter 4, outside factors, in earnest** (the user: it was only a handful of pages, and the topic is incredibly important). It grew from 5 pages to 10, every number checked against its study's abstract.

- `text/outside.md` rewritten and extended from PubMed: an opening page (what shifts the odds, how to read a ratio); body weight in depth (both ends of the scale pooled in 18 studies, couples' weight and waist, IVF, PCOS and weight loss, the trials of losing weight before IVF and their two-year follow-up); diet (the Mediterranean diet pooled, omega-3 and trans fats, dairy, iron, vitamin D before conception, diet and miscarriage); supplements, adapted from the sourced research note (folic acid and multivitamins, fish oil, CoQ10, the Cochrane antioxidant reviews, the FAZST and MOXI trials in men, vitamin D, inositol, DHEA, melatonin), without its dosing and safety part; alcohol and caffeine (the dose-response meta-analyses); sleep, night work and the body clock (16 cohorts pooled); vaping and cannabis; the partner (his age and miscarriage, his weight, his habits); the factors together (a six-point risk score); and the genetic test of cause (Mendelian randomisation of smoking, alcohol, coffee and BMI).
- "In your DNA" boxes (`out_overview`, `out_box`): the person's body-mass-index, omega-3 and chronotype scores from `trait_scores.json`, only those over the 3% impact rule (coffee, alcohol, smoking and sleep-length scores explain too little and are named as not shown), and her copies of MTHFR C677T and HFE C282Y from the nutrition package's findings, each with its study. The boxes say the DNA places levels and tendencies, not her habits.
- Charts: the chapter's forest plot grows to 24 rows (weight, alcohol, dairy, vitamin D, fish oil, vaping, the partner), with its own axis ticks (`FORESTS` entries may carry a fifth item); the supplements forest and the men's trials chart, drawn up for the research note, now appear (`OUT_CHARTS`); a new chart of the risk score.
- The chapter no longer borrows the cycle notes' overview, alcohol-and-supplements and stress-and-shift-work sections (now covered in more depth); it keeps "Smoking and the menopause" and "Weight, the menopause and lifestyle advice". The genetics notes' Mendelian randomisation table, mostly about cancers and longevity, moved to the end of the clinical-markers part of chapter 3.

## 0.1.31 (in progress, branch `fertility`)

**The cover's body types are three real-looking torsos, unlabelled** (the user: the drawn figures were ugly; don't call people petite, average and voluptuous, or any build at all: show three realistic torsos, breasts, waist and hips, at different BMIs, and let the pictures tell it).

- The drawn women (`figure`, `FIGURES`) are gone. `body_types` now shows three torsos cropped from public-domain paintings, shoulders to upper thigh, side by side, picked by the user from 30 cropped candidates (`research/bodytypes/candidates/`, git-ignored): Amaury-Duval's Birth of Venus (1862), Lefebvre's La Vérité (1870) and the centre bather of Renoir's Large Bathers (1884–87), in `fertility/report/images/body_*.jpg` with their entries in `credits.json` (so they appear in the image credits). Earlier rounds put Cranach, Ingres and two Rubens figures there; the user found the choice is easier by eye from a folder.
- No labels under the pictures (`BODIES` is just the three files); the caption carries the studies' lines (lean: too little energy can stop ovulation, Gordon 2017; heavier: obesity lowered the monthly chance, Boxem 2024) and names the painters.
- The cycle ring on the cover no longer names genes (`cover_genes` is gone): only "your cycle" in the middle. The gene names meant little before chapter 2 explains them (the user).
- Tried and dropped: openly licensed photographs (Wikimedia Commons, Openverse) gave no matched set across weights, and a 3D render (Blender with the MakeHuman add-on) did not look real enough.

## 0.1.30 (in progress, branch `fertility`)

**The cover's body types are women, petite to voluptuous** (the user: readers want to see bodies, breasts, torso and below, from petite to voluptuous, to picture themselves and pick the type they are).

- The dress forms are replaced by three standing women in a two-piece swimsuit, drawn front-on from smooth outlines (`figure`, `body_types`, `FIGURES`): Petite, Average and Voluptuous, each with her own bust, waist, hip, thigh and arm widths and a different skin tone. They keep the studies' lines (lean: too little energy can stop ovulation, Gordon 2017; a higher weight: obesity lowered the monthly chance, Boxem 2024), and the caption still says the DNA does not read a body type.
- The figures are sized so the cover stays one page.

## 0.1.29 (in progress, branch `fertility`)

**A new cover, and the report is the "Reproductive report"** (the user: the figures on page one were awful and not flattering; revamp it completely, and find a better headline than "Your fertility, read from your DNA").

- The cover is redrawn: a dark colour field across the top of the page (`cover_field`, drawn by `Doc.cover_page`) with the title "Reproductive report", the subline "Fertility, hormones and the reproductive years, read from your DNA", the profile and the date, and the cycle as a large ring of arcs at the measured mean phase lengths with ovulation marked and the person's genes in the middle. The ring is drawn without numbers, so nothing on it escapes the number check.
- The three body types are no longer drawn as people: they are three tailor's dress forms, lean, average and heavier, with a tape at the waist (`dress_forms`), and keep their cited lines (Gordon 2017; Boxem 2024) in the figure and caption.
- The page header, the PDF's title and the endometriosis report's pointer say "Reproductive report" (`TITLE`); the file keeps its name, fertility_report.pdf, so the Fertility tab's card and the server routes are unchanged.

## 0.1.28 (in progress, branch `fertility`)

**Outside factors and sex life are separate chapters, both in depth; the cover shows three body types** (the user: separate outside factors from sex life; outside factors in depth on diet, stress, lifestyle and toxins; sex life on oestrogen, testosterone, the waist-to-hip ratio, oxytocin and what drives desire and mating behaviour; the cover with three female body types, not only the cycle).

- Chapter 4 is "Outside factors: diet, stress, lifestyle and toxins", from a new notes file `text/outside.md` (25 studies fetched from PubMed, every number checked against its abstract) with the cycle notes' sections placed beside it: a fertility-diet pattern, trans fats, sugar-sweetened drinks, folate, seafood, diet and vitamin D in IVF; stress measured (alpha-amylase) and asked, in IVF too; exercise, sleep and shift work, caffeine, cannabis; smoking in depth, chemicals in consumer products (phthalates, bisphenol A, PFAS), cadmium and lead, pesticide residues, air pollution and road noise. A new chart sets 13 of these fecundability ratios side by side (`charts.FORESTS["outside.md"]`).
- Chapter 6 is "Sex life and hormonal health" (`ch_sex`), from a new notes file `text/sex.md` (13 studies): oestradiol and progesterone across the cycle, testosterone between women and in trials, oxytocin at orgasm and in new couples, prolactin after orgasm, kisspeptin, low desire and depression, and body shape (the waist-to-hip ratio, conception and oestradiol). The genetics of testosterone, the mating-behaviour section (moved from the archetypes of chapter 3) and pain during sex follow. The "In your DNA" box adds the PCOS and first-period scores where shown.
- Endometriosis is now chapter 7 (`ENDO`, `SEX_CH`); the summary, front-page findings and the standalone report's note follow.
- The cover: three schematic figures, lean, average and heavier, each with what the studies tie to it (Gordon 2017; Boxem 2024), above a smaller cycle ring (`cover_bodies`). The user chose these three and no mark for her: no DNA score reads a body type.
- The language check turned away three amounts that read as doses (µg, g, mg a day); the text gives the studies' bands in words.

## 0.1.27 (in progress, branch `fertility`)

**Outside factors before the chance of a baby, and what a lower egg reserve means** (the user: chapter 5 before chapter 4, with chapters 3 and 4 as the background that chapter 5 brings home; explain what a lower egg reserve means and why it lowers the chance of conception).

- Outside factors, sex life and hormonal health is now chapter 4 and explains what each factor does. Getting older, the chance of a baby, and IVF is chapter 5 and applies it: it opens with what it builds on (the archetype lean of chapter 3, the outside factors of chapter 4, the endometriosis chance of chapter 6), the menopause score line names chapter 3, and the table and chart of what each outside factor does to the menopause estimate moved here from the old chapter 5, under "Your DNA against the outside factors of chapter 4". Chapter numbers in the summary, the front page's findings and the endometriosis chapter follow (`OUT_CH`, `AGE_CH`).
- New section "What a lower egg reserve means" (`reserve_part`): what the reserve is, the notes' sections on measuring it, egg quality and DNA repair (moved from the age section), then why a lower reserve lowers the chance of a baby: not the monthly chance (Steiner 2017 found none with a low AMH), but a shorter span before fertility ends (Broekmans 2009, te Velde 2002), ovarian ageing that also wears the eggs (Titus 2013, Ruth 2021), and fewer eggs in IVF (Sunkara 2011, Lebovitz 2022); and how the model uses it. "Your reserve" gives her estimated pool at 35 against the studies' women (moved from the IVF box).
- "te Velde 2002" now prints as a reference number: a study name from the module's rows is also registered by its surname.

## 0.1.26 (in progress, branch `fertility`)

**Chapters 4 and 7 of the fertility report are one chapter, without the repeats** (the user: merge chapters 4 and 7, keep all the detail, cut the overlap).

- Chapter 4 is now "Getting older, the chance of a baby, and IVF": the menopause and egg reserve, then the chance of a baby and the age to start, what moves the age, pregnancy, and IVF. Outside factors (5) and endometriosis (6) keep their numbers; the one-line-per-chapter summary is its own page before the appendices.
- Repeats removed: Leridon's and Habbema's figures were written out in chapter 7 and again in the notes' section of chapter 4; they now come once, from the notes. The two charts of the chance by starting age (one year in chapter 4, four years in chapter 7) are one chart, with the 90%, 75% and 50% starting ages marked; the two "In your DNA" boxes are one. Chapter 5's table of the chance at 38 for smokers is gone: the factor table gives smoking in starting ages, and gains its heavy-smoking row (10 to 19 a day for 10 or more years, monthly chance 0.77, Wesselink 2019; `estimates.Plan` takes `smoking_heavy`). The second pregnancy section sits under the first and no longer repeats Magnus 2019's miscarriage figures.
- The endometriosis line in the factor box reads the lifetime chance with `endometriosis.lifetime()`, since chapter 4 now comes before chapter 6.
- A citation that writes out its PMID no longer also cites another paper by the same first author and year (`_cite_part`): "Zhu 2018, PMID 30481189" printed two reference numbers.

## 0.1.25 (in progress, branch `fertility`)

**Chapter 7 of the fertility report: when to start a family, and IVF** (the user: merge IVF with the motherhood chapter, and estimate the age to start, from endometriosis, conception, menopause and outside factors, so that answers can later combine the outside factors with the genes).

- The old chapters 7 (IVF) and 8 (the joy of motherhood) are one chapter. It opens with the age to start: Leridon 2004's and Habbema 2015's figures, then the person's latest starting ages for a 90%, 75% and 50% chance of a live birth within four years without IVF (Leridon's window), against the studies' women, with a chart. "What moves the age" runs the same model with one factor at a time added to her DNA: endometriosis, overweight, obesity, smoking now, 14 or more servings of alcohol a week, each row with its studies' numbers. IVF follows as before; the motherhood text, picture and chart are gone, and the one-line summary of the report closes the chapter with the new starting age.
- `estimates.Plan` is the model: the menopause estimate with the answers it already takes (smoking, BMI, parity), plus effects on the monthly chance (smoking: Wesselink 2019 from the module; overweight 0.88 and obesity 0.72: Boxem 2024; alcohol 0.82: Mikkelsen 2016), on miscarriage (odds 1.49 and 1.44: Boxem 2024; 1.75 with endometriosis: Zullo 2017) and on menopause (endometriosis, hazard 1.28 before 45: Thombre Kulkarni 2022). Endometriosis's 1.77-fold infertility under 35 (Prescott 2016) becomes a monthly-chance ratio set at 30 and applied at every age, so its relative risk fades with age (1.56 at 37) as the cohort found, with no cliff at 35. The effects are in `report.py` `PLAN_EFFECTS` and printed beside their studies, so the number check holds them to the abstracts. The app's questions will pass a woman's answers to the same `Plan`.
- The language check caught "start by about 31.7" as an instruction; the text says "latest starting age".
- `tests/test_fertility_plan.py`: the odds and hazard helpers, the chance falling with age, the endometriosis ratio reproducing its relative risk.

## 0.1.24 (branch `fertility`)

**Chapter 2 of the fertility report opens with the cycle at a glance** (the user: the gene pages need a summary up front of how each part of the cycle reads).

- "Your cycle at a glance" (`report.py`, `cycle_glance`): first the steps in words, phase by phase ("The follicular phase: follicle response to FSH weaker; egg-to-follicle growth signals stronger"), then one table per phase with a row per step of chapter 1: which way the person's genes push it (the step's own words, mixed, changed with the direction not known, or no change found) and what that rests on (the gene, the variant and the tissue GTEx measured it in, or the studied form she carries). Under each table: how many of the phase's genes are more active, less active or typical in any tissue, and her least common genotype there.
- It reads the chapter's own step readings (`attribute_reading`): a step counts as pushed only by a change in the tissue where the step happens or a measured form, each gene's sign quoting its source in `text/cycle_steps.json`.
- Directions, not grades: no source says which way is better for a step, and the text says so. A Top N% per step against European women was tried and dropped: GTEx has at most one signed eQTL per step in the step's own tissue (its ovary and uterus samples are small), so the percentile would only restate one genotype.

## 0.1.23 (branch `fertility`)

**The fertility report from the Fertility tab** (the user: the people already loaded need the report too, not only a person added after it existed).

- A card under the tab's hero, for women's profiles only, writes the report on this computer ("Write the report", "Write it again") and opens it in the browser ("Open the report"). While it is written the card shows the time so far and the build's last line; when the number check stops a build it shows the numbers not found. Below it: when the PDF was written, its size, and how many numbers were found in their studies. Male profiles, profiles marked as a minor's and a page opened from disk get no card.
- The local server runs it (`explorer/server.py`, `FertilityReport`): `GET /api/fertility/report?id=P` (the state), `POST /api/fertility/report` (starts the same command "Add a person" runs, in the background, one report at a time and not while a person is being added), `GET /api/fertility/report.pdf?id=P` (the PDF, served inline, only on this machine). A report being written keeps the app from stopping by itself.
- The report package's light parts (where it writes, `reports_dir`; who gets one, `refuse`) moved to `fertility/report/__init__.py`, so the server answers without loading the typesetting.

## 0.1.22 (branch `fertility`)

**The fertility report: a PDF per female profile, every number about the research checked against its study** (the user: the report must work for different profiles with different answers; a language model may be added on top later, but the baseline has to be at least 95% set).

- The report built by hand in the research folder now lives in the module, `cluster_analysis/fertility/report/`, and endometriosis is its chapter 6 (the endometriosis report's two chapters, its notes in the technical appendix). `python -m cluster_analysis.fertility.report <profile>` writes `fertility_report.pdf` into the profile's folder; "Add a person" (`pipeline.py`) runs it for female profiles after the explorer, and a failure there does not stop the pipeline. The text (`report/text/*.md`), images and their credits, and the charts' study values travel with it.
- Which paper each "(Author Year)" means is a choice made once, in `report/citations.json`; the records (title, abstract, journal) come from PubMed through the lookup cache (`report/pubmed.py`, namespace `pubmed_record`, packed in the knowledge bundle like any public lookup).
- **The number check** (`report/verify.py`) runs on every build and stops it when it fails: each number in a paragraph, table row or chart that cites a study must be in that study's abstract, allowing for rounding, percentages written as fractions, words ("one in five") and thousands separators. A number the report works out from a study's figures (an age band printed as 20–24, a difference of two means) is listed with its reason in `report/derived.json`. Values computed from the person's DNA are marked where they are written and are not looked up. A number in the written text (`text/*.md`) with no citation at all is an error too, unless `derived.json` lists it as a definition ("1 is no change"). Axis ticks, years, variant names and formula constants are not data. The result goes to `fertility_report_check.json` beside the PDF.
- The report's outputs (`fertility_report.pdf`, `endometriosis_report.pdf` and their `*_report_check.json`) go to the profile's own `reports/` folder (`data/output/cluster_analysis_GRCh38/profiles/<id>/reports/`) instead of loose among the datasets, and `.gitignore` ignores those file names anywhere, so a report cannot be committed even if a build is pointed elsewhere. The process, end to end, is written up in `cluster_analysis/fertility/report/report_fertility.md` (tracked): where the text and the person's data come from, the build steps, the number check, the outputs, how to change the report, and the conditions for a language model on top.
- What the check found and what changed: the FSH ampoule sentence said "needed 15 ampoules" where the study's 15 is the difference from women without the allele (now "needed 15 more"); three citations named the wrong paper (the FSH, progesterone and hCG timing rows); a step count was read as the wrong measure; the summary table gave PCOS 14 loci where the chapter (and Moolhuijsen 2026) gives 29; chart values from twin studies and GWAS (heritability, loci against sample size, the archetypes) had no study named beside them and now do, so they are checked too; the egg-pool appendix's 1,000 follicles now cites Faddy 1992, whose abstract gives it.
- Built and checked on three female profiles (XX_1 and two 1000 Genomes samples): 1,398 to 1,406 numbers found in their studies, 21 derived, none missing. About 700 numbers remain in generated text without a citation: the person's gene lists, GTEx tissue counts, list numbering and the like, listed in the check file.
- A profile can be marked `"minor": true` in `profiles.json`; the report refuses minors and male profiles.
- The endometriosis data step (`fertility/endometriosis.py`: the person's reading of the Rahmioglu 2023 and Koller 2026 lead variants) runs for every profile in the `fertility` step, men included, because a daughter's range needs the other parent's reading.

## 0.1.21 (in progress, branch `fertility`)

**The cycle, gene by gene, on the Fertility tab** (the user: bring the cluster analysis's fertility elements in, following the full cycle with genes attached to each segment; at the bottom for now).

- Two cards at the bottom of the Fertility tab for female profiles: the 28-day cycle from the female fertility theme (hormone shapes, the lining, the person's changed genes on the day they act, one column per phase with every gene coloured by the person's call) and the in-depth view under it (part 1, how each section works with its Reactome steps and UniProt genes; part 2, what the person's variants change). Both are the Themes tab's own drawings (`drawCycle` in `th.js`, `fd-view` in `fd.js`); the Themes tab keeps them too.
- On the Fertility tab a phase opens how it works, and a gene opens what the person's variants change in the section it works in (on the Themes tab a gene still opens the gene panel). `thSel(themeId)` builds a named theme without the Themes tab's picks; `fdGo` scrolls to the view on the page in sight.

## 0.1.20 (in progress, branch `fertility`)

**The Fertility tab as a dashboard: an overview, one set of answers, and period pain from studies and DNA together** (the user: a rich overview of female reproductive health that extends downward, with estimates that combine studies with genetic traits, starting with cramping and its genetic and environmental causes).

- **At a glance**: a card of tiles at the top, each an estimate computed as on its own card (severe period pain, a baby within one and four years starting at the person's age or 35, menopause and menopause before 45), then the conditions and cycle traits the DNA alone places ("Top N% · higher risk", with the GWAS impact). A tile leads to its section.
- **One set of answers** for every estimate: age, BMI, smoking (status, cigarettes a day, years smoked, age at quitting), age at first period and children as numbers, the pill, endometriosis. Each card maps them to its own studies' categories (first period 11 or younger, 12, 13, 14, 15 or older for the menopause study; 8–11, 12–14, 15 or older for the period pain study). Kept in the browser as before; old answers carry over. The menopause card lost its own boxes.
- **Period pain and the cycle**, a new card: the chance of severe period pain in a year (Ju 2015, 9,688 women aged 22–27: 24.5% said sometimes or often). It moves with the DNA, directly through the one variant found for pain severity (Jones 2016, near NGF: 0.1 points per copy on a 0–3 scale, put in the scale's standard deviations from how many of its 11,891 women gave each level) and through endometriosis (61% of women with it had severe pain, 24% without; the endometriosis score sets the chance of having it) and the first period score; and with the answers (smoking 23% to 33%, the pill 21% against 31%, children, first period, BMI from the study's adjusted odds ratios). "Why" splits the change into the DNA's part and the answers'; "What the study found" draws every factor's shares with the person's group marked; then the genes, and the rest of the cycle's scores. Outside the study's ages the age isn't used and the review's sentence (Ju 2014) says what changes with age.
- **Two new scored traits**: period pain (Jones 2016, one lead) and heavy periods (Pujol Gualdo 2025, 60,359 European cases, 10 leads).
- **Odds ratios count as signed effects** for the fertility module: the GWAS Catalog signs a beta with "increase"/"decrease" but an odds ratio carries neither, so every case-control study reporting odds ratios was skipped (heavy periods fell to a study of 320 African-American cases). `nutrition.gwas_rows(odds=True)` reads ln(OR) when the CI text is only the interval and the sample has cases; scores.json carries `odds_ratios`, so nutrition and lab tests read exactly as before. The seven traits scored before keep the same studies and scores.

## 0.1.19 (in progress, branch `fertility`)

**Egg reserve and menopause: an estimate from DNA and four boxes, on the curves the studies give.** A new card at the top of the Fertility tab draws two linked charts on one age axis, the eggs left in an ovary and the share of women who have reached menopause by each age, for women in the studies and estimated for the person, with a line the person drags to an age to read both. The estimate starts from the population and moves with the menopause score and the answers to four boxes (smoking, BMI, age at first period, children); a table shows what each step moved. Why: age is the main driver of fertility, the egg pool runs out at menopause, and the person's genetics and history shift when.

- Every number is read from its study at build time by `fertility/menopause.py` (choices in `fertility/menopause.json`; a pattern that no longer matches stops the build): the egg-pool curve and its five parameters (Wallace & Kelsey 2010, 325 ovaries; menopause at about 1,000 follicles), the population's ages at natural menopause in six bands (Mishra 2017, InterLACE, 51,450 women), and the relative risk ratios per age band for smoking by status and cigarettes a day (Zhu 2018, 207,231 women), BMI (Zhu 2018, 24,196 women; read from the authors' open copy, the only paper here without open full text at Europe PMC), age at first period and children (Mishra 2017).
- The menopause score enters through a Gaussian copula with the share of differences the person's read lead variants explain (6.3% for 33 of 52 read on a test profile, not the 8.3% of all 52); the same variants' effects in years, added up, agree with the shift it gives. An unanswered age at first period is estimated from the menarche score: the chance it came at 11 or younger. Each answer divides out the study's mix of answers, so an unanswered box leaves the population as it is.
- A person's egg-pool curve follows the paper's hypothesis that a woman's curve keeps its shape with the height that puts 1,000 follicles at her age at menopause; drawn for the median with a band from the 10th to the 90th percentile.
- Checked against an independent Python calculation step by step (identical to the decimal); the answers stay in the viewer's browser.
- Smoking duration is not offered: for current smokers the study counts the years up to menopause, so a later menopause means more years by definition; status and cigarettes a day are used instead.
- New datasets: `fer_meno` (public), `fer_meno_person`.
- **The chance of a baby, by the age trying starts** (the user's request: what people care about is their odds of becoming pregnant between 35 and 45). The card now reads top to bottom: age at menopause, the egg reserve under it, then the chance of a pregnancy ending in a live birth within one year and within four years of starting to try, from 30 to 45 with 35 to 45 marked, with a table across those ages. Each chart has its own age range, line and readout, and the difference from women in the studies shaded. The chance comes from the monthly model Habbema 2015 uses (Leridon's): a couple's monthly chance of conceiving (23% before 30, falling with age by Steiner & Jukic 2016's ratios), pregnancy loss and permanent sterility by age from the model, and couples differing by a Beta distribution whose spread is fitted at build time to Leridon 2004's six published chances (within one and four years from 30, 35 and 40); it matches all six within 2 points, and a worse fit stops the build. The person's sterility ages follow her menopause estimate (te Velde 2002: the end of fertility as variable as menopause and about ten years before it, read as keeping the same rank). The first try, a curve of the share of women past their last possible birth (Eijkemans 2014), was replaced: it didn't answer the question.
- **The menopause estimate, redrawn and explained** (the user: the chart's line didn't respond and it looked poor). The estimate now stands on its own (age, the likely range, the comparison, the chance before 45 and 40), the chart shows when menopause is likely to come (the curve of ages, the person's filled, both medians labelled, 8 in 10 of the estimate shaded), and under it "Why": what each step moved the estimate, in years, and the genes behind the menopause score with the person's copies and what each adds against the average European (`fer_meno_person` now lists them). Every chart lost its separate slider: the line follows the pointer, can be dragged, and moves with the arrow keys, its value at the line; checked with real mouse and key events in Chrome. The population curve is now smooth through the study's own totals (each band's share exactly the study's) instead of flat within bands, so the curve has no steps.
- **Smoking as the study measured it**: smoking now by cigarettes a day; used to smoke by the years between quitting and the estimated menopause (the study's 1–5, 6–10 and 11–15 years; more than 15 as never smoking, as it found for more than 10), or by cigarettes a day without an age at quitting. One row of the study's table at a time, never two.
- **Where smoking, first period and genes act** (the user questioned how little smoking moved the estimate). Checked against Zhu 2018's own table: 20 or more a day moves the median 1.6 years there and 1.4 here (the study's ratios are adjusted). The large published numbers are the risks of an early or premature menopause, and of the "15–20 years smoked" row, which counts years up to menopause and so is inflated by definition. The card now shows that risk: the headline gives the chance before 45 and 40 as times that of women in the study, and each step in "Why" gives its effect on both next to the years. Smoking now also lowers the chance of a baby directly: Wesselink 2019's fecundability ratios (current regular smokers 0.90, former 0.89, 10 or more a day for 10 years or more 0.77) multiply the monthly chance, with a new "Years smoked" box used only for this; the section says what moved the chance at 38 (the menopause estimate, then smoking).
- **Impact scores on the fertility traits**, the same GWAS impact as every other trait (`inheritance/gwas_impact.py`: the sum of chi²/N over the lead variants of the trait's GWAS study, ranked among all 2,451 scored traits). `fertility/scores.py impact()` takes it from the study `nutrition.py` would score the trait from, also for a trait scored from a PGS Catalog score, whose own share is reported beside it; `scores.py --impact` adds it without asking the PGS Catalog again. The cards show the chip and "How much this score says". Testosterone in women 10.5% and menopause 8.3% are high impact, menarche 3.5% modest, fibroids, cycle length, PCOS and endometriosis little.

## 0.1.18 (2026-12-01, branch `fertility`)

**A commercial fertility module, started.** The female fertility card explains one cycle gene by gene; the new module puts the person's results on the frame the research gives: the age curves, egg reserve and egg quality as separate tracks, and the reproductive traits that genetics can score. It lives in its own package, `cluster_analysis/fertility/` ([fertility.md](architecture/fertility.md)). This first step chooses the scores:

- `fertility/score_traits.json` chooses the traits (age at natural menopause and at the first period, cycle length, endometriosis, uterine fibroids, PCOS, testosterone in women) and the words for each end of the scale; `fertility/scores.py` picks each trait's score by a fixed rule and writes `fertility/scores.json`, which `nutrition.py` scores like the cancer scores.
- The rule ranks PGS Catalog scores by the share of the trait they explain in their own evaluations (partial r², incremental R², R² without covariates), not by how often they were evaluated: every candidate had one on-trait publication, and the count also credited evaluations on unrelated traits. A score explaining under 0.5% gives way to the lead variants of the trait's GWAS Catalog study. That is why menopause comes from Ruth 2021's leads (the Catalog's best explains 0.3%) and fibroids from Kim 2025's; PCOS has no Catalog score. No cap on variants: genome-wide scores are scored on the same panel variants for the person and the reference.
- The European reference for the four Catalog scores (menarche PGS002627, cycle length PGS002128, endometriosis PGS002077, testosterone PGS003507) is built on D: (`genome/pgs_reference.py build --set fertility`).
- `profiles.py run --steps fertility` scores every female profile (`fer_tests`, `fer_findings`, `fer_steps`). Checked on a test profile: the menarche score reads only 56% of its panel variants, so its result was compared with an independent score from Perry 2014's lead variants; both gave the same percentile.
- **The Fertility tab, rebuilt from scratch** (after Biomarkers; `explorer/fe.*`), guided by the two research notes on cycle and age and on genetics. It shows the age frame (nine curves from large studies in four tracks: the chance of conceiving, egg reserve, egg quality, treatment by age), the seven scores by track, sixteen single variants with their GWAS Catalog associations and the person's copies, and what a consumer DNA file cannot read. `fertility/module.py` builds its data in the same `fertility` step: `module.json` only chooses studies, patterns and anchors, and every number and sentence is read from the abstract at build time; a mismatch stops the build. Alleles reported on the other strand are flipped against Ensembl's alleles. New datasets: `fer_frame`, `fer_outside` (public), `fer_variants`, `fer_meta`.

Also in this version: `DNA_ALLOW_HOSTS` lets the server answer on another address of this machine (a VPN address for a demo, with `DNA_BIND_HOST`), and the README describes Ask's Restricted mode as it is (by default only the question and public research reach the model).

## 0.1.17 (2026-11-30)

**The full imputation panel, installed from the app.** An installed copy now gets the same imputation as the developer's machine: App → Updates offers the 1000 Genomes high-coverage panel (25 bref3 files, the site list and the European PGS reference behind the cancer and fitness percentiles), 5.1 GB in 5 parts under GitHub's 2 GB per file, 14.3 GB installed in `data/panel/`, which app updates and uninstalls leave alone unless the person deletes their data. Each part is checked against the signed feed and each file against its part's manifest; a stopped download resumes at the next part ([updates.md](architecture/updates.md)).

- Imputation runs only on the full panel: the compact pack dropped about a quarter of the trait variants ("signal over size"), so it now serves only as lite mode's site list, and "With imputation" says where to get the panel until it is there.
- `genome/panel_root.py` finds the panel in one place (`DNA_PANEL_ROOT`, the app's copy, a developer's), instead of a path to D: in four modules. Without it an installed copy could not compute the cancer and fitness percentiles.
- Release builds ask the feed in the `data` release by default (`build_desktop.FEED_URL`); before, CI's installers asked no feed at all. CI downloads only the installer's packs, not the panel. The update signing key exists now (`cluster_analysis/update_key.pub`; the private key is kept off the repository).

**The sample family.** People trying the app without a file of their own can add three public people from the 1000 Genomes Project, a mother, a father and their daughter (CEU: NA12892, NA12891, NA12878), from the welcome screen ("Try the sample family") or App → The sample family. Their chip-like DNA files ship in the references pack (`data/reference/samples/`, never in git; `cluster_analysis/samples.json`), they are added one after another (`pipeline samples`, `/api/samples`), the daughter with her parents set, and imputed with the three left out of the panel, a setting the run keeps so a resume keeps it too. Without the panel they are added lite.

**Tested** in a release build on D: with no path to this machine: the panel installed from a signed feed through the app's own updater (5 parts, 220 s from local files), then NA12878's file imputed on it (Beagle read `data/panel/.../bref3`, 3,199 reference samples) and analysed, all stages done.

`docs/outreach/` is now git-ignored: the outreach material is kept locally, not in the public repository.

## 0.1.16 (2026-11-27)

**Updates: a signed feed and data packs.** An install is four things that change at different speeds: the app, the
knowledge bundle, the imputation pack and the analysis references. Each now has its own version and can be updated
on its own from one feed (`cluster_analysis/updates.py`, [updates.md](architecture/updates.md)).

- The feed, `feed.json`, is signed with Ed25519. The app holds only the public key (`cluster_analysis/update_key.pub`)
  and refuses a feed that doesn't check. Every download must match the feed's sha256, and every file in a pack the
  sha256 in its own `pack.json`. Paths outside the pack's folder are refused.
- Installing a pack unpacks and checks it beside the old files, then switches them in. The files it replaces are kept
  for a one-step rollback ("Back to <version>"). A failed install leaves the old files in place.
- After an update the app marks the people's results as made with older data, and **Recompute** makes them again:
  re-imputation after a new imputation pack, then the analysis and the site.
- **App → Updates…** shows each part's installed and offered version with Install, Back to, Recompute and Check again.
  From a terminal: `python -m cluster_analysis.updates status|install|rollback`.
- `scripts/release.py`: `keygen` (the private key stays off the repository), `pack imputation|references` and
  `feed`, which writes `feed.json`, its signature and `SHA256SUMS.txt`.

**CI.** `.github/workflows/tests.yml` runs the tests on Windows and Linux for every push. `release.yml` builds both
installers for a version tag from the code and the data packs of the `data` release
(`build_desktop.py --packs`), as a draft release with checksums. The feed is signed afterwards on the maintainer's
machine, so the key never goes to GitHub.

**Packs measured.** The imputation pack is 1.23 GB unpacked, not the 669 MB the disk showed (the folder is
NTFS-compressed). Zipped it is 441 MB, because bref3 deflates to about a third; the references are 1.01 GB and the
knowledge bundle 362 MB.

**Trait scores from more of the imputation.** Trait scores can now read a second tier of imputed calls (measured 80 to 90%
right), turned on per person under App, "Imputed calls for ...", or Beagle's expected allele counts (dosage, for the forecast
tests). Single-variant findings keep the strict calls. Three forecasts sealed for one pair, one per scoring, were
checked against the real child: with more of the imputation the predicted fields matched the observed errors. Details:
[inheritance.md](architecture/inheritance.md), "Which calls the trait scores use".

**Privacy page.** `docs/PRIVACY.md` lists everything that stays on the computer and every way information leaves it,
with what each one carries.
The installer shows it as its first page.

**The installer** built from the packs is 1,766 MB (`DNA-Analyzer-0.1.16-setup.exe`). It now carries the imputation
pack, so imputation works on any install, and it is still under GitHub's 2 GB per-file limit. An installer that puts
its own pack back wins over the update record: the pack's `pack.json` says what is in place, and a rollback is
refused when the files no longer match the last update.

**The imputation pack, validated wider.** `scripts/spike/validate_pack.py` now takes any public 1000 Genomes sample
and three chip layouts: MyHeritage, 23andMe (GSA v3) and AncestryDNA (OmniExpress-24). It scores chr1-22 and the X
(PARs and the region between them; a man's X on the 0/2 scale), on all pack positions and on the imputed-only ones.
Against the full panel, on the positions the chip doesn't measure, the pack agrees within 0.02 points everywhere:
the man on 23andMe 98.46% exact (full 98.47%), on AncestryDNA 99.13% (99.15%), the woman on MyHeritage 98.74%
(98.75%), and the X 97.5-99.4% for both sexes on all three layouts, equal to the full panel. Table:
[imputation.md](architecture/imputation.md), "Validated across chips and both sexes".

**The pack alone, end to end.** An app built the way CI builds it (from the release packs, with no references from
this machine) added the public 23andMe-layout sample with the full panel absent. All five stages finished in 44
minutes, and the knowledge bundle answered every lookup (no live API call).

**Sources and documentation** gains "What leaves this computer", the in-app copy of the privacy page. The line about
the AI model now names every provider and says "Restricted mode off" instead of "sharing on".

**Ask: "How the question was understood".** The box above each answer was headed "How the question was read"; it
shows the model's interpretation of the question and its plan, so it now says so (Ask tab and the saved report).

**Public trios imputed as strangers.** `DNA_IMPUTE_EXCLUDE` leaves panel samples out of the imputation reference
(`genome/impute.py`), so a 1000 Genomes family can be imputed from chip-like files without copying itself from the
panel. Used to check the sealed child forecasts on a public trio (CEU: NA12891, NA12892 and their daughter NA12878),
whose results can be published, unlike a private family's. The imputation summary records the samples left out and
the reference actually used (3,199 of 3,202) ([imputation.md](architecture/imputation.md)).

**Hybrid deck: privacy in depth, and the PDF.** Two closing slides: each GDPR rule genetic data touches (Art. 9,
9(2)(a) and 7(3), 5(1)(c), 25, 32, 17, 12-15, Chapter V, the household exemption) with how the app meets it, and what
leaves the computer; and Ask's Save as PDF, shown with the real report for XY_1's cancer conversation
(`ask_charts_hybrid.py`, `report_fan`), with taking it to go as the next step.

**The trio checked.** The sealed forecasts held on the public CEU trio: in the app's default scoring the daughter
landed inside the 80% field on 86.6% of 2,045 traits and inside the 98% field on 99.5%; dosage gave 80.5% and 98.9%
of 2,457. Settled variants came out as predicted, 16,694 of 16,694. Its chart is kept for the inheritance material, not the Ask deck
([inheritance.md](architecture/inheritance.md)).

## 0.1.15 (2026-11-27)

**GWAS impact: how much each trait's scale says.** Every one of the 2,494 trait models has an impact score: the share
of the differences between people that the study's strongest (lead) variants explain, from each variant's p-value and
the study's size, the same way for every trait (`inheritance/gwas_impact.py`). Levels: high 8% and over, modest 3 to
8%, little under 3%. Over the 2,450 scorable traits the median is 3.34% and the mean 4.16% (half fall between 1.41% and
5.68%); measurements have a median of 3.82%, case-control studies (diseases) 0.32%. 44 studies get no figure (brain-scan
maps, multi-trait MTAG analyses, sums past 50%). Details and caveats: [inheritance.md](architecture/inheritance.md),
"How much a scale says".

- "See the genes" opens with **How much this score says**: the impact with its level, where the trait ranks among all
  traits, the median and average for comparison, and, for the familiar traits, what the study's own paper reports,
  quoted with a link (`inheritance/impact.py`, `impact_picks.json`).
- The Biomarkers trait list sorts by **Highest impact first**.
- The variant counts now say what they are: "193 of the study's 209 strongest variants read", not "of 209 variants".

**Inheritance opens like Biomarkers.** Every predicted trait opens with How much this score says (the GWAS impact,
its rank among all traits, and the paper's own figure for a familiar trait); both lists show an impact chip per row and
sort by "Highest impact first".

**Families.** A profile can name its `parents` (profiles.json). A parent and child, or siblings, are never paired as a
couple: the pipeline skips such pairs and both pair pickers (Inheritance, and Ask's Inheritance switch) leave them out.

**Predicted vs actual, in the Inheritance tab.** Once a child in the app has been checked against the forecast its
parents' pair sealed (`forecast check`), the tab gets a switch: Prediction, or Predicted vs actual for that child
(`explorer/ic.js`, cloned from the Inheritance module; dataset `inh_checks`, on this computer only). It shows the
seal and when it was made, scorecards (Mendel, settled variants, fields, correlation, information), the whole-trait
embedding among simulated daughters and strangers, the familiar traits with the predicted fields and the child's
actual place as a gold ring, every trait sorted by the biggest miss (filters: outside the 80% or 98% field), and the
single-gene traits' odds against the outcome.

**Tool groups named by what they read.** Every tool works for the person, so "yours" was the wrong word for one
group: the Ask panel, Sources and documentation and the PDF now say looks up research, reads your DNA, draws a view
(and answer step).

**Ask can list your GoF and LoF genes.** "Show me my GoF genes" used to fail: Ask had no tool for the explorer's
gene function calls. `my_genes_by_function` (GA) lists the person's genes called gain of function, loss of function
or altered, across the clusters or in one, each with its variant, genotype, copies and what the call rests on: a
reviewed protein change (ClinVar, UniProt, lab assays) or an expression effect (more or less of the same protein in
some tissues, GTEx), the reviewed ones first. The Ask tab draws them as a table. Most GoF calls rest on expression,
so the distinction matters. Found on the way: at least one "reviewed" GoF call rests on a note that says the
opposite ("no effect on ... activity"), a classifier issue to look at.

**Ask answers as a PDF.** "Save as PDF" beside every answer, and "Conversation as PDF" for several: a structured
report with the question and how it was read, the answer, key figures, how it ties together, the person's readings,
and the whole chain (every tool called with its letter logo, its arguments, what came back or why it was sent back,
and the databases and APIs it read), then the cited sources and follow-ups. Made on this computer from the saved
conversation; nothing is sent. `agent/report.py`; reportlab added to the app's packages. The tool-to-database map
moved into `explorer/ask_tools.json`, shared by the Ask tab and the PDF. Follow-ups: a question's PDF holds the conversation up to it, each follow-up
marked; a long sent-back message no longer breaks the PDF; the model's bold text and paragraphs come through. Ask's
child, trait and study tools now carry each trait's GWAS impact, so "how much does this matter" gets an answer. Every trait scale
Ask draws (a child's, and the person's own) shows "How much this score says" with its level chip and figure, as in
the Biomarkers and Inheritance tabs; the PDF's results table carries it too.

**The X chromosome in the trait predictions.** The 2,494 trait models used to leave out every X variant. Now X
associations count, a man's single X as 0 or 2 copies, each person ranked against their own sex there, a daughter
getting one X from each parent and a son his mother's only. A trait with X variants gets a prediction for a
daughter and one for a son, so the child-sex switch changes the predictions where biology says it should. Details:
[inheritance.md](architecture/inheritance.md), "The X chromosome in the trait models".

**The first forecast kept as the baseline.** Both sealed forecasts, the ledger and the check against the real
daughter are kept (and archived); the daughter's profile was removed so she can be re-imported once the logic is
fixed, and the new check compared with this one.

**Tools as letter logos.** Each of Ask's tools has an abbreviation, a name and a description in one file
(`explorer/ask_tools.json`), used by both Sources and documentation and the Ask tab, where the source tiles are smaller
and a Tools group lights each logo while the model calls it (blue research, green yours, purple drawn). A test keeps
the file and the tool registry in step, with no abbreviation used twice.

**The release and outreach plan** is in [outreach/TODO.md](outreach/TODO.md) (dated 2026-11-26): the XX_2
check, a public demo with a 1000 Genomes trio, the release work, licence and privacy pages, signing, videos and
funding.

**A sealed forecast, to test the predictions on a real child** (`inheritance/forecast.py`). `freeze` writes everything
the Inheritance tab predicts for a child of a pair, from the parents alone, with a SHA-256 seal in an append-only
ledger; `check` compares it with the child's own DNA once the child is added, and refuses a forecast that was changed
or made after the child joined. It tests, from the most basic up: Mendel (every child genotype one copy from each
parent, error rate by call tier), the variant odds (information over population frequencies; settled variants), the
traits (whether 80% of the child's places fall inside the 80% fields, error mean 0 and spread 1), and the single-gene
traits. Sealed on 2026-11-26 for a daughter of two profiles, then resealed with an **embedding**: the predicted
child as one vector over every trait, beside 500 daughters drawn by Mendel from the parents' genotypes and 500
random Europeans, so check can place the real child among real-looking sisters or among strangers. The first check against a real child (her results private) confirmed the Mendelian parts and
found three flaws in the method, written up in [inheritance.md](architecture/inheritance.md): bell-curve fields for
traits ruled by one rare variant, slightly wide fields, and an embedding baseline without call errors.

**Which scales measure the same thing** (`inheritance/overlap.py`, `{ref}/inheritance/trait_overlap.json`). Every trait
model scored on the 525 European founders of the 1000 Genomes panel, and every two scales correlated (linkage
included). Body mass index moves with childhood body size (r 0.39), waist (0.38), weight (0.36), hip (0.35) and body
fat (0.33). 125 families at r >= 0.6; the joining is single-linkage, which chains the blood lipids into one family of
249 and the protein levels into one of 118, so it needs a stricter rule before the page uses it.

**Familiar traits: 25 more.** Pulse rate, blood pressure, triglycerides, type 2 diabetes, alcohol, Addiction (smoking
initiation), insomnia, migraine, lung function, kidney function, bone density, coronary artery disease, atrial
fibrillation; grip strength and voice-breaking timing for men; waist-hip ratio, first-period timing and menopause for
women; body fat and lean mass in one Body composition card; years of schooling, intelligence, depression, neuroticism
and risk taking. A trait for one sex shows only for that sex (the person, or the child's sex switch);
`featured.json` has `sex` and `group`.

**Ask keeps going.** A question runs on the server: a reload, another window or switching away no longer loses it.
The page reattaches to a running question and replays its steps, reopens each profile's last conversation, lists
earlier ones, and retries a dropped poll. The Ask tab shows a pulsing dot while a question runs and a solid one when an
answer waits.

## 0.1.14 (2026-11-26)

**Ask on other AI models.** Besides Claude Code (login) and Anthropic (API key): OpenAI, Google Gemini, Mistral,
OpenRouter and any OpenAI-compatible server, by the user's own API key (`agent/models.py`). The model is picked from
the provider's own list; keys are saved encrypted on the computer. Gemini by login was left out: Google replaced the
Gemini CLI with Antigravity CLI for free and Google One users on 2026-06-18, and its streaming format isn't documented.

**Restricted mode, on by default.** The switch that decides whether the external model may access the person's
results for the items a question names. On (green): the model gets the question and public research only, and the
answer is general. Off (yellow): interpreted results go to the model, some genotypes included. A folded note above the
question box explains both modes, a child's results and the GDPR points, naming the connected model and its company.

**Ask and Inheritance.** `my_child` reads what a child of the two profiles picked under the Inheritance switch (one XX,
one XY) could inherit, drawn as the Inheritance tab's scales and odds bars; `trait_model` gives the study behind a
trait. `my_traits` reads the person's own GWAS trait scores, drawn as scales with the genes that push them. Neither
sends a genotype, a variant id or a profile id to the model.

**The Ask box.** One composer (question, Restricted mode, Inheritance, the model, Ask), at most 820 px wide; short
suggestions; the placeholder follows the switches.

**Sources and documentation.** The Sources tab, renamed and moved to the right, lists what Ask can show and look up,
from its tool registry (a test keeps the list and the tools in step). The glossary was removed.

## 0.1.13 (2026-11-25)

**Biomarkers redesign.** One person's version of the Inheritance tab: a hero, familiar traits as cards with scales,
"Which cancers XY_1's genes lean toward", all GWAS traits (largest studies first) with the GWAS Catalog's source, and
the blood tests at the bottom.

**Results in words.** Ranks are "Top 24% · taller" or "Bottom 28% · lower LDL cholesterol" from the exact percentile,
never fixed bands or "Nth of 100" (CLAUDE.md). The cancer verdicts and the slide-2 grade bar follow it.
