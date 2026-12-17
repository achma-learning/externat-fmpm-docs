# Releases

What users can download, now and before. History of every change: [`CHANGELOG.md`](./CHANGELOG.md). All releases: [GitHub Releases](https://github.com/achma-learning/externat-fmpm-docs/releases).

## Tracks
| Track | Release file(s) | Comes from | Version source | Tag prefix | Users get it from |
|---|---|---|---|---|---|
| Android app | `externat-fmpm-X.Y.Z.apk`, `externat-fmpm-X.Y.Z.zip` (APK + `README-installation.txt`) | built by CI: `./gradlew :app:assembleRelease` in `.github/workflows/android.yml`, never committed | the git tag (`v1.2.3` → `versionName` 1.2.3); `versionCode` = CI run number | `v` | GitHub Releases (sideload) |

The PDFs and JSON in the repo are not a separate track: they ship inside the APK.

## Current versions
| Track | Version | Tag | Date | Download latest | Download exactly this version |
|---|---|---|---|---|---|
| Android app | 1.2.4 | `v1.2.4` | 2026-12-17 | [latest release](https://github.com/achma-learning/externat-fmpm-docs/releases/latest) | [`externat-fmpm-1.2.4.apk`](https://github.com/achma-learning/externat-fmpm-docs/releases/download/v1.2.4/externat-fmpm-1.2.4.apk) |

## Roll back a user
1. Android refuses an APK with a lower `versionCode` than the installed one, so **uninstall first**. This **erases the checklist, favorites and settings**: there is no export yet.
2. Download the older `.apk` from its release page (pinned link: `…/releases/download/<tag>/externat-fmpm-<version>.apk`) and install it.
3. From v1.2.1 the app checks for updates weekly and will offer the newer release again: tap **Plus tard** once (that version is then not offered automatically again) or turn off **Paramètres → Mises à jour → Vérifier chaque semaine**. v1.0.0 and v1.2.0 have no update check.

Also: an APK signed with a different key can't be installed over the current one either. All releases use the repo key, so this only concerns APKs from other sources (or debug builds).

## Signing
- Every release APK is signed with the **public key committed in the repo**: `android/signing/externat-fmpm-release.jks`, alias `externat`, password `externat-fmpm` (`android/app/build.gradle.kts`). It's public on purpose: personal project, sharing is fine. No GitHub secrets needed.
- **Never replace or regenerate it:** a new key means every user has to uninstall (checklist lost). Accepted trade-off: anyone could sign an APK that phones accept as an update of this app.

## How to release
**Easiest:** ask Claude Code "release v1.0.1" (or the next version). It does the steps below.

🤖 Agent mode, through CI. No tag push is needed (Claude Code cloud sessions can't push tags): the workflow creates the tag itself.
0. The update check in the app (from v1.2.1) reads the latest non-pre-release Release and its first `.apk` asset: keep the asset name ending in `.apk`.
1. Move CHANGELOG `[Unreleased]` → `## [vX.Y.Z] — YYYY-MM-DD` (the workflow copies that section into the release notes) and merge to `main`; CI green on `main`.
2. Start the **Android** workflow manually on `main` with input `version` = `X.Y.Z`: GitHub → Actions → Android → **Run workflow** (or Claude Code's GitHub Actions tool). Pushing a tag `vX.Y.Z` from a terminal does the same.
3. The workflow builds and signs the APK, zips it with `README-installation.txt`, and runs `gh release create vX.Y.Z --target <main sha>` with SHA-256 sums. A version with a hyphen (`1.1.0-beta.1`) becomes a **pre-release**. A manual run from another branch, or with a malformed version, fails on purpose.
5. Check the release page, then mark the CHANGELOG heading ✅ and add a row below.

Manual fallback (🧭): GitHub → Actions → Android → the tag's run → artifact `externat-fmpm-apk`, then Releases → Draft a new release → choose the tag → drag in the APK.

## Release checklist
- [ ] `python scripts/check_data.py` OK; `./gradlew :app:lintDebug :app:testDebugUnitTest :app:assembleRelease` green (CI does all three)
- [ ] CHANGELOG section dated `## [vX.Y.Z] — YYYY-MM-DD`
- [ ] Tag pushed; release lists `.apk` + `.zip` with non-zero sizes and SHA-256; one download tested
- [ ] CHANGELOG heading ✅ with the tag SHA; history row added here

## Release history
Newest first.
| Date | Tag | Commit | Files | Notes |
|---|---|---|---|---|
| 2026-12-17 | `v1.2.4` | `a309556` | `.apk`, `.zip` | 27 new documents (projet décanal, examens écrits, résidanat sections, règlements et normes), 53 documents. Workflow started by the owner (the cloud session's token can't dispatch it or create tags) |
| 2026-12-10 | `v1.2.3` | `5de31e9` | `.apk`, `.zip` | 8 new documents (simulation, guide de l'étudiant 2020, ECOS, stage), 26 documents |
| 2026-12-07 | `v1.2.1` | `21f88ed` | `.apk`, `.zip` | update check (weekly + Settings button), 18 documents |
| 2026-12-07 | `v1.2.0` | `7dac131` | `.apk`, `.zip` | 13 new documents grouped by section, download site |
| 2026-10-24 | `v1.0.0` | `5842a5b` | `.apk`, `.zip` | first release, public repo key |

---

## Update Protocol (Verbatim)
> **For the AI Assistant:** when asked to "release", "ship" or "update RELEASE.md":
> 0. Say which mode you're in (🤖 Agent / 🧭 Manual / Mixed).
> 1. Phase 0: read RELEASE.md, CHANGELOG `[Unreleased]`, version sources, release candidates, tags, releases (Manual: ask me to paste what you can't open).
> 2. Phase 1: ask me what ships — only what RELEASE.md → Tracks doesn't answer yet.
> 3. Phase 2: which tracks changed since their last tag, and the bump for each.
> 4. Phase 3: prepare the bump, the CHANGELOG move, RELEASE.md, the files and the notes (Manual: as numbered file cards).
> 5. Phase 4: show me the plan and **stop**.
> 6. After my OK, Phase 5: ship it (Agent) or walk me through it step by step (Manual), verify, mark ✅, update RELEASE.md.
