# Updates: data packs, the signed feed and releases

How an installed copy learns about a new version and new data, and how a release is made. Code:
`cluster_analysis/updates.py` (the app's side), `scripts/release.py` (the maintainer's side), `.github/workflows/`
(CI). Written 2026-11-27 (0.1.16).

## What can be updated

An install is five things that change at different speeds, so each has its own version:

| Kind | What it is | Size (2026-11-27) | Installed at | Update means |
|---|---|---|---|---|
| `app` | the program: Python, the Java runtime, the code | ~0.3 GB | the program folder | a new installer; the page says "Version X is out" and links to it |
| `knowledge` | the knowledge bundle: the public lookups, cut to what the code reads (`knowledge.py`) | 362 MB | the lookup cache | its lookups are added to the cache; a machine's own lookups are kept |
| `imputation` | the imputation pack: the 1000 Genomes high-coverage panel cut to the positions the chips measure and the analysis reads (`scripts/spike/build_pack.py`) | 441 MB zipped, 1.23 GB unpacked | `data/reference/imputation/pack` | replaced as a whole |
| `references` | the analysis references: ClinVar, the GWAS Catalog, Reactome, the gene annotation, ... (`genome/references.json`, tiers impute, analyse and, since 0.1.51, built: the derived public tables such as the Inheritance tab's trait models and ClinVar's conditions) | 1.01 GB | `data/reference` | the files it lists are replaced |
| `panel` | the full 1000 Genomes high-coverage panel imputation runs on: 25 bref3 files, the site list and the European PGS reference (`genome/references.json`: `panel_bref3`, `panel_sites`, `pgs_reference`, `pgs_reference_cancer`) | 5.1 GB in 5 parts, 14.3 GB unpacked | `data/panel/1kGP_high_coverage_GRCh38` | replaced as a whole; not in the installer, downloaded from App → Updates |

The people, their DNA files and results are never in a pack and never touched by an update.

