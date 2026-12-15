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

The fertility report is finished and committed (0.1.44). Next, in the user's order:

### 1. Ask

The conversation agent in `cluster_analysis/agent/`, the explorer's Ask tab. Design: `architecture/agent.md`. The
decision log and the open list: `architecture/ask-decisions.md`.

- Restricted mode stays the default (`agent/settings.py`, `share_results` off): the model sees public facts only.
  Say "external access", never "share" or "send to Claude".
- `agent/providers.py` holds the models a person can connect (Anthropic, Claude Code login, OpenAI-compatible).
- The public tools must never read personal data; `tests/test_agent.py` enforces it, and "What is sent" in
  `architecture/agent.md` is what the wording must match.
- Carried over from the decision log as the largest items: a golden set of ~50 questions run after every change; the
  deep pass still being one long model loop (per-card writers in parallel would cut it from ~740k tokens to a few
  thousand a card); the unused `quick.py` and `run.py` still in the tree; the tab's new texts being English only.

### 2. The introduction slides

The six-step introduction on the Home tab, which every viewer goes through once before the other tabs open. Parts,
settings and the lock: `architecture/explorer.md`, "The introduction (Home tab)". Files: `explorer/in.html`,
`in.css`, `in.js`, and `explorer/intro.py`, which writes the `intro_stats` dataset.

- `settings.json` turns it on: `intro_required` and `intro_min_seconds` are both off during development, so they
  need deciding and testing before release.
- Every text node is one whole template so the Swedish layer can replace it: keep it that way when editing.

### 3. The installer

One offline installer, roughly 1 GB, built by `scripts/build_desktop.py --release --installer [--target linux]` onto
D:. The whole process, the first-run screen, the launcher and the key store: `architecture/production.md`.

- The user builds and installs the installers themselves; don't run GUI installers here.
- Open from `production.md`: code signing (`SIGNTOOL` needs a certificate, so Windows still warns), AppImage needing
  a writable path beside read-only code, the size (most of the 1 GB is already-compressed references), the imputation
  upgrade as a separate download, and running the Linux tarball on a Linux machine.

## Standing rules that bite most often

- **The repo is public.** Never commit DNA files, genotypes, per-person results or anything derived from them, not
  even in docs or examples. `cluster_analysis/profiles.json` and
  `cluster_analysis/fertility/report/text/readability.json` are modified in the working tree and must stay
  uncommitted.
- **Document as you go:** every iteration adds its `CHANGELOG.md` entry under the version in
  `cluster_analysis/version.py` and updates the `architecture/` page it touches, in the same change.
- **Bump the patch version every iteration.**
- `CHANGELOG.md` is CRLF; the other files are LF. Check after editing.
