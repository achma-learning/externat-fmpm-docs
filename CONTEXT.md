# Externat FMPM — AI Context File
_Last synced: 2026-12-17 @ 8ec475f (+ branch: 53 documents, Règlements et normes zip)_

## 1. What This Is (Plain English)
- **In one sentence:** a pocket library for Marrakech medical students. It holds the official hospital-internship objectives, cut by specialty and year, plus the faculty's guides, and an Android app that shows them offline with a tick-box checklist.
- **Why it exists:** the objectives are buried in two long PDF guides (2022 and an older one). This repo cuts them into one PDF per specialty/year, pulls out their text, and puts everything in a phone app you can use on a hospital floor without network.
- **Who uses it:** the owner (a FMPM student) on their own phone and tablet, maybe friends via the APK. Not on the Play Store, not an official faculty app.
- **Vibe:** polished personal tool. Strict about data accuracy (medical objectives are never invented or reworded), relaxed about everything else.

## 2. How To Run It
- **Setup once:**
  - Python 3 + `pip install pymupdf python-docx` (data scripts).
  - JDK 17+ and the Android SDK with API 37. Point `android/local.properties` at it (`sdk.dir=…`, not committed) or set `ANDROID_HOME`.
  - Linux only: `export LC_ALL=C.UTF-8` before Gradle, or file names with accents break the build.
- **Regenerate the data:** `python scripts/build_objectives.py`, then `python scripts/build_app_data.py`, then `python scripts/build_site.py` (download page), then `python scripts/check_data.py`.
- **Add a guide/document:** PDF in `others/` (NFC name, < 25 MB) + one line in `data/guides.json`, then `build_site.py`. No app code.
- **See the app:** `cd android && ./gradlew :app:assembleDebug` → install `android/app/build/outputs/apk/debug/app-debug.apk` on a phone.
- **Tests + lint:** `cd android && ./gradlew :app:testDebugUnitTest :app:lintDebug`.
- **Build / deploy:** every push to `main` → GitHub Actions builds the APK (artifact `externat-fmpm-apk`). Pushing a tag `v1.2.3` → GitHub Release with `.apk` + `.zip`. Steps are in `RELEASE.md`.
- **Required secrets:** none. The release key is committed on purpose (`android/signing/`). The Gradle build only reads `VERSION_CODE` and `VERSION_NAME`, which CI sets (`android/app/build.gradle.kts:13-14`). No `.env` file.
- **Ship an update:** ask Claude Code "release v1.0.1". That means: move CHANGELOG `[Unreleased]` to the new version, merge to `main`, then run the **Android** workflow on `main` with input `version=1.0.1`. The workflow creates the tag and the Release (`RELEASE.md`). Cloud sessions can't push tags (`the remote end hung up unexpectedly`).

## 3. Tech Stack
- **Data side:** Python 3, `pymupdf` (cut/compress/read PDFs), `python-docx` (reads the hand-corrected transcriptions).
- **App:** Kotlin 2.4.21, Jetpack Compose BOM 2026.09.00 (Material 3 1.4.0), AGP 9.4.1 with built-in Kotlin, Gradle 9.8.2, compileSdk/targetSdk 37, minSdk 24 (`android/gradle/libs.versions.toml`).
- **Load-bearing libs:** navigation-compose 2.10.2, material3-adaptive 1.3.0 (list-detail), material3-adaptive-navigation-suite, DataStore Preferences 1.3.0, kotlinx-serialization-json 1.12.0. PDFs are drawn by the platform `android.graphics.pdf.PdfRenderer` (no PDF library). Icons are local vector drawables.
- **Tests:** JUnit 4, Robolectric 4.17 (on SDK 34), Compose ui-test.
- **What kind of project:** content repo (PDFs + JSON) + single-module Android app + CI.
- **External services:** one at runtime: the GitHub releases API (`…/data/Updates.kt`), weekly at startup in release builds or on demand, user can turn it off. GitHub Actions for builds and releases.

