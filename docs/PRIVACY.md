# Privacy: what stays on your computer and what leaves it

DNA-Analyzer runs on your own computer. It has no account, no login and no server of ours that holds your data.
This page lists every way information leaves the computer, and what it carries.

## Stays on your computer

- **Your DNA file**, and everything made from it: the imputation, the results in every tab, the trait scores, the
  inheritance forecasts, the Ask tab's readings and saved conversations. They are stored in the app's `data` folder
  (on Windows `%LOCALAPPDATA%\DNA-Analyzer\data`, on Linux `~/.local/share/DNA-Analyzer/data`).
- **The app's page** is served only on this computer (`127.0.0.1`): other devices on your network can't open it, and
  other websites in your browser can't call it (`cluster_analysis/explorer/server.py`).
- **An API key** you give the Ask tab is stored encrypted for your Windows user (DPAPI), or on Linux in a file only
  your user can read. It is never shown again or put in a results file (`cluster_analysis/agent/keystore.py`).

Nothing is uploaded when you add a person. Imputation (Beagle with the included reference panel) and every analysis
step run on this computer.

## Leaves your computer, and only then

| When | Goes to | What it carries |
|---|---|---|
| You ask a question in the Ask tab | the AI model you connected (your Claude Code login or your own API key for Anthropic, OpenAI, Google, Mistral, OpenRouter or a server you name) | the question and the public research the tools found. With Restricted mode off, also the interpreted results for the items the question touches ("CYP2C9 normal metaboliser", "Top 10% · higher"). Never the DNA file, raw genotypes, or the person's name or profile id. Restricted mode is on by default. Details: `docs/architecture/agent.md`, "What is sent" |
| The Ask tab looks up research | public research services (Europe PMC, NCBI, Ensembl, the GWAS Catalog, ...) | public names only: a gene, a drug, a condition the question named |
| A lookup the included research data lacks | the public service it comes from (UniProt, Ensembl, Reactome, Europe PMC, GTEx, ...) | the gene or variant id it looks up. These are logged in the app's cache (`misses.log`) so the next release can include them |
| The app checks for updates (once per start, only in a build with an update feed) | our update feed on GitHub | the request itself: the app's name and version in the User-Agent, nothing else |
| You install an update | GitHub's download servers | the request for that file |

Every update is checked before it is used: the feed must carry our signature, and every downloaded file must match
the checksum the signed feed gives (`cluster_analysis/updates.py`).

## Deleting

**App → Delete <person>** removes that person's DNA file, imputation, results and Ask readings. **App → Delete
everything** removes every person, the Ask history, the saved API key and the lookups made for someone's questions;
the public research data and reference files stay. Uninstalling asks whether to keep or delete the `data` folder.

## Results files

**Save results** writes a person's results to a file you keep. It holds genotypes and results, so treat it like the DNA
file itself. Opening one in another copy of the app adds that person there; nothing is sent anywhere.
