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
| Testosterone in women | PGS003507 (Ding 2023, 979,739 variants) | 6.0% |

Female infertility and AMH have neither a Catalog score nor a GWAS study with signed leads, and are left out.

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
- `fer_variants`: sixteen variants with replicated reproductive findings (FSHB, FSHR, LHCGR, MCM8, AMH, LIN28B, CHEK2,
  PLK4, SMAD3, F5, F2, MTHFR). For each: the person's genotype and how it was read (measured, or imputed with its
  confidence), the study sentences, and the GWAS Catalog's genome-wide reproductive associations (best 8 per variant,
  one per trait and allele) with the person's copies of each allele. Older studies report some alleles on the other
  strand (rs314280 T on an A/G site): `forward()` flips them against the alleles Ensembl lists at 0.5% or more in
  Europeans and drops palindromic sites it cannot place. Units are kept only when the catalog names one (years,
  months, mIU/ml); "unit" there means the study's own scale.
- `fer_outside`: what a consumer chip cannot read (FMR1 repeats, chromosomes, rare POI variants, SMN1 copies, rare
  variants in raw data), each with its study's sentence.

The export adds `fer_meta` (the traits' names, words and tracks from `scores.json`) for the score cards.

## The tab (`explorer/fe.*`)

The Fertility tab, after Biomarkers, is drawn from scratch by `fe.js` and reuses the Biomarkers score card (`bmCard`).
A male profile gets a line saying the tab is for female profiles.

1. The hero: what the tab shows for this person.
2. The age frame: one bar chart per curve, a column per track, each with the study's sentence and link.
3. Scores by track: the seven scores as "Top N% · direction" on the shared scale, with what each score explains or,
   for lead-variant scores, the study it comes from.
4. Single variants by what they bear on: genotype, how it was read, the association table, the study sentences.
5. What a DNA file of this kind cannot read.
