# The fertility module

The female fertility card under Themes explains one cycle, gene by gene ([themes.md](themes.md)). The fertility module
is its commercial successor: it puts a person's results on the frame the research gives, the age curves of egg
reserve, egg quality and the chance of conceiving, with reserve and quality kept as separate tracks, and the
reproductive traits that genetics can score. It is built in `cluster_analysis/fertility/`, a package of its own that
meets the others only through files.

## Status

Started in 0.1.18 on the `fertility` branch. Done: the choice of polygenic scores, their European reference (set
`fertility` on D:), the `fertility` step of `profiles.py run`, which scores every female profile into
`fer_tests`, `fer_findings` and `fer_steps` and builds the tab's data (`module.py`), and the first version of the
Fertility tab (below). Next: the archetypes from the research notes, carrier status, the Swedish strings, and whether
the old fertility card under Clusters stays.

Checked on a test profile: the menarche score read only 56% of its panel variants (the others 86-90%), so its result
(1st percentile) was compared with an independent score from the 109 lead variants of Perry 2014 (105 read): also the
1st percentile.

## Scores

```mermaid
flowchart LR
    T["score_traits.json<br/>traits, words, direction"] --> S["scores.py<br/>the rule"]
    PGS["PGS Catalog<br/>scores + evaluations"] --> S
    GW["GWAS Catalog<br/>lead variants"] --> S
    S --> J["scores.json"]
    J --> R["pgs_reference build --set fertility<br/>525 European founders (D:)"]
    J --> N["nutrition.py --config scores.json --prefix fer<br/>per female profile"]
    R --> N
```

`score_traits.json` only chooses: the traits, their ontology IDs, a pattern the score's reported trait must match, the
words for each end of the scale (`more`, `less`, `average`: "Top 12% · later menopause") and which end the notes count
as less favourable (`higher`: menopause `better`, because the early end is the one linked to premature ovarian
insufficiency; endometriosis, fibroids and PCOS `worse`; the rest neutral).

`scores.py` picks each trait's score by a rule, so no score is chosen by hand:

