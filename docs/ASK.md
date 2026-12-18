# Ask: question your genome in your own words

<p align="center"><img src="media/ask-working.png" width="100%" alt="Ask at work on 'What cancers do I have to be watchful for?': how the question was understood, the plan, every step so far, and the databases and tools lit while in use"></p>
<p align="center"><sub>Ask at work, from the recorded run in the app's Introduction tab (NA12878, a public 1000 Genomes sample).</sub></p>

Ask is the part of DNA-Analyzer you talk to. You type a question the way you would ask a person, "What cancers do I
have to be watchful for?", "Does my CYP2C19 type matter for any medicine?", "How tall would a child of ours be?", and
the answer comes from two places only: what the app has already worked out about your genome, and the public research
it reads. Not from a language model's memory.

It does that by being a **hub**. The app has no AI of its own and no account. You connect the model you already use
(your Claude Code login, or your own key for Anthropic, OpenAI, Google Gemini, Mistral, OpenRouter or any
OpenAI-compatible server), and the app gives that model 31 tools to work through, and nothing else. The model
understands the question, decides what to look up, and writes the answer. The app holds the data, the privacy rules
and an **anti-hallucination check** that every answer must pass before you see it.

Everything else in DNA-Analyzer works without a model. Ask is the way to navigate it all at once.

## Contents

