<img src="cluster_analysis/explorer/runtime/icon.png" width="64" align="left" alt="">

# DNA-Analyzer

**Read your own consumer DNA test against the public research, on your own computer.**

DNA-Analyzer turns the raw data file you can download from MyHeritage, 23andMe or AncestryDNA into a desktop app,
the **Gene Cluster Explorer**. It shows what your genome says about health themes, medicines, nutrients, lab values,
fertility and what a child could inherit. Every finding is traced to the study or database it comes from. Your DNA
file never leaves your computer: there is no account, no upload and no server of ours.

<br clear="left">

---

## Contents

- [Why it exists](#why-it-exists)
- [At a glance](#at-a-glance)
- [What you see](#what-you-see)
- [How a result reads](#how-a-result-reads)
- [From a chip to a genome](#from-a-chip-to-a-genome)
- [Facts come from sources](#facts-come-from-sources)
- [Ask: your genome, your model, no hallucinations](#ask-your-genome-your-model-no-hallucinations)
- [The fertility report](#the-fertility-report)
- [Inheritance](#inheritance)
- [Privacy](#privacy)
- [Getting it running](#getting-it-running)
- [Trying it without your own DNA](#trying-it-without-your-own-dna)
- [Updates](#updates)
- [How it is built](#how-it-is-built)
- [Development](#development)
- [Status and roadmap](#status-and-roadmap)
- [Contributing](#contributing)
- [Licence and data sources](#licence-and-data-sources)
- [Documentation](#documentation)

---

## Why it exists

A consumer DNA test reads about 600,000 positions of your genome. The company shows you a handful of results and
lets you download the rest as a raw file. That file holds far more than the company's report uses, but on its own it
is a list of letters: `rs1801133  AG`. What those letters mean is spread across dozens of public databases and
thousands of papers.

The usual ways to read the raw file each give something up:

- **Upload it to a website.** Your genome then sits on someone else's server, under their terms.
- **Ask a general chatbot.** It answers from memory, and it can invent a gene's effect, a figure or a study that
  doesn't exist.
- **Read the research yourself.** That takes a biology degree and months.

DNA-Analyzer does that reading on your own computer. It looks every variant up in the public research, joins the
results by what the genes do in the body, and shows them in plain language. Where a fact appears, its source
appears with it.

## At a glance

- **Runs locally.** A desktop app for Windows (an installer) and Linux (a tarball). The page is served only on
  `127.0.0.1`; other devices and other websites can't reach it.
- **From a chip to a genome.** Your ~600,000 measured positions are imputed against the 1000 Genomes high-coverage
  panel (3,202 people, GRCh38) with Beagle 5.5, run on your machine. Every imputed call carries a confidence tier
  measured on your own file, not taken on trust from the model.
- **Organised by mechanism.** Health themes (cancer, female and male fertility, mind, muscle) are networks of genes
  grouped by what they do, coloured by your own results.
- **Every fact has a source.** Effects, frequencies, pathways and citations come from public databases and papers,
  fetched by the build, never written by a language model.
- **Ask.** Type a question in everyday words. The AI model you already use (your Claude Code login or your own API
  key) answers through the explorer's own tools, and a check reads the answer before you see it.
- **A fertility report.** A PDF of about 130 pages for a woman's profile, in which every number about the research
  is checked against the study it cites before the file is written.
- **Inheritance.** What a child of two profiles could inherit, as odds: conditions, traits and drug-gene types.
- **Offline.** The research the analysis needs ships with the app, so adding a person makes no network calls.
- **English and Swedish.**

## What you see

The explorer is one page with a tab per area.

| Tab | What it covers |
|---|---|
| **Introduction** | A guided tour in seven steps: how a DNA test becomes a genome, how to read a cluster, your own data at a glance, Ask shown answering a real question, and what EU law says about your DNA |
| **Clusters** | The health themes as gene networks. Each gene is coloured by your call (more active, less active, changed, typical), with the studies behind it and the nutrients that act within the theme |
| **Medicines** | Drug-gene results: your star alleles and metaboliser types, CPIC guidelines and ClinPGx annotations for your genotypes, and drug labels. A gene whose defining variant your file can't read is marked "not determined", never guessed as typical |
| **Gene pathway** | A gene's chemical lifecycle step by step (Reactome): what each step takes in and gives out, its cofactors and regulators, and where your variants act |
| **Biomarkers** | Lab values and nutrients: genetic scores placed against 1000 Genomes Europeans, the uptake and conversion steps behind each one, and which of your variants move it |
| **Fertility** | For women's profiles: reproductive-trait scores, egg reserve and quality as separate tracks on the age curves from the research, the cycle gene by gene, period pain, and the fertility report |
| **Inheritance** | A child of an XX and an XY profile: recessive, dominant and X-linked conditions, single-gene traits, drug-gene types and 2,494 polygenic trait models, as odds |
| **Ask** | Questions in your own words, answered from your results and the public research through the explorer's tools, and checked |
| **Sources and documentation** | Every database and API the explorer draws on, what each contributes, and the tools Ask can call |

The explorer speaks in risk and evidence: what a genotype means for a risk, an exposure or a response, and what the
studies found. It does not tell anyone what to do.

## How a result reads

Scores are given as the share of people on your side of the scale, with the direction in words:

> **Top 24% · taller**
>
> **Bottom 28% · lower LDL cholesterol**

The figure is the exact percentile against the 1000 Genomes reference, never rounded into fixed bands. Scale ends are
labelled in words (shorter · average · taller), and a key says what each mark means. Explanations start simple and
add detail as they go, in plain language; the formulas sit in a closed technical section at the end.

## From a chip to a genome

```mermaid
flowchart LR
    F["Raw DNA file<br/>MyHeritage · 23andMe · AncestryDNA<br/>~600,000 positions, GRCh37"] --> L["Read and lift<br/>to GRCh38"]
    L --> I["Impute<br/>Beagle 5.5 + 1000 Genomes<br/>3,202 people, 30x"]
    I --> C["Check<br/>hide measured positions,<br/>impute them, score"]
    C --> T["Calls with a<br/>confidence tier"]
```

1. **Reading.** `genome/formats.py` reads all three companies' formats (CSV, `.txt`, `.zip`, gzipped or not) into one
   shape. A file whose positions don't match the expected genome build is stopped, not guessed at.
2. **Lifting.** Positions move from GRCh37 to GRCh38 with UCSC's chain file; about 270 of 585,000 calls don't map and
   are dropped.
3. **Imputation.** Beagle compares your measured positions with the haplotypes of the panel's 3,202 people and fills
   in the positions in between. The X chromosome is imputed in three parts, because men have one copy between the
   pseudo-autosomal regions and two within them.
4. **The check.** Positions your chip measured are hidden and imputed back, and the result is scored against what
   was measured. That gives the accuracy of your own imputation, per frequency band and probability band.
5. **Tiers.** Each call gets a tier from that measured accuracy:

| Tier | Meaning | Used for |
|---|---|---|
| measured | read by the DNA test itself | everything |
| high | 98% or more right in your own check | everything, marked "imputed" |
| medium | 90% or more right | theme findings, not single-variant conclusions |
| low | under 90% | counted, not used |
| untested | fewer than 100 checked calls in its band | counted, not used |
| not excluded | "doesn't carry it" for a rare variant imputation often misses | shown as "not detected, not excluded" |

Imputation is not sequencing: it estimates the positions a chip skipped from the people who share your stretches of
DNA. The tiers say how far each estimate can be trusted, and rare variants that imputation tends to miss are never
reported as absent.

When imputation can't run (no reference panel yet, or too little memory), a person can be added in **measured-variants
mode**: only what the chip read, with the scores marked as based on fewer variants.

## Facts come from sources

No effect, frequency, pathway or citation in the app is written by a language model. They are fetched from these
sources, by their APIs or bulk files, and cached:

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
never asked about the variants one particular person carries.

The full list, with what each source contributes and how it is reached, is in
[docs/architecture/sources.md](docs/architecture/sources.md) and the app's **Sources and documentation** tab.

## Ask: your genome, your model, no hallucinations

Ask helps you find your way around your genome as the explorer shows it. It is a hub: it connects the AI model you
already use to the explorer's own tools. You ask in everyday words ("What cancers do I have to be watchful for?",
"Which medicines does my CYP2C19 type matter for?"), and the model reads your genes, scores and the research behind
them through those tools.

### Anti-hallucination

Ask a general chatbot about your DNA and it answers from memory: it can invent a gene's effect, a figure or a study
that doesn't exist. In Ask the model can only use what the tools return, from the public databases and your own
results, and a check reads every answer before you see it:

| Check | Sends the answer back when |
|---|---|
| Citations | it cites a source no tool returned in this conversation |
| Figures | a figure is not in the source it cites, or not in the result of yours it names |
| Ranks | a "Top N%" is one the question didn't ask about, or written the wrong way round |
| Advice | anything reads as clinical advice |
| Coverage | it skips an area its own plan said it would cover, or answers a "what can I do" question before searching the research |
| Summary | the short summary at the top is missing |

A failed answer goes back to the model with every problem listed and is rewritten. After two soft failures, the
unsupported citations and figures are removed and listed as dropped rather than shown.

### Your model, your choice

- **Engines:** a Claude Code login, an Anthropic API key, or any OpenAI-compatible provider (OpenAI, Google Gemini,
  Mistral, OpenRouter, or a server you name). The key is stored encrypted (DPAPI on Windows, a file only your user can
  read on Linux) and never shown again.
- **Restricted mode is on by default.** The model sees your question and the public research only, never your
  results. Turned off, it also gets the *interpreted* results for the items a question touches ("CYP2C9 normal
  metaboliser", "Top 10% · higher"), so it can weave them into the answer. It never gets the DNA file, the raw
  genotypes, your name or your profile id.
- **What it costs:** you pay your own provider. A recorded run of the cancer question above took 170 seconds and
  cost $0.12 on Claude Sonnet through Claude Code. The token line under each answer shows the billed count.
- **Optional.** Everything else in the explorer works without a model.

### MCP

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

## The fertility report

For a woman's profile, the Fertility tab builds a PDF of about 130 pages. It covers:

- the cycle and how age changes it;
- the genetics behind reproduction;
- her own reproductive-trait scores, and the archetype nearest to her;
- outside factors (weight, diet, alcohol and caffeine, stress, sleep, exercise, smoking, toxins, the partner), with her
  own scores where genetics speaks to them;
- egg reserve, the chance of a baby by age, and the latest starting ages for one, two or three children;
- sex life and hormonal health;
- endometriosis;
- a technical appendix and the references.

**The number check.** Every number about the research must be found in the title or abstract of the study it cites.
The check allows rounding to the printed precision, percent and fraction forms, number words and thousands
separators. Numbers computed from the person are marked as hers and counted separately. Numbers worked out from a
study's figures are listed with their reasoning. The build fails while any number is unaccounted for. A typical
report: 2,226 numbers found in their studies, 23 derived and documented, 0 not found.

**The citation check.** Every PMID is compared with the PubMed record of the paper it is cited as. The last full
sweep: 1,422 citations, 0 wrong, 14 allowed with a written reason (group-authored papers PubMed lists without a first
author, compound surnames).

The process, from the research notes to the checked PDF, is in
[cluster_analysis/fertility/report/report_fertility.md](cluster_analysis/fertility/report/report_fertility.md).

## Inheritance

At every position each parent passes one of their two copies, each with a chance of one half; a father's single X
goes to every daughter and to no son. From two profiles the Inheritance tab works out what a child could inherit:

- **Conditions:** ClinVar pathogenic or likely pathogenic variants (reviewed, not conflicting) that either parent
  carries, with the mode of inheritance from HPO. Shown as the child's chance of being affected or a carrier, per son
  and daughter on the X.
- **Single-gene traits,** with the variant's allele from its ClinVar record.
- **Drug-gene types:** the four equally likely pairs of the parents' star alleles, typed with CPIC's rules.
- **Polygenic traits:** 2,494 GWAS trait models, each with an impact score for how much of the difference between
  people its lead variants explain. Each forecast has an 80% field: the range the child's
  result falls in four times out of five. The fields are checked against children's measured results, to make sure
  about 80% really fall inside.

Each row also says how far each parent's call can be trusted, using that parent's own imputation check.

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

## Getting it running

### The desktop app

There is no published release yet; the installers are built from this repository (below). Once a release is
published it will appear under [Releases](https://github.com/Lyceriuss/DNA-Analyzer/releases).

| | Download | On disk |
|---|---|---|
| The app (Windows installer) | about 1.9 GB | about 7 GB after the first start, which unpacks the research data |
| The full imputation panel (optional, from **App → Updates**) | 5.1 GB in 5 parts | 14.3 GB more |

- **Windows:** a per-user installer into `%LOCALAPPDATA%\DNA-Analyzer`, with no administrator rights needed. It adds
  desktop and Start-menu icons and brings its own Python and Java. The app opens in its own window and stops by
  itself when the window is closed.
- **Linux:** a tarball with `install.sh` (into `~/.local/share/DNA-Analyzer`, with a menu entry) and `start.sh`.
- **Imputation** needs the full panel and 8 GB of memory or more. The pipeline measures the machine, sizes Beagle to
  it, and estimates the time before it starts. Without the panel, people are added in measured-variants mode.
- **Unsigned for now:** Windows SmartScreen warns on the download until the installer carries a code-signing
  certificate.

Adding a person: **Add a person** → choose the raw file → the app checks it, imputes, analyses and loads the results.
A run that is stopped resumes where it was.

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

## Trying it without your own DNA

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

- **The first public release:** a tagged build, the signed feed published, and a code-signing certificate so Windows
  doesn't warn.
- **Linux:** run the tarball on a real Linux machine, then an AppImage.
- **Phones:** a web app that keeps the DNA on the phone, starting with measured variants, then imputation in the
  browser.
- **Ask:** a per-sentence claims check, in which every sentence cites its source and is judged against it.
- **A legal review** of the positioning, the terms of use and the licence notices before release.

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
| [agent.md](docs/architecture/agent.md) | Ask: the conversation, its tools, engines, Restricted mode, the checks, MCP and OAuth |
| [explorer.md](docs/architecture/explorer.md) | The datasets, the tabs and the introduction |
| [updates.md](docs/architecture/updates.md) | The signed feed, packs, rollback, releases and CI |
| [production.md](docs/architecture/production.md) | The desktop app, the installers and the research bundle |
| [PRIVACY.md](docs/PRIVACY.md) | Every way information can leave the computer |