1. A PGS Catalog score qualifies when it is reported for the trait, was developed in people of European ancestry only
   (the reference's ancestry), has a GRCh38 harmonised file, and has been evaluated on the trait itself.
2. Qualifying scores are ranked by the share of the trait they explain in their best on-trait evaluation, counting only
   measures of the score's own share (partial r squared, partial R², incremental R², R² without covariates). A plain R²
   ranks after these: it can be the whole model's (one fibroid score: 0.19 with covariates, 0.004 alone).
3. Under 0.5% of the trait's variance, the trait is scored from the lead variants of one GWAS Catalog study instead
   (`nutrition.anchor_study`: European, the most lead variants with a signed effect, then the largest).
4. A trait with a `sample` pattern in `score_traits.json` is scored only from GWAS Catalog studies whose sample
   matches it, and the marker carries the pattern so `nutrition.py` reads the leads of that sample only: a
   both-sexes score never stands in for a women-only study (0.1.46, SHBG: the PGS Catalog's four SHBG scores are
   all both sexes, so it comes from the women-only Ruth 2020 study). `python -m cluster_analysis.fertility.scores
   --only shbg` re-selects one trait and keeps the others as they are in `scores.json`.

The rule ranks by variance explained, not by the number of evaluating publications as the cancer rule does: every
candidate had exactly one on-trait publication, and the publication count also credited evaluations on unrelated
traits (a hearing study for the menarche scores). There is no cap on variants: genome-wide scores are computed on the
same variants for the person and the 525 founders ([nutrition.md](nutrition.md), `genome/pgs_reference.py`).

| Trait | Score (2026-11-30) | Share explained |
|---|---|---|
| Age at natural menopause | lead variants, Ruth 2021 (GCST90320256, 52 leads) | Catalog's best 0.3%, below the bar |
| Age at first period | PGS002627 (Weissbrod 2022, 831,098 variants) | 10.1% |
| Menstrual cycle length | PGS002128 (Privé 2022, 414,081 variants) | 3.5% |
| Endometriosis | PGS002077 (Privé 2022, 534,802 variants) | 0.9% |
| Uterine fibroids | lead variants, Kim 2025 (GCST90461958, 96 leads) | Catalog's best 0.4%, below the bar |
| Polycystic ovary syndrome | lead variants, Day 2018 (GCST007089, 14 leads) | no Catalog score |
| SHBG in women (0.1.46) | lead variants, Ruth 2020 (GCST90012106, 188,908 women, 285 leads) | Catalog's scores all both sexes (rule 4); impact 18.4% |
| Testosterone in women | PGS003507 (Ding 2023, 979,739 variants) | 6.0% |
| Period pain (0.1.20) | lead variant, Jones 2016 (GCST003927, 1 lead, near NGF) | no Catalog score |
| Heavy periods (0.1.20) | lead variants, Pujol Gualdo 2025 (GCST90454221, 10 leads) | no Catalog score |

Female infertility and AMH have neither a Catalog score nor a GWAS study with signed leads, and are left out.

Most of these traits are case-control studies, which the GWAS Catalog reports as odds ratios. It signs a beta with
"increase" or "decrease" in the CI text, and an odds ratio carries neither, so until 0.1.20 those rows had no signed
effect and their studies were passed over. The fertility module reads them as ln(OR) (`nutrition.gwas_rows(odds=True)`,
`scores.json` `odds_ratios`) when the CI text is only the interval and the sample has cases. Period pain has one lead
variant, too few to score (three placed are needed), so `cycle.py` reads the person's copies of it directly.

### Impact

Each trait also carries its GWAS impact (`selected.impact` in `scores.json`), worked out as for every other trait
([gwas_impact.py](../../cluster_analysis/inheritance/gwas_impact.py)): the sum of chi²/N over the lead variants of the
study `nutrition.anchor_study` picks for the trait, with its rank among all scored traits. It is taken from that
study also when the trait is scored from a PGS Catalog score: it says how much the trait's strongest variants
explain, and the card reports the score's own share beside it (the two come from different studies and measures).
`python -m cluster_analysis.fertility.scores --impact` refreshes it alone. For a condition the share is on the scale
of the study's own mix of cases and controls.

| Trait | Impact (2026-12-01) | Study |
|---|---|---|
| Testosterone in women | 10.5%, high | Venkatesh 2025, 266 leads |
| Age at natural menopause | 8.3%, high | Ruth 2021, 52 leads |
| Age at first period | 3.5%, modest | Perry 2014, 109 leads |
| Uterine fibroids | 1.6%, little | Kim 2025, 96 leads |
| Menstrual cycle length | 0.7%, little | Laisk 2018, 5 leads |
| Polycystic ovary syndrome | 0.5%, little | Day 2018, 14 leads |
| Endometriosis | 0.3%, little | Koller 2026, 62 leads |

## The tab's data (`module.py`)

```mermaid
flowchart LR
    MJ["module.json<br/>choices only"] --> MP["module.py --dna --out-dir"]
    EP["Europe PMC abstracts"] --> MP
    GC["GWAS Catalog file<br/>(data/reference)"] --> MP
    VEP["Ensembl VEP alleles"] --> MP
    DNA["the person's calls<br/>(imputed when present)"] --> MP
    MP --> F1["fer_frame (public)"]
    MP --> F2["fer_outside (public)"]
    MP --> F3["fer_variants (personal)"]
```

`module.json` only chooses: which study gives each age curve and a regular expression that finds its numbers in the
abstract, which variants get a card and the anchor phrase that locates each study sentence, and which limits of a
DNA file are named. `module.py` reads every number and sentence from the abstract at build time; a pattern or anchor
that no longer matches stops the build, so no number is shown without its source.

- `fer_frame`: nine curves in four tracks: the chance of conceiving (Leridon 2004, Dunson 2004), egg reserve
  (Wallace 2010, Du 2016), egg quality (Franasiak 2014, Magnus 2019) and treatment by age (Sunkara 2011, Devesa 2018,
  Hirsch 2024). Each point keeps the abstract's own text ("13–14") and a value to draw (a range's midpoint).