**Imputation needs the full panel** (2026-11-30, the user's option A and the rule "signal over size"): the compact pack drops about a quarter of the trait models' variants, so it now serves only as the site list lite mode and the analysis read, and the Add-a-person dialog offers "With imputation" only once the panel is installed (`impute.panel()` marks the pack `full=False`; `pipeline.imputation_problems` says what is missing and where to get it). `genome/panel_root.py` is the one place that finds the panel: `DNA_PANEL_ROOT`, then the app's `data/panel/1kGP_high_coverage_GRCh38`, then a developer's copy on D:.

### The panel in parts

GitHub takes files up to 2 GiB, and the panel is 14.3 GB (5.1 GB zipped: bref3 deflates to about a quarter). `release.py pack panel` writes it as `panel-<version>.partNN.zip`, each under 1.8 GB, each with its own `pack.json` for the files it holds and their unpacked size. The feed lists the parts (`packs.panel.parts`: url, size, sha256, unpacked), and `updates.install` takes them one at a time: download (resumed), check against the feed, unpack into the stage with every file checked against the part's `pack.json`, delete the zip, record the part in `stage/parts.json`. Only when every part is in does the stage switch in. A stopped install resumes at the first part not yet unpacked; free space for the parts still to come is checked before the first download (the stage and the panel sit on the same disk, so the switch is a move). `tests/test_panel_parts.py`.

## The feed

Installed copies ask `https://github.com/Lyceriuss/DNA-Analyzer/releases/download/data/feed.json` (the release build writes it into `settings.json`, `build_desktop.FEED_URL`; `DNA_UPDATE_URL` at build time overrides it). The feed and every data pack live in the `data` release, so the packs' relative urls resolve there; the installers are in each version's release and the feed links them by full address (`release.py feed --app-base-url`, default `.../releases/download/v<version>`).

`feed.json`, with `feed.json.sig` next to it:

```json
{"format": 1, "published": "2026-11-27T03:00:00",
 "app": {"version": "0.1.16", "notes": "...", "windows": {"url": "DNA-Analyzer-0.1.16-setup.exe", "size": 0, "sha256": "..."},
         "linux": {...}},
 "packs": {"imputation": {"version": "2026-11-27", "min_app": "0.1.16", "url": "imputation-2026-11-27.zip", "size": 0, "sha256": "...", "notes": "..."},
           "references": {...}, "knowledge": {...}}}
```

- **Signed:** `feed.json.sig` is the base64 Ed25519 signature over feed.json's exact bytes. The app holds only the
  public key, `cluster_analysis/update_key.pub`; the private key lives off the repository (default
  `D:/DNA-Analyzer-keys/update_key.pem`, `DNA_SIGNING_KEY`), and `release.py keygen` refuses a path inside it.
  A feed that doesn't check is refused whole, so a copy on any mirror is as good as the original.
- **Every file checked twice:** a download must match the sha256 the signed feed gives; a files pack's members must
  each match the sha256 in its own `pack.json`, and the members must be exactly the ones it lists (no extra file, no
  path outside its folder: `updates._safe`).
- **`min_app`:** a pack that needs newer code waits ("needs a newer app first") until the app is updated.
- **Relative urls** resolve next to the feed, so feed, signature, packs and installers go into one GitHub release.
- **Asked once per start**, and only by a build that sets `DNA_UPDATE_URL` (the installer build does). The request
  carries nothing but the app's name and version.

## Install, switch, roll back

A files pack is a zip: `pack.json` (`{format, kind, version, built, files: {path: sha256}}`) and those files.

1. **Download** into `data/packs/<kind>/`, resumed if interrupted, checked against the feed.
2. **Unpack** into `data/packs/<kind>/stage/`, every file checked against `pack.json`.
3. **Switch:** each file moves into place; the one it replaces moves to `data/packs/<kind>/previous/` first. A failure
   half way puts the old files back. The record, `data/packs/installed.json`, keeps the version, the one before, and
   which files were replaced or added.
4. **Roll back** (one step): the replaced files come back from `previous/`, the added ones are removed.

The knowledge bundle installs through `knowledge.install` (it only adds lookups, so it has no rollback).

**Stale results.** After an install or rollback the record marks what the people's results were made with:
`imputation` (re-impute and analyse again) or `analysis` (analyse again). **Recompute** in the Updates panel runs
`updates.recompute_commands()`: `genome.impute` for each person added with imputation (not lite ones, not imported
results files), then `cluster_analysis.profiles run` and the site rebuild. With a new imputation pack that is about an
hour per person.

In the app: **App → Updates…** (`explorer/ap.js`) lists each kind with the installed and offered versions, Install,
"Back to <version>", Recompute and Check again; the server runs one action at a time in the background
(`/api/updates`, `server.Updates`), and the app doesn't stop by itself while one runs. From a terminal:
`python -m cluster_analysis.updates status|install KIND|rollback KIND`.

## Making a release

On the maintainer's machine (it has the references, the cache and the key):

```bash
python scripts/release.py keygen                        # once; commit cluster_analysis/update_key.pub
python -m cluster_analysis.knowledge build              # when the lookups changed (fill first: 3-6 h)
python scripts/release.py pack imputation               # -> D:/DNA-Analyzer-build/release/<version>/
python scripts/release.py pack references
python scripts/release.py pack panel                    # when the panel changed: 5 parts, about 12 min
gh release upload data <the three zips> <the panel parts> --clobber   # the "data" release
git tag v0.1.16 && git push origin v0.1.16              # CI: tests, Windows and Linux installers, a draft release
# after reviewing the draft: download the installers, then
python scripts/release.py feed --windows ... --linux ... --knowledge ... --imputation ... --references ... --panel <parts>
gh release upload data feed.json feed.json.sig SHA256SUMS.txt --clobber
```

The feed is signed after CI, on this machine, so the key never goes to GitHub.

### Tested: the panel from the feed (2026-11-30)

A release build in `D:/DNA-Analyzer-build/e2e` (no `DNA_PANEL_ROOT`, no developer fallback: not a git checkout), its feed pointed at a local signed copy: before the install it refused imputation and said where to get the panel; `updates install panel` fetched, checked and unpacked the 5 parts in 220 s; then the pipeline imputed NA12878's chip-like file (the trio left out, 3,199 reference samples) with Beagle reading the app's own `data/panel/1kGP_high_coverage_GRCh38/bref3`, and analysed and exported it, every stage done.

## CI

- `.github/workflows/tests.yml`: the unit tests on Windows and Linux for every push and pull request (tests that need
  the panel or a person's data skip themselves; a clean clone without `data/` passes: 190 tests, 3 skipped, 2026-11-27).
- `.github/workflows/release.yml`: for a `v*` tag, both installers from the code at that tag and the packs of the
  `data` release (`build_desktop.py --release --installer --references none --packs packs`), with `SHA256SUMS.txt`,
  as a **draft** release. The Windows job installs Inno Setup and uses a Temurin JDK for jlink. It downloads only
  the installer's packs (`references-*`, `imputation-*`, `knowledge-*`), never the panel's parts.

## Tested (2026-11-27)

In an app built the way CI builds it (`--references none --packs`, D:), with the full panel absent:
- **The pipeline on the pack alone:** the public 23andMe-layout sample added in 44 minutes, all stages done, the
  imputation's summary naming the pack, no live lookup (no `misses.log`).
- **Install and rollback at full size,** with a throwaway key in that copy only: a 441 MB imputation pack installed in
  15 s (download, both checks, switch), rolled back in under a second, all 26 files back byte for byte.
- **Recompute:** re-imputation, every analysis step and the site rebuild in 31 minutes; the stale mark cleared.
- **The installer** from the packs: `DNA-Analyzer-0.1.16-setup.exe`, 1,766 MB (it now carries the imputation pack),
  under GitHub's 2 GB per file. Its first page is the privacy text (`docs/PRIVACY.md` as plain text,
  `build_desktop.privacy_text`).

**An installer may put its own pack back:** an app update replaces `data/reference`, including a pack the feed
installed later. So the version in place is read from the pack's own `pack.json`, not the record, and a rollback is
refused when the files in place aren't the ones the last feed install put there.

**No code signing** (the user, 2026-12-18): the app is free, and a certificate is a yearly cost. Windows SmartScreen
warns on the installer, and the README and the release notes say to choose More info, then Run anyway. The update
feed is signed regardless: that signature, not a certificate, is what protects installed copies.

## Published (2026-12-18)

The first public release, made by hand from the tested build rather than by CI (the parity test against the dev
server ran on this installer):

- **`v0.1.51`** (marked Latest), tagged on `ed92a2c`: `DNA-Analyzer-0.1.51-setup.exe` (1,879,430,537 bytes, sha256
  `adc8afc0...`) and its `.sha256`. Creating the release creates the tag, which starts `release.yml`; its last step
  fails because the release already exists, and nothing is overwritten.
- **`data`**: `knowledge-2026-12-17.zip`, `imputation-2026-12-17.zip` and `references-2026-12-17.zip`, the packs the
  0.1.51 installer carries, next to the 2026-11-30 ones and the panel's five parts (2026-11-30, unchanged).
- **The feed**, `feed.json`, `feed.json.sig` and `SHA256SUMS.txt` in `data`, made with `release.py feed --app-version
  0.1.51 --windows ... --knowledge ... --imputation ... --references ... --panel <5 parts>` into
  `D:/DNA-Analyzer-build/release/0.1.51/` and signed with `D:/DNA-Analyzer-keys/update_key.pem`. It offers app
  0.1.51, the three 2026-12-17 packs and the panel, so a fresh install has nothing to update except the optional
  panel. The feed went up last, once every file it lists was in place.
