# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the Android app adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). The app version comes from the git tag (`v1.2.3` → `versionName` 1.2.3); content-only changes outside a release get dated sections.

**How to read this:**
- Newest first. Dates are commit dates. The whole history is here; search it (`Ctrl+F`) for an error message, a file name or a feature.
- `(a3f291)` is a short SHA — `git show a3f291` to see the diff.
- Entries explain symptom + cause, not just "fixed."
- Last known-good commit: search for `✅`. The first hit from the top is the newest version or change that was checked and worked.

---

## [Unreleased]
_Changes since the last version._

---

## [v1.2.4] — 2026-12-17 ✅ `a309556`
_27 new documents (53 in all), from PRs #8, #9 and #10. No app code change._

### Added
- 6 documents from an uploaded *Règlements et normes* zip, 53 in all. Règlements et examens: *Règlement intérieur 2024* (before the 2015 one), *Règlement des études et des évaluations* (2017), *Règlement des évaluations 2024*, *Charte des thèses 2024*, *Cahier des normes pédagogiques nationales* (CNCES 2015, harmonized 2017; national, so the share text names no faculty). Programmes des études: *Formation initiale en médecine (2024)*. Years come from the documents and their PDF creation dates. Files kept as uploaded (all < 650 KB, text layer present).
  - Not added, already shipped with the same bytes: the zip's *Charte des examens 2017* and *Référentiel du stage hospitalier*, and the uploaded *Carnet de stage 2015*.
  - ECOS guide kept as is: the two uploaded copies (3.6 MB, 6.2 MB with OCR) are ~200 dpi page images; the repo's 16 MB copy is the vector original (sharper when zoomed, CONTEXT §6). The OCR copy's only gain is selectable text, which the app doesn't use.
