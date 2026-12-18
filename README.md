<img src="cluster_analysis/explorer/runtime/icon.png" width="64" align="left" alt="">

# DNA-Analyzer

<br clear="left">

**Your DNA test read far more deeply: the genome filled in, then read against the research, on your own computer.**

DNA-Analyzer is a free, open-source app ([Apache 2.0](LICENSE)) that reads the raw file from a DNA test on your own
computer. More than 50 million people have one from AncestryDNA, 23andMe or MyHeritage alone ([database sizes, March
2026](https://thednageek.com/database-sizes-march-2026/)). The test reads about 600,000 positions of the genome, and
the company's report uses a small part of them; the rest is a list of letters, `rs1801133  AG`, whose meaning is
public but spread across 30 databases and thousands of papers written for scientists. About a third of the positions
appear in that research.

DNA-Analyzer fills in the rest. A machine-learning model ([Beagle
5.5](https://faculty.washington.edu/browning/beagle/beagle.html), a hidden Markov model) matches the person's DNA
against the full genomes of 3,202 people sequenced by the 1000 Genomes Project, on the current reference genome,
GRCh38. It imputes 63.4 million positions and keeps the 5.65 million of highest confidence (8.9%); of the measured
positions it was tested on, **99.1%** came back right. It then reads every variant against the public sources, never
a language model's memory, and shows the results in plain language, as risk and evidence, each with the study it
comes from. Unlike uploading the file to a website or asking a general chatbot, your DNA never leaves your computer.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/overview-dark.png">
  <img src="docs/media/overview-light.png" width="100%" alt="A DNA test's 596,548 measured positions, 63.4 million imputed against the 1000 Genomes panel on GRCh38, 5.65 million of them kept as the calls of highest confidence, and a filled-in genome of 6.25 million calls, all on your computer">
</picture>

Her research-linked variants then rise from 197,098 to **1,189,003, six times as many**, and 83% of them exist only
because of imputation:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/research-dark.png">
  <img src="docs/media/research-light.png" width="100%" alt="Four donut charts of the mother's variants found in the research, from the test alone and with imputation: any source 197,098 to 1,189,003; GWAS Catalog 30,992 to 237,833; ClinVar 26,396 to 80,913; polygenic scores 155,178 to 919,255. Below, the logos of the 30 sources and tools the app reads">
</picture>

Each of those is read against its source, and the findings are shown in plain language, with the study they come from.
Your DNA file never leaves your computer: there is no account, no upload and no server of ours.

## Why this?

**These companies already have your DNA, so why wouldn't you?**

Most countries are 10+ years from implementing gene-based therapy and diagnostics. Why wait, when you can have access
to the wealth of information they will draw from themselves?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/questions-dark.png">
  <img src="docs/media/questions-light.png" width="100%" alt="What would you ask your DNA? Six questions, each with the genes and research behind it: which pharmaceutical sensitivities you have (CYP2C19, CYP2D6, SLCO1B1), which exercise you respond the best to (ACTN3, ACE), which diet would benefit you the most (FADS1, FADS2, MTHFR), which psychological profile you lean towards (chronotype, sleep, mood), which cancer sensitivities you might carry (BRCA1, MSH6, polygenic scores), and how your reproductive system is constructed (menopause, cycle, endometriosis, PCOS)">
</picture>

One thing becomes obvious as you learn more about your DNA: how much more of us is nature than we tend to think. Most
people recognise themselves in it, understand why some things have always been the way they are, and learn to accept
and make use of what makes them different.

<br>

<table>
<tr><td>

**A tour of the app: the Introduction tab**

The first thing the app shows, stepped through in about 30 seconds: how a DNA test becomes a genome, how each variant
is read against the research, what the results cover, a gene's pathway, a health cluster, and Ask. The
[Ask section](#ask) shows a question answered in full.

<img src="docs/media/intro.webp" width="100%" alt="The Introduction tab, stepping through how a DNA test becomes a genome">

<sub>Every clip on this page is the real app, recorded on the <a href="#try-it-on-a-public-family">sample family</a>:
three people from the 1000 Genomes Project whose genomes are public for research.</sub>

</td></tr>
</table>

<br>

---

## Contents

- [Install it and add your DNA](#install-it-and-add-your-dna)
  - [From a chip to a genome](#from-a-chip-to-a-genome)
- [What it does](#what-it-does)
  - [How a result reads](#how-a-result-reads)
- [The explorer, tab by tab](#the-explorer-tab-by-tab)
  - [Introduction](#introduction) · [Clusters](#clusters) · [Medicines](#medicines) · [Gene pathway](#gene-pathway) ·
    [Biomarkers](#biomarkers) · [Fertility](#fertility) · [Inheritance](#inheritance) · [Ask](#ask) ·
    [One page per person](#one-page-per-person)
- [Checked, not claimed](#checked-not-claimed)
- [Privacy](#privacy)
- [Try it on a public family](#try-it-on-a-public-family)
- [Updates](#updates)
- [How it is built](#how-it-is-built)
- [For developers](#for-developers)
- [Development](#development)
- [Status and roadmap](#status-and-roadmap)
- [Contributing](#contributing)
- [Licence and data sources](#licence-and-data-sources)
- [Documentation](#documentation)

---

## Install it and add your DNA

### Get the installer

The app installs on **Windows** with one installer, `DNA-Analyzer-<version>-setup.exe`. It will be published on the
[Releases](https://github.com/Lyceriuss/DNA-Analyzer/releases) page with the first public release; until then there
is no download.

| You need | |
|---|---|
| A computer | 64-bit Windows |
| Disk space | about 9 GB: the 1.9 GB installer, and about 7 GB once the first start has unpacked the research data |
| For imputation (optional) | 8 GB of memory or more, and 14.3 GB more disk for the imputation data (a 5.1 GB download) |
| An internet connection | for the research lookups and updates; your DNA file is never sent |

### Install it

1. **Run the installer.** Windows may warn that the publisher is unknown, because the installer isn't code-signed.
   Choose **More info**, then **Run anyway**.
2. **Click through the steps.** The app installs for your user only, so it doesn't ask for an administrator password.
   It brings everything it needs with it and adds a desktop icon and a Start-menu entry.
3. **Open DNA-Analyzer.** It opens in its own window. The first start unpacks the research data, once. Closing the
   window stops the app.

To add people with imputation, download the imputation data from **App → Updates** in the app. It comes in five
parts, and a stopped download resumes where it was.

### Get your raw DNA file

<ins>**You must request this file from your provider, and they tend to make it difficult.**</ins>

The raw file is the full list of positions your test read, not the report. **AncestryDNA**, **23andMe** and
**MyHeritage** each let you download it from your account's DNA settings, as a `.txt`, `.csv` or `.zip` file. Keep it
as it is: the app reads each of these formats.

Inside, it is one line per position: the variant's name (its rsID), the chromosome, the position on it and the two
letters you carry there, one from each parent. A MyHeritage file, for example, begins like this (a made-up example; the
letters differ from person to person):

```csv
# MyHeritage DNA raw data.
RSID,CHROMOSOME,POSITION,RESULT
"rs1801133","1","11856378","AG"
"rs4988235","2","136608646","AA"
"rs429358","19","45411941","TT"
"rs7412","19","45412079","CC"
"rs6025","1","169519049","--"
```

A file holds about 600,000 such lines. `--` means the test couldn't read that position. AncestryDNA and 23andMe use
tabs instead of commas, and AncestryDNA puts the two letters in separate columns.

### Add a person

Click **+ Add a person** and choose the file. The app reads it, shows what it found (the company's format, the number
of positions, the sex read from the DNA) and asks for a name. Use a name or a code, not your full name: it only
appears in the app's profile switcher. Then pick how to add the person:

- **Measured variants:** only what the test read. Ready the soonest, on any computer.
- **With imputation:** fills in the positions between them from 3,202 reference genomes, for fuller results. Needs
  the imputation data and 8 GB of memory or more.

The window shows how long it will take on your own computer, estimated before it starts. You can close the window and
keep using the app; the progress stays in the header, and a stopped run resumes where it was. When it is done, the
person appears in the profile switcher, with every tab filled in.

No raw file at hand? **App → The sample family** adds three people whose genomes are public for research, to try the
app on ([more about them](#try-it-on-a-public-family)).

### From a chip to a genome

<p align="center">
  <img src="docs/media/add.webp" width="100%" alt="Adding a person: the file is checked, imputed chromosome by chromosome, analysed and loaded">
</p>
<p align="center"><sub>Adding the daughter of the sample family, start to finish: a time-lapse of a run of about an
hour and a half on an ordinary desktop computer.</sub></p>

You add a person by dropping their raw file into **Add a person**. What happens next:

1. **Reading the file.** All three companies' formats (CSV, `.txt`, `.zip`, gzipped or not) are read into one shape.
   The sex is read from the X chromosome. A file whose positions don't match the expected genome build is stopped,
   not guessed at.
2. **Lifting.** Positions move from the older genome build (GRCh37) to the current one (GRCh38) with UCSC's chain
   file; about 270 of 585,000 calls don't map and are dropped.
3. **Imputation: filling in the gaps.** DNA is inherited in long stretches, and distant relatives share them without
   knowing it. [Beagle 5.5](https://faculty.washington.edu/browning/beagle/beagle.html) lines each stretch of your
   measured positions up with the full genomes of the 3,202 people the 1000 Genomes Project sequenced at high
   coverage, finds the ones who share it, and reads the positions in between from them. The X chromosome is imputed
   in three parts, because men have one copy between the pseudo-autosomal regions and two within them.
4. **A test on itself first.** Before trusting it, the app hides positions your chip *did* measure, imputes them
   back, and scores the result against what was measured. That gives the accuracy of **your own** imputation, per
   frequency band and probability band, not a figure taken on trust from a paper.
5. **Confidence tiers.** Each imputed call gets a tier from that measured accuracy:

| Tier | Meaning | Used for |
|---|---|---|
| measured | read by the DNA test itself | everything |
| high | 98% or more right in your own check | everything, marked "imputed" |
| medium | 90% or more right | theme findings, not single-variant conclusions |
| low | under 90% | counted, not used |
| untested | fewer than 100 checked calls in its band | counted, not used |
| not excluded | "doesn't carry it" for a rare variant imputation often misses | shown as "not detected, not excluded" |

6. **Analysis.** Nine steps read the genome against the research: health themes, gene calls, medicines, nutrition, lab
   tests, fitness, cancer risk, fertility and inheritance. Then the person appears in the profile switcher.

For the sample family's mother, as an example (imputed with her family left out of the panel, as a stranger would
be):

| | Positions |
|---|---|
| Measured by her chip-like file | 596,548 |
| Imputed by Beagle: every position of the GRCh38 panel | 63,399,629 |
| Kept, high tier (98% or more right in her own check) | 5,434,481 |
| Kept, medium tier (90% or more right) | 217,632 |
| Not used: low or untested | 141,975 |
| Not counted: "doesn't carry a rare variant", which imputation can't confirm | 56,377,701 |
| **Her genome in the app: measured plus kept** | **6,248,661** |

Of the measured positions hidden and imputed back, **99.1%** came back right. The results read **3,936** genes
against the research.

**What imputation is not.** It is not sequencing. It estimates the positions a chip skipped from the people who share
your stretches of DNA. It is very good for common variants and weak for rare ones, which is why a rare variant that
imputation didn't find is reported as "not detected, not excluded", never as absent. The tiers say how far each
estimate can be trusted.

When imputation can't run (no reference panel yet, or under 8 GB of memory), a person can be added in
**measured-variants mode**: only what the chip read, ready in minutes, with the scores marked as based on fewer
variants.

---

## What it does

DNA-Analyzer works in three steps, all on your own computer: it **fills in** the genome the test skipped,
**reads** every variant against the public research, and **shows** the results by what the genes do in the body, in
plain language, each with its source.

### How a result reads

Scores are given as the share of people on your side of the scale, with the direction in words:

> **Top 24% · taller**
>
> **Bottom 28% · lower LDL cholesterol**

The figure is the exact percentile against the 1000 Genomes reference, never rounded into fixed bands. Scale ends are
labelled in words (shorter · average · taller), and a key says what each mark means. Explanations start simple and
add detail as they go, in plain language; the formulas sit in a closed technical section at the end. The explorer
speaks in risk and evidence: what a genotype means for a risk, an exposure or a response, and what the studies
found. It does not tell anyone what to do.

---

## The explorer, tab by tab

### Introduction

A guided tour in seven steps, which you can jump between: how a DNA test becomes a genome, what imputation added for
this person, how to read a cluster, the person's own data at a glance, Ask answering a real question, and what EU law
says about genetic data. The clip at the top of this page is this tab.

### Clusters

<p align="center"><img src="docs/media/clusters.webp" width="100%" alt="The cancer theme: the life of a cell, then the risk per cancer and the variants behind it"></p>

Health themes (cancer, female and male fertility, fitness, psychology, nutrition) as networks of genes, grouped by the
mechanism they act through: repair, growth signals, hormones, the supply of building blocks. Each gene is coloured by
the person's own call: more active, typical, less active, or changed with the direction unclear. Each one shows why it
is in the theme (Gene Ontology, Reactome, UniProt, GWAS).

The cancer theme, for instance, places 1,716 genes on the stages a cell lives through (resting, copying its DNA,
dividing, meeting damage, ageing, being cleared) and shows where the person's changed genes gather. Below that, a
polygenic score per cancer from the PGS Catalog, placed among 1000 Genomes Europeans, with every variant that moves it
in the person's favour or against, each with its study.

**How a gene gets its colour.** The app takes the strongest evidence there is for the person's genotype, in this
order, and says which one it used:

1. the gene's allele function from CPIC (for drug genes);
2. a lab measurement of that exact protein change (MaveDB);
3. an effect with a direction curated in UniProt;
4. a change that stops the protein early;
5. an effect curated in UniProt without a direction (shown as *changed*);
6. two prediction tools that agree it is damaging (SIFT and PolyPhen), marked *likely*;
7. a measured effect on how much of the gene is made (GTEx), the same way across its main tissues.

With none of these, the gene has *no known effect*. More or less active describes the gene, not whether that is good:
a less active tumour-suppressor gene is a risk, a less active PCSK9 lowers cholesterol. The theme says which applies.

### Medicines

<p align="center"><img src="docs/media/medicines.webp" width="100%" alt="The drug genes, then a search for simvastatin with its guidelines and studies"></p>

How the person's genes bear on medicines: whether a drug is likely to work as usual, needs a different dose, or carries
a higher risk of side effects.

- **Drug genes.** The person's star alleles and metaboliser types for CYP2C19, CYP2D6, CYP3A5, DPYD, TPMT, UGT1A1,
  SLCO1B1 and others, typed with CPIC's rules. A gene whose defining variant the file can't read is marked **not
  determined**, never guessed as typical.
- **Medicines.** Search any medicine by name, brand (Alvedon, Panodil), ATC code, gene or condition. Each one shows
  the dosing guidelines that apply (CPIC, DPWG) and every study finding for the person's genotype, graded from A+
  (guideline-grade) to C (one study).

| Grade | Means |
|---|---|
| **A+** | a dosing guideline (CPIC, DPWG and others), a drug label that requires testing, or ClinPGx level 1A |
| **A** | ClinPGx level 1B, an expert-panel ClinVar record, or a label that recommends testing |
| **B** | ClinPGx level 2A or 2B, or an informative label |
| **C** | one study, or studies that disagree (ClinPGx level 3) |

Nothing is filtered out: every finding is shown with its grade, the strongest first, with the studies behind it (how
many, their size, the p-value and the odds or risk ratio where reported). Drug labels come from the FDA, EMA, PMDA,
Health Canada and Swissmedic. Each drug gene also shows how common its alleles are in all five 1000 Genomes
ancestries, because several matter far more outside Europe (CYP2C19\*2 and \*3 in East Asia, NUDT15 in East Asia and
Latin America, CYP2D6\*17 in Africa).

What a chip can't settle is said, not guessed: CYP2D6 deletions and duplications, HLA types other than HLA-B\*57:01,
and rare DPYD variants beyond the four CPIC tests.

For the sample family's mother: grade A+ and A evidence covers 92 medicines, and for 29 of them her genes differ from
the typical case.

### Gene pathway

<p align="center"><img src="docs/media/pathway.webp" width="100%" alt="A gene's pathway, step by step, with the person's variant marked"></p>

Every gene makes a protein that does one job in a chain: it takes up a substance, converts it, or moves it on. This
tab follows that chain from start to end (Reactome) and marks where the person's variants change a protein: what
each step takes in and gives out, its cofactors, what switches it on or off (OmniPath), and the tissue where it is
made most (GTEx). It is the place to see *why* a gene matters, not just that it does.

Each step's chemistry comes from Reactome and Rhea, its cofactors and regulation from UniProt, and the chain is
followed beyond the gene's own pathway until it reaches a building block or an exit: excreted, made inert, burned for
energy or recycled. Molecules that sit in hundreds of reactions (water, ATP, NAD) are not used to link steps, or every
chain would join every other. Where a lab has measured each genotype of a protein (MaveDB), the gene's panel shows
that ladder, with the person's genotype on it. The tab covers 207 genes in about 500 pathway roles; the alcohol chain
(ADH1B, then ALDH2) is the introduction's example.

### Biomarkers

<p align="center"><img src="docs/media/biomarkers.webp" width="100%" alt="Trait cards: Top or Bottom N%, the scale, and the genes behind one"></p>

Where the person's genes place them on more than 2,000 traits compared with Europeans: body measures, blood values,
sleep, diseases and more, each from one large study in the GWAS Catalog. Every card reads the same way: the result
("Bottom 15% · less body fat"), what the study measured, the scale with its words at each end, the study and its size,
and **See the genes**: every variant the person carries that pushes the trait up or down.

The lab tests a doctor's report shows (lipids, vitamins, iron, liver and kidney values) come last, with what each one
measures and the steps of uptake and conversion behind it.

**Nutrients.** For each nutrient, the steps by which the body takes it up, carries it and converts it (Reactome), the
person's variants pinned to the step they act on, and a genetic score for its blood level. The step is the answer and
the score is the sum: "SLC23A1 V264M on step 2, the sodium-driven uptake of vitamin C" says where the chain narrows,
while "Bottom 7%" adds every variant up into one place among Europeans. A score is a place, not a size: each variant
moves a level a little, so a low place can mean a modest difference in the blood. Some genes move the test more than
the body (TCN1 lowers total B12 partly by carrying less of it), and the card says so. The intake reference is one line
of context, from the Nordic Nutrition Recommendations 2023.

### Fertility

<p align="center"><img src="docs/media/fertility.webp" width="100%" alt="The fertility estimates changing as an age is entered, then period pain"></p>

For women's profiles. The research on fertility is mostly curves by age: how many eggs are left, how their quality
falls, how the chance of conceiving changes. The Fertility tab puts a person on those curves, with her DNA and, if she
wants, a few answers of her own. Leave a box empty and she is taken as the studies' women were; fill one in and the
estimate moves, each step explained in years or percentage points. The answers stay in her browser.

**At a glance.** Tiles for each estimate and for each condition and cycle trait her DNA places, each opening its card.

**Egg reserve and menopause.** When her egg pool is likely to run out, built in steps, each from a study:

| Step | From |
|---|---|
| Ages at natural menopause among women | Mishra 2017, 51,450 women in six age bands |
| + her menopause score | the lead variants of Ruth 2021, combined by how much of the differences they explain |
| + her first period | her answer, or the chance of 11 or younger from her first-period score |
| + smoking, weight, children | Zhu 2018's risk ratios per age band (207,231 women for smoking) |
| → her egg pool by age | Wallace & Kelsey 2010's model of the ovarian reserve |
| → her chance of a baby within one and within four years, by the age trying starts | the monthly model behind Habbema 2015, fitted to Leridon 2004 (within 2 points of all six of its figures); smoking's monthly effect from Wesselink 2019 |

The card shows the likely age at menopause with its range, the chance before 45 and before 40 (where smoking, an
early first period and the genes act most), the egg reserve from 20 to 55, and the chance of a baby by starting age.
Every chart has a line you can drag, and shading for where she differs from the studies' women.

**Period pain and the cycle.** The chance of severe period pain in a year: 24.5% of 9,688 young women in Ju 2015, moved
by a variant near NGF (Jones 2016), her endometriosis and first-period scores, and her answers on smoking, children,
the pill and weight. Then her cycle length, heavy periods, fibroids and PCOS.

**Her reproductive-trait scores,** each as "Top N% · direction": age at menopause, age at first period, cycle length,
endometriosis, fibroids, PCOS, SHBG and testosterone in women, period pain, heavy periods. Each score is picked by a
fixed rule, not by hand: the PGS Catalog score developed in Europeans that explains the most of the trait in its own
evaluation, or, when none explains at least 0.5%, the lead variants of the strongest GWAS Catalog study (women-only
studies for women-only traits). Each says how much it can say.

**Single variants** with replicated reproductive findings (FSHB, FSHR, LHCGR, MCM8, AMH, LIN28B, CHEK2, F5, F2,
MTHFR and others), each with how it was read and the studies' own sentences. **The age frame:** nine curves in four
tracks (the chance of conceiving, egg reserve, egg quality, treatment by age), each from its study. **The cycle, gene by
gene:** the 28-day cycle with her variants in the phase they act in. And **what a DNA file of this kind cannot read**:
FMR1 repeats, chromosome changes, rare variants behind early menopause, SMN1 copies.

Every number on the tab is read from its study's abstract or open full text when the app is built; a pattern that no
longer matches stops the build, so no number is shown without its source.

**The fertility report.** One click writes a PDF of about 130 pages: the cycle and how age changes it, the genetics
behind reproduction, her scores and the archetype nearest to her, outside factors (weight, diet, alcohol and caffeine,
stress, sleep, exercise, smoking, toxins, the partner), egg reserve and the chance of a baby by age, the latest
starting ages for one, two or three children, sex life and hormonal health, endometriosis, a technical appendix and
the references.

Every number about the research in it must be found in the study it cites, or the report isn't written
([below](#checked-not-claimed)). The process is in
[cluster_analysis/fertility/report/report_fertility.md](cluster_analysis/fertility/report/report_fertility.md), the
module in [docs/architecture/fertility.md](docs/architecture/fertility.md).

### Inheritance

<p align="center"><img src="docs/media/inheritance.webp" width="100%" alt="The sample family's parents: a child's traits, and what each parent passes on"></p>

At every position each parent passes one of their two copies, each with a chance of one half; a father's single X
goes to every daughter and to no son. From two profiles the Inheritance tab works out what a child could inherit:

- **Conditions:** ClinVar pathogenic or likely pathogenic variants (reviewed, not conflicting) that either parent
  carries, with the mode of inheritance from HPO, as the child's chance of being affected or a carrier, per son and
  daughter on the X.
- **Single-gene traits,** with the variant's allele from its ClinVar record.
- **Drug-gene types:** the four equally likely pairs of the parents' star alleles, typed with CPIC's rules.
- **Polygenic traits:** 2,494 GWAS trait models. Each forecast has an 80% field: the range the child's result falls in
  four times out of five. For each trait, the genes are split into those **settled** (both parents carry the same
  letters, so the child gets them for certain) and those left **to chance**.

Each row says how far it can be trusted: the chance both parents' calls are right. An imputed call is rated by how
often calls like it were right in that parent's own imputation check; a measured call on a common variant is above
99% right (chip against sequencing in 49,908 UK Biobank participants); a measured carrier of a very rare variant is
right only 16% of the time in the same study, and the row says so. A call that can't be used gives no odds, only what
still follows from the other parent.

**How much a scale says.** Every trait carries its GWAS impact: the share of the differences between people that the
study's strongest variants explain. Height's says much (35.5%), the median trait's 3.3%, and many conditions' far
less; the chip beside the result shows it, so a striking place on a weak scale reads as what it is. Where the study's own paper
states how much its score explains, that sentence is quoted with a link.

**The X chromosome.** A daughter gets her father's single X for certain and one of her mother's two by chance; a son
gets only his mother's. Traits with variants on the X get a forecast for a daughter and one for a son, and each person
is placed against people of their own sex.

**Tested on a real child.** The sample family's daughter is in the app too, so her parents' forecast can be checked
against her actual genome. The forecast was made from the parents alone and sealed (its SHA-256 written to a ledger)
before she was added. Then:

| Measured on the daughter | Result |
|---|---|
| Polygenic traits compared | 2,457 |
| Her result inside the 80% field | **80.5%** (the field is right if this is about 80%) |
| Her result inside the 98% field | **98.9%** |
| Settled variants (the child had to get them) that she has | **16,694 of 16,694** |
| Single-gene traits whose outcome the forecast allowed | 5 of 5 |

### Ask

<p align="center"><img src="docs/media/ask.webp" width="100%" alt="Ask answering 'What cancers do I have to be watchful for?' for the sample family's daughter"></p>
<p align="center"><sub>A recorded run, replayed: the question, the tools the model called, and the checked answer.</sub></p>

Ask lets you question your genome in your own words, and answers from what the app knows about you and from the
research, never from a model's memory. It is a hub: it connects the AI model you already use, through your Claude Code
login or your own API key, to the app's own tools. The model understands the question and writes the answer; every
fact in it comes from the tools, and the app checks the answer before you see it.

**The full guide, with a recorded question step by step, the tools, the check, privacy and the law:
[docs/ASK.md](docs/ASK.md).**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/ask-dark.png">
  <img src="docs/media/ask-light.png" width="100%" alt="How Ask answers a question. On your computer: your question, the tools that answer from the public research and your results (14 research tools, 10 that read your results, 5 that draw the app's views), the check, and your answer. In your model: understanding the question, asking the tools, writing the answer. A failed check sends the answer back to be rewritten. Restricted mode is on by default">
</picture>

#### What you can ask

Anything the explorer can show, asked the way you would ask a person:

- **Your health themes:** "What cancers do I have to be watchful for?", "Why is my lung cancer score higher?"
- **Medicines:** "Which medicines does my CYP2C19 type matter for?", "What do the guidelines say about statins and
  my SLCO1B1 type?"
- **A gene or a variant:** "Why should I care about MTHFR?", "What does rs1801133 do?"
- **The research:** "What do studies say lowers homocysteine in people with my MTHFR type?" Ask searches Europe PMC,
  reads the papers it finds and reports what they measured, as research findings, not advice.
- **Fertility:** "What do my genes say about my age at menopause?", "Which of my genes act in the menstrual cycle?",
  with the fertility themes, the reproductive trait scales and their studies.
- **Family:** "What would a child of these two profiles inherit?", with the Inheritance tab's forecast.

Follow-up questions continue the conversation, and each answer suggests a few.

#### What an answer holds

- **How the question was understood:** what it was taken to mean, what a genome can and can't say about it, and the
  plan, shown at once while the rest runs.
- **A short summary**, then the key figures, each with its source, and the evidence in more detail.
- **Your own results** for what the question touched, as the explorer's cards ("Top 24% · taller", "CYP2C19 \*1/\*2,
  intermediate metaboliser"), shown on your screen.
- **The explorer's views drawn into the answer:** a cluster, a pathway, a medicine, a nutrient, the papers.
- **Every step it took:** the tools called, in order, with the databases each one read, lit up in the Sources and Tools
  panel as they run.
- **What it cost:** the tokens your provider billed, and the price for an Anthropic key.
- **Save as PDF** for one answer, or **Conversation as PDF** for all of them: made on your computer, with the whole
  chain of tools and sources written out.

#### Anti-hallucination

Ask a general chatbot about your DNA and it answers from memory: it can invent a gene's effect, a figure or a study
that doesn't exist. In Ask the model can only use what the tools return, and every answer is checked before you see
it:

| Check | Sends the answer back when |
|---|---|
| Summary | the short summary at the top is missing |
| Research done | a "what can I do" answer comes before the research was searched |
| Ranks | a "Top N%" is one the question didn't ask about, or written the wrong way round |
| Advice | anything reads as clinical advice |
| Areas read | it skips an area its own plan said it would cover |
| Citations | it cites a source no tool returned in this conversation |
| Figures | a figure is not in the source it cites, or not in the result of yours it names |
| Links | a link between findings is missing its area, genes or sources |

A failed answer goes back to the model with every problem listed and is rewritten. The first four always send it
back; after two rounds on the others, the unsupported citations and figures are removed and listed as dropped rather
than shown.

#### Connect your model

Ask needs a model, and it is yours: the app has no account and no AI of its own.

1. Open the **Ask** tab and click **Connect AI**.
2. Pick how to connect:
   - **Claude Code:** if it is installed and signed in on this computer, click **Use Claude Code**. Questions run on
     your Claude plan, with no key to paste.
   - **An API key:** from Anthropic, OpenAI, Google Gemini, Mistral, OpenRouter, or any OpenAI-compatible server.
     Paste the key and click **Save key**; it is stored encrypted on this computer and never shown again. Then click
     **Load models** and pick one that supports tools.
3. Ask your question.

**Restricted mode is on by default.** The switch under the question box decides what your model may see. On, it gets
your question and the public research only; your results stay on your screen beside its answer, and its answer stays
general. Off, it also gets the *interpreted* results for what the question touches ("CYP2C9 normal metaboliser",
"Top 10% · higher"), so it can weave them into the answer. It never gets the DNA file, the raw genotypes, your name or
your profile id. The folded note above the box explains both, and your consent.

**What it costs:** you pay your own provider. The recorded run above took 170 seconds and cost $0.12 on Claude Sonnet
through Claude Code. Everything else in the explorer works without a model.

#### For developers: MCP

The same tools are available to any MCP client:

```bash
python -m cluster_analysis.agent mcp       # every tool over stdio, for a client on the same machine
                                           #   claude mcp add dna-research -- python -m cluster_analysis.agent mcp
python -m cluster_analysis.agent remote    # the public research tools over HTTP, protected by OAuth 2.1
```

`remote` follows the MCP authorization specification (OAuth 2.1 with PKCE, Protected Resource Metadata, dynamic
client registration, resource indicators), with a built-in sign-in or an identity provider such as Microsoft Entra ID,
Auth0, Amazon Cognito, Keycloak or Google. It serves public research tools only: nothing about anyone's genome is
reachable through it. Details in [docs/architecture/agent.md](docs/architecture/agent.md).

### One page per person

<p align="center"><img src="docs/media/profiles.webp" width="100%" alt="Switching the Biomarkers tab between the mother, the father and the daughter"></p>

Every tab is drawn for the person selected in the profile switcher. The **App** menu deletes one person, or everything
personal, and **Save results** writes one person's results to a file that **Open results** reads back, on this or
another computer, without the DNA file.

The explorer is in English and Swedish.

---

## Checked, not claimed

**Facts come from sources.** No effect, frequency, pathway or citation in the app is written by a language model.
They are fetched from these sources, by their APIs or bulk files, and cached:

| Area | Sources |
|---|---|
| Variants and genes | Ensembl (VEP, gene annotation), UniProt, MaveDB, NCBI Gene, the 1000 Genomes high-coverage panel |
| Disease and traits | ClinVar, the GWAS Catalog, the PGS Catalog, HPO, EFO, Open Targets |
| Medicines | ClinPGx (PharmGKB), CPIC, ChEMBL |
| Pathways and function | Reactome, QuickGO, STRING, OmniPath, GTEx |
| Literature | Europe PMC, PubMed |
| Nutrition | the Nordic Nutrition Recommendations 2023 (Livsmedelsverket) |

Curated configuration files only *choose*: which genes form a theme, which lab tests and traits to score, which
polygenic score represents a trait (picked by a fixed rule, not by hand). Public services are queried with public
identifiers only (a gene symbol, an rsID, a drug name), over fixed sets that are the same for everyone. They are
never asked about the variants one particular person carries. The full list is in
[docs/architecture/sources.md](docs/architecture/sources.md) and the app's **Sources and documentation** tab.

**The numbers are checked against the research.**

| Check | What it does | Last result |
|---|---|---|
| Imputation accuracy | measured positions hidden, imputed back and scored, per person | 99.1% right for the sample family's mother |
| Fertility report, numbers | every number about the research must be in the title or abstract of the study it cites; the build fails otherwise | 2,226 found in their studies, 23 derived and documented, **0 not found** |
| Fertility report, citations | every PMID compared with the PubMed record of the paper it is cited as | 1,422 citations, **0 wrong**, 14 allowed with a written reason |
| Inheritance forecasts | a sealed forecast from two parents compared with their real child's genome | 80.5% inside the 80% fields over 2,457 traits; 16,694 of 16,694 settled variants as predicted |
| Ask | the anti-hallucination check on every answer | an answer that fails is rewritten or its claims dropped |
| The installed app | the sample family run through a built install and compared with the development server, dataset by dataset | identical results, the same report to the page |

---

## Privacy

| Stays on your computer | Leaves it, and only then |
|---|---|
| Your DNA file, the imputation, every result, the trait scores, the inheritance forecasts | **Ask:** your question and the public research go to the model *you* connected; with Restricted mode off, also the interpreted results the question touches. Never the DNA file |
| Ask's saved conversations and readings | **Research lookups:** public names only (a gene, a drug, a condition), never your variants |
| Your API key, encrypted | **Update check:** once per start, the app's name and version, nothing else |

- The page is served on `127.0.0.1` only, checks a header against cross-site requests, and limits uploads.
- The **App** menu deletes one person, or everything personal (people, results, conversations, the saved key);
  typing DELETE confirms.
- The uninstaller asks before removing your data; the default is to keep it.

The full list, with every way information can leave the computer: [docs/PRIVACY.md](docs/PRIVACY.md).

## Try it on a public family

The app offers a **sample family**: the CEU trio from the 1000 Genomes Project, a mother (NA12892), a father (NA12891)
and their daughter (NA12878), whose genomes are public for research. Their files are chip-like files cut from their
1000 Genomes genotypes at the positions of the Illumina GSA chip, in 23andMe's layout. They are imputed with all three
left out of the reference panel, as a stranger would be, so their results show what a real customer's would look
like. The daughter's parents are added first, so the Inheritance tab can compare her with the forecast made from them.

## Updates

An installed app holds four things that update separately: the app itself, the research data (the knowledge bundle),
the analysis references, and the imputation data.

- The app asks a **signed feed** once per start. The feed is signed with Ed25519, and the app holds only the public key.
  A feed that doesn't verify is refused whole.
- Every download must match the checksum in the signed feed, and every file inside a pack must match its own
  manifest.
- Downloads resume, and a data update can be **rolled back** one step.
- After an update that changes results, **Recompute** re-runs what is out of date for the people already added.

How a release is made: [docs/architecture/updates.md](docs/architecture/updates.md).

## How it is built

```mermaid
flowchart LR
    subgraph local["Your computer"]
        F["Raw DNA file"] --> G["genome/<br/>read · lift · impute · tier"]
        G --> A["cluster_analysis/<br/>themes · evidence · medicines<br/>nutrition · lifecycle · fertility<br/>inheritance"]
        K[("Research data<br/>knowledge bundle")] --> A
        A --> D["datasets"]
        D --> E["Gene Cluster Explorer<br/>127.0.0.1"]
        E --> Q["Ask<br/>tools + checks"]
    end
    P[("Public research<br/>APIs and bulk files")] -.->|"built once,<br/>shipped as a bundle"| K
    Q <-->|"question + public research<br/>(+ interpreted results if allowed)"| M["Your AI model"]
```

Each feature is its own package, and the packages meet only through files: your calls, each package's outputs and the
explorer's datasets. A package can be replaced or run elsewhere without touching the others.

```
genome/              reading DNA files, lifting to GRCh38, imputation and confidence tiers, measured-variants mode,
                     the reference manifest (references.json)
cluster_analysis/    the analysis, one package per feature
  themes/              theme graphs and their cross-reference with a person's DNA (Clusters)
  evidence/            how a variant changes its gene: function evidence, gene calls, literature
  medicines/           drug genes, star alleles, guidelines and drug labels (Medicines)
  nutrition/           nutrients, lab tests, fitness and cancer scores (Biomarkers, Clusters)
  lifecycle/           a gene's chemical lifecycle (Gene pathway)
  fertility/           reproductive-trait scores, egg reserve, the cycle, and the fertility report (report/)
  inheritance/         what a child of two profiles could inherit, and the GWAS trait models
  agent/               Ask: the conversation, its tools and checks, the engines, the MCP and remote servers
  explorer/            the page (one part per tab), the dataset export, the build and the local server
  knowledge.py         the research data shipped with the app, for offline use
  updates.py           the signed feed, packs, install, switch and rollback
  pipeline.py          adding a person end to end: check, impute, analyse, load
scripts/             the desktop build and launcher, releases, reference downloads
tests/               unit and end-to-end tests
docs/                the changelog, privacy, to-do, and one architecture page per part
```

## For developers

Everything below assumes a terminal. Regular users only need the [installer](#install-it-and-add-your-dna).

### Linux

A tarball with `install.sh` (into `~/.local/share/DNA-Analyzer`, with a menu entry) and `start.sh`, built with
`--target linux` below. It is not yet tested on a real Linux machine.

### Building the installers

```bash
python scripts/build_desktop.py --release --installer                  # Windows: Inno Setup setup.exe
python scripts/build_desktop.py --release --installer --target linux   # Linux tarball (built on Windows with uv)
```

Only files git doesn't ignore are packed, so nothing under `data/` or a cache can reach an installer. No one's
profile ships: the app starts empty. See [docs/architecture/production.md](docs/architecture/production.md).

### From source

Python 3.10 (the global interpreter; the project doesn't use a virtual environment) and Java 11+ for Beagle.

```bash
pip install -r requirements.txt
python -m genome.references status                 # which reference files are present (genome/references.json)

python -m cluster_analysis.explorer serve          # http://127.0.0.1:8000, with "Add a person" for the whole pipeline
```

Or step by step:

```bash
python -m genome.impute data/input/<file>.csv      # Beagle with the 1000 Genomes panel
python -m cluster_analysis.profiles run            # every analysis step for every profile (cached)
python -m cluster_analysis.explorer export         # datasets -> data/output/explorer_GRCh38/datasets/
python -m cluster_analysis.explorer check          # renders every tab, profile and language; fails on errors
```

The panel lives outside the repository (`DNA_PANEL_ROOT`); `scripts/fetch_1kgp_hc_panel.sh` downloads, checks and
converts it.

### Docker

`Dockerfile` and `compose.yaml` run the explorer with Python and Java. The data and the reference panel are mounted
from the host; personal data never goes into the image.

## Development

```bash
python -m unittest discover -s tests               # the test suite; tests needing the panel or a person skip
python -m cluster_analysis.explorer check          # renders all tabs, profiles and both languages headless
python -m cluster_analysis.fertility.report.citecheck   # every PMID against its PubMed record
```

- **The explorer is built from parts.** Edit `cluster_analysis/explorer/*.js|css|html` and `page.html`, never
  `index.html`: `python -m cluster_analysis.explorer build` writes it.
- **Swedish.** `cluster_analysis/explorer/i18n_sv.json` maps each English text to Swedish. Every text node is one
  whole template with `{}` placeholders, so the layer can replace it.
- **CI** runs the tests on Windows and Linux for every push (`.github/workflows/tests.yml`). A `v*` tag builds both
  installers as a draft release (`release.yml`).
- **Rate limits.** `cluster_analysis/sources.py` waits on 429 and 503 and caches every answer, so a rebuild doesn't ask
  twice.

## Status and roadmap

Version 0.1.51. The analysis, the explorer with all its tabs, Ask, the fertility report and the Windows installer run
end to end.

Next:

- **The first public release:** a tagged build with the installer, and the signed update feed published. The installer
  stays unsigned: the app is free, and a certificate is a yearly cost.
- **Linux:** run the tarball on a real Linux machine, then an AppImage.
- **Phones:** a web app that keeps the DNA on the phone, starting with measured variants, then imputation in the
  browser.
- **Ask:** a per-sentence claims check, in which every sentence cites its source and is judged against it.

What changed in each version: [docs/CHANGELOG.md](docs/CHANGELOG.md). What is open: [docs/TODO.md](docs/TODO.md).

## Contributing

- **The repository is public. Never commit DNA files, genotypes, or anything derived from a person, not even in
  examples.** `data/input`, `data/output`, `data/reference` and `cluster_analysis/cache` are ignored by git; keep
  personal output there. Test with the public 1000 Genomes samples (`genome/sample_person.py` writes any of them in
  any company's format).
- **Facts come from sources, not from a language model.** Configs choose; sources say.
- **Risk and evidence, never clinical advice.** Results are phrased as what the studies found, guidelines as facts
  about the guideline.
- **Document as you go.** Each change adds its entry to `docs/CHANGELOG.md` and updates the architecture page it
  touches.
- Respect each source's rate limits and terms.

## Licence and data sources

The code is under the [Apache License 2.0](LICENSE). The public data the app downloads and ships keeps its own terms:
some sources ask for attribution and some use share-alike licences (ClinPGx, for example). The **Sources and
documentation** tab and [docs/architecture/sources.md](docs/architecture/sources.md) list each source.

The 1000 Genomes data comes from the International Genome Sample Resource; the sample family's genomes are public
for research.

## Documentation

| Page | What it covers |
|---|---|
| [docs/architecture/README.md](docs/architecture/README.md) | The whole system, and an index of the pages below |
| [imputation.md](docs/architecture/imputation.md) | Formats, the panel, the confidence tiers and how they are measured, measured-variants mode |
| [sources.md](docs/architecture/sources.md) | Every external source: what it gives and how it is reached |
| [themes.md](docs/architecture/themes.md) | The theme graphs and what each gene colour means |
| [evidence.md](docs/architecture/evidence.md) | Gene function calls from evidence (gain or loss of function) |
| [medicines.md](docs/architecture/medicines.md) | Star alleles, metaboliser types, guidelines and drug labels |
| [nutrition.md](docs/architecture/nutrition.md) | Nutrients and lab values: the steps, your variants on them, the net effect |
| [lifecycles.md](docs/architecture/lifecycles.md) | A gene's chemical lifecycle |
| [fertility.md](docs/architecture/fertility.md) | The fertility module and the report, with the number check |
| [inheritance.md](docs/architecture/inheritance.md) | Conditions, traits, drug genes and the GWAS trait models for a child |
| [ASK.md](docs/ASK.md) | Ask for users: what to ask, a recorded question step by step, the check, what your model receives, the law, costs, the tools |
| [agent.md](docs/architecture/agent.md) | Ask: the conversation, its tools, engines, Restricted mode, the checks, MCP and OAuth |
| [explorer.md](docs/architecture/explorer.md) | The datasets, the tabs and the introduction |
| [updates.md](docs/architecture/updates.md) | The signed feed, packs, rollback, releases and CI |
| [production.md](docs/architecture/production.md) | The desktop app, the installers and the research bundle |
| [PRIVACY.md](docs/PRIVACY.md) | Every way information can leave the computer |
