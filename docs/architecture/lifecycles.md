# Gene pathways

The Gene pathway tab follows one gene's product through the body as a chain of chemical steps: where its building
block comes from, the reactions before and after the gene's own step, where the product goes and who acts on it next,
and where the chain ends (excreted, made inert, burned for energy, or recycled). On every step it shows the enzymes
that do the work, and for each enzyme in the library the person's genotype and what it does to that enzyme. Beside
the chain: the cofactors and vitamins the protein needs, who switches it on or off, and a panel of the evidence behind
the person's call.

Why a chain rather than a list of genes: a variant's effect depends on its neighbours. A less active enzyme fed by a
more active one can let its input build up; two less active steps in a row make a bottleneck. The tab points those
pairs out.

The code keeps its older name: the `cluster_analysis/lifecycle` package, the `lifecycle_*` datasets and the tab id
`lifecycle` all belong to this tab. Only the name people see changed ("Gene lifecycle" became "Gene pathway" on
2026-11-16).

| Part | File |
|---|---|
| Building the chains (public, no DNA) | `cluster_analysis/lifecycle/lifecycle.py` |
| The shipped chains | `cluster_analysis/lifecycle/lifecycles.json` (in git, no genotypes) |
| Cofactors, regulators, a one-gene trace, the person's calls | `cluster_analysis/lifecycle/gene_trace.py` |
| The function call per variant | `cluster_analysis/evidence/evidence_call.py` ([evidence.md](evidence.md)) |
| The datasets | `cluster_analysis/explorer/export.py --lifecycles` |
| The tab | `cluster_analysis/explorer/lc.js`, `lc.css`, `lc.html` |
| Ask's pathway tools | `pathway`, `show_pathway` in `cluster_analysis/agent/tools.py` ([agent.md](agent.md)) |

## Coverage

The shipped file covers every gene of the SNP library plus TNF: 219 genes, of which 207 have Reactome reactions,
giving 491 pathway roles (a gene can work in several pathways; up to 3 are kept per gene). The other 12 have no
reaction in Reactome for their protein, and the tab says so. The roles by Reactome's top-level area:

| Area | Roles |
|---|---|
| Metabolism | 116 |
| Signal transduction | 82 |
| Immune system | 43 |
| Transport of small molecules | 31 |
| Disease | 29 |
| Developmental biology | 24 |
| Gene expression | 22 |
| Cellular responses to stimuli | 19 |
| DNA repair | 18 |
| Drug ADME (absorption, distribution, metabolism, excretion) | 17 |
| Metabolism of proteins, neuronal system, hemostasis, sensory perception, other | the rest |

Across all roles: 491 steps are a gene's own (focal), 464 come from the same pathway, 148 extend the chain
downstream beyond it, 9 upstream.

## How a chain is built (`lifecycle.py`)

```mermaid
flowchart TB
    G["gene symbol"] --> UP["UniProt<br/>reviewed human entry: accession,<br/>cofactors, activity regulation"]
    UP --> RX["Reactome<br/>the protein's reactions"]
    RX --> GRP["group by pathway<br/>rank: catalysed by the gene,<br/>then library genes involved"]
    GRP --> WALK["walk up and down inside the pathway<br/>'preceding event' links,<br/>molecules handed on"]
    WALK --> EXT{"chain ends at a<br/>building block or an exit?"}
    EXT -->|no| SHARE["extend through shared molecules<br/>(ChEBI) beyond the pathway"]
    SHARE --> EXT
    EXT -->|yes| ROLE["one role: ordered steps,<br/>start and end in words"]
    G --> OP["OmniPath<br/>directed, signed regulators"]
    ROLE & OP & UP --> LC["lifecycles.json<br/>(shipped, no genotypes)"]
    CALLS["each person's calls<br/>(on their computer)"] --> OVER["genotype and evidence call<br/>on each library enzyme"]
    LC --> OVER
    OVER --> EXP["export.py --lifecycles"]
    EXP --> D1["lifecycle_steps"]
    EXP --> D2["lifecycle_genes"]
    EXP --> D3["gene_function"]
```

Only public identifiers are sent anywhere (a gene symbol, a UniProt accession, a Reactome or ChEBI id). Every lookup
is cached in `cluster_analysis/cache` with waits on 429 and 503, so a rebuild repeats no request.

