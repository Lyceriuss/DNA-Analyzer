# Changelog

What changed in each version and why, newest first. Every iteration adds its entry here (the version is in
`cluster_analysis/version.py`); the design behind each change is in `docs/architecture/`.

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
