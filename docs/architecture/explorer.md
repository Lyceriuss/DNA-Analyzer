# The Gene Cluster Explorer

A local web page, served on 127.0.0.1 by `python -m cluster_analysis.explorer serve` (it was first a claude.ai artifact,
no longer updated). The page holds no genotypes itself; it reads the datasets next to it.

## The introduction (the Introduction tab)

The first tab, labelled Introduction (its id stays `home`, so `?tab=home` links keep working). Before the other tabs
open, a viewer goes through seven steps, each with the method's numbers and the selected person's:

1. How it works: the pipeline on this computer, and what imputation is
2. Read against research: the databases, and the person's findings by evidence grade
3. What your DNA can do for you: cancer as the worked example
4. Inside a gene: its pathway
5. Reading a cluster
6. Ask: questions in your own words. Ask as a hub between the person's own model and the explorer's tools, then an
   "Anti-hallucination" box (why it isn't a chatbot answering from memory). Then a replay of one recorded Ask turn (`ask_demo.json`, built into the page as
   `window.GX_ASK_DEMO`): NA12878, a public 1000 Genomes sample, asking which cancers to watch for. Drawn with
   the Ask tab's own parts (`window.GX_ASK` from `ask.js`): the question, how it was understood, each step as it ran,
   the Sources and Tools grid lit per tool (`TOOL_SRC`), then the whole answer (`answerBox`, without the views, which
   would read the selected person's datasets). It needs no model, key or server, so every viewer sees the same.
   Re-record it by asking the question for `XX_NA12878` and writing that turn to `ask_demo.json` (the fields the
   replay draws; no follow-ups). It starts on a button: the question is typed in, the steps follow about 1.7 s apart,
   and the answer is scrolled into view when it arrives. The window is drawn at 84% with a fixed height and scrolls
   inside, so it reads as a preview of the tab. Nothing else on the step. "Open Ask".
7. Your DNA and EU law

- **Parts.** `in.html`, `in.css`, `in.js` draw it; `intro.py` writes the `intro_stats` dataset it reads. Every text
  node is one whole template, so the Swedish layer can replace it. A step's `tab` adds an "Open …" button, named by
  its `open` (else its title).
- **Made compulsory** by `settings.json`: `intro_required` sends every viewer through it once per browser (kept in
  `localStorage` as `gx-intro-done`), `intro_min_seconds` is how long Next waits on each step, and there is no
  skipping. Both are off during development; `build.py` puts the settings in the page as `window.GX_SETTINGS`.
- While it is compulsory and unfinished, `gx.show` forces the Introduction tab and `.gx-locked` shuts the others.
- **Any step opens directly**: the counter is a menu of the steps and each segment of the progress bar is a button.
  `#intro=N` opens step N, and the address follows the step (when it holds no other link), so a reload stays on it.
  While the introduction is compulsory, only the steps already seen can be opened, and `#intro=` is ignored.

## Tabs and their datasets

```mermaid
flowchart LR
    subgraph PAGE["index.html"]
        P["Profile"]
        B["Biomarkers"]
        L["Lifecycle<br/>lc.*"]
        C["Clusters<br/>th.*"]
        M["Medicines<br/>md.*"]
        N["Nutrition<br/>nt.*"]
        I["Inheritance<br/>ih.*"]
        F["Fertility<br/>fe.*, fo.js, fb.js, fc.*, fm.*,<br/>the cycle from th.js and fd.js"]
    end
    FE["fer_tests, fer_meta, fer_variants, fer_meno_person, fer_cycle_person (per person),<br/>fer_frame, fer_outside, fer_meno, fer_cycle"] --> F
    IH["inh_meta, inh_conditions,<br/>inh_traits, inh_drugs (per pair)"] --> I
    HM["hp_modules, hp_links,<br/>hp_bridges, hp_tilts, kpis"] --> P
    BS["biomarker_snps, bio_reach,<br/>module_biomarker"] --> B
    LS["lifecycle_steps"] --> L
    LG["lifecycle_genes"] --> L
    GF["gene_function"] --> L
    GF --> C
    TM["theme_meta"] --> C
    TG["theme_genes"] --> C
    TL["theme_links"] --> C
    TP["theme_pathways"] --> C
    MG["med_genes"] --> M
    MD["med_drugs"] --> M
    MGU["med_guidance"] --> M
    MN["med_names"] --> M
    NN["nut_nutrients, nut_findings,<br/>nut_steps"] --> N
```

## Producing the datasets

```mermaid
flowchart TB
    T1["theme_graph.py fertility_female"] --> X1["theme_XX_fertility_female.json"]
    T2["theme_graph.py fertility_male"] --> X2["theme_XY_fertility_male.json"]
    T3["theme_graph.py cancer"] --> X3["theme_XY_cancer.json"]
    LC["lifecycle/lifecycles.json"] --> E
    X1 & X2 & X3 --> E["explorer/export.py out/bundle.json<br/>--lifecycles … --dna …"]
    TH["themes.json (muscle)"] --> E
    EVJ["function_evidence.json,<br/>literature.json"] --> E
    E --> D1["lifecycle_steps, lifecycle_genes,<br/>gene_function"]
    E --> D2["theme_meta, theme_genes,<br/>theme_links, theme_pathways"]
    MP["medicines.py"] --> D3["med_genes, med_drugs,<br/>med_guidance, med_names"]
    NP["nutrition.py"] --> D4["nut_nutrients, nut_findings,<br/>nut_steps"]
```

```bash
python -m cluster_analysis.themes.theme_graph fertility_female
python -m cluster_analysis.themes.theme_graph fertility_male
python -m cluster_analysis.themes.theme_graph cancer
python -m cluster_analysis.medicines.medicines
python -m cluster_analysis.nutrition.nutrition
python -m cluster_analysis.library.overlay data/input/MyHeritage_raw_dna_data_XY.csv --dashboard out   # Profile tab datasets
python -m cluster_analysis.explorer.export out/bundle.json \
    --lifecycles cluster_analysis/lifecycle/lifecycles.json      # every profile; the shipped, person-free walks
```

Gene rows carry the evidence call (`function`: GoF / LoF / normal / altered / unknown) and what it means for the
person (`outcome`: positive / negative / neutral / unclear / typical / unknown; see
[evidence.md](evidence.md#from-the-call-to-positive-or-negative)). Nothing written by the old library is shown: not
its 1–10 ratings, not its sentences.

Each dataset is a flat list of rows. Nested data (evidence, SNP lists, frequencies) is stored as a JSON string in a
field and parsed by the page.

## Building and serving

```mermaid
sequenceDiagram
    participant P as pipeline / profiles run
    participant X as explorer export
    participant B as build.py --standalone
    participant S as explorer serve (desktop app)
    participant W as the app window
    P->>X: each package's outputs for every finished person
    X->>B: datasets/*.json (+ version.txt: the app version that exported them)
    B->>S: site/: index.html, runtime.js, tokens.css, d3, data/*.json
    W->>S: the page, its datasets, /api/* (add a person, Ask, delete, quit)
    S-->>W: served on the person's own computer only
```

`python -m cluster_analysis.explorer export` writes the datasets, `site` rebuilds the page from its parts, and `serve`
runs both as needed and serves the result with the API behind "Add a person", Ask, the App menu and the Fertility
tab's report card (`explorer/server.py`; the routes are listed at its top). The desktop app's launcher starts `serve` and opens the page in its own window. After an update,
the datasets are exported again once, because `version.txt` names an older app.

The old claude.ai artifact is no longer updated; `python -m cluster_analysis.explorer publish` still writes its
minified copy and manifest, for when it is asked for (CLAUDE.md).

## Language (English / Swedish)

The page is drawn in English. A translation layer (`i18n.js`, the page's last script) follows what is drawn and, with
Swedish selected, shows each text in Swedish. The drawing code doesn't change, and English stays the fallback.

```mermaid
flowchart LR
    DRAW["dash.draw<br/>writes English text"] --> MO["MutationObserver<br/>(only while SV is on)"]
    MO --> KEEP["keep the English per node"]
    KEEP --> TR{"translate"}
    TR -->|"exact key"| SV["Swedish text"]
    TR -->|"template with {} values"| SV
    TR -->|"several sentences, a list,<br/>tooltip lines"| PARTS["each part on its own"] --> SV
    TR -->|"no key (source text)"| EN["English as drawn"]
    BTN["EN / SV buttons"] --> SET["walk the page:<br/>show Swedish, or restore English"]
    SET --> LS["localStorage<br/>per viewer"]
```

Two dictionaries arrive with the page's other data; text drawn before one arrives is translated when it does:

| Dataset | File | Holds |
|---|---|---|
| `i18n_sv` | `explorer/i18n_sv.json` (~830 entries) | The page's own wording, with `{}` templates |
| `i18n_sv_terms` | `explorer/i18n_sv_terms.json` (~1,600) | Source terms: the library's traits, systems and genotype readings, module names, disease and trait names from Open Targets, the GWAS Catalog and ClinVar |

`explorer/i18n_terms.py` lists which source terms the datasets and the library contain and which still lack Swedish.
Long source texts stay English: UniProt and ClinPGx/CPIC texts, Reactome and GO names, paper titles. A dosing
recommendation is safer read in its original wording than in a translation.

Templates are matched by scanning for their fixed parts, not with regular expressions: a regex with several open
values can backtrack for minutes on a long paragraph. Results are remembered per text, so the cost is paid once.

## Page parts

`page.html` is the shell and `th.*`, `lc.*`, `md.*`, `nt.*` and `i18n.js` are the parts; `build.py` assembles them into
`index.html` and the minified copy that is published (`build/publish.json`, checked against the artifact's 256 KiB
document limit). Colours are CSS tokens with light and dark values. `build.py --standalone` writes the same page as a
static site with its own runtime (`runtime/dash.js`) and tokens (`runtime/tokens.css`): the page the desktop app serves.
How it ships: [production.md](production.md).