- 2 more documents (28 in all): *Projet décanal 2019-2023* (227 pages, 11.9 MB; re-saving gains nothing) in Guides de la faculté; *Organisation et déroulement des examens écrits* in Règlements et examens. They missed v1.2.3: PR #7 was merged before they were pushed.
- 19 documents from the faculty page *Formation spécialisante médecine* (fmpm.uca.ma, `page_id=5266`), 47 in all, in three new sections that mirror the page:
  - **Formation spécialisante (résidanat)**: accès et durée (internat, résidanat), spécialités disponibles (2024), formation du résident. The page's *Guide de Résident* line has no link; it is the *Guide du résident et de l'interne 2017* the repo already ships (the copy the owner uploaded has the same bytes), so that entry moved from Guides de la faculté to this section, 4th as on the page. Same id: favorites and recents keep pointing to it.
  - **Résidanat : documents administratifs**: circulaire conjointe n° 031 (2013) on residency administration (ministries, share text names no faculty), attestation, dossier de stage, 7 stage request forms (chirurgie, biologie, médecine, pédiatrie, militaires, Casablanca/Rabat, étranger < 6 mois), congés, pièces for the 1st-year exam and the DSM.
  - **Collège des spécialités** (2018): présentation, charte, réflexions sur la formation du résident.
  - Checked: all 19 files are byte-identical to a second download, open and render, and each matches its link label on the page.
  - *Spécialités disponibles* is the file already in the repo but unused (`liste-specialites-fmpm-2024.pdf`, same bytes as the site's): renamed and now shipped, which reverses T023.
  - Files are kept as downloaded (all < 130 KB). The forms, the circulaire and the 1st-year exam note are scans without a text layer; the congés / attestation / DSM notes have OCR with garbled letterheads. The site's three WordPress uploads 404 with the link as written (NFC): the server stores them NFD.

---

## [v1.2.3] — 2026-12-10 ✅ `5de31e9`
_8 new documents (26 in all), from PR #7._

### Added
- New **Simulation médicale** section (app Guides tab + download page), 2 FMPM documents on the simulation centre CSI-2S: *Guide Simulation* (44 pages) and *Simulation médicale à la FMPM* (3 pages, the teaching project). Two other uploads (*Centre de simulation CSI-2S* presentation, *L'enseignement par simulation à la FMPM*) were left out: they repeat pages 27–40 of the Guide (same 2017-2018 review). Two of the uploaded files were the same *Guide Simulation* (identical bytes): added once. The Illustrator guide has no editor bloat (re-saving saves < 1 KB): kept as-is.
- 6 more documents (26 in all): *Guide de l'étudiant 2020* (3rd edition) in Guides de la faculté; *Charte du stage hospitalier*, *Référentiel du stage hospitalier*, *Chefs de service et référents de stage*, *Carnet de stage 2015* in Guides de stage; *Guide de l'ECOS* (2016) in Règlements et examens.
- *Guide de l'ECOS* came in at 40 MB, over the 25 MB limit: its text is drawn as vector outlines (no text layer), stored by Quartz with 4-decimal coordinates. Rounding path coordinates to 0.1 pt (colours to 3 decimals) brings it to 15.9 MB, still vector, renders identical (0.004 % of pixels differ at 200 dpi). Not searchable, as in the original.

---

## [v1.2.1] — 2026-12-07
_Adds the update check. From this version on, the app finds the next releases by itself; from v1.0.0 or v1.2.0, install this one by hand once (over the old one: the checklist is kept)._

### Added
- Update check: **Paramètres → Mises à jour** button, and an automatic check at startup at most once a week (switch to turn it off). A newer GitHub Release prompts **Mettre à jour** (opens the APK in the browser) / **Plus tard** (that version isn't offered again automatically). `(07c15cf)`

### Changed
- **Architectural:** the app now declares the `INTERNET` permission (normal, granted at install, no prompt) for the update check, its only network use: one GET to the GitHub releases API, nothing sent. Debug builds never check automatically. `(07c15cf)`

### Removed
- "Descriptif des modules de 1re année": its 76 pages are the first 76 of the S1–S8 descriptif (1st to 4th year), which stays; 1.7 MB less in the APK. 18 documents. `(cc75954)`

### Fixed
- `main` CI failed after PR #5 with `AssertionError at AppSmokeTest.kt:42`: the new Settings test scrolled with the lazy-list helper, but Settings is a plain scrolling `Column`; now `performScrollTo()`. Test-only, the app was unaffected. `(5a31c3f)`

---

## [v1.2.0] — 2026-12-07
_Section added afterwards with v1.2.1: v1.2.0 was released from `7dac131` (PR #4) before the CHANGELOG had its own heading, so its release notes have no CHANGELOG excerpt._

### Added
- 13 documents in the app and on the site (19 in all): règlement intérieur 2015, charte des examens 2017, modalités de validation, barème and blank answer sheet for QCM, programme 2015 (FM1–FM7), module descriptions (1st year; S1–S8), stage calendar template, FMPC internat/résidanat guides 2021 (médecine, pharmacie). `(7dac131)`
- Medicine 4+2 and pharmacy 5+1 "architecture modulaire" tables, transcribed from images into vector PDFs by `scripts/build_architecture.py`; cut-off words completed in grey italics, the illegible S4 stage length left as "…". `(7dac131)`
- `index.html` download page, generated from `data/guides.json` + `data/index.json` by `scripts/build_site.py`: APK of the latest release, documents by section, 78 objective PDFs, accent-insensitive search, year filter; `.nojekyll` for GitHub Pages. `(7dac131)`
- `check_data.py` now checks `guides.json` (fields, slug ids, byte-exact NFC paths, 25 MB) and fails if `index.html` is stale. `(7dac131)`

### Changed
- Guides tab grouped by section (`categorie` in `guides.json`); share text names the source faculty (`etablissement`: FMPM by default, FMPC for the Casablanca guides, none for the transcriptions). `(7dac131)`
- Charte des examens 8.1 → 2.0 MB and modalités de validation 16.4 → 0.8 MB by stripping Illustrator/Photoshop editing data; every page pixel-identical (MuPDF and Poppler). `(7dac131)`

### Fixed
- `others/Guide-de-létudiant-FMPM-2024.pdf` was stored with an NFD name while `guides.json` used NFC: byte-exact lookups (web servers, `check_data.py`) missed it. Renamed to NFC. `(7dac131)`

---

## [v1.0.0] — 2026-10-23
_First release of the Android app, signed with the public key committed in `android/signing/`._

### Added
- Android app **Externat FMPM** in `android/` (Kotlin, Compose, Material 3, minSdk 24 / target 37): fully offline, no permissions. `(9e7f832, f460c50)` ✅ verified (f460c50): lint clean, 15/15 tests, R8 release build
- Objectifs module: 43 specialties by category, year/version filters (remembered), accent-insensitive name + full-text search with highlights. `(f460c50)`
- Per-objective checklist saved in DataStore, keyed by stable objective `id`; progress `12 / 20`, `Tout décocher` with confirmation. `(f460c50)`
- PDF viewer on platform `PdfRenderer`: background rendering, LRU bitmap cache, pinch/double-tap zoom with re-render, page jump, `Ouvrir avec une autre application` fallback. `(f460c50)`
- Share PDFs via `FileProvider` with readable names (`Cardiologie - 3A - objectifs de stage 2022.pdf`), save anywhere via SAF. `(f460c50)`
- Guides tab (6 full guides from `data/guides.json`), Favoris & récents (last 20), settings (theme, dynamic color, inverted dark pages). `(9e7f832, f460c50)`
- Tablet / landscape: navigation rail and list-detail two-pane layout. `(f460c50)`
- `data/objectifs.json` — 1,331 objectives extracted from `drafts/*.docx` by `scripts/build_app_data.py`, with `data/objectifs_report.md` for review. `(a38a66a)` ✅ verified (a38a66a): deterministic rerun, `check_data.py` OK
- `scripts/check_data.py` — CI check: every `fichier` exists, objectives match `index.json`, unique IDs. `(a38a66a)`
- GitHub Actions `android.yml`: data check, lint, tests, R8 APK artifact `externat-fmpm-apk`; `v*` tag → Release with `.apk` + `.zip`. `(b30c4e8)`
- Manual release: run the Android workflow on `main` with input `version` (e.g. `1.0.1`); it creates the tag and the Release itself, since cloud sessions can't push tags. `(pending)`
- Hyphenated tags (`v1.1.0-beta.1`) are published as GitHub pre-releases; release notes start with the tag's CHANGELOG section. `(0006055, bdc0563)`

### Changed
- **Breaking:** test APKs from the Actions tab built before v1.0.0 were signed with throwaway debug keys and can't be updated to v1.0.0 — uninstall them once (checklist lost), then install from Releases. `(pending)`
- Architectural: release signing uses `android/signing/externat-fmpm-release.jks`, committed on purpose (personal project), instead of GitHub secrets; every build is signed with the same key. `(pending)`
- Architectural: Gradle task `copy<Variant>AppContent` copies repo PDFs/JSON into generated assets with ASCII slugs, so no PDF is duplicated under `android/`. `(9e7f832)`
- README: new "Application Android" section (install, signing, releases, content updates); `drafts/*.docx` are now a data source, no longer "unused drafts". `(1e37530)`

### Fixed
- Build failed with `Failed to create MD5 hash for file … th��sard 2015 fmpm.pdf (No such file or directory)` — JVM ran in a POSIX locale; CI now sets `LC_ALL=C.UTF-8`. `(b30c4e8)`
- Robolectric UI tests would fail on CI with `Android SDK 36 requires Java 21 (have Java 17)` — pinned to SDK 34. `(b30c4e8)`

### Security
- The release signing key and its password are **public** in the repo (owner's choice): anyone can sign an APK that phones accept as an update of this app. Install only APKs from this repo's Releases. `(pending)`
- APKs, AABs, other keystores and `local.properties` stay git-ignored (`.gitignore` has a single exception for the release key). `(9e7f832, pending)`

### Broken
- Not yet run on a real device or emulator: PDF rendering, zoom, WhatsApp share and the SAF save flow are only build/lint-checked. `(f460c50)`

---

## 2026-10-23 — objectives split per specialty
### Added
- 78 objective PDFs in `objective par specialite/` (43 specialties × years × 2022/old) cut from the two stage guides by `scripts/build_objectives.py`. `(da1cd4f)`
- `data/specialites.json` (source of truth, specialty → version → year → pages) and generated `data/index.json`. `(da1cd4f)`
- Full guides in `sources/` (2022 guide, rasterized 15 MB copy of the 68 MB old guide, text list of old objectives) and `others/` (student, resident, thesis guides). `(da1cd4f)`
- Hand-corrected OCR transcriptions of both guides in `drafts/`. `(da1cd4f)`
- README with specialty table between `<!-- TABLE:START -->` / `<!-- TABLE:END -->` (rewritten by the build script). `(da1cd4f)`

---

## 2026-10-23 — the first commit
- Project started: empty repository with `.gitattributes` (`* text=auto`). `(763665d)`

---

[Unreleased]: https://github.com/achma-learning/externat-fmpm-docs/compare/v1.2.1...HEAD
[v1.2.1]: https://github.com/achma-learning/externat-fmpm-docs/compare/v1.2.0...v1.2.1
[v1.2.0]: https://github.com/achma-learning/externat-fmpm-docs/compare/v1.0.0...v1.2.0
[v1.0.0]: https://github.com/achma-learning/externat-fmpm-docs/releases/tag/v1.0.0

---

## Update Protocol (Verbatim)
> **For the AI Assistant:** When asked to "Update CHANGELOG.md":
> 1. Quick mode (default): find the most recent SHA cited in the existing file. Full rebuild (only if I ask, or there's no file): start from the first commit.
> 2. Run `git log` and `git diff --stat` for everything since that SHA.
> 3. Apply the WIP Decoder — derive intent from diffs when commit messages are vague.
> 4. Group consecutive same-intent commits into single entries; split when intent changes.
> 5. Skip noise (lockfiles, formatter passes, typos, no-op commits).
> 6. Detect version bumps in manifests — if found, move the `[Unreleased]` entries into a `## [vX.Y.Z] — YYYY-MM-DD` section and add its link reference at the bottom.
> 7. Append new entries above existing ones. **Never rewrite past entries** except to fix factual errors or repair the Keep a Changelog shape (and note the correction inline).
> 8. Keep every past section, however old. Never trim, archive or delete history.
> 9. Keep every entry under 2 lines. The file itself has no length limit.
> 10. Add ✅ markers only for tagged versions and for changes I confirmed or a check passed. For "rescue", follow Rescue Mode.
> 11. Follow [Keep a Changelog](https://keepachangelog.com/en/): bucket order, ISO dates, link references, `[YANKED]`, deprecations and breaking changes always listed.
