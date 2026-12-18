# DNA-Analyzer: notes for agents

## Rules

- **The repo is public.** Never commit DNA files, genotypes, per-person results or anything derived from them, not even
  in docs or examples. `data/input`, `data/output`, `data/reference` and `cluster_analysis/cache` are ignored by git;
  keep personal output there. `docs/outreach/` is git-ignored too (the user, 2026-11-30): kept locally, never pushed. One exception, confirmed by the user on 2026-11-24: `docs/outreach/` (the investor
  material) may show XY_1's results in its screenshots and PDF; XY_1 consents to that being public. On 2026-11-27 the
  user confirmed XX_1 consents too: her results, and the predicted child of XX_1 and XY_1, may appear there. Never XX_2
  (the real child). One more, confirmed by the user on 2026-12-16: one recorded Ask conversation for NA12878 (profile
  `XX_NA12878`, a public 1000 Genomes sample), `cluster_analysis/explorer/ask_demo.json`, the introduction's Ask demo. And one more, confirmed by the user on 2026-12-18: the README's clips and screenshots
  (`docs/media/`) may show the 1000 Genomes CEU trio, the app's sample family (`XX_NA12892`, `XY_NA12891`,
  `XX_NA12878`, all public samples), recorded from an install that holds only them; widened by the user the same day to `docs/ASK.md`, the Ask guide,
  which quotes the recorded NA12878 answer and shows its stills. Nothing else.
- **Profiles are named XX and XY** (see `cluster_analysis/profiles.json`), never by initials. Other DNA files in
  `data/input` belong to other people: don't analyse or publish them unless asked.
- **Facts come from sources, not from a language model.** Effects, frequencies, pathways and citations are fetched from
  the APIs and bulk files in `docs/architecture/sources.md` at build time. Curated configs (`nutrients.json`,
  `labtests.json`, theme graphs) only choose which tests, genes or traits to use.
- Outputs speak in risk and evidence, never clinical advice (the user's rule, 2026-11-19): no "see a doctor", "ask for a
  test", dose or drug instructions; guidelines are reported as facts about the guideline, prevention as risk factors.
  No disclaimers either. For Ask, `cluster_analysis/agent/language.py` holds the rule and the check that enforces it.
- **Results are "Top N%" or "Bottom N%" with the trait's direction** (the user's rule, 2026-11-25): the share of people
  on that side, from the exact percentile, never rounded into fixed bands and never "Nth of 100", with no long
  sentence around it: "Top 24% · taller", "Bottom 28% · lower LDL cholesterol". Scale ends are labelled in words
  (shorter · average · taller), and a key says what each mark on the scale is. Explanations start simple and
  get more detailed as the text goes on, in plain language for adults without a biology degree; no level pickers, no
  baby talk; the formulas go in a closed technical section at the end.
- **Ask and the model the user connects.** Restricted mode is the default (the user's rule, 2026-11-26:
  `share_results` off in `cluster_analysis/agent/settings.py`): the model sees public facts only. Turned off, the
  interpreted results for the items a question touches go to the user's own model (their API key or Claude Code
  login) so the summary can weave them; never the DNA file. Public tools never
  read personal data (`tests/test_agent.py`); see "What is sent" in `docs/architecture/agent.md`.
- Use the global Python; no virtual environments.
- Respect API rate limits and bot checks (`cluster_analysis/sources.py` waits on 429/503).
- Commit or push only when asked.
- **Document as you go** (the user's rule, 2026-11-26): every iteration adds its entry to `docs/CHANGELOG.md` (what
  changed and why, under the version in `cluster_analysis/version.py`) and updates the `docs/architecture/` page it
  touches, in the same change, not afterwards.

## Layout

`genome/` reads and imputes DNA files. `cluster_analysis/` holds the analysis, one package per feature (`themes`,
`evidence`, `lifecycle`, `medicines`, `nutrition`, `inheritance`, `agent`), the explorer (`explorer/`) and the old SNP library (`library/`:
`snp_traits.json`, its reader and tools; no tab is drawn from it any more, being phased out). The packages meet only through
files (the person's calls, each package's outputs, the explorer's datasets), so each can be replaced on its own: keep it
that way. The PDF report was removed on 2026-11-13. Details: `cluster_analysis/README.md` and `docs/architecture/`.

## Genome build and disks

The analysis runs on GRCh38 with the 1000 Genomes high-coverage panel (`genome/build.py`, `DNA_BUILD`; GRCh37 for
comparison). The panel and its site list live on D: (`D:\DNA-Analyzer-reference`), outside the repo. Large jobs:
check free space on C: and D: first, never stream bulk data through a Docker container's stdout (Docker logs it into
its virtual disk on C:), write to files on D: instead, and verify outputs against an independent count. Every
reference file is listed in `genome/references.json`; `python -m genome.references status` checks them. Keep the
`source` tier: it is what the built references are rebuilt from.

## The explorer: localhost

```bash
python -m cluster_analysis.profiles run          # per-profile analysis (slow: API calls, cached)
python -m cluster_analysis.explorer export       # datasets -> data/output/explorer_GRCh38/datasets/
python -m cluster_analysis.explorer serve        # http://127.0.0.1:8000, with "Add a person" (cluster_analysis/pipeline.py)
python -m cluster_analysis.explorer check        # render every tab, profile and language; fails on errors
```

Edit the parts (`explorer/*.js|css|html`) and `explorer/page.html`, never `explorer/index.html`: `build` writes it.

Shipping (`docs/architecture/production.md`): `python -m cluster_analysis.knowledge build` packs the lookup cache as
the knowledge bundle (public lookups only; Ask's readings and searches stay out), `scripts/build_desktop.py --release
--installer [--target linux]` builds the installers on D:. The build copies only files git doesn't ignore.
The localhost site is the explorer: no page size limit, no internet needed (d3 is in `explorer/runtime/`), served on
127.0.0.1 only because the datasets hold genotypes.

### The old claude.ai artifact

https://claude.ai/artifact/Rsz3RYugnZyvWnixS9168o is no longer updated; publish to it only when asked. Its page is
limited to 262,144 bytes (`build.py --publish` writes the minified copy and checks it), and publishing goes through
`python -m cluster_analysis.explorer publish` and `manifest.json`: upload each changed dataset as an asset, point its
`datasets/<name>` document at the returned `/_blob/<id>` (ArtifactData `batch`, pinned with `if_version`), update
`files/index.html` if the page changed, then `publish --record name=/_blob/<id> ... --page`. The Swedish datasets
(`i18n_sv`, `i18n_sv_terms`) are `[{en, sv}]` rows; `publish` writes them in that form.
