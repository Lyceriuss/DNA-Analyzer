# The fertility report: the whole process

How a personal fertility report is made, from a DNA file to a checked PDF, and how to change it without breaking the
rule that every number about the research comes from a source. This file is tracked; what the report writes is not
(see "Outputs" below).

```
DNA file ─► profile analysis ─► module datasets ─► explorer export ─► report build ─► checks ─► PDF
            (profiles.py)        (fer_*, fd_*,       (theme_genes)     (report.py)      language
                                  endometriosis)                                        numbers
```

## 1. Where the content comes from

The report has two kinds of content, and they are made differently.

**The general text** (what the cycle is, how age acts, what the archetypes are, how IVF works) was written from the
research notes in `research/fertility/` (kept locally, git-ignored). Those notes were built from PubMed searches whose
queries and saved records sit beside them. The parts used in the report were moved here:

| File | What it holds |
|---|---|
| `text/cycle_and_age.md` | the cycle, age and the egg pool, outside factors, archetypes, IVF |
| `text/genetics.md` | the genetics: genes of each step, the scores, what a consumer file cannot read |
| `text/cycle_story.md`, `text/cycle_steps.json` | chapter 1, the cycle from day 1, and the steps the gene charts follow |
| `text/outside.md` | chapter 4 in depth: diet, stress, exercise, sleep, caffeine, cannabis, smoking, chemicals, metals, pesticides, air and noise |
| `text/sex.md` | chapter 6: the hormones and signals of desire, body shape and the waist-to-hip ratio |
| `text/extra.md` | what the notes did not cover: twinning, timing of reproduction, pregnancy risks by age, sex life and hormonal health, becoming a mother |
| `text/readability.json` | how well a consumer chip reads each variant the report names (public, per rsid) |
| `images/`, `images/credits.json` | openly licensed images and where each is from |

Every statement with a number cites its study as "(Author Year)". `citations.json` says which PMID each name and year
means (the `general` map, and an `endometriosis` map used while chapter 7 is written). This is a choice of paper,
never a fact: the fact is read from the paper's record.

**The person's part** is computed from the profile's datasets, never written by hand:

| Dataset (in the profile's folder) | Made by | Used for |
|---|---|---|
| `fer_tests`, `fer_variants` | `nutrition.py --config fertility/scores.json` | the nine DNA scores, single variants |
| `fer_meno*`, `fer_cycle*`, `fer_frame`, `fer_outside` | `fertility/module.py` | menopause, cycle, age frame, outside factors |
| `fd_genes`, `fd_phases`, `fd_impact` | the explorer export (theme calls) | the genes through the cycle |
| `endometriosis.json` | `fertility/endometriosis.py` (GWAS Catalog lead variants) | chapter 7, a daughter's range |

The estimates (menopause, egg pool, chance of a baby) are the Fertility tab's own (`estimates.py`), so the PDF and the
tab agree.

## 2. Building it

```bash
python -m cluster_analysis.profiles run --person XX_1 --steps fertility   # the module's datasets
python -m cluster_analysis.explorer export                                # fd_* (theme calls)
python -m cluster_analysis.fertility.report XX_1 [XX_NA12892 ...] [--age 34] [--no-strict]
python -m cluster_analysis.fertility.report.endometriosis XX_1            # chapter 7 as a report of its own
```

"Add a person" (`cluster_analysis/pipeline.py`) runs the report for each new female profile after the explorer
export. A failure there is logged and does not stop the person being added.

For a profile already loaded, the Fertility tab has a report card (served by `explorer serve` only): "Write the
report" asks the local server (`POST /api/fertility/report`, `explorer/server.py` `FertilityReport`) to run the same
command in the background, one report at a time; the card shows its progress, the numbers the check did not find
if it stops, and "Open the report" (`GET /api/fertility/report.pdf`) when the PDF is there.

`report.refuse()` turns away a profile that is not female or that is marked `"minor": true` in `profiles.json`.

What `build()` does, in order:

1. **Person.** Loads the datasets above for the profile (`Person`), and adds the studies the module names to the
   citation map.
2. **Chapters.** The cover, titled "Reproductive report" (`TITLE`): a colour field drawn on the page
   (`cover_field`, `Doc.cover_page`) with the title and the cycle as a ring at the measured mean phase lengths; below it three bodies, lean to heavier, unlabelled torsos cropped from public-domain
   paintings (`images/body_*.jpg`, credited) so a reader can see which is closest to her, with what the studies tie to
   each (`body_types`, `BODIES`; a figure, so its caption goes through the number check). Then: 1 the cycle, 2 genes through the cycle (opening with the cycle at a glance: which
   way the person's genes push each step, from changes in the step's own tissue or a studied form), 3 scores, archetypes and markers, 4 outside factors:
   diet, stress, lifestyle and toxins (`ch8`, from `text/outside.md` and the cycle notes: the background chapter 5
   applies), 5 getting older, the chance
   of a baby, and IVF (`ch5`: what it builds on from chapters 3, 4 and 6 (`built_on`), the menopause estimate with the
   outside factors, the egg reserve and why a lower one lowers the chance (`reserve_part`), then `chance_part` with
   the starting ages, `factors_part`, `pregnancy_part`, `ivf_part`), 6 sex life and hormonal health (`ch_sex`, from `text/sex.md`:
   oestrogen, progesterone, testosterone, oxytocin, prolactin, kisspeptin, the waist-to-hip ratio, mating behaviour),
   7 endometriosis (`endometriosis.fertility_chapter`); the one-line-per-chapter summary (`report_lines`); the appendices (what a DNA
   file cannot read, the technical appendix with endometriosis's notes) and the references.
   - Written text goes through `render()` (Markdown, `{{chart:...}}` places), which marks it as prose for the check.
   - Charts are drawn by `charts.py` (fixed study values, each label naming its study) and `report.py` (the person's
     own charts).
   - Citations become numbered markers (`cite()`); PubMed records come through the lookup cache (`pubmed.py`,
     namespace `pubmed_record`, public, packed in the knowledge bundle).
3. **Language check.** `check_language()` runs every sentence through `cluster_analysis/agent/language.py`: no
   clinical advice, no instructions, no disclaimers. Any hit stops the build.
4. **Number check.** `numbers_check()` (below). Any number not found stops the build unless `--no-strict`.
5. **PDF.** `book.py` typesets it (Segoe UI, else Vera on Linux), with contents and figure numbers.

## 3. The number check: the baseline

The goal: the same report for any profile, with that profile's answers, where at least 95% of the content is fixed and
every number about the research is traceable. `verify.py` makes that a build rule, not a hope.

- **Units.** The text that went into the PDF is split into units: a paragraph, a list item, a table row, a figure with
  its caption and the labels drawn in it.
- **Studies.** For each unit, the studies it cites: bracketed or bare "Author Year", `PMID n`, numbered markers.
- **Lookup.** Each number in the unit must be in the title or abstract of one of those studies. Matching allows the
  printed rounding, ×100 and ÷100 (0.51 and 51%), number words ("one in five"), "million" and thousands separators.
- **Not data.** Axis ticks, years and author-years, chapter references, "in 100" and "of 100", variant and gene
  names, licence versions, scientific notation and formula constants are skipped.
- **The person's values.** Anything computed from the profile is written through `you()` and counted, not looked up:
  percentiles, copies, estimates, the chart axes drawn on the person's range, gene descriptions from UniProt or NCBI.
  A personal value must always be marked: an unmarked one can match an abstract by chance on one profile and fail on
  the next.
- **Worked-out numbers.** `derived.json` lists, per PMID, numbers the report derives from a study's figures (an age
  band printed as 20–24, a difference of two means), each with its reason. Under `prose` are the few definitions the
  written text may give without a source ("1 is no change").
- **Uncited prose.** In the written text (`text/*.md`), a number with no citation fails the check unless `prose`
  allows it. Generated text about the person (gene lists, tissue counts) is reported as uncited, not failed.

The result goes to `reports/fertility_report_check.json`: the counts, every problem with its unit and studies, and
the uncited units.

## 4. Outputs

Everything the report writes holds the person's results, so it goes into the profile's own folder under `data/output`,
which git ignores:

```
data/output/cluster_analysis_GRCh38/profiles/<id>/reports/
    fertility_report.pdf               the report
    fertility_report_check.json        the number check
    endometriosis_report.pdf           chapter 7 on its own (when built)
    endometriosis_report_check.json
```

`.gitignore` also ignores these file names anywhere, in case a build is pointed elsewhere (`build(out=...)`). Never
copy a report or its check file into the repo: both are derived from a person's DNA.

## 5. The starting ages and the answers to come

Chapter 5 gives the latest starting age for a 90%, 75% and 50% chance of a live birth within four years, without IVF.
The model is `estimates.Plan`: the Habbema 2015 conception model fitted to Leridon 2004 (one monthly chance that
varies between couples and falls with age, miscarriage rising with age, sterility moved by the menopause estimate),
given a woman's DNA and a set of answers:

| Answer | What it changes | Source |
|---|---|---|
| `smoking` (menopause.py's categories) | monthly chance; menopause | Wesselink 2019 (from the module); Zhu 2018 |
| `smoking_heavy`: true, with a current category | monthly chance 0.77 (10 or more a day for 10 or more years) in place of 0.90 | Wesselink 2019 |
| `bmi`: `over`, `obese` | monthly chance; miscarriage; menopause | Boxem 2024; Zhu 2018 |
| `parity` | menopause | Mishra 2017 |
| `alcohol`: `14plus` | monthly chance | Mikkelsen 2016 |
| `endometriosis`: true | monthly chance (set from Prescott 2016's 1.77-fold infertility at 30); miscarriage; menopause before 45 | Prescott 2016; Zullo 2017; Thombre Kulkarni 2022 |

The effects are in `report.py` `PLAN_EFFECTS`, printed in the chapter beside their studies so the number check
holds them to the abstracts. The report has no answers, so it shows one factor at a time on top of the DNA. When the
app asks the questions, it passes the answers to `Plan` and every factor is combined with the genes in one estimate.

## 6. Changing the report

| To change | Edit | Then |
|---|---|---|
| general text | `text/*.md` | cite each number as "(Author Year)"; add the name to `citations.json` if new |
| a fixed chart | `charts.py` | each label names its study, so its values are checked |
| a personal part | `report.py`, `endometriosis.py` | wrap every computed value in `you()` |
| a number derived from a study | `derived.json` | give the PMID, the number and why |
| the typesetting | `book.py` | look at the rendered pages |

Then build at least two female profiles strictly (the public 1000 Genomes samples XX_NA12892 and XX_NA12878 are good
second and third cases) and read the pages you changed. A fix that passes on one profile only usually means a personal
value was not marked.

When the check fails, it prints the number, the PMIDs it looked in and the unit. Read the abstract: either the text
is wrong (fix the text), the citation names the wrong paper (fix `citations.json`), the number is the person's (mark
it), or it is worked out from the study (add it to `derived.json` with the reason).

## 7. A language model on top

The verified baseline is the report. A model may later add to it (a summary that weaves the person's results, plainer
wording of a section), under two conditions:

- **Restricted mode.** What the model sees follows Ask's rules (`cluster_analysis/agent/settings.py`,
  `docs/architecture/agent.md`): public facts only by default; the person's interpreted results only when the user
  turns Restricted mode off, and never the DNA file.
- **The same checks.** Whatever the model writes goes through `check_language()` and `verify.check` like the rest, so
  a number it cannot source fails the build.

## See also

- `docs/architecture/fertility.md`, "The fertility report": the file table and the check in brief.
- `docs/CHANGELOG.md`, 0.1.22: when the report moved into the module and what the check found.