**1. The protein.** UniProt's reviewed human entry for the symbol: its accession, its cofactors (FAD, pyridoxal
phosphate, zinc …) and its activity-regulation text. No reviewed entry, no chain.

**2. Its reactions.** Reactome's mapping from the accession to every human reaction the protein takes part in. Each
reaction is read with its inputs and outputs (with ChEBI ids and compartments), its catalysts, and the reactions
Reactome lists as preceding it. A step whose molecules are the same on both sides but move between compartments is a
transport step: where the product goes is part of its life.

**3. Roles.** The gene's reactions are grouped by the lowest pathway they belong to. Pathways where the gene is the
catalyst come first, then those with more library genes in them, then larger ones. Up to 6 candidates are built and
the 3 whose chains hold the most library genes are kept as the gene's roles; the rest are counted as "other pathways".

**4. The walk inside the pathway** (`walk`). From the gene's own step, the walk goes upstream and downstream, up to
10 steps each way (`MAX_PATHWAY_STEPS`). A step follows another when Reactome says so ("preceding event") or when the
first hands the second a molecule or protein. At each fork it takes the step that adds new small molecules to the
chain (proteins and complexes are carriers, not new chemistry), preferring steps catalysed by library genes
(`step_score`: two points per library catalyst, one for having any catalyst). Up to 3 other candidates are kept as
alternatives. A step that only leads back to molecules already in the chain closes a cycle and the walk stops there:
"Cycle: tetrahydrofolate is regenerated inside the folate cycle".

**5. Beyond the pathway** (`extend`). Where the pathway runs out, the chain follows shared molecules through other
reactions, up to 4 more steps each way (`MAX_EXTENSION`), until it reaches one of these ends:

| Direction | End | Written as |
|---|---|---|
| upstream | the molecule comes in from outside the cell | "Taken up from the blood: …" |
| upstream | no library gene makes it | "Starts at …: no source among the library genes (often diet, circulation or general metabolism)" |
| upstream | a hub molecule | "Starts at …, a molecule shared by many pathways" |
| downstream | a waste or inert form: urea, urate, creatinine, a glucuronide or sulfate, hippurate, oxalate, bilirubin, mercapturate, CO2, ammonia, bile-acid conjugates, calcitroic acid | "Excreted or inert: …" |
| downstream | a molecule of central energy metabolism: acetyl-CoA, pyruvate, succinate, fumarate, 2-oxoglutarate, citrate, oxaloacetate, malate | "Enters central energy metabolism as …" |
| downstream | the product returns to a molecule already in the chain | "Recycled: … goes back into the cycle" |
| either | only proteins or complexes | "Starts from / Ends as a protein or complex" |
| either | the step limit | "Chain continues beyond this view" |

Going upstream, only a producer that is a library gene or an uptake from the blood counts: a side reaction (a drug
that releases ethanol) is not where a building block comes from. Molecules that Reactome keeps under different ids
for the same chemistry (folate polyglutamates and plain folates, stereo prefixes) are joined by name (`norm`,
`name_events`).

**Hub molecules.** Water, ATP, NAD(H), NADP(H), CoA, protons, phosphate, oxygen and the like sit in hundreds of
reactions; following them would connect every chain to every other. A molecule in more than 40 reactions
(`HUB_LIMIT`) is not followed by id (only by a narrower name search), and a fixed list of currency molecules
(`gene_trace.CURRENCY`, by ChEBI id) never links steps.

**6. What else the protein needs** (`finish`): its cofactors, and the vitamins behind them (`COFACTOR_VITAMIN`: FAD
and FMN → B2, pyridoxal phosphate → B6, cobalamin → B12, thiamine → B1, NAD → B3, biotin → B7, zinc, iron, …);
UniProt's activity-regulation text; and up to 10 regulators from OmniPath, only directed interactions onto this gene,
each marked activates, inhibits or acts on, library genes first.

## The person's calls on the chain

The shipped file has no genotypes. When the datasets are written (`explorer/export.py --lifecycles`), each person's
calls go on: `gene_trace.person_status` runs the library analysis on the person's calls (on their computer) and gives
each library gene its SNPs with genotype, function call, basis, evidence and outcome; `summarize` picks one per gene:
a SNP with an evidence-backed effect first (strongest basis first), then one with evidence of typical function, then
one whose effect has a positive or negative reading.