- [What you can ask](#what-you-can-ask)
- [How a question is answered](#how-a-question-is-answered)
- [One question, step by step](#one-question-step-by-step)
- [What an answer holds](#what-an-answer-holds)
- [Anti-hallucination: the answer check](#anti-hallucination-the-answer-check)
- [Risk and evidence, never advice](#risk-and-evidence-never-advice)
- [What your model receives](#what-your-model-receives)
- [Privacy and the law](#privacy-and-the-law)
- [A child of two profiles](#a-child-of-two-profiles)
- [Save as PDF](#save-as-pdf)
- [Connect your model](#connect-your-model)
- [What it costs](#what-it-costs)
- [The tools](#the-tools)
- [What Ask can't do](#what-ask-cant-do)
- [For developers](#for-developers)

---

## What you can ask

Anything the explorer can show, and the research behind it. Some examples, by area:

| Area | Questions | What Ask reads |
|---|---|---|
| **Cancer** | "What cancers do I have to be watchful for?" · "Why is my lung cancer score higher?" · "Do I carry anything in BRCA1 or BRCA2?" | your polygenic scores for nine cancers (PGS Catalog), ClinVar records, the variants behind each score, IARC and the European Code Against Cancer for known causes |
| **Medicines** | "Which medicines does my CYP2C19 type matter for?" · "What do the guidelines say about statins and my SLCO1B1 type?" · "Is paracetamol handled differently in my body?" | your star alleles and metaboliser types, CPIC and DPWG guidelines, ClinPGx findings graded A+ to C, ChEMBL |
| **A gene or a variant** | "Why should I care about MTHFR?" · "What does rs1801133 do?" · "Which of my genes are less active?" | UniProt, Reactome pathways, GWAS associations, ClinVar, your call and how it was read (measured or imputed, with its confidence) |
| **Traits and biomarkers** | "Where do my genes put my LDL cholesterol?" · "Am I built for endurance or for sprint?" · "What about my sleep timing?" | where you stand on 2,000+ GWAS Catalog traits, as "Top 24% · taller", with the genes that push each one and how much the score can say |
| **Nutrition** | "What does my genome say about vitamin D?" · "How do I convert omega-3?" | the nutrient's uptake and conversion steps, your variants at each, your genetic baseline, the Nordic Nutrition Recommendations |
| **Fertility** | "What do my genes say about my age at menopause?" · "Which of my genes act in the menstrual cycle?" · "What does research say about FSHR and egg reserve?" | the female and male fertility themes gene by gene, your place on the reproductive trait scales (age at menopause, age at first period, endometriosis, PCOS, SHBG, testosterone), and the studies behind them |
| **Research** | "What do studies say lowers homocysteine in people with my MTHFR type?" · "What's the newest research on APOE?" | Europe PMC: all of PubMed and the open full texts, searched with public names, read paragraph by paragraph, reported as what the studies measured |
| **Family** | "What would a child of these two profiles inherit?" · "How tall would a child of ours be?" | the Inheritance tab's forecast for the pair: each trait's likely place and range, conditions and medicine genes as odds |

Badly framed questions are fine. "Which cancer is most likely to kill me?" is understood as what a genome can speak
to, inherited predisposition, and the answer says up front what it can't: whether a cancer will happen, or how it
would end.

The Fertility tab's own estimates (the chance of a baby by age, the menopause estimate with your answers, period pain)
are computed in that tab from your answers, which stay in your browser; Ask doesn't read them. It reads the genetic
side: the scores, the genes and the research.

Follow-up questions continue the conversation, and every answer suggests a few.

## How a question is answered

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/ask-dark.png">
  <img src="media/ask-light.png" width="100%" alt="How Ask answers a question. On your computer: your question, the tools that answer from the public research and your results (14 research tools, 10 that read your results, 5 that draw the app's views), the check, and your answer. In your model: understanding the question, asking the tools, writing the answer. A failed check sends the answer back to be rewritten. Restricted mode is on by default">
</picture>

1. **Understand.** The model's first call says what it took the question to mean, what a genome can and can't say
   about it, the aim (explain, risk, strategies, research), the areas it will cover, and a plan. It is on your screen
   at once, before any lookup.
2. **Find the names.** A drug by any name or spelling (Alvedon, Panodil, paracetamol), a gene, a lab test, a
   condition, a mechanism: matched to what the explorer holds.
3. **Read your results.** The tools that read your results put them on your screen as the explorer's own cards.
4. **Research.** When your results and the app's data don't settle it, the model searches the literature, reads the
   papers it finds, and looks for study sentences about a genotype group.
5. **Draw.** The explorer's views go into the answer: a gene network, a pathway, a medicine, a nutrient's steps, a
   research digest.
6. **Answer.** A summary, key figures with their sources, how the findings tie together, the evidence in more detail,
   follow-up questions.
7. **Check.** The app checks the answer against everything the tools returned in this conversation. A failure goes
   back to the model with every problem listed at once.
8. **Readings.** On your computer, the app picks the plain-language readings for your result cards, written once for
   everyone and stored with the app, so nothing about you is needed to write them.

A question gets **10 lookups**, **20** when it asks for strategies or research. Every call is checked against its
schema before it runs, and every result is recorded in the turn's ledger, the list the check reads.

## One question, step by step

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/ask-turn-dark.png">
  <img src="media/ask-turn-light.png" width="100%" alt="One recorded Ask turn for NA12878: the question, how it was understood, the plan; twelve calls in order (reading the question, her cancer scores, inherited risk, three variant lookups of which one had no public facts, four paper searches, BRCA2, the checked answer); the answer's summary; 170 seconds and $0.12">
</picture>

The recording that replays in the app's Introduction tab, a real run for NA12878, a woman from the 1000 Genomes
Project whose genome is public for research. A few things to notice in it:

- **The plan came first.** Four steps, on screen before any lookup: scores, inherited conditions, the genes behind a
  raised score, then the answer.
- **A failed lookup stayed failed.** rs17487514 (near CHRNB4) is not in the local index, so the tool said there were
  no public facts for it. The answer then says "this lookup did not return a lung-specific effect size for these
  variants, so the level comes from your combined score", instead of supplying a number from memory.
- **The research was outward.** Four searches of Europe PMC, on lung cancer and basal cell carcinoma, each with the
  outside factors that move them (smoking, radon, sunburn).
- **It checked what a score can't see.** BRCA2 was read and is typical; the answer adds that BRCA1 and the Lynch
  syndrome genes were not examined, and that reading a chip is not sequencing.
- **10 lookups, the budget for a question.**

The answer itself, as the app draws it:

<details>
<summary><b>The whole answer</b> (a tall image)</summary>
<p align="center"><img src="media/ask-answer.png" width="100%" alt="The full answer for NA12878: the summary, two key figures with their GWAS studies, the evidence in more detail with PubMed citations, her nine cancer scores as Top/Bottom N% scales with the variants behind them, the readings marked worth attention or favourable, the eight sources, and the time, tokens and cost"></p>
</details>

## What an answer holds

- **How the question was understood:** what it was taken to mean, what a genome can and can't say about it, and the
  plan.
- **A short summary**, two to four sentences, then the **key figures**, each tied to its source (a GWAS study, a
  PubMed id, or one of your results).
- **How it ties together:** each area of the question with your genes behind it, the studies, and the finding.
- **The evidence in more detail**, with every citation linked.
- **Your own results** for what the question touched, as the explorer draws them: "Top 24% · taller", "CYP2C19
  \*1/\*2, intermediate metaboliser", the trait scales with the genes that push them, your genotypes coloured by what
  they do.
- **The explorer's views** drawn into the answer.
- **Readings** of your results, marked worth attention or favourable, with a link into the tab they come from.
- **Every step it took:** the tools, in order, with what each returned, and the Sources and Tools panel, where each
  database and tool lights up while in use and stays outlined once read.
- **Time, tokens and cost.**
- **Save as PDF.**

## Anti-hallucination: the answer check

Ask a general chatbot about your DNA and it answers from memory. It can invent a gene's effect, a figure, or a study
that doesn't exist, and nothing on the page tells you which sentence that was. In Ask the model can only use what the
tools returned in this conversation, and the app checks every answer before you see it:

| Check | Sends the answer back when | |
|---|---|---|
| Summary | the two-to-four-sentence summary is missing | always |
| Research done | a "what can I do" answer comes before two searches of the literature, or names a strategy it never searched | always |
| Ranks | a "Top N%" is one the question didn't ask about, or is written the wrong way round | always |
| Advice | anything reads as clinical advice | always |
| Areas read | it skips an area its own plan said it would cover | twice, then dropped |
| Citations | it cites a source no tool returned in this conversation | twice, then dropped |
| Key figures | a figure is not in the source it cites, or not in the result of yours it names | twice, then dropped |
| Links | a link between findings is missing its area, genes or sources | twice, then dropped |

A rejected answer goes back with every problem listed and is rewritten whole. The first four always send it back.
After two rounds on the others, the answer is kept with the unsupported citations and figures removed, and the
removals are listed as dropped on the page, so you see what didn't hold up.

The check runs inside the app's `answer` tool, so it holds whichever model is connected: Claude, GPT, Gemini or a
model on your own server face the same rules.

## Risk and evidence, never advice

Ask speaks the way the rest of the app does: what a genotype means for a risk, an exposure or a response, and what the
studies found. It does not tell anyone what to do. A guideline is reported as a fact about the guideline ("CPIC
recommends an alternative for poor metabolisers"); prevention appears as the risk factors the research names
("tobacco smoking is a known cause of bladder cancer"). There are no "see a doctor" lines, no doses to take, no drugs
to switch. The rule lives in `cluster_analysis/agent/language.py`, and the Advice check enforces it.

## What your model receives

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/ask-privacy-dark.png">
  <img src="media/ask-privacy-light.png" width="100%" alt="What your model receives. Restricted mode on, the default: your question, the public research, and only the kind of result shown on your screen. Restricted mode off: also the interpreted results for the items the question names. Never, in either mode: the DNA file, other genotypes, your name or profile id, a child's rsIDs or alleles, searches built from your variants">
</picture>

**Restricted mode is on by default.** The switch sits under the question box; the folded note above the box,
"External access to your results, and your consent", explains both settings before you change anything.

- **On:** your model gets the question and the public research. From the tools that read your results it learns only
  what kind of result is on your screen and how many ("9 cancer scores"), so it knows when to stop looking. Your
  results stay on your screen beside its answer; the app adds your readings itself. The answer is weaker, a general
  explanation, and the panel says so.
- **Off:** it also gets the *interpreted* results for the items the question names, and only those: "CYP2C9 \*1/\*1,
  normal metaboliser", "homocysteine: Top 10% · higher", "PTGS2 rs20417 CC". That lets it write one answer that
  weaves your results and the evidence together. Turning it back on stops sending from the next question.
- **Never, in either mode:** the DNA file, genotypes outside the items a question names, your name, your profile id.

Searches are built from public names only (a drug, a gene, a condition the question named), never from a list that
depends on your genotypes. The public research tools never read personal data, and an automated test
(`tests/test_agent.py`) checks every one of them. A follow-up sends the earlier questions, plans, the tools called with
their public arguments and the model's own explanations, never your results or anything shown only on your screen.

Where the connected model's company keeps or uses what it receives is set out in that company's terms; the privacy
note in the Ask tab names the model and the company that runs it.

## Privacy and the law

Genetic data is a special category of personal data under the EU's GDPR. DNA-Analyzer treats it that way in the
product itself rather than in a policy: the app runs on your computer, holds no account and keeps no copy of your
data anywhere else. How the design lines up with the regulation:

| GDPR | What it asks | In DNA-Analyzer |
|---|---|---|
| Art. 9 | genetic data is a special category | the DNA file and every result stay on your computer; the page is served on 127.0.0.1 only |
| Art. 9(2)(a), 7(3) | explicit consent, as easy to withdraw as to give | Restricted mode stays on until you turn it off; turning it on again stops sending from the next question |
| Art. 5(1)(c) | data minimisation | with Restricted mode off, only the interpreted results for the items a question names |
| Art. 25 | data protection by design and by default | the restrictive setting is the default, and the public tools are tested never to read personal data |
| Art. 32 | security of processing | the API key is encrypted for your Windows user (DPAPI); the server checks a header against cross-site requests |
| Art. 17 | erasure | the App menu deletes one person, or everything personal, conversations and the key included |
| Art. 12–15 | transparency and access | every step, tool and source of an answer is on screen and in its PDF |
| Ch. V | transfers outside the EU | nothing personal leaves unless you turn Restricted mode off; then it goes to the model company you chose |
| Art. 2(2)(c) | the household exemption | running it for yourself and your family on your own computer |

The full list of what can leave the computer, and when: [PRIVACY.md](PRIVACY.md).

## A child of two profiles

Switch on **Inheritance** under the question box and pick one XX and one XY profile from those on this computer. Every
question is then about a child the two could have, worked out by the Inheritance tab's model: at each variant the
child gets one copy from each parent, so some results are **settled** (both parents pass on the same letters) and some
are **left to chance**. Ask reads that forecast through its `my_child` tool, for the traits, conditions and genes the
question names (at most eight), and draws each result as the Inheritance tab does: both parents' marks, the child's
most likely place, and the fields that 8 and 98 children in 100 land in.

Asked "How tall would a child of ours be?", the answer is a place and a range, not centimetres, with how much the
height score can say. A condition or a single-gene trait comes as odds; a medicine gene as the child's possible types
with their chances.

A child follows the same switch as everything else. With Restricted mode off, the model gets bands, ranges and odds,
with the parents called "the XX parent" and "the XY parent". It never gets an rsID, a genotype, an allele letter, a
star allele, a profile id or a name.

## Save as PDF

Every answer has **Save as PDF** beside its question, and a conversation of several questions has **Conversation as
PDF** beside New. The PDF is made on your computer from the saved conversation: no model is called and nothing is
sent. Per question it holds:

1. the question, the model, Restricted mode, the time and tokens, and how the question was understood;
2. the answer: the summary with linked citations, the key figures with their sources, how it ties together, the
   evidence in more detail;
3. your readings and the results the question put on your screen, in the explorer's words ("Bottom 45% · lower");
4. **the chain:** every tool called, in order, with the arguments it was called with, what came back or why the check
   sent the answer back, and the databases it read; then those databases with who runs them and their links;
5. the sources the answer cites, the views it drew, and the follow-up questions.

A follow-up builds on the questions before it, so a question's PDF holds the conversation up to and including it. Its
first page and every footer say it holds personal genetic results.

## Connect your model

1. Open the **Ask** tab and click **Connect AI**.
2. Pick how:
   - **Claude Code.** If it is installed and signed in on this computer, click **Use Claude Code**. Questions run on
     your Claude plan, with no key to paste. Ask starts it with no built-in tools and only the app's tools.
   - **An API key.** Anthropic, OpenAI, Google Gemini, Mistral, OpenRouter, or a custom OpenAI-compatible server (a
     base URL). Paste the key and click **Save key**: it is stored encrypted for your Windows user and never shown
     again; no page or endpoint returns it. Then click **Load models**, which lists the models from the provider's
     own list, and pick one that supports tools.
3. Ask your question.

| Engine | How it runs |
|---|---|
| Anthropic API | the Messages API in the app's own loop: at most 16 steps, prompt caching on, Sonnet at medium effort by default |
| OpenAI-compatible | Chat Completions with function tools in the same loop; plain HTTPS, no SDK, waits on rate limits |
| Claude Code | `claude -p` with the app's tools over MCP and nothing else, on your plan |

The answer check, the drawings and Restricted mode are the same whichever model runs: they belong to the app.

## What it costs

You pay your own provider, and the app shows what each question used.

| Measured | Result |
|---|---|
| The recorded run above | 170 s, 12 calls, $0.12 at API prices (Claude Sonnet through Claude Code) |
| Three everyday questions, re-measured on 2026-12-16 | $0.12, $0.15 and $0.21 a question |
| On a Claude subscription through Claude Code | nothing extra: the tokens count against the plan |
| Other providers | shown as tokens; there is no price table for them |

Tokens are held down by prompt caching (in recorded turns nearly all input is read from the cache), compact tool
results, the lookup budget, short follow-up context, and readings written once for everyone instead of per question.
Each turn's tokens are shown split as billed: fresh input, cache reads, cache writes, output.

## The tools

The model works through these 31 tools and nothing else. Each has a letter logo, which lights up in the Ask tab while
it runs.

| | Tool | Kind | What it gives |
|---|---|---|---|
| EH | `catalogue` | Public research | What the explorer holds: the clusters, cancer types, lab tests, nutrients and fitness tests to match a question to |
| NF | `resolve` | Public research | Name finder: what a name refers to, a drug by any name, a gene, a test, a condition |
| GF | `gene` | Public research | Gene facts: a gene's function (UniProt), clusters, strongest GWAS variants and ClinVar records |
| VF | `variant` | Public research | Variant facts: a variant's alleles, European frequency, associations, ClinVar and ClinPGx records |
| CF | `cluster` | Public research | Cluster facts: a cluster's mechanisms and traits, or the genes of one of them |
| GT | `trait_variants` | Public research | GWAS traits matching a phrase and their strongest variants |
| SBT | `trait_model` | Public research | The study behind a trait: the GWAS Catalog study and EFO definition behind a trait's scale |
| DG | `drug` | Public research | Drug genetics: dosing guidelines (CPIC) and ClinPGx annotations with the effect of every genotype |
| SG | `research_genotypes` | Public research | Studies by genotype: study sentences that report results for a genotype group |
| PS | `search_papers` | Public research | Paper search: all of PubMed and the open full texts, through Europe PMC |
| PR | `read_paper` | Public research | Paper reader: a paper's abstract, and the full-text paragraphs that answer the question |
| NR | `recent_papers` | Public research | Newest research: the latest papers on a topic or gene, newest first |
| PF | `pathway` | Public research | Pathway facts: a gene's Reactome reactions with their inputs and outputs |
| NUF | `nutrient` | Public research | Nutrient facts: a nutrient's blood tests and its uptake and conversion steps |
| YS | `my_scores` | Your results | Your genetic scores for cancers, lab tests, nutrients and fitness, each as a scale with the variants behind it |
| YT | `my_traits` | Your results | Where your genes place you on any of 2,000+ GWAS Catalog traits, with the genes that push it |
| YM | `my_medicine` | Your results | Your guideline and ClinPGx results for one drug |
| MO | `my_medicines` | Your results | Every gene whose result changes the dosing guidance for you |
| YC | `my_cluster` | Your results | Your variants in a cluster's mechanisms and the study findings for your genotypes |
| YG | `my_gene` | Your results | Your result for one gene across the clusters, tables and pathways |
| GA | `my_genes_by_function` | Your results | Your genes called gain of function, loss of function or altered, with the evidence behind each call |
| IR | `my_condition` | Your results | Your risk alleles for a condition from the GWAS Catalog and ClinVar |
| NB | `my_nutrient` | Your results | Your genetic baseline for a nutrient and your variants at its steps |
| CSO | `my_child` | Your results | What a child of two profiles could inherit: trait scales, odds for conditions and medicine genes |
| GN | `show_cluster` | View | Gene network: the cluster around a gene, from STRING and Gene Ontology, coloured by your results |
| GP | `show_pathway` | View | Gene pathway: a gene's steps in the body from Reactome |
| MV | `show_medicine` | View | Medicine view: a link into the Medicines tab for the drug, with your guideline results |
| NS | `show_nutrient` | View | Nutrient steps: how a nutrient is taken up and converted, with your variants marked |
| RD | `show_papers` | View | Research digest: the papers behind the answer, each with the sentences that carry its finding |
| RQ | `understand` | Control | Its reading of the question and its plan, shown before it starts |
| AN | `answer` | Control | The answer, checked against what the tools returned before you see it |

What goes back to the model differs by kind. **Public research** tools return their full result: facts that are the
same for everyone. **Your results** tools return the shape of what is on your screen, plus the interpreted results
when Restricted mode is off. **Views** return "shown". The public lookups behind the tools (UniProt, Europe PMC,
ClinPGx, Open Targets, Reactome and the rest) are cached, and most ship with the app.

## What Ask can't do

- **It can't see what the chip didn't read.** A consumer chip and imputation give common variants; rare
  high-impact ones, repeat expansions, copy numbers and whole-gene deletions need sequencing, and Ask says so when a
  question reaches them.
- **It can't answer from nothing.** With no model connected, there is no Ask; the rest of the app works.
- **It can't give a person's absolute chance of a disease from a score.** A polygenic score places you among
  Europeans; Ask reports that place and what else moves the risk.
- **It doesn't read the Fertility tab's estimates,** which use answers kept in your browser.
- **It is in English.** The tab's labels are also in Swedish; the answers are English.

## For developers

The design, every decision and its measurements: [architecture/agent.md](architecture/agent.md) and
[architecture/ask-decisions.md](architecture/ask-decisions.md).

**The same tools over MCP.**

```bash
python -m cluster_analysis.agent mcp       # every tool over stdio, for a client on the same machine
claude mcp add dna-research -- python -m cluster_analysis.agent mcp
DNA_PERSON=XX_NA12878 python -m cluster_analysis.agent mcp   # the profile the personal tools read

python -m cluster_analysis.agent remote    # the public research tools over HTTP, with OAuth 2.1
```

The answer check runs inside the server's `answer` tool, so any MCP client gets it too. `remote` serves the 14 public
tools only: no personal tool, no view and no person sits behind it, so nothing about anyone's genome is reachable
through it. It follows the MCP authorization specification: Protected Resource Metadata (RFC 9728), OAuth 2.1 with
PKCE, dynamic client registration (RFC 7591), resource indicators (RFC 8707), a built-in sign-in for demos, or an
external identity provider (Microsoft Entra ID, Auth0, Amazon Cognito, Keycloak, Google) through its JWKS.
`tests/test_remote_mcp.py` runs the whole flow against a real server.

**Models by job.**

| Tier | Model | Job |
|---|---|---|
| 0 | none | matching names, result cards, every answer check |
| 1 | Haiku | readings for every possible result, written once and cached |
| 2 | Sonnet, medium effort | the conversation |
| 3 | Opus, adaptive thinking | the research agent on the command line (`python -m cluster_analysis.agent ask`) |

**Where things are.**

| Path | Holds |
|---|---|
| `cluster_analysis/agent/converse.py`, `tools.py` | the conversation loop and the 31 tools |
| `cluster_analysis/agent/language.py` | the advice and rank rules |
| `cluster_analysis/agent/settings.py` | Restricted mode (`share_results`, off by default) |
| `cluster_analysis/agent/report.py` | the PDF |
| `cluster_analysis/agent/mcp_server.py`, `remote.py` | MCP over stdio, and over HTTP with OAuth |
| `cluster_analysis/explorer/ask.*` | the tab |
| `cluster_analysis/explorer/ask_tools.json` | each tool's letters, name and description |
| `data/output/agent/sessions/` | your conversations (personal, ignored by git) |
| `tests/test_agent.py`, `test_report.py`, `test_models.py`, `test_remote_mcp.py` | the privacy rules, the PDF, the providers, the OAuth flow |