- `fer_variants`: nineteen variants with replicated reproductive findings (FSHB, FSHR, LHCGR, MCM8, AMH, LIN28B, CHEK2,
  PLK4, SMAD3, F5, F2, MTHFR), and since 0.1.46 a `signals` track of three for dopamine, endorphins and oxytocin
  (COMT rs4680, OPRM1 rs1799971, OXTR rs53576), each with its null or small findings as the studies give them. For each: the person's genotype and how it was read (measured, or imputed with its
  confidence), the study sentences, and the GWAS Catalog's genome-wide reproductive associations (best 8 per variant,
  one per trait and allele) with the person's copies of each allele. Older studies report some alleles on the other
  strand (rs314280 T on an A/G site): `forward()` flips them against the alleles Ensembl lists at 0.5% or more in
  Europeans and drops palindromic sites it cannot place. Units are kept only when the catalog names one (years,
  months, mIU/ml); "unit" there means the study's own scale.
- `fer_outside`: what a consumer chip cannot read (FMR1 repeats, chromosomes, rare POI variants, SMN1 copies, rare
  variants in raw data), each with its study's sentence.

The export adds `fer_meta` (the traits' names, words and tracks from `scores.json`) for the score cards.

## Egg reserve and menopause (`menopause.py`, `explorer/fm.*`)

The estimate at the top of the tab: when the person's egg pool runs out, from DNA and four boxes, on the curves the
studies give. `menopause.json` only chooses the studies and where each number sits (a table row in the open full text,
a sentence); `menopause.py` reads them at build time and stops the build when one no longer matches. It runs in the
`fertility` step after the scores, and writes `fer_meno` (public: the parts, each with its study's sentence) and
`fer_meno_person` (the person's menopause and menarche scores). The tab (`fm.js`) computes the estimate in the page,
so it follows the boxes as they change; the answers stay in the viewer's browser.

```mermaid
flowchart LR
    POP["Population: ages at natural menopause<br/>Mishra 2017, 51,450 women, six bands"] --> G["+ menopause score<br/>Gaussian copula, r² of the read leads"]
    G --> M["+ first period<br/>answered, or the chance of 11 or younger from the menarche score"]
    M --> F["+ smoking, BMI, children<br/>relative risk ratios per age band"]
    F --> D["The person's distribution of<br/>age at natural menopause"]
    D --> E["Egg pool by age<br/>Wallace & Kelsey 2010, 1,000 left at menopause"]
    D --> K["Chance of a baby within 1 and 4 years<br/>Habbema 2015 model, Steiner 2016, fitted to Leridon 2004;<br/>sterility ages moved by te Velde 2002;<br/>smoking's monthly ratio, Wesselink 2019"]
    D --> C["Share with menopause by each age"]
```

1. **Population.** Mishra 2017 (InterLACE): the share of women in each band (<40, 40–44, 45–49, 50–51, 52–53, 54+).
   Ages were reported in whole years, so a reported 45–49 is the true ages 45 to 50 and half a year is added to the
   means. A smooth curve through the study's own totals: the share with menopause by each band edge is the study's
   exactly; below 40 two more points from the premature group (its mean 36.5 and SD 2.5: the mean and two SDs
   below), above 54 two from an exponential tail whose mean gives the study's overall mean (49.9); between them a
   monotone cubic on the log-odds, so there are no steps at the band edges.
2. **Menopause score.** A Gaussian copula: each age has a liability L = Φ⁻¹(F(age)); given the score's z,
   L ~ N(r·z, 1 − r²). r² is the share of differences the person's read lead variants explain (the sum of χ²/N over
   them, as for the impact score), not all 52: a test profile reads 33 (6.3%). Check: the same variants' effects in
   years, added up against the average European (Σ β·(copies − 2·frequency)), give about the shift the copula gives
   the median (−0.76 against −0.6 to −0.7 years on the test profile).
3. **Answers.** Each study's relative risk ratios for its own age bands (each band against 50–51), divided by the mix
   of answers among its women, then multiplied by the answer given: an unanswered box leaves the population unchanged.
   Smoking (Zhu 2018, 207,231 women): status and cigarettes a day; duration is not offered, because for current
   smokers the study counts the years up to menopause, so a later menopause means more years by definition. BMI
   (Zhu 2018, 24,196 women, read from the authors' open copy). Age at first period and children (Mishra 2017;
   children as counted over life). The ratios come from models adjusted for the other factors and are combined as if
   independent.
4. **First period from DNA**, when not answered: P(11 or younger) = Φ((Φ⁻¹(14.1%) − r·z)/√(1 − r²)), r² the menarche
   score's R² in its own evaluation (10.1%); the two answers' ratios mixed by that chance.
5. **Egg pool.** Wallace & Kelsey 2010: log10(eggs) = a/4 · [1 + erf((age − b + c/2)/(d√2))] ·
   [1 − erf((age − b − c/2)/(e√2))], a 5.56, b 25.6, c 52.7, d 0.074, e 24.5 (the paper's equation image prints
   "+ b"; only "age − b" reproduces its checks: about 300,000 at the peak, 11.5% left at 30 against its 12%, 2.2% at
   40 against 3%, 1,000 at 49.5 against 49.6). Under the paper's hypothesis (one SD in the peak population is one SD in
   age at menopause) a woman's curve has the height a = 3 / shape(age at menopause), drawn for the median and the 10th
   and 90th percentiles.

The numbers (median, 10th and 90th percentiles, before 45, before 40) come from the estimate itself; the lines are
drawn smoothed (a Gaussian of 0.9 years) so the bands' edges don't show as steps. Checked against an independent
Python calculation for the test profile with all four boxes answered: the same to the decimal at every step.

6. **The chance of a baby.** The monthly model Habbema 2015 uses (Leridon's), read from its full text: a couple's
   monthly chance of conceiving, 23% on average before 30, falling with age by Steiner & Jukic 2016's fecundability
   ratios (34–35 0.86, 36–37 0.81, 38–39 0.70, 40–41 0.47, 42–44 0.39 against 30–31); a conception ends in a live birth
   unless lost (12% at 20 to about 35% at 45); none once permanently sterile (1% at 25 to 55% at 45, on the log-odds
   between). Couples differ: their monthly chances follow a Beta distribution with that mean, whose concentration is
   the one number fitted at build time to Leridon 2004's chances of a live birth within one and four years from 30, 35
   and 40 (75, 66, 44 and 91, 84, 64%). The fit (kappa about 4.4) matches all six within 2 points; worse than 3 stops
   the build. P(live birth within n months from age a) = mean over couples of Σₖ (1 − sterile(a + k/12)) ·
   ∏ⱼ₍<ₖ₎ (1 − hⱼ) · hₖ, with hₖ = p · decline(age) · (1 − loss(age)). A woman's own sterility ages follow her
   menopause estimate: te Velde 2002 found the end of fertility as variable as menopause and about ten years earlier,
   read as keeping the same rank, so her share sterile at age t is her chance of menopause by the age at which the
   same share of the menopause study's women had reached it. `menopause.py chance()` and `fm.js` compute the same
   model (a 2,000-point grid over couples).
7. **Smoking** uses one row of Zhu 2018's table, never two (each measure was its own model against never smokers):
   smoking now by cigarettes a day; used to smoke by the years between quitting and the estimated menopause (1–5,
   6–10, 11–15; more than 15 as never smoking, as the study found for more than 10), or by cigarettes a day without
   an age at quitting.
8. **Smoking and conceiving.** Smoking also lowers the monthly chance itself, apart from bringing the end of fertility
   earlier: Wesselink 2019 (PRESTO, 5,473 women trying for a child) gives fecundability ratios against never smokers,
   read from its abstract: current regular smokers 0.90, former 0.89, 10 or more a day for 10 years or more 0.77
   (occasional 0.88, read but not offered). A proportional probabilities ratio, so it multiplies every couple's
   monthly chance, in every month of trying. The 0.77 row is used when "Cigarettes a day" and "Years smoked" both
   reach it; "Years smoked" is used only here (in Zhu 2018 duration is counted up to menopause, so it can't be used
   for the menopause estimate). The ratios are against never smokers while the model's women include smokers, so the
   change is slightly overstated; smoking's effect on pregnancy loss is not included. The full tables (by intensity
   and duration separately) are behind a bot check at PubMed Central and not open at Europe PMC, so only the abstract's
   rows are used.

The card reads top to bottom: the estimate (age at menopause, the likely range, the comparison, the chance before 45
and 40); when menopause is likely to come (the curve of ages, 38 to 62, both medians labelled, 8 in 10 of the
estimate shaded); "Why": what each step moved the median, in years, and the chance of menopause before 45 and
before 40 (where smoking, an early first period and the genes act most: smoking 20 a day moves the median about 1.4
years but nearly doubles the chance before 40), and the genes behind the menopause score with
the person's copies and what each adds against the average European (β · (copies − 2·frequency), from
`fer_meno_person`); the egg reserve (20 to 55); and the chance of a baby within one and within four years by the age
trying starts (30 to 45, 35 to 45 marked, with a table), with what moved it at 38: the menopause estimate, then
smoking's monthly ratio. Each chart has a line that follows the pointer, can be dragged
and moves with the arrow keys, with its value at the line; the difference from women in the studies is shaded.