## 4. Code Map (The Important Files Only)
- `data/specialites.json` — **source of truth**: specialty → version → year → source pages. Edit this, never `index.json`.
- `scripts/build_objectives.py` — cuts the guides into `objective par specialite/`, rewrites `data/index.json` and the README table between `<!-- TABLE:START -->` / `<!-- TABLE:END -->`.
- `scripts/build_app_data.py` — docx → `data/objectifs.json` + `data/objectifs_report.md`. Watch out: the heading → specialty maps (`HEADINGS_2022`, `HEADINGS_OLD`, `SWITCH_OLD`) are hand-written.
- `scripts/check_data.py` — CI sanity check (files exist, IDs unique, objectives match entries).
- `data/guides.json` — the 53 guides/documents shipped in the app and listed on the site. `categorie` = section in the Guides tab (order of first appearance); `etablissement` = faculty named when sharing (default `FMPM`, `FMPC (Casablanca)`, or `""` when unknown).
- `scripts/build_site.py` — generates root `index.html` (download page) from `guides.json` + `index.json`. Stdlib only, deterministic; `check_data.py` fails if the page is stale. `.nojekyll` lets GitHub Pages serve files as-is.
- `scripts/build_architecture.py` — source text of the two "architecture modulaire" tables transcribed from images; prints them to PDF with headless Chrome. Edit cells there, never the PDFs.
- `android/app/build.gradle.kts` — build config + `CopyAppContentTask`, which copies repo PDFs/JSON into generated assets with ASCII names.
- `android/app/src/main/java/io/github/achmalearning/externat/MainActivity.kt` — **open first**: splash, edge-to-edge, theme.
- `…/ui/ExternatApp.kt` — navigation (bottom bar / rail, routes).
- `…/data/Catalog.kt`, `Filters.kt`, `Search.kt` — pure logic, unit-tested.
- `…/data/UserPreferences.kt` — DataStore: checklist, favorites, recents, settings, update-check state.
- `…/data/Updates.kt` — update check: GitHub `releases/latest`, version compare, weekly rhythm. Prompt dialog in `ExternatApp.kt`, button in `ui/settings/SettingsScreen.kt`.
- `…/ui/viewer/PdfViewer.kt` + `PdfDocument.kt` — PDF viewer (zoom, cache, rendering).
- `android/app/src/test/…/CatalogTest.kt`, `AppSmokeTest.kt` — data tests + Robolectric UI smoke tests.
- `.github/workflows/android.yml` — CI, signing (and the stable-tag guard), release creation.
- `android/signing/externat-fmpm-release.jks` — the public release key. **Never replace it.**
- `RELEASE.md` — how to ship; `android/README.md` — app architecture.

## 5. Rules For Editing This Code
- **Never invent, reword or "fix the meaning" of an objective.** Only light cleanup (hyphenation, spaces, merged lines). Real source errors are fixed in `drafts/*.docx`, then the script is rerun.
- Content changes = edit `data/specialites.json` or `drafts/*.docx` → run both build scripts → commit the generated files. No app code changes for content.
- Never commit APKs, AABs, other keystores, `local.properties` or build folders (`.gitignore`). The one committed key is `android/signing/externat-fmpm-release.jks`. Every committed file stays under 25 MB (GitHub web upload limit).
- Don't copy PDFs into `android/`: the Gradle task pulls them from the repo at build time.
- App: no network except the update check (one GET to the GitHub releases API, nothing sent; owner asked for it). Only the normal `INTERNET` permission, no runtime permissions, no install permission (the APK opens in the browser), no analytics, no Firebase. Stable AndroidX/Jetpack libraries only, no alpha. Every new dependency needs a reason.
- UI text is French, in `res/values/strings.xml` (plurals where a count is shown).
- Lint must stay at "No issues found" (`abortOnError = true`).
- Keep the `<!-- TABLE:START -->` / `<!-- TABLE:END -->` markers in `README.md`.
- Releases: tags on `main` only, never moved or deleted (`RELEASE.md`).

## 6. Fragile Bits & Landmines
- **Objective IDs are positional** (`cardiologie:2022:3A:01` = 1st objective of that entry). Inserting or removing an objective in a docx shifts later IDs, so already-ticked boxes move to the wrong objective. Prefer appending.
- **Signing key = update path.** Android only updates an app with an APK signed by the same key. All releases are signed with the public repo key (`android/signing/`, password in `build.gradle.kts`, public on purpose). Replacing or regenerating that key forces every user to uninstall, and the checklist is lost. Accepted trade-off: anyone can sign an "update" with it.
- **fmpm.uca.ma downloads:** WordPress uploads (`/wp-content/uploads/…`) with accents 404 when fetched as linked (NFC); request the NFD-encoded URL. The `wd.fmpm.uca.ma` files are plain ASCII names.
- **Accented file names:** every tracked path is NFC (the 2024 student guide was NFD until 2026-12; renamed). Web servers (GitHub Pages) match bytes, so an NFD file 404s from `index.html`: `check_data.py` now rejects any `fichier` that isn't found byte-exactly. The Gradle copy task still tolerates NFD (`resolve()` in `build.gradle.kts`). The JVM needs a UTF-8 locale on Linux (symptom: `Failed to create MD5 hash for file … th��sard`).
- **`build_app_data.py` heuristics:**
  - a line ending with ":" becomes the sub-header of the lines after it;
  - a `)` that closes a parenthesis that was never opened ends that list;
  - lowercase continuation lines get merged into the previous line.
  They were tuned on the current docx, so read `data/objectifs_report.md` after any source change.
