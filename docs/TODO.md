# Engineering to-do

The tracked list of engineering work, newest plan first. Marketing, outreach and the release narrative live in
`docs/outreach/TODO.md`, which git ignores: anything another developer needs belongs here instead.

This file does not repeat the per-feature open questions. Each area keeps its own, and those are the source of truth:

| Area | Its open questions |
| --- | --- |
| Ask (the agent) | [architecture/ask-decisions.md](architecture/ask-decisions.md), "Open" |
| Shipping, installers, the web app | [architecture/production.md](architecture/production.md), "Still open" and "Open questions" |
| Updates and releases | [architecture/updates.md](architecture/updates.md) |
| Imputation and references | [architecture/imputation.md](architecture/imputation.md) |
| Known bugs | [KNOWN_ISSUES.md](KNOWN_ISSUES.md) |

## Now: the three things before launch (set by the user, 2026-12-15)

The fertility report is committed (0.1.47, 2a440fe); its last open items are under "The fertility report: open"
below. Next, in the user's order:

### 1. Ask

The conversation agent in `cluster_analysis/agent/`, the explorer's Ask tab. Design: `architecture/agent.md`. The
decision log and the open list: `architecture/ask-decisions.md`.

- Restricted mode stays the default (`agent/settings.py`, `share_results` off): the model sees public facts only.
  Say "external access", never "share" or "send to Claude".
- `agent/providers.py` holds the models a person can connect (Anthropic, Claude Code login, OpenAI-compatible).
- The public tools must never read personal data; `tests/test_agent.py` enforces it, and "What is sent" in
  `architecture/agent.md` is what the wording must match.
- Token cost (0.1.48, ask-decisions D30): a turn costs $0.12-0.21 on Claude Code, measured as billed (the tab showed
  about half, from an output undercount). The prefix every step resends is 12,550 tokens, down from 15,263. The ~740k
  figure was the old research loop (`run.py`), which the tab doesn't use. Next levers: deferring rarely used tool
  schemas (tool search), and the advice check sending back study doses quoted as findings.
- Carried over from the decision log as the largest items: a golden set of ~50 questions run after every change (the
  three questions in D30 are its seed); the unused `quick.py` and `run.py` still in the tree; the tab's new texts being
  English only.

### 2. The introduction slides

The seven-step introduction on the Introduction tab (Ask added as step 6 in 0.1.49; the fertility report's
step, added then too, removed in 0.1.50), which every viewer goes through once before the other tabs open. Parts, settings and the lock:
`architecture/explorer.md`, "The introduction". Files: `explorer/in.html`,
`in.css`, `in.js`, and `explorer/intro.py`, which writes the `intro_stats` dataset.

- `settings.json` turns it on: `intro_required` and `intro_min_seconds` are both off during development, so they
  need deciding and testing before release.
- Every text node is one whole template so the Swedish layer can replace it: keep it that way when editing.
- Step 6 (Ask) replays a recorded turn for NA12878 (`explorer/ask_demo.json`, 0.1.50). Re-record it when Ask's
  answer format changes, so the demo shows what the tab shows.

### 3. The installer

One offline installer, roughly 1 GB, built by `scripts/build_desktop.py --release --installer [--target linux]` onto
D:. The whole process, the first-run screen, the launcher and the key store: `architecture/production.md`.

- The user builds and installs the installers themselves; don't run GUI installers here.
- No code signing (the user, 2026-12-18): the app is free and a certificate costs every year; Windows warns on the
  download and users choose More info, Run anyway.
- Open from `production.md`: AppImage needing
  a writable path beside read-only code, the size (most of the 1 GB is already-compressed references), the imputation
  upgrade as a separate download, and running the Linux tarball on a Linux machine.

## The fertility report: open

From the user's PDF feedback of 2026-12-15; done so far: the chapter 6 box (0.1.46), the BMI entry, endometriosis
trimmed in chapter 5, the 80% starting ages (0.1.47).

- **Graphs readable at a glance.** The user wants it more obvious what some graphs refer to; the message was cut off at
  "We don't have the" and the user no longer remembers the rest. Go through the figures with them.
- **"What happens mechanically" (proposed, not approved):** a chapter 6 section on the female mechanics of sex
  (arousal, tenting) and a chapter 1 caveat that the Kunz sperm-transport waves were measured in unaroused subjects
  (Levin 2011). Ask before writing.
- Every change: rebuild the three female profiles (`python -m cluster_analysis.fertility.report <ID>` for XX_1,
  XX_NA12878, XX_NA12892) with 0 numbers not found, run `python -m cluster_analysis.fertility.report.citecheck`, and
  read the changed pages. Details: `cluster_analysis/fertility/report/report_fertility.md`.

## Standing rules that bite most often

- **The repo is public.** Never commit DNA files, genotypes, per-person results or anything derived from them, not
  even in docs or examples. `cluster_analysis/profiles.json` (it lists XX_2) is
  modified in the working tree and must stay uncommitted. `fertility/report/text/readability.json` is public (the
  held-out 1000 Genomes panel's values, no person's data) and is committed since 0.1.46.
- **Document as you go:** every iteration adds its `CHANGELOG.md` entry under the version in
  `cluster_analysis/version.py` and updates the `architecture/` page it touches, in the same change.
- **Bump the patch version every iteration.**
- `CHANGELOG.md` is CRLF; the other files are LF. Check after editing.