Next: the Swedish strings, the archetypes, and carrier status.

## Period pain and the cycle (`cycle.py`, `explorer/fc.*`)

```mermaid
flowchart LR
    POP["Ju 2015: severe period pain<br/>24.5% of 9,688 women aged 22–27"] --> NGF["+ variant near NGF<br/>Jones 2016, per copy 0.1 of a 0–3 scale"]
    NGF --> EN["+ endometriosis<br/>answered, or the chance of it from its score"]
    EN --> MN["+ first period<br/>answered, or the chance of 11 or younger from its score"]
    MN --> ANS["+ smoking, children, the pill, BMI<br/>Ju 2015's shares; BMI adjusted odds ratios"]
    ANS --> EST["The person's chance of<br/>severe period pain in a year"]
```

`cycle.json` only chooses where each number sits; `cycle.py` reads them at build time into `fer_cycle` (public) and
`fer_cycle_person`:

1. **Population.** Ju 2015 (Australian Longitudinal Study on Women's Health, 1973–78 cohort, aged 22–27 in 2000):
   24.5% answered "sometimes" or "often" to severe period pain in the last 12 months. Table 1 gives the share of
   women in each group and the share with pain in it: age, smoking (never, ex, under 10, 10–19, 20 or more a day),
   children, age at first period, the pill, endometriosis, BMI; Table 3 the odds ratios for BMI adjusted for the
   others.
2. **Each answer**: the share with pain in the woman's group as odds against the study's whole mix (so an empty box
   changes nothing), multiplied in as if independent. BMI: the adjusted ratios turned into shares that keep the
   study's mix (the normal-weight share solved so the weighted mix is the study's). Age only inside 22–27; outside,
   Ju 2014's sentence on what eases pain with age is shown instead of a number.