- **Scrambled rows in the old guide** (e.g. `cardiaque chez Décrire un l'aspect…`) are scrambled in the source itself. They are flagged in the report, not fixed.
- **Robolectric must stay on SDK 34** (`android/app/src/test/resources/robolectric.properties`): SDK 35+ needs Java 21, CI uses JDK 17 (`Android SDK 36 requires Java 21`). The `--add-opens=java.base/jdk.internal.access` test flag in `build.gradle.kts` is also needed.
- **Maven Central 429s:** local Gradle runs sometimes hit `Received status code 429 … Too Many Requests`. Retry with `--max-workers=2`; it isn't a code problem.
- **PDF viewer zoom:** gesture detectors sit outside the `graphicsLayer` (screen coordinates), and the LazyColumn's own scroll sits inside it (unscaled). Reordering these modifiers breaks zoom or scrolling. The extra bottom padding while zoomed is what lets you reach the last page.
- **Bitmap recycling:** `PageCache` recycles only bitmaps that aren't displayed (`acquire`/`release` in a `DisposableEffect`). Recycling one still on screen crashes with "trying to use a recycled bitmap".
- **Skip on cleanup passes:** these look removable but aren't.
  - `sources/guide de stage old - compresse.pdf`: 15 MB rasterized copy. The 68 MB original lives only in git-ignored `sources/original/`.
  - `drafts/*.docx`: the text source, not leftovers.
  - `android/distribution/README-installation.txt`: goes into the release zip.
  - `CLAUDE.md`: pointer to this file.
- **Editor bloat in PDFs:** Illustrator/Photoshop exports can carry their editing copy in `/PieceInfo` (Charte des examens was 8 MB, modalités 16 MB). Strip it with PyMuPDF (`xref_set_key(page, "PieceInfo", "null")`, `save(garbage=4, deflate=True)`) and compare renders. Re-saving iLovePDF files makes them bigger: keep those as-is.
- **Outlined-text PDFs (ECOS guide):** InDesign → Quartz exports with text as vector paths are huge (40 MB). Round content-stream path coordinates to 0.1 pt and keep colour operands at ≥ 3 decimals (rounding `rg` values to 1 decimal changes colours); compare renders. Don't rasterize what can stay vector.
- **Transcribed tables:** `{{…}}` in `build_architecture.py` = word completed where the source image was cut (grey italics in the PDF); "…" = illegible (pharmacy S4 stage length). Never fill these in by guess.
- **Update check depends on release shape:** it reads the latest *non-pre-release* GitHub Release, strips `v` from the tag and takes the first `.apk` asset. Renaming the asset to something not ending in `.apk`, or publishing without one, silently means "no update". Debug builds never auto-check (`BuildConfig.AUTO_UPDATE_CHECK`), so Robolectric tests stay offline.
- **Known warnings (harmless today):** the test file uses `createAndroidComposeRule`, deprecated in favor of the `v2` API (which needs explicit test synchronization). Gradle also prints "Deprecated Gradle features… incompatible with Gradle 10", coming from plugins.

## 7. Current State
- **Last shipped:** `v1.2.3` (2026-12-10, `5de31e9`): PR #7, 8 new documents (simulation, student guide 2020, ECOS guide, stage documents), 26 documents.
- **Last merged:** PR #9: 19 résidanat documents from the faculty's *Formation spécialisante médecine* page, 3 new sections mirroring it (the 2017 resident guide moved into the first one); with PR #8 (*Projet décanal*, *Organisation des examens écrits*).
- **Working on now:** branch `claude/beautiful-hopper-6ip8qd`: 6 documents from an uploaded *Règlements et normes* zip (règlement intérieur 2024, règlement des études et des évaluations, règlement des évaluations 2024, charte des thèses 2024, cahier des normes pédagogiques nationales 2015, formation initiale 2024): 53 documents, 27 in `[Unreleased]`. Next release (v1.2.4) would ship them.
- **Next up:** see `TRAJECTORY.md`.

## 8. Update Protocol (Verbatim)
> **For the AI Assistant:** When asked to "Update CONTEXT.md":
> 1. Re-run Phase 0 — check for new or changed `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` / `.github/` files, merge what's new, and re-run Phase 3 so each of them still points to `CONTEXT.md`.
> 2. Re-scan the tree, manifests, and `.github/workflows/` for drift.
> 3. Read our recent conversation for new decisions, fragile bits discovered, or shifted goals.
> 4. Refresh the `_Last synced_` line with today's date and current commit SHA.
> 5. Rewrite — do not append. One clean source of truth. Preserve still-true content, revise the rest.
> 6. Keep §1 and §2 in plain English. Keep the file under ~200 lines.
