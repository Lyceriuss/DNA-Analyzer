# Ask: how it works

Ask is the explorer's question tab. A person types a question about their own genome ("What cancers do I have to be
watchful for?", "Which medicines should I be careful with?", "How do I build muscle with my genes?") and gets an answer
that rests on the same results and public sources as the other tabs, with every figure and citation checked against
what the tools actually returned.

Two ideas shape it:

- **Ask navigates the genome as the app shows it.** It doesn't invent a second analysis. The model works through the
  explorer's own tools: it finds what the question names, reads the person's results for those items as the tabs
  hold them, draws the tabs' own views into the answer, and researches outward only where the local data stops.
- **Ask is a hub for the person's own model.** The app ships no model and no account. The person connects one: their
  Claude Code login, or their own key for Anthropic, OpenAI, Google Gemini, Mistral, OpenRouter or any
  OpenAI-compatible server. Everything that keeps answers honest (the tools, the privacy rules, the answer check) lives
  in this package and runs on the person's computer, so it holds whichever model is connected. We call that layer
  **anti-hallucination**: a model can only cite what a tool returned, and a figure must be in its source's text.

The code is `cluster_analysis/agent/` (28 modules, about 6,700 lines), served by `cluster_analysis/explorer/server.py`
and drawn by `cluster_analysis/explorer/ask.js` and `ask.css`.

| Document | Written for | Holds |
|---|---|---|
| [docs/ASK.md](../ASK.md) | people using the app | what to ask, a recorded question step by step, privacy and the law, connecting a model, cost |
| **this page** | developers | how a turn runs, every tool, the checks, the engines, the data on disk, the API |
| [ask-decisions.md](ask-decisions.md) | developers, for the history | why it is built this way: decisions D1 to D30 in the order they were made, and the open list |