3. **The variant near NGF.** Jones 2016 (11,891 European women, pain rated none 1,785, little 3,478, moderate 4,208,
   extreme 2,420): 0.1 points per copy. The scale's SD from those counts (0.97) puts it at 0.10 SD per copy; the
   person's copies against twice the allele's frequency shift the liability, share = Φ((Φ⁻¹(p) + shift)/√(1 − r²)),
   r² the variant's χ²/N (0.48%).
4. **Endometriosis**, when not answered: the chance of it by the study's ages from the score,
   Φ((Φ⁻¹(3.1%) + r·z)/√(1 − r²)) with r² the score's own share (0.87%); the shares with pain of women with (61.3%) and
   without (24.0%) it, mixed by that chance, against the same mix at 3.1%.
5. **First period**, when not answered: the chance it came at 11 or younger from the first period score (as on the
   menopause card), mixing the study's groups the same way.

The card: the estimate with 100 dots for the study's women and for the person; "Why", in percentage points, the DNA's
steps and the answers' apart; "What the study found", each factor's shares with the person's group marked; the DNA
(the NGF variant with the study's sentences, the endometriosis and first period scores and what they move); the rest
of the cycle's scores (cycle length, heavy periods, first period, fibroids, PCOS); sources and formulas.

## The overview and the shared answers (`explorer/fo.js`, `fb.js`)

The tab opens with "at a glance": tiles for the estimates, each computed by its card's own functions
(`fcEstimate`, `fmSummary`: the menopause estimate and the chance of a baby within one and four years starting at the
person's age, or 35 when no age is given), then a tile per condition and cycle trait the DNA alone places. A tile
scrolls to its card. Under it, "About" the person: the shared boxes (age, BMI, smoking with cigarettes a day, years
smoked and age at quitting, first period and children as numbers, the pill, endometriosis), kept in the browser
(`fm.answers.<person>`, answers from 0.1.19 migrated). A change redraws the overview, period pain and menopause cards,
not the boxes, so typing isn't interrupted; each card maps the numbers to its studies' categories (`fmMap`, `fcMap`).

## The fertility report (`report/`)

A PDF for one female profile, titled "Reproductive report" (a cover with the cycle ring and three unlabelled torsos, lean to heavier, cropped from public-domain paintings): the cycle and age, the genetics, the person's scores and archetypes (the archetype map with the average woman and the nearest archetype; "What
stands out" with a scale and a "What it means" passage per result, worded as a propensity), outside factors as chapter 4 (body weight, diet, supplements, alcohol and caffeine, stress,
sleep and night work, exercise, smoking and vaping, toxins, the partner, the factors together and the genetic test of
cause, with the person's own body-mass-index, omega-3 and chronotype scores and her MTHFR C677T and HFE C282Y copies in
"In your DNA" boxes), getting older with the egg reserve, the chance of a baby, the latest starting ages and
IVF as chapter 5 (built on chapters 3 and 4), sex life and hormonal health as chapter 6 (with body shape, skin, hair and height, and the person's propensities for
them on one scale), endometriosis as chapter 7, a one-line-per-chapter summary, a technical appendix and the references. Built by
`python -m cluster_analysis.fertility.report <profile> [--age N] [--no-strict]`; "Add a person" runs it for female
profiles after the explorer (`pipeline.py`, not fatal; its analysis runs the `fertility` step first, which writes the
`fer_*` files the report reads), and the Fertility tab's report card builds it for a profile
already loaded (below). `report.refuse()` turns away male profiles and any profile
marked `"minor": true` in `profiles.json`. It reads the module's outputs, the nutrition package's `nut_findings.json` and `nut_nutrients.json` (the nutrient
scores beside the Estimations matrix's vitamins and minerals ladder) and the explorer's exported `theme_genes.json`,
so it runs after them. It writes into the profile's `reports/` folder (git-ignored with the rest of `data/output`;
`.gitignore` also ignores the report file names anywhere). The whole process, from the research notes to the checked
PDF, and how to change the report: `cluster_analysis/fertility/report/report_fertility.md`.

| File | What it holds |
|---|---|
| `report.py` | the document: chapters, the person's parts, the number check's hooks; chapter 2 opens with `cycle_glance`, each step's direction from the step readings |
| `endometriosis.py` | chapter 7 (`fertility_chapter`) and the same text as a report of its own |
| `book.py` | typesetting: fonts (Segoe UI, else reportlab's Vera on Linux), styles, Markdown blocks, figures, contents |
| `charts.py` | the drawn charts, and the study values of the fixed ones, each label naming its study |
| `estimates.py` | the menopause, egg-pool and chance-of-a-baby estimates, as in `menopause.py`; `Plan`: the latest starting ages under a set of answers, and `Plan.family`: the chance of one, two or three children by starting age (chapter 5) |
| `text/*.md` | the written text, with `{{chart:...}}` places for the charts |
| `citations.json` | which PMID each "(Author Year)" means; the `endometriosis` map applies while chapter 7 is written |
| `pubmed.py` | PubMed records (efetch) through the lookup cache, namespace `pubmed_record` |
| `verify.py`, `derived.json` | the number check and the numbers it accepts without finding them |
| `report_fertility.md` | the process, end to end: sources, build steps, the check, outputs, how to change it |

### The number check

The baseline of the report is that every number about the research is in the study it cites. `verify.check` splits
the text that went into the PDF into units (a paragraph, a list item, a table row; a figure with its caption and the
labels drawn in it), finds the studies a unit cites (bracketed or bare "Author Year", `PMID n`, the numbered markers),
and looks for each number in their titles and abstracts. Matching allows rounding to the printed precision, ×100 and
÷100 (0.51 and 51%), number words, "million" and the thousands separators PubMed and the report use.

Not data: axis ticks (four or more rising labels, an evenly spaced run, a log run), years and author-years, chapter
references, "in 100" and "of 100", variant and gene names, licence versions, scientific notation and formula constants.

Values computed from the person are written through `you()` (`\x03…\x04`, stripped before typesetting) and
counted, not looked up: percentiles, copies, estimates, the model's chances, gene descriptions from UniProt or NCBI
Gene, GTEx evidence, the axes of charts drawn on the person's own range.

`derived.json` lists, per PMID, the numbers the report works out from a study's figures, each with its reason, and
under `prose` the numbers the written text may give without a source (definitions, the day count). Written text is
marked by `render()` (`verify.PROSE`): a number in it with no citation fails the check.

A build fails while any number is unaccounted for (`--no-strict` writes the PDF anyway). The details go to
`reports/fertility_report_check.json` in the profile's folder (`endometriosis_report_check.json` for the chapter on its own):
the counts, the problems, and the units with numbers and no citation, which are generated text about the person.

The check is the baseline a language model would build on: anything a model adds to the report later has to pass it.

## The tab (`explorer/fe.*`)

The Fertility tab, after Biomarkers, is drawn from scratch by `fe.js` and reuses the Biomarkers score card (`bmCard`).
A male profile gets a line saying the tab is for female profiles.

1. The hero: what the tab shows for this person. Under it, for women's profiles when the page is served by
   `explorer serve`, the report card (0.1.23): "Write the report" builds the PDF in the background through the
   local server (`/api/fertility/report`, `server.py` `FertilityReport`, one at a time), "Open the report" opens it
   from `reports/`, and the card says when it was written and what the number check found, or why a build stopped.
2. At a glance, then the shared answers (above).
3. Period pain and the cycle (above).
4. Egg reserve and menopause (above).
5. The age frame: one bar chart per curve, a column per track, each with the study's sentence and link.
6. Scores by track: the nine scores as "Top N% · direction" on the shared scale, with what each score explains or,
   for lead-variant scores, the study it comes from, and the GWAS impact (chip, and "How much this score says").
7. Single variants by what they bear on: genotype, how it was read, the association table, the study sentences.
8. What a DNA file of this kind cannot read.
9. The cycle, gene by gene (0.1.21): the female fertility theme's 28-day cycle and its in-depth view
   (`docs/architecture/themes.md`, "Female fertility in depth"), drawn here for female profiles. A phase opens how it
   works; a gene opens what the person's variants change in the section it works in.