**The function call** comes from evidence about the variant, not from the library's wording
(`evidence/evidence_call.py`, strongest first):

| Basis | Evidence | Call |
|---|---|---|
| cpic | the CPIC allele function of a pharmacogene star allele (CYP2C19\*2: no function) | GoF, LoF, normal |
| measured | a MaveDB deep mutational scan of this protein change: the median score below 80% of the standard protein is less active, above 125% more | GoF, LoF, normal |
| curated | UniProt's curated effect of the change with a direction ("55% of wild-type activity") | GoF, LoF |
| truncating | the allele people carry stops the protein early (stop gained, frameshift, splice site) | LoF |
| curated | a curated effect without a direction | altered |
| predicted | SIFT (not low confidence) and PolyPhen both call the change damaging | LoF, worded "likely" |
| expression | GTEx: the allele raises or lowers the gene's expression in the same direction in every tissue reported | GoF, LoF, worded "more/less expressed" |
| none | nothing about function | unknown |

Protein evidence is relative to the standard protein, so the person's copies of the changed allele carry it (COMT
Met is the low-activity form however common it is). Expression is relative to the genotype most Europeans carry. A
change that breaks the protein outranks its expression. The number of copies (the dose) is how many of the effect
allele the person carries; zero copies is typical function.

The library's own wording is kept beside it as `library_function` (`gene_trace.function_call`: activity words decide,
then normal wording, then a truncating minor allele, then "altered"), and what the call means for the person
(`outcome`: positive, negative, neutral, typical, unclear, unknown) comes from the library's polarity for that trait.

## The datasets

| Dataset | One row per | Columns |
|---|---|---|
| `lifecycle_steps` | step of a gene's role | gene, role, order, section (upstream-extension, pathway, focal, downstream-extension), reaction and Reactome id, inputs, outputs, transport and the move ("cytosol → extracellular region"), the enzymes as chips (gene, in library, genotype, call, dose, outcome), alternatives |
| `lifecycle_genes` | role of a gene | gene, role, pathway and its top-level area, number of steps, how the chain starts and ends, the gene's genotype, call and outcome, cofactors, vitamins, regulation text, regulators, other pathways, and UniProt's own words for what the protein does, its diseases and where it is made |
| `gene_function` | library gene | rsID, genotype, call, dose, basis and its evidence sentence, the library's wording, common and minor alleles and the minor allele's European frequency, outcome, how many SNPs the gene has, the evidence summary, the genotype ladder, the literature |

`gene_function` is shared: the Clusters tab and Ask (`my_genes_by_function`, the function calls on every finding)
read it too.

## The tab (`lc.js`)