Contents: [One turn](#one-turn-from-the-question-to-the-saved-answer) ·
[The system prompt](#the-system-prompt) · [The tools](#the-tools) · [Result cards](#result-cards-what-a-personal-tool-puts-on-the-screen) ·
[What is sent](#what-is-sent) · [The ledger](#the-ledger) · [The answer check](#the-answer-check-toolst_answer) ·
[Language rules](#language-rules-languagepy) · [Readings](#readings-written-once-for-everyone-picked-on-this-computer) ·
[Function calls and the DNA strip](#function-calls-and-your-dna-at-a-glance) · [Engines](#engines) ·
[Events and the HTTP API](#events-and-the-http-api) · [Sessions](#sessions-and-follow-ups) · [Cost](#cost-costpy) ·
[The page](#the-page-askjs) · [The PDF](#the-ask-report-a-conversation-as-a-pdf-reportpy) ·
[MCP](#the-mcp-server-mcp_serverpy) · [Remote MCP](#the-remote-mcp-server-with-oauth-21-remotepy) ·
[Keys and providers](#keys-and-providers) · [Concurrency](#concurrency) · [Older flows](#older-flows-kept-for-the-command-line) ·
[The public index](#the-public-index-indexpy) · [Tests](#tests) · [Files](#files-and-settings) · [Limits](#limits-and-constants)

## One turn, from the question to the saved answer

```mermaid
flowchart TB
  P[Ask tab<br/>ask.js] -->|POST /api/agent/converse| S[server.py<br/>Agent.converse: a job]
  S --> C[converse.ask]
  C --> E{Engine<br/>run.backend}
  E -->|API key| A[Anthropic Messages API loop]
  E -->|OpenAI-compatible key| O[Chat Completions loop]
  E -->|Claude Code login| CC[claude -p + MCP server]
  A & O & CC --> T[tools.call<br/>31 tools]
  T --> L[(Ledger<br/>refs and texts)]
  T --> K[(Result cards<br/>person's screen)]
  T --> V[(Views)]
  T -->|answer| CH{Answer check}
  CH -->|problems| A & O & CC
  CH -->|accepted| R[Readings, calls, DNA strip<br/>on this computer]
  R --> SV[(Session file)]
  S -.->|GET /api/agent/events| P
```

`converse.ask(question, person, session_id, emit, stop, pair)` runs one turn:

1. **The request.** The page posts the question (2 to 2,000 characters), the profile id, the conversation id for a
   follow-up, and for a child question the XX and XY profiles picked under the box. The server checks each against a
   pattern and starts a background job (`Agent.converse`); the page gets the job id at once and polls for events.
2. **The conversation.** A new session, or the saved one for a follow-up (`session.Session.load`). A follow-up for
   another profile starts a new conversation: a session belongs to one person.
3. **The context.** `tools.new_context` holds everything the turn builds: the person, Restricted mode, the ledger
   (carried over from earlier turns), the result cards, views, study findings, the plan, the answer, the lookup count,
   the trace. The question's words of four letters or more go in too: `my_cluster` uses them to pick study findings.
4. **The prompt.** For a follow-up, `Session.context` first (what came before, see [Sessions](#sessions-and-follow-ups)),
   then "New question:" and the question. The system prompt is built for the mode (`system_prompt(share)`).
5. **The engine loop.** The model calls tools; each runs here through `tools.call`. Its first call is `understand`
   (the reading and the plan, shown at once); then lookups, the person's results, views; then `answer`, which the
   check accepts or sends back. Up to 16 model steps.
6. **A finishing pass.** If the model stopped without an accepted answer (and the person didn't press Stop), the
   engine runs once more with a note listing the tools already called, whose results the check still holds, asking
   for the answer.
7. **Views added without tokens** (`auto_views`). The views the turn's results call for when the model didn't draw
   them: a nutrient's conversion steps after `my_nutrient`, a medicine after `my_medicine`, and the cluster areas the
   turn read, one network per cluster grouped by mechanism (at most 8 mechanisms).
8. **Readings** (`converse.readings`). The plain-language readings for the person's own results and for the study
   findings that name their genotype group, written once for everyone and picked here (see [Readings](#readings-written-once-for-everyone-picked-on-this-computer)).
   At most 8 result readings and 6 study readings.
9. **Calls and the DNA strip** (`attach_calls`, `genotype_hero`). Each finding gets the person's function call for
   its variants; the answer's web gets one per gene; the turn's key genes get the strip at the top of the answer.
10. **Saved.** The turn goes into `data/output/agent/sessions/<id>.json` and a `turn` event tells the page to draw it.

What the turn records: the question, Restricted mode, the reading and plan, every call with its arguments and kind,
the cards, the views, the answer, the readings, seconds, tokens (the conversation's and the readings'), the model's
name, the trace, the DNA strip, and whether the question asked for ranks.

## The system prompt

`converse.SYSTEM`, about 1,500 tokens, sent once per turn as the system prompt. In order, it tells the model to:

1. **Call `understand` first:** a one-sentence reading of the question (what a genome can and can't say about it), the
   aim, a short plan. Keep the person's goal: "what should I think about to stay lean" asks which strategies work, and
   must not become a risk question. List as areas only what it will read, as strategies only what it will search.
2. **Find what the question names** (`resolve`, `catalogue`; "paracetamol is acetaminophen").
3. **Read the person's results** with the `my_*` tools. Here the prompt has one of two sentences, by mode:
   - Restricted mode on (`BLIND`): "You never see their values: the results go to their screen and you get back only
     what kind of result was shown. Never ask for or guess their genotypes; write the summary so it holds for anyone."
   - Restricted mode off (`SHARED`): the results also come back as interpreted results, to weave into the summary.

   Each `my_*` result says what is now on the screen (`screen_has`). When that answers the question (dosing
   guidelines, ClinPGx texts for their genotypes, their scores), explain it from the public facts behind it and finish.
4. **Otherwise research,** preferring meta-analyses, trials and large studies. A strategies question is never answered
   by the person's results alone: their results say which genes matter, studies say how people with those genotypes
   respond. The prompt gives the pattern: `search_papers` for trials by genotype, `research_genotypes` with the
   strategy as topic, `read_paper` for effect sizes; "that genotype made no difference is a finding too".
5. **A cluster question:** its mechanisms that bear on it are the areas, read in one `my_cluster` call with the ids
   comma-separated; each area with notable variants gets a finding or a strategy.
6. **Draw views** where they help.
7. **Answer once, complete:** a summary whose first sentence answers the question as asked; 2-5 highlights
   (`label | value | source ref`, effects and sizes, never how common a genotype is); a plain explanation citing refs
   as the tools returned them; a link for every area and strategy; 2-4 follow-ups. Strategies are evidence ("in
   trials, carriers of … lost more weight on …"), not instructions.

Then the cross-cutting rules: say which of the person's variants drive a result; a child's parents are "the XX parent"
and "the XY parent"; every link between a result and the question's subject must come from a cited tool result, never
general knowledge; a follow-up builds on the conversation and rereads an earlier study with `read_paper(find=[...])`;
no disclaimers; about 8 lookups (budget 10, or 20 for strategies and research); independent tools called together.
Last come `language.RULE` (risk and evidence, never advice) and `language.RANK_RULE` (ranks only when asked).

With programmatic tool calling on (`DNA_AGENT_PTC=1`, API engine only), `SCRIPT_RULE` is added: the scripted lookups
are async functions inside code execution, and only what the script prints reaches the model.

The MCP server sends no `instructions` when it runs inside the Ask tab (`DNA_TURN_FILE` set), since Claude Code
already has the prompt as `--system-prompt`; other MCP clients get it as the server's instructions.

## The tools

All 31 tools are one registry, `tools.TOOLS`: name → (kind, function, JSON schema, description). The API loop, the
OpenAI-compatible loop and the MCP server all serve this registry, so the three engines see the same tools.

### Four kinds, by what goes back to the model

| Kind | Count | The model gets | The screen gets |
|---|---|---|---|
| public | 14 | the full result: facts that are the same for everyone. Every ref and text goes into the ledger | nothing directly (the trace line) |
| personal | 10 | the result's shape (which kinds of data are now on the screen), plus the interpreted results when Restricted mode is off | result cards |
| view | 5 | "shown" | one of the explorer's views, drawn in the answer |
| control | 2 | `understand`: what the check will ask of the answer; `answer`: accepted, or every problem at once | the plan; the answer |

### Every call, in `tools.call`

1. An unknown tool name is refused.
2. **The lookup budget.** Public and personal calls count: 10 a turn, 20 when the aim is strategies or research
   (`budget_of`). Past the budget the call returns "The lookup budget for this turn is used. Call answer now".
   Views and control calls are free.
3. **The record for the check.** Every lookup's arguments go into `lookup_args` (the check's "areas read"). The four
   outward tools (`search_papers`, `research_genotypes`, `recent_papers`, `read_paper`) also count in `outward` and
   keep their query, topic and find words in `outward_args` (the check's "research done").
4. **Arguments** not in the schema are dropped; a missing required one is an error back to the model.
5. **The call runs.** An exception becomes an error result ("gene failed: TimeoutError: …"), never a crash of the turn.
6. **The trace.** One line per call for the person's screen (`_trace`, `_note`): what was asked, and what came back
   ("on your screen: Cancer risk: breast; …", "3 papers: …", "no study reports results by genotype for these") or why
   it was refused. Never sent to the model.
7. **Restricted mode off:** a personal call's result also carries `results`, the interpreted form of the cards it just
   put on the screen (see [What is sent](#what-is-sent)). The study findings on those cards go into the ledger, so the
   model may cite them.
8. **The result** goes back as compact JSON with empty fields dropped at every depth, cut to 24,000 characters with a
   note (`facts.clip`).

### Public tools (14)

| Tool | Arguments | Reads | Returns |
|---|---|---|---|
| `catalogue` | none | the explorer's configs and theme graphs (`route.catalogue`) | the ids the explorer holds: clusters with their mechanisms and phases, cancer types, lab tests, nutrients, fitness tests |
| `resolve` | `text`, `kind` (any, drug, gene, condition, theme) | the term index (`terms.match`): every drug by name, generic, trade name and class; cancers; lab tests; nutrients; fitness tests; clusters, phases, mechanisms and traits; gene symbols. Typos and other languages included; Open Targets search for conditions the index doesn't name | up to 12 candidates with type, id, label, score |
| `gene` | `symbol` | UniProt (what the protein does), the theme graphs (its clusters and mechanisms), the local index (GWAS Catalog traits and variants, ClinVar records with at least one review star) | protein function, clusters, up to 12 traits ranked by study count, the strongest variants, ClinVar |
| `variant` | `rsid` | the local index (alleles and European frequency from 1000 Genomes, every genome-wide association with its effect allele and size, ClinVar), ClinPGx, function evidence | up to 10 associations and the records |
| `cluster` | `theme`, `mechanism`, `trait`, `limit` | the theme graphs (Gene Ontology, Open Targets) | without mechanism or trait: the cluster's mechanisms and traits; with one: its genes, strongest evidence first |
| `trait_variants` | `trait` | the GWAS Catalog in the local index | the traits matching the phrase and their strongest variants (12) |
| `drug` | `name` (any name: Tylenol) | CPIC recommendations (`data/reference/cpic_recommendations.json`), ClinPGx clinical annotations of levels 1A to 4 | the guidelines; up to 10 annotations, strongest level first, each with every genotype's effect (first sentence, 180 characters); the full texts go to the ledger |
| `research_genotypes` | `rsids` (up to 10), `topic` | Europe PMC through `morsels.for_variant` | per variant, up to 6 study sentences that name a genotype group and carry a number; also kept for the person's readings |
| `search_papers` | `query`, `limit` | Europe PMC (PubMed and open full texts) | papers with ids, titles, years, citations, whether the full text is open |
| `read_paper` | `pmid`, `find` | Europe PMC: the abstract; with `find`, the open full text's paragraphs that use those words (up to 9,000 characters) | first author, year, types, citations, the abstract, the matching paragraphs; all quotable |
| `recent_papers` | `query`, `since_year` (2023), `limit` (6, at most 15) | Europe PMC, newest first | each paper with its type, journal, citations and the 2 sentences that carry its finding (`evidence.pick`) |
| `pathway` | `gene` | the explorer's Gene pathway data when it maps the gene with 6 or more steps, else Reactome live (UniProt accession → the protein's reactions → each reaction's inputs and outputs) | up to 16 steps; each a Reactome ref |
| `nutrient` | `name` | `nutrition/nutrients.json` and the `nut_steps` dataset | the blood tests and the uptake and conversion steps with the genes at each |
| `trait_model` | `trait` | the person-free trait models file (`inheritance/predict.py`) | the GWAS study (people, lead variants), the EFO definition, how a child's prediction is made, and the scale's GWAS impact |

### Personal tools (10)

| Tool | Arguments | Puts on the screen |
|---|---|---|
| `my_medicine` | `name` | the guideline results for the person's genes for that drug, and a card of ClinPGx's text for the person's own genotype at each annotated variant (up to 12, strongest level first) |
| `my_medicines` | none | every gene whose result changes dosing guidance, with each drug it affects |
| `my_scores` | `domain` (cancer, lab, nutrient, fitness), `ids` | the person's genetic score per item; for cancer, the causes IARC lists for that cancer as risk factors (European Code Against Cancer, `themes/cancer_prevention.json`) |
| `my_cluster` | `theme`, `mechanism` (ids, comma-separated, up to 8) | per mechanism, how many of the person's genes are changed and which have the strongest evidence; plus study sentences naming the person's genotype group for the cluster's well-known variants |
| `my_gene` | `symbol` | the person's result for the gene across the explorer |
| `my_condition` | `name` | for conditions no score covers: how many risk alleles of the strongest associations the person carries against the European average, and any reviewed pathogenic ClinVar variant in the genes behind it |
| `my_nutrient` | `name` | the person's genetic baseline for the nutrient's blood level, and their variants at its steps (up to 10, grade A+ first) |
| `my_traits` | `about` (traits as written) | where the person's genes place them among Europeans on GWAS traits (the Biomarkers tab's 2,000+), as a scale with the genes that push it and the scale's GWAS impact |
| `my_child` | `about` | for a child of the two profiles picked under the box: trait scales, condition odds, medicine-gene types (see [Pair results](#pair-results-inheritance)) |
| `my_genes_by_function` | `function` (GoF, LoF, altered), `theme` | the person's genes with that call, one per gene, with the variant, genotype and evidence (`functions.py`; curated calls first, then two copies before one, then effects seen in more tissues) |

### Views (5)

| Tool | Draws |
|---|---|
| `show_cluster` | the cluster network around a gene or a mechanism, coloured by the person's results |
| `show_pathway` | a gene's pathway as steps (calls `pathway` first if this turn hasn't) |
| `show_medicine` | the Medicines tab's view of a drug |
| `show_nutrient` | a nutrient's uptake and conversion steps with the person's variants |
| `show_papers` | a research digest of the papers named, with their key findings |

### Control (2)

**`understand`** takes the reading, the aim (strategies, risk, explain, research, other; a free-text aim from an MCP
client is read by its words), the plan, and optionally up to 6 strategies and 8 areas. It replies with what the answer
check will hold the answer to, so the model can plan for it rather than be sent back: read every area in one
`my_cluster` call, search every strategy, and write one link per area and strategy. (A rejected answer is rewritten
whole, so saying it up front saves a full rewrite; ask-decisions D30.)

**`answer`** takes the summary, explanation, follow-ups, highlights and links, and runs [the answer check](#the-answer-check-toolst_answer).

### The tools as people see them

`explorer/ask_tools.json` gives every tool an abbreviation (its letter logo), a name and a plain description, and
the databases it reads (ids in `explorer/sources.json`). The Ask tab lights a tool's logo while it runs; Sources and
documentation lists them; the PDF names them. Its `drawn` list names what the tab draws on its own: Key figures,
Your DNA at a glance, How it ties together, Cluster areas, Sources. `tests/test_agent.py` (`DocumentedTest`) checks
that every tool has an entry and every entry a tool.

## Result cards: what a personal tool puts on the screen

Every personal tool returns cards of one shape, whichever tab's data answered (`providers.card`):

```
{provider, id, title, level, value, headline, rows: [{label, value, note, ...}], known: [...], unknown: [...],
 links: [{tab, params, label}], topic, focus, findings?, higher?, genes?, pair?}
```

- **`provider`** is the kind: cancer, lab, nutrient, fitness, theme, findings, gene, condition, medicines, trait,
  inheritance, function.
- **`level`** is how the person stands, used to order cards and pick readings: high, raised, typical, lowered, low
  (the score's internal bands: highest 10%, 75th-90th, 25th-75th, 10th-25th, lowest 10%), differs (a medicine result
  that changes guidance), unknown (no data). What the person reads is never the band: the page writes the exact
  percentile as "Top 24% · taller".
- **`value`** orders cards in a ranking (a percentile, a count). **`higher`** says which way is better for a score
  (better, worse), so the page and the model know whether "high" is good news.
- **`links`** open the matching tab with the item selected ("Open clopidogrel").
- **`topic`** is a public search topic set only from what the question matched (a named condition, drug, cancer type,
  mechanism), never from which of the person's results stand out, so a study search can't reveal anything about them.

A card's direction for the page (`_score_direction`): a medicine result that differs needs attention; a score is
favourable or not by its level and which way is better; anything else is information.

The model, with Restricted mode on, gets only `_shape(cards)`: that something was shown, the kinds (`provider`
values), and `screen_has`, plain sentences of what kind of answer is now on the screen ("the person's genetic score per
cancer type with the variants behind it and the known risk factors"), plus a note that the values are on the screen and
the public facts come from the public tools. Not the titles: a title such as "TPMT: Intermediate metabolizer" is a
result.

## What is sent

Ask needs a model, and connecting one is the person's own setup (their Claude Code login or their own key), so what
that model receives is their decision too. They set it under the Ask box: "External access to my results". The page
calls the default **Restricted mode**; the setting behind it is `share_results` in `data/output/agent/settings.json`
(`agent/settings.py`), off by default since 2026-11-26.

| Restricted mode | The model receives | The summary |
|---|---|---|
| on (default; `share_results` off) | the question; the public research the tools return; for personal tools, only which kinds of result were shown | the model's general explanation, which holds for anyone; the person's own readings are added on this computer |
| off (`share_results` on) | the same, plus for the items the question touches the person's interpreted results: a gene's type ("CYP2C9 \*1/\*1, normal metaboliser"), a score's rank and which way is better ("bottom 10% of Europeans (a higher genetic risk or level than 90%)"), the genotype a finding applies to ("PTGS2 rs20417 CC"), and the study sentences behind them | written by the model, weaving the person's results and the evidence together |

The interpreted form (`tools.interpreted`) per card: its title, kind and level; for a score, its rank in words
(`_rank`: the favourable end is "top", never an ordinal percentile); which way is better; the headline and up to 10
rows with percentiles rewritten as ranks; the first thing it can't tell; up to 6 study findings with gene, rsID,
groups, sentence and PMID.

**Never sent, in either mode:** the DNA file; genotypes outside the items a question touches; the person's name or
profile id; anything only drawn on the screen (views, readings, the DNA strip). Searches are built from public names
only (a drug, a gene, a condition the question named), never from a list that depends on the person's genotypes.
Public tools never read personal data: `tests/test_agent.py` (`TestPrivacy.test_tools_read_no_personal_data`) runs
every public tool and fails if one opens a file under `data/input` or `data/output`.

A follow-up's context (`Session.context`) never carries the person's results either; with Restricted mode off it adds
the earlier summaries, which already went to the model.

Anthropic's handling of API and Claude Code data is set out in its own terms; by default it doesn't train on it. The
other providers' terms are theirs; the privacy note under the box names the connected model and the company that runs
it (`run.company`).

### Pair results (Inheritance)

A child is worked out on this computer from two profiles picked under the Ask box (the "Inheritance" switch, then one
XX and one XY from the profiles on this computer; the same pick as the Inheritance tab's `ih_xx`/`ih_xy`), so it has no
switch of its own: Restricted mode decides, as for every result. The pick goes with the question (`pair` in
`/api/agent/converse`); `pair.pair_of` uses it when the explorer has results for that pair, else the person with the
first profile of the other sex. `my_child` (`agent/pair.py`) reads that pair's results for the traits, conditions and
gene symbols the question names, at most 8 items.

| Restricted mode | The model receives |
|---|---|
| off | for each named item: the child's band and its middle 80% and 98% ranges ("Top 24% · taller"), each parent's band, how many of the study's variants are settled, left to chance or unread, the scale's GWAS impact; for a condition or single-gene trait, the mode, how many copies each parent carries and the child's odds; for a drug gene, each parent's metaboliser type and the child's types with their odds |
| on (default) | the public part only: which traits, conditions and genes matched, their EFO definitions, the GWAS study, the HPO modes |

Never sent for a pair, in either case: an rsID, a genotype or allele letter, a star allele, a profile id or name (the
parents are "the XX parent" and "the XY parent"), or an item the question didn't name. The generic sharing path in
`tools.call` leaves pair cards out (`my_child` sends its own, narrower result), and a pair result can't be a highlight
unless it reached the model. The tab draws a child's results as the Inheritance tab does (both parents' marks, the 80
and 98 in 100 fields, odds bars for conditions and medicine genes) from numbers kept in the screen card, never sent.

**GWAS impact** travels with every trait scale (`my_traits`, `my_child`, `trait_model`): how much of the differences
between people the study's lead variants explain, its level (high 8% and over, modest 3-8%, little under 3%), its rank
among all traits, and the median and mean of all traits. It is a property of the study, the same for everyone. The tab
draws it as "How much this score says" with the level chip (`impactLine` in `ask.js`); the PDF lists it with each result.

## The ledger

`facts.Ledger` is what the tools have shown the model, and the answer check's ground truth:

| Field | Holds |
|---|---|
| `refs` | ref id → label and URL, for every source a tool returned: `PMID:…`, `ClinPGx:…`, `GWAS:GCST…`, `ClinVar:…`, `UniProt:…`, `Reactome:…` |
| `texts` | ref id → the texts the model was shown for it: abstracts, full-text paragraphs, ClinPGx annotation texts for every genotype, UniProt function, study sentences |
| `variants` | rsID → chromosome, position, alleles, European frequency (from `variant`) |
| `genes` | gene symbols looked up with `gene` |

It is saved with the session and carries over to follow-ups, so a paper read in turn 1 can be cited in turn 3 without
reading it again. With Restricted mode off, the study findings on a personal tool's cards are added too, since the
model has seen them.

## The answer check (`tools.t_answer`)

The answer arrives as one `answer` call. Every problem is reported at once, so the model fixes them in one rewrite.

| Check | What it rejects | How it decides | |
|---|---|---|---|
| Summary | an answer without a summary | the `summary` field is empty | hard |
| Research done | a strategies answer with no research behind it | aim is strategies, fewer than 2 outward lookups, and budget left | hard |
| Strategies searched | a strategy listed in `understand` but never searched | none of the strategy's words (four letters or more, minus common ones such as diet, training, intake) appear in an outward lookup's query, topic or find list (`researched`) | hard |
| Ranks | a rank the question didn't ask for, or an ordinal percentile | `language.rank_problems` on the summary and explanation | hard |
| Advice | anything that reads as clinical advice | `language.advice` on the summary, explanation and every link's finding | hard |
| Areas read | an area listed in `understand` but never read | none of the area's mechanism ids, nor its words cut to five letters, appear in a lookup's arguments (`covered`; "hormones" matches the mechanisms of that phase) | soft |
| Links | a missing web | the aim is strategies or explain, or areas or strategies were listed, and there are no links, or some listed area or strategy has none | soft |
| Link form | a malformed link | not four `|`-separated parts. A gene or ref no tool returned is dropped from the link (kept as `left_out`), not the whole link | soft |
| Citations | a ref no tool returned in this conversation | every `[PMID:…]`, `[ClinPGx:…]`, `[GWAS:…]`, `[ClinVar:…]`, `[UniProt:…]`, `[Reactome:…]` in the text must be in the ledger | soft |
| Highlights | a key figure that its source doesn't hold | see below | soft |

**Highlights** are `label | value | source`. Each must have three parts; must not be advice; must pass the rank rule
(a personal rank as "yours" when ranks weren't asked is refused). Its figures (`interpret.figures`, the numbers in the
value) must all be in the cited ref's ledger texts. A highlight sourced "yours" is the person's own result: refused
with Restricted mode on; otherwise the label's words must match one of the person's interpreted results, and the value's
figures must be in that result. At most 6 are read.

**Hard and soft.** Hard problems always send the answer back. Soft ones send it back up to twice
(`MAX_REJECTIONS = 2`); the third time the answer is kept with what didn't hold removed: unsupported citations are
cut from the text, failing highlights and links left out, and all of them listed as `dropped` (the tab and the trace
say "accepted; dropped what the tools didn't support: …"). The rejections counter covers the whole turn.

**What the accepted answer holds:** summary, explanation, up to 4 follow-ups, the highlight tiles, the web of links,
`refs` (every cited ref, highlight source and link ref, with label and URL from the ledger) and `dropped`.

The check is the same on every engine: on the API and OpenAI-compatible engines a rejection returns as a tool error;
on Claude Code the `answer` tool runs inside the MCP server and returns the same error.

## Language rules (`language.py`)

**Risk and evidence, never advice** (the user's rule, 2026-11-19). `RULE` goes into every prompt that writes text for
the person (the conversation, the readings). `advice(text)` returns the phrases that break it:

- advising phrases: "see/ask/tell/consult … your doctor, pharmacist, specialist", "get/ask for/request a (blood, lab,
  genetic) test", "you should", "you may want to", "it is wise/advisable", "make sure", "we recommend", "consider
  taking/getting/switching…", "do not take/use/exceed", "avoid taking…", "start at 5", "take no more than";
- sentences that start as an instruction: test, re-test, avoid, take, start, stop, adjust, increase, reduce,
  supplement, use, check, limit, keep, choose, switch, aim, eat, drink, monitor, follow, skip…;
- a dose (IU, mg, µg, mcg, g, per day) in a sentence that doesn't attribute it to a guideline, label, NNR, study,
  trial, cohort or group;
- verdicts on what to do: "is reasonable", "is indicated", "a good choice", "practical approach", "what to do".

A guideline is reported as a fact about the guideline ("the CPIC guideline lists a lower starting dose for this
group"), prevention as risk factors ("tobacco smoking is a known cause"). Readings that break the rule are not kept
(`categories.py`, `interpret.py`); an answer that breaks it is sent back.

**Ranks only when asked** (the user's rule, 2026-11-20). `ranks_asked` is true for a risk question or when the
question uses rank words (percentile, rank, score, compare, top, bottom, where do I stand, how high, odds, risk, prone,
likely, chance). An ordinal percentile ("the 95th percentile") is always refused; a personal "top/bottom N%" is refused
when ranks weren't asked. `rank_words` turns a percentile into what people read: the favourable end is "top" (a low
risk at the 3rd percentile is "top 3%", a high one at the 98th "bottom 2%"); 40-60 is "normal (near the European
baseline)"; a score with no better side is "highest/lowest N%". Unless asked, the person's scores are context: one
sentence at the end of the summary, the last part of the explanation.

## Readings: written once for everyone, picked on this computer

The person's result cards and study findings come with a plain reading ("Your result means …"). The model that writes
them is never told whose genome it is or which result they have: it writes a reading for **every** category a domain
has, once, from public facts, and this computer picks the person's. Writing the whole domain, never one person's
selection, keeps the choice from revealing anything (ask-decisions D14, D16).

| Module | Writes readings for | Keyed by | Cached as |
|---|---|---|---|
| `categories.py` | every single-gene CPIC result (NAT2 poor metaboliser, CYP2B6 intermediate…) with what its guidelines recommend; every item of the cancer, lab, nutrient and fitness domains in each of the five bands; a condition the question names, in each band of its risk-allele count | `med|GENE|RESULT`, `score|DOMAIN|ITEM:MARKER|BAND`, `cond|LABEL|BAND` | `cluster_analysis/cache/agent_cat_<id>.json` |
| `interpret.py` | every study sentence that names a genotype group: one reading per group the sentence names ("If you carry the C allele: …") and a takeaway kept apart from the finding | the finding's id | `cluster_analysis/cache/agent_interp_<id>.json` |

The writer is the small model: Haiku 5.5 by API key (`DNA_AGENT_SMALL_MODEL`), `haiku` on Claude Code
(`DNA_AGENT_SMALL_CC`), or the small model picked for an OpenAI-compatible provider (`models.complete_json`). Batches
of 16 categories or 18 findings. Each reading is checked before it is kept: it may use only the numbers its facts or
sentence give; a group label must be written in the sentence; and it must pass the advice check.

What the turn picks (`converse.readings`): results ordered by level (differs and high first), a typical result only
while fewer than 3 others stand out; for a named drug, the person's result for each gene its guidelines use, with its
reading, and a row for every gene the guideline uses that a chip can't read reliably ("so this result is unknown");
ClinPGx's text for the person's own genotypes, the same effect at variants inherited together merged into one row (up
to 6); then the study findings that name the person's group, from their cluster cards and from this turn's
`research_genotypes` (`morsels.apply` turns the person's genotype into the labels papers use: CT and TC, protein
letters such as RX for ACTN3 R577X, "T allele" carriers). At most 8 result readings and 6 study readings.

Each study reading gets a direction for its colour: `direction(text)` reads "reduced risk", "protective", "better
response" as favourable, and "increased risk", "toxicity", "poor response", "reduced efficacy" as needing attention.

## Function calls and "Your DNA at a glance"

Every finding row gets the person's **function call** for each of its variants (`attach_calls`), in the explorer's
words: less active (LoF), more active (GoF), changed with direction unclear (altered), typical function, no function
call. `converse.Calls` builds them from three places:

- per variant and per gene: the `gene_function` and `theme_genes` datasets (a gene's most telling call wins: LoF and
  GoF before altered before normal);
- per medicine gene: the CPIC phenotype (poor, intermediate, slow, decreased → less active; rapid, ultra, increased →
  more active; normal, extensive → typical);
- for a variant with no call: how many copies of the variant allele the genotype holds ("1 copy of T; its effect on
  the gene isn't measured"), with the alleles from the local index or, for variants it lacks, Ensembl's record
  (`sources.ensembl_vep`, cached, public ids only).

The answer's web gets one call per gene or variant it names, so its nodes are coloured.

**The DNA strip** (`genotype_hero`): up to 4 key genes of the turn (those named in the question, then the web's, then
the findings'), each with the person's headline genotype and its call: a medicine gene's star alleles and CPIC result,
else its most telling variant; and up to 6 of the gene's other variants. Built on this computer for the screen, never
sent to the model. Saved turns from before it existed get it when opened (`/api/agent/session`).

## Engines

`run.backend()` picks the engine: the provider chosen in the AI model panel when it is set up, else the first that is
(an Anthropic key, then Claude Code). `DNA_AGENT_BACKEND` forces one. The tools, the check, the readings and
Restricted mode are the same on all three: they are this package's, not the model's.

| | Anthropic API (`_engine_api`) | OpenAI-compatible (`_engine_openai`) | Claude Code (`_engine_cc`) |
|---|---|---|---|
| When | an Anthropic key: typed in the tab, `ANTHROPIC_API_KEY`, or remembered | a provider chosen in the panel with its key saved: OpenAI, Google Gemini (its OpenAI-compatible endpoint), Mistral, OpenRouter, or a custom base URL | no key, and the `claude` command line is found (`DNA_CLAUDE_CLI`, PATH, or the VS Code extension's copy) |
| Model | `claude-sonnet-5-5` (`DNA_AGENT_CONVERSE_MODEL`), effort medium | picked by the person from the provider's own `/models` list; never assumed | `sonnet` (`DNA_AGENT_CONVERSE_CC`), effort medium |
| Loop | Messages API, ours: up to 16 steps, 8,000 output tokens a step, prompt caching on | Chat Completions with function tools, ours: up to 16 steps, 8,000 output tokens | Claude Code's own loop, with only our tools over MCP |
| Tools | `tools.schemas()` | the same, as function tools; `additionalProperties` removed (Gemini rejects it) | the MCP server (`mcp_server.py`) |
| A rejected answer | a tool result with `is_error` | a tool message starting "Error:" | the MCP tool's error |
| Tokens and cost | from each response's usage | tokens only (no price table for other providers) | from the stream: the latest usage per message, then the closing `result` event's totals |
| Transport | the `anthropic` SDK, 4 retries | plain HTTPS through urllib, waits on 429 and 5xx; no SDK | a subprocess |

**Claude Code in detail.** The engine writes the turn's context to `data/output/agent/sessions/<id>.turn.json` (the
person, the mode, the ledger, the cards, views, findings, plan, answer, counters, trace, the question) and starts:

```
claude -p --output-format stream-json --verbose --tools "" --mcp-config {dna: python -m cluster_analysis.agent mcp,
  env DNA_TURN_FILE=<turn file>} --strict-mcp-config --allowedTools mcp__dna__<each tool> --permission-mode dontAsk
  --no-session-persistence --model sonnet --effort medium --system-prompt <the prompt>
```

No built-in tools (`--tools ""`), no other MCP servers (`--strict-mcp-config`), no prompts for permission, nothing
saved in Claude Code's history. The prompt goes in on stdin. Every tool call runs in the MCP server process, which
reads and rewrites the turn file around each call, so the person's results reach the tab through the file and never
pass through Claude. The engine reads the stream for the plan, tool calls and views as they happen; at the end it reads
the turn file back and deletes it. It runs on the person's Claude plan: the tokens count against the plan, and the
dollar figure shown is what the same turn would cost on the API.

**Programmatic tool calling** (`DNA_AGENT_PTC=1`, a prototype on the API engine): the seven read-only lookups in
`tools.SCRIPTED` (gene, variant, cluster, trait_variants, search_papers, research_genotypes, recent_papers) can only
be called from a script the model writes inside Claude's code execution (`code_execution_20260120`); the script keeps
what matters and prints it, and only the printout enters the model's context. Personal tools, views, `understand` and
`answer` stay direct, so what reaches the screen and the check is unchanged.

## Events and the HTTP API

A question runs as a job in the server (`server.Agent`); the page polls `GET /api/agent/events?job=J&after=N` and
draws each event as it arrives. A job keeps every event, so a window that was closed, reloaded or opened later attaches
to a question still running, or finished in the last hour (`status.active`), instead of losing it.

| Event | Sent when | Holds |
|---|---|---|
| `start` | the turn begins | session id, question |
| `understood` | `understand` returns | the reading and plan (aim, areas, strategies) |
| `tool` | a tool is called | name, arguments, kind; `via: script` under programmatic calling |
| `tool_done` | it returns | ok, or the first 200 characters of the error |
| `view` | a `show_*` tool draws | the view's data |
| `usage` | after each model step | tokens so far, split as billed, and the API price |
| `step` | the finishing pass, readings being written | which step, the sources in use |
| `turn` | the turn is saved | session id and turn index |
| `error` | the turn failed | the message |

The events reply also has `done` and, once done, the saved turn.

| Route | Method | Does |
|---|---|---|
| `/api/agent/status` | GET | the engine, the model and its company, every provider and whether it is ready, the settings, the pairs with results, the active questions |
| `/api/agent/converse` | POST | starts a turn: `question`, `person`, `session`, `pair` |
| `/api/agent/events` | GET | the job's events after N |
| `/api/agent/stop` | POST | asks a job to stop (checked between model steps; Claude Code is killed) |
| `/api/agent/session` | GET | a saved conversation |
| `/api/agent/sessions` | GET | the 30 most recent conversations: id, person, first question, turns |
| `/api/agent/report` | GET | a conversation or one turn as a PDF |
| `/api/agent/settings` | POST | sets `share_results` (Restricted mode) |
| `/api/agent/key` | POST | an Anthropic key (`sk-ant-…`), kept in memory, saved encrypted when "remember" is ticked |
| `/api/agent/provider` | POST | the provider, its key, the model and small model, a custom base URL |
| `/api/agent/models` | POST | a provider's own model list |
| `/api/agent/forget` | POST | deletes a provider's saved key |
| `/api/agent/quick`, `/ask`, `/answer`, `/fill` | | the older flows (see [Older flows](#older-flows-kept-for-the-command-line)) |

Every `/api/agent/*` route refuses a request whose Host header isn't this machine (`Handler._local`: 127.0.0.1,
localhost, or an address listed in `DNA_ALLOW_HOSTS`), and every POST must carry the page's `X-GX` header, which a
page on another site can't send without a CORS preflight this server never answers. No route returns a key: the
status says only whether one is set.

## Sessions and follow-ups

A conversation is `data/output/agent/sessions/<id>.json`, id `YYYYMMDD-HHMMSS-xxxxxx` (anything else is refused before
a file is opened). It holds the person, the turns and the ledger; it is written to a temporary file and moved into
place, so a crash can't leave half a file.

What a follow-up sends the model (`Session.context`): "The conversation so far (the person's own results were shown to
them, not to you)", then per earlier turn the question, the model's reading, the tools it used with their public
arguments (up to 20), its explanation and the follow-ups it suggested; with Restricted mode off, its summary too.
Never the person's results, the readings picked for them, or anything shown only on their screen. "Ask about this" on
a study or a gene sends that item's public id with the question, as if the person had typed it.

## Cost (`cost.py`)

Each turn records its tokens split the way they are billed, and their price on the API:

| Model family | Input | Output | Cache read | Cache write (5 minutes) | Cache write (1 hour) |
|---|---|---|---|---|---|
| Sonnet | $2.00 | $10.00 | $0.10 | 1.25 × input | 2 × input |
| Haiku | $0.10 | $0.50 | $0.01 | 1.25 × input | 2 × input |
| Opus | $4.00 | $20.00 | $0.20 | 1.25 × input | 2 × input |

Per million tokens (Claude API reference, November 2026). Claude Code writes its cache for an hour, the API for five
minutes by default; the split comes from the response when it gives it.

**Measured** (three questions on Claude Code, 2026-12-16; ask-decisions D30): $0.12-0.21 a question. The recorded
demo question ("What cancers do I have to be watchful for?", NA12878) took 170 s and $0.12: 12 tool calls, 78,859
cache-read tokens, 17,897 cache-write, 3,830 output, 10 fresh input.

**Why cache reads dominate.** Every model step resends the prefix: on Claude Code 12,550 tokens, of which 5,682 are
Claude Code's own, about 1,500 the system prompt and about 4,600 the 31 tool schemas. A turn makes 5-25 steps, so the
prefix is most of its cache reads. What holds the cost down: prompt caching, compact tool results (empty fields
dropped, 24,000-character cap), the lookup budget, a short follow-up context, readings written once for everyone, the
system prompt sent once (not also as MCP instructions), and `understand` telling the model up front what the check
wants, since a rejected answer is rewritten whole.

## The page (`ask.js`)

The Ask tab is about 1,100 lines of plain JavaScript (`ask.js`), its styles (`ask.css`) and a three-line template
(`ask.html`), built into the explorer page by `build.py`. Its parts:

- **The box and its switches:** the profile, "External access to my results" (Restricted mode) with the folded note
  on consent above it, the Inheritance switch with its XX and XY pickers (`pickPair`), and the AI model panel
  (`keyBox`: provider, key, model from the provider's list, small model).
- **While it runs** (`follow`): the reading and plan, the Tools group with each tool's letter logo lit while it runs,
  the sources in use, the running token count and price (`tokLine`). Stop is always there.
- **The answer** (`answerBox`, `turnBox`), top to bottom: the summary with linked citations (`prose`); Key figures
  (`tilesBox`); Your DNA at a glance (`heroBox`, genotypes coloured by their call); How it ties together (`webBox`, the
  web of links); the person's readings (`yoursBox`); score cards (`scoresBox`), trait scales (`traitBox`), a child's
  results (`childBox`, `childScale`, `oddsBar`), function calls (`functionBox`); the views (`clusterView`,
  `pathwayView`, `nutrientView`, `papersView`, `areasView`); the explanation; sources; follow-ups as buttons.
- **The chain:** every call with its trace line, the plan, and what the check sent back.
- **Save as PDF** beside every question, "Conversation as PDF" beside New (`pdfLink`).
- **Ranks** on the page are written with `rankWords` like the server's, so "Top 24% · taller" reads the same
  everywhere.

The Introduction tab's Ask step replays a recorded turn (`explorer/ask_demo.json`, NA12878, a public 1000 Genomes
sample) with the same drawing functions, so the demo shows what the tab shows. Re-record it when the answer format
changes.

## The Ask report: a conversation as a PDF (`report.py`)

Every answer has "Save as PDF" beside its question, and a conversation of several questions "Conversation as PDF"
beside New (`GET /api/agent/report?session=ID[&turn=N]`, or `python -m cluster_analysis.agent.report ID [--turn N]`).
A follow-up builds on the questions before it, so a question's PDF holds the conversation up to and including it, each
follow-up marked as one. The PDF is made on this computer from the saved conversation (no model is called, nothing is
sent) and downloaded by the person; its first page and every footer say it holds personal genetic results. Per
question:

1. the question, the model, Restricted mode, time and tokens; how the question was understood (reading, aim, plan);
2. the answer: the summary (with linked citations), key figures with their sources, how it ties together (area,
   genes, studies, finding), the evidence in more detail;
3. the person's readings (picked locally) and the results the turn put on their screen, older percentiles rewritten
   in the explorer's words ("Bottom 45% · lower", `report.ranked`);
4. **the chain**: every tool called, in order, with its letter logo and kind, the arguments it was called with, what
   came back or why the answer check sent it back, and the databases it read; then those databases and APIs with
   who runs them and their links (`explorer/ask_tools.json` "sources", `explorer/sources.json`);
5. the sources the answer cites, the drawings it made (listed; open the conversation to see them), follow-ups.

The font is one already on the computer (DejaVu Sans from matplotlib, Segoe UI, or the system DejaVu), else
Helvetica with the few symbols it lacks written out. reportlab ships with the app (`requirements.txt`). Text is cut
before its formatting goes on, never inside it, and the model's **bold** and paragraphs are kept.
`tests/test_report.py` builds them from a made-up conversation, a follow-up included.

## The MCP server (`mcp_server.py`)

`python -m cluster_analysis.agent mcp` serves the 31 tools over stdio. The Ask tab starts Claude Code with it; any MCP
client can use it the same way. Each tool's schema is `tools.py`'s own, parameter descriptions and enums included (the
one the SDK derives from a function signature has none). The answer check runs inside the server's `answer` tool, so
it holds whichever model is connected. MCP clients don't enforce the answer schema, so `answer.shape` checks it as part
of the validation.

- **In the Ask tab** (`DNA_TURN_FILE` set): the turn file is the shared context, read before and written after every
  call; no `instructions` are sent.
- **On its own:** `DNA_PERSON` names the profile the personal tools read; their results are kept in
  `data/output/agent/mcp_turn.json`; the system prompt is the server's instructions. For Claude Code:
  `claude mcp add dna-research -- python -m cluster_analysis.agent mcp` from the repo root.

## The remote MCP server, with OAuth 2.1 (`remote.py`)

`python -m cluster_analysis.agent remote [--host 127.0.0.1] [--port 8765] [--public-url URL]` serves the **public**
tools only (`tools.PUBLIC`: genes, variants, clusters, drugs, papers, pathways, nutrients) over Streamable HTTP at
`/mcp`, for MCP clients on other machines. No personal tool, no view and no person sits behind it, so nothing about
anyone's genome can be reached through it; each call gets a fresh context (its own lookup budget and ledger).

It follows the MCP authorization specification:

- **Discovery.** An unauthenticated request gets 401 with a `WWW-Authenticate` header pointing to the OAuth Protected
  Resource Metadata (RFC 9728, `/.well-known/oauth-protected-resource/mcp`), which names the authorization server.
- **Tokens** need the scope `dna.research` and must be issued for this server's own URL (RFC 8707 resource
  indicators, `validate_token_resource`).
- **Built-in sign-in** (default): an authorization server in the process, from the MCP SDK's
  `OAuthAuthorizationServerProvider`. OAuth 2.1 with PKCE (S256), dynamic client registration (RFC 7591), a sign-in page
  at `/login` guarded by `DNA_OAUTH_PASSWORD` (a random one is printed when unset), single-use codes (5 minutes),
  access tokens for an hour, rotating refresh tokens for 30 days, revocation. Tokens live in memory: a restart signs
  everyone out. Meant for demos and one operator.
- **External identity provider:** with `DNA_OAUTH_ISSUER` and `DNA_OAUTH_JWKS_URL` (and `DNA_OAUTH_AUDIENCE`, default
  the server's `/mcp` URL) the server is a resource server only and accepts JWTs from that provider (Microsoft Entra ID,
  Auth0, Amazon Cognito, Keycloak, Google), checked against its published keys, issuer, audience and expiry.

`tests/test_remote_mcp.py` runs the whole flow against a real server: discovery, registration, PKCE, sign-in, the token
exchange (and that a code works once), an MCP session with the bearer token listing exactly the public tools, and the
refusal of a wrong password and of a made-up token.

## Keys and providers

**The Anthropic key** comes from `ANTHROPIC_API_KEY`, or from `data/output/agent/api_key`, which the tab writes when
"remember" is ticked (`keystore.py`): on Windows encrypted with DPAPI for the current Windows user (only this account on
this computer can read it; a copied file is useless), on Linux and macOS a file only its owner can read (mode 600;
protected by permissions, not encrypted). A plain-text key from an older version is rewritten in the protected form
when read. Otherwise the server keeps the key in memory for the session.

**Other providers** (`models.py`): OpenAI, Google Gemini, Mistral, OpenRouter, and a custom OpenAI-compatible server
by its base URL (which may run without a key, such as a model served on the person's own machine). Each key is saved
the same way, one file per provider (`api_key_<provider>`), or read from `OPENAI_API_KEY`, `GEMINI_API_KEY`,
`MISTRAL_API_KEY`, `OPENROUTER_API_KEY`. The model and the small model are picked from the provider's own list; a
model name must look like a model id. `chat` runs one step of the tool loop; `complete_json` asks for one structured
answer (the schema in the instructions, the reply parsed and its required keys checked, retried once), used by the
readings and the question router. `tests/test_models.py` runs the loop against a stand-in server on localhost.

## Concurrency

- **A question** is a background thread in the server; asking returns a job id at once. Several conversations can run
  (one per window); the older research flow runs one at a time.
- **The server** is a `ThreadingHTTPServer`: the page and its data are served while a question runs.
- **Claude Code** runs as its own process and the tools as another (the MCP server); they share the turn through a file.
- **Within a model step** the tool calls run in order: they are local and take milliseconds, and the slow ones (Europe
  PMC) are cached.
- **Readings** are written in batches; study findings for a cluster's well-known variants are researched in a
  background thread (`morsels.prefetch`) so the next question finds them cached.

## Older flows, kept for the command line

Two earlier designs are still in the package. The Ask tab uses neither; both are candidates for removal (docs/TODO.md).

**The research agent** (`run.py`, `facts.py`, `answer.py`): the first, stricter design. The model never sees a
genotype. It researches from public facts only (Claude Opus 5.5, adaptive thinking, effort high; `DNA_AGENT_MODEL`,
`DNA_AGENT_EFFORT`) and writes its answer as a **template**: for each variant it picks, what carrying 0, 1 or 2 copies
of the effect allele means. This computer then reads the person's calls for those variants and shows the reading that
applies (`answer.fill`), with no network call; one run serves every profile. `answer.validate` rejects, up to 5 times:
a variant not looked up with `variant()` or with an effect allele that isn't one of its two (with a hint when it is on
the other strand); anything but exactly one reading each for 0, 1 and 2 copies; a ref no tool returned; a quote that
isn't word for word in what a tool returned; a percentage or fold change in none of the texts its sentence cites. The
loop streams with thinking summaries, runs up to four tool calls in parallel, stops at 40 steps, and logs every step
to `data/output/agent/runs/<id>.jsonl` (no personal data). About $1 a question.

**The quick answer** (`quick.py`, `terms.py`, `route.py`): no model in the answer at all. `terms.match` finds what the
question names, `terms.kind` the shape of answer wanted and what it asks that can't be known (mortality, timing), the
providers read the person's cards, `evidence.studies` finds the strongest studies for the topics the question named,
and rules write a verdict. `route.py` lets Haiku read the question first when a model is connected.

Commands: `python -m cluster_analysis.agent ask "QUESTION" --person XY`, `quick`, `fill ANSWER_ID --person XY`, `list`.

## The public index (`index.py`)

Bulk lookups use `cluster_analysis/cache/agent_index.sqlite` (`DNA_CACHE_DIR` moves it), built from public files by
`python -m cluster_analysis.agent index` (a few minutes, about 470 MB, ignored by git):

| Table | From | Holds |
|---|---|---|
| `gwas` | `gwas_associations_ontology.zip` (GWAS Catalog) | associations at p ≤ 5e-8, one row per SNP, trait and study: effect allele, odds ratio or beta and direction, allele frequency, sample, paper |
| `genes` | the same | the genes each SNP is mapped to |
| `clinvar` | ClinVar | records that say something about a variant's effect (pathogenic, risk factor, drug response, protective, association) with review stars |
| `sites` | the 1000 Genomes site list (`genome/build.py`), plus `index --vep` | each SNP's GRCh38 position, its two alleles, the European allele frequency; `--vep` adds variants earlier Ensembl VEP runs cached, so popular candidate-gene variants that are neither GWAS hits nor in ClinVar (PPARGC1A rs8192678) can be read too |

Lookups that need the network (UniProt, Europe PMC, ClinPGx, Open Targets, Reactome, Ensembl) are cached in
`cluster_analysis/cache` like the other packages' lookups, with waits on 429 and 503 (`sources.py`), and most ship with
the app's knowledge bundle. Ask's own readings and searches are left out of the bundle.

## Tests

| File | Checks |
|---|---|
| `tests/test_agent.py` | `TestPrivacy`: no public tool opens a file under `data/input` or `data/output`; inputs are checked against the schemas. `TestLoop`: a tool call, a rejected answer, then an accepted one, on a stand-in client. `PairTest`: Restricted mode sends the public part only; with it off only interpreted results; the picked pair; only what was asked; `trait_model` opens no personal file; the generic sharing path skips pair cards. `TraitsTest`: restricted and open. `FunctionCallsTest`: order and privacy. `DocumentedTest`: every tool in `ask_tools.json`. `TestValidate`, `TestFill`: the older research agent's check and fill |
| `tests/test_models.py` | the OpenAI-compatible loop against a stand-in server on localhost |
| `tests/test_report.py` | the PDF from a made-up conversation, a follow-up included |
| `tests/test_remote_mcp.py` | the OAuth flow and the public-only tool list of the remote server |

## Files and settings

| Path | In git | Holds |
|---|---|---|
| `cluster_analysis/agent/*.py` | yes | the package |
| `cluster_analysis/explorer/ask.js`, `ask.css`, `ask.html` | yes | the tab |
| `cluster_analysis/explorer/ask_tools.json` | yes | each tool's letter logo, name, description and sources |
| `cluster_analysis/explorer/ask_demo.json` | yes | the recorded NA12878 turn the Introduction replays (a public sample) |
| `cluster_analysis/cache/agent_index.sqlite` | no | the public index |
| `cluster_analysis/cache/agent_cat_*.json`, `agent_interp_*.json` | no | the readings written for everyone |
| `cluster_analysis/cache/` (other) | no | public lookups (Europe PMC, UniProt, Reactome, …) |
| `data/output/agent/settings.json` | no | Restricted mode, the provider, the models, a custom base URL |
| `data/output/agent/sessions/` | no | conversations: questions, plans, calls, results shown, answers (personal) |
| `data/output/agent/api_key`, `api_key_<provider>` | no | remembered keys (DPAPI on Windows) |
| `data/output/agent/mcp_turn.json` | no | the stand-alone MCP server's results |
| `data/output/agent/answers/`, `fills/`, `runs/` | no | the older research agent's templates, per-person fills (personal) and step logs |

| Variable | Default | Sets |
|---|---|---|
| `DNA_AGENT_BACKEND` | none | forces the engine: `api`, `claude-code`, `openai` |
| `DNA_AGENT_CONVERSE_MODEL` | `claude-sonnet-5-5` | the conversation's model on the API |
| `DNA_AGENT_CONVERSE_CC` | `sonnet` | the conversation's model on Claude Code |
| `DNA_AGENT_SMALL_MODEL` | `claude-haiku-5-5` | the readings' model on the API |
| `DNA_AGENT_SMALL_CC` | `haiku` | the readings' model on Claude Code |
| `DNA_AGENT_PTC` | off | programmatic tool calling on the API engine (prototype) |
| `DNA_AGENT_MODEL`, `DNA_AGENT_EFFORT`, `DNA_AGENT_CC_MODEL` | `claude-opus-5-5`, `high`, `opus` | the older research agent |
| `DNA_CLAUDE_CLI` | found | the Claude Code command line |
| `DNA_TURN_FILE` | set by the engine | the MCP server's shared turn |
| `DNA_PERSON` | none | the profile a stand-alone MCP server reads |
| `DNA_CACHE_DIR` | `cluster_analysis/cache` | where the index and lookups live |
| `DNA_OAUTH_PASSWORD`, `DNA_OAUTH_ISSUER`, `DNA_OAUTH_JWKS_URL`, `DNA_OAUTH_AUDIENCE` | | the remote MCP server's sign-in |
| `DNA_ALLOW_HOSTS`, `DNA_BIND_HOST` | none, `127.0.0.1` | serving the explorer to another device (a VPN address); everyone who can reach it sees every person's results |

## Limits and constants

| What | Value | Where |
|---|---|---|
| Model steps a turn | 16 (plus one finishing pass) | `converse.MAX_TURNS` |
| Output tokens a step | 8,000 | the engines |
| Lookups a turn | 10; 20 for strategies and research | `tools.CALL_BUDGET`, `DEEP_BUDGET` |
| Outward lookups before a strategies answer | 2 | `tools.MIN_OUTWARD` |
| Soft rejections before what failed is dropped | 2 | `tools.MAX_REJECTIONS` |
| A tool result | 24,000 characters | `facts.MAX_CHARS` |
| Strategies and areas in a plan | 6 and 8 | `t_understand` |
| Highlights read, links read, follow-ups kept | 6, 12, 4 | `t_answer` |
| Result readings and study readings shown | 8 and 6 | `converse.readings` |
| Key genes in the DNA strip | 4, each with up to 6 other variants | `genotype_hero` |
| Items in a child question | 8 | `pair.ITEMS` |
| Question length | 2 to 2,000 characters | `server._agent_post` |
| Conversations listed | 30 | `session.listing` |
| A finished question stays attachable | 1 hour | `Agent.status` |
| Reading batches | 16 categories, 18 findings | `categories.BATCH`, `interpret.BATCH` |