- **Pickers:** the gene (every gene with a chain), and its roles as buttons ("Abacavir transmembrane transport · 5
  steps").
- **Start here:** what the colours mean, why a gene's chain matters in real life (the same for everyone), and the same
  four points for the selected gene from its own data: the drugs ClinPGx links to it, its cofactors and vitamins, its
  regulators, and the tissue where GTEx sees its expression change.
- **The chain** as a left-to-right node graph: start, molecule, step, molecule, step, …, end. Steps are cards with
  their enzymes as chips; molecules are round nodes; long chains wrap into rows, with brackets over runs of steps
  from the same part (the pathway, the extension); the gene's own step is outlined and the view opens centred on it. A
  chain that ends on a molecule it passed earlier is drawn as a cycle.
- **Colours:** blue more active (GoF), green typical function, red less active (LoF); a gene outside the library is
  marked with an asterisk, and a chip shows the genotype and, for a changed gene, the dose ("ALDH2 GA ×1").
- **Route patterns:** between neighbouring steps, a note where the person's calls could make a molecule build up or
  run short: "Possible build-up of acetaldehyde: a more active step feeds a less active one", "Bottleneck around …:
  two less active steps in a row", "Lower supply of …: a less active step feeds the next one", with "Other enzymes at
  that step may make up for it" when the step has more than one.
- **The enzyme cards:** one per library enzyme on the chain: the person's call, how big the effect is, the capacity
  scale, and where to read more.

### The gene panel

```mermaid
flowchart LR
    GF["gene_function row"] --> E["Effect on the gene<br/>call, basis, evidence sentence"]
    GF --> LAD["Genotype ladder<br/>every genotype, its call and outcome,<br/>capacity where MaveDB measured it"]
    GF --> PGX["Drugs<br/>ClinPGx, strongest level first"]
    GF --> PAP["Papers<br/>with quoted effect sizes"]
    GF --> NOTE["Library note"]
```

- **Effect on the gene:** the call and the evidence it rests on, in words (for a measured change: "p.X: N% of wild-type
  function in MaveDB assays (median of K)"); a GTEx line for the person's copies of the expression allele, and a note when it
  disagrees with the activity call.
- **Evidence tiers** (`export.evidence_summary`): 1 measured protein function (MaveDB, up to 8 scores with their
  conditions), 2 curated functional effect (UniProt), 3 expression effect (GTEx: allele, copies, tissues, direction,
  strongest tissue), 4 predicted damage only (SIFT and PolyPhen), 5 none; plus the top 3 ClinPGx annotations with the
  phenotype for the person's genotype.
- **The genotype ladder** (`export.genotype_ladder`): every library genotype at the SNP from the common homozygote to
  the less common one, each with its call and what it means. Where MaveDB measured the change, an activity estimate as
  a share of the common form: each allele contributes half, the common allele 1 and the variant its measured score, so
  a heterozygote at a 40% variant sits at 70%. The person's row is marked.
- **Papers:** the literature for the SNP (`evidence/literature.json`): papers and the sentences that quote an effect.
- **The library note:** the library's own sentence for the genotype. It was written with a language model and is
  shown as a note, never as the call (the call comes from the evidence above).

## Where else the chains appear

- **The Introduction** draws the alcohol chain (ADH1B and ALDH2) with the same drawing function (`LC.other`), so every
  install shows it even before a person is added.
- **Ask:** `pathway` returns a gene's steps (from these datasets when they map the gene with 6 or more steps, else
  built live from Reactome), and `show_pathway` draws them in the answer.
- **Clusters:** a gene with a chain links to it ("has lifecycle" in the cluster rows).

## Rebuilding the file

The file is built without a DNA file and committed, so every install has the tab and the introduction's example.
`tests/test_lifecycles.py` checks that it holds no genotype. (Until 2026-11-23 it was built with XY's DNA and lived
only in `data/output`, so fresh installs had neither.)

```bash
GENES=$(python -c "import json; print(' '.join(sorted({v['gene'].split()[0] for v in json.load(open('cluster_analysis/library/snp_traits.json', encoding='utf-8')).values()})))")
python -m cluster_analysis.lifecycle.lifecycle $GENES TNF --out cluster_analysis/lifecycle/lifecycles.json   # never --dna here
python -m cluster_analysis.explorer export   # puts each person's calls on the chains
```

- Use the first word of each library `gene` field as the symbol: the rest is an alias in brackets ("AOC1 (DAO)"), and
  an alias alone can name a different protein (DAO is D-amino acid oxidase).
- TNF is listed in the library as "TNF-alpha" and needs its official symbol, so it is added by hand.
- Reactome returns 503 under load: rerun the genes that failed and merge.
- `--dna` adds one person's calls to the printed text and the file, for a look at one person; keep such a file in
  `data/output`, never in the repo.

**A one-gene trace** (`gene_trace.py`) goes further for a single gene: the reactions on both sides from Reactome and
from UniProt's catalytic activities oriented by their physiological direction (Rhea equations), the human enzymes
that act on each molecule, the regulators, and the chain patterns around the gene from the person's calls (pile-up,
bottleneck, starved, fast flow). It writes `data/output/cluster_analysis/trace_<GENE>.json` and `.md`:

```bash
python -m cluster_analysis.lifecycle.gene_trace ALDH2 --dna data/input/<file> [--depth 2]
```

## What it can't show

- **A chain is a simplification.** Metabolism is a network; the tab shows one route through it per role, picked by
  rules (new molecules, library enzymes first). The alternatives at each fork are listed, not drawn.
- **Reactome's coverage decides the chain.** Twelve library genes have no reactions there; for some others the
  mapped pathway is thin (ADRB2 has three steps), and Ask then builds its own from Reactome live.
- **A call is about one SNP.** The panel picks one SNP per gene; a gene's other variants, and variants a chip doesn't
  read, can change the picture.
- **Patterns are possibilities.** A build-up or bottleneck is what two calls in a row could mean, not a measured
  level; other enzymes at a step may make up for it, and the tab says so.
