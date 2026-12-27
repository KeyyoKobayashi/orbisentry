# Orbisentry 2.0.0 publication readiness

## Source publication status

- Orbisentry 2.0.0 has not received a security audit.
- Ubuntu installation testing remains pending.
- The Android artifact is a debug build, intended for debug signing. Its signature has not been independently verified. It is unsuitable for a production release.
- Privileged administration functionality remains unassessed.
- No production deployment is approved.

The source publication request authorized a normal push of `main`. The requested credential check remains unperformed, so the push is on hold. No binary artifacts, release or APT repository were published.

## Final verification

Publication remains on hold. No push, tag, release, signing or deployment was performed.

| Check | Status |
| --- | --- |
| Commit and branch | Verified: `main` at `1ce7cd328336c5641ac6a552ecfc2f4182bf8516` |
| Working tree | Verified: this report is untracked; no tracked changes were present |
| Security audit | Not performed. No scanner result or comprehensive source, history, artifact or configuration review is available |
| Ubuntu installation | Pending. No verified disposable Ubuntu 26.04 environment was used |
| Android identity | Verified from APK metadata: `com.lanternscope.app`, `2.0.0`, code `2`, minimum API `26` |
| Android signing | Debug build only. Production signing has not been verified |
| CI | Previous runs failed at startup, with no jobs or logs available |

The existing Android ID was retained for upgrade continuity. Changing it in a future release would create a distinct Android application and require an explicit product decision.

The failed runs used `.github/workflows/build.yml` under the previous commit. GitHub reported `startup_failure` and an empty job list for [run 52123635677](https://github.com/KeyyoKobayashi/orbisentry/actions/runs/52123635677), [run 52123578096](https://github.com/KeyyoKobayashi/orbisentry/actions/runs/52123578096) and [run 52122980988](https://github.com/KeyyoKobayashi/orbisentry/actions/runs/52122980988). The latest run had no check runs or failed logs. The failure occurred before any job ran. Available metadata does not identify the cause, so runner availability, configuration and other causes remain unconfirmed. The candidate replaces the old workflow with CI and release-candidate workflows. Their remote execution remains pending.

Fresh installation, service startup, dashboard access after installation, upgrade, removal, reinstall and persistent-data preservation remain untested. The earlier extracted-package smoke test does not establish those results. No production server was accessed.

The remaining blockers are an independent security review, disposable installation testing, production signing and release configuration, and successful remote CI. Publication requires explicit approval.

**Publication is on hold.** The required security audit has not been performed. No push, release or APT publication was made.

## Repository and history

The local branch is `main` at `1ce7cd328336c5641ac6a552ecfc2f4182bf8516`. The remote is [KeyyoKobayashi/orbisentry](https://github.com/KeyyoKobayashi/orbisentry). A fetch of `main` returned `c8f02d4f87654450740eb2ed27fb3cf203ac6ed0`. The local branch is one commit ahead and zero behind, so a normal fast-forward push was compatible at the time of checking.

The working tree and index were clean before this report was added. The tracked-file inventory contained 81 files and there were no untracked files. The commit history and change list were checked as Git metadata only. The complete change list for the candidate appears below.

## Security audit and signing

The working tree, history, configuration and artifacts have not received the requested security scan. No clean result can be asserted. An independent qualified reviewer must complete the requested review before publication.

Production signing configuration and required GitHub secrets have not been verified. No signed APT repository has been published or tested. Do not publish unsigned packages as a production release.

## Debian package

The built package reports `orbisentry`, version `2.0.0+ubuntu26.04`, architecture `amd64`, and dependencies `python3 (>= 3.14), python3 (<< 3.15)`. The earlier extracted-package CLI and HTTP smoke test passed under WSL.

Full installation, service lifecycle, upgrade, removal and persistent-data behavior remain untested. The available Ubuntu WSL instance was not established to be a clean disposable test environment, so the package was not installed there. No production server or its data was touched.

## Android

The debug APK metadata reports application ID `com.lanternscope.app`, version name `2.0.0`, version code `2`, and minimum Android API `26`. Its SHA-256 is `16730c504dbda9bc97af0a6455cc27ebf6f3307f4f9ab13c63ca9370e539b67b`.

The earlier release build was unsigned. Production signing configuration has not been independently verified. The debug APK is for testing and is not a production-signed release.

## GitHub Actions

Both workflow files parsed as YAML locally. This does not establish GitHub Actions semantic validity. CI declares push, pull request, manual and reusable triggers. The release-candidate workflow declares tag and manual triggers and produces workflow artifacts. The current workflow does not publish an APT repository or a GitHub release.

The latest remote runs shown by GitHub were older runs with `startup_failure`. The candidate workflows have not run remotely. Permissions, secret handling and production publishing configuration have not been security-reviewed.

## Remaining steps

1. Obtain the independent security audit required by the publication request. Stop if it reports a finding.
2. Validate installation, upgrade and removal in a disposable Ubuntu 26.04 environment.
3. Have the release owner resolve signing and determine any required GitHub secrets. Their names and values are not established here.
4. Recheck the remote branch and obtain explicit approval before a normal push of the existing commit.
5. Validate the resulting CI runs. Publish a signed APT repository only after its separate release process is complete and tested.

This report is a new working-tree file and is outside commit `1ce7cd3`. Including it in GitHub would require a separate commit.

## Candidate change list

The following paths are changed by `1ce7cd3` relative to its parent. The complete tree also includes unchanged tracked files.

- "A" ".env.example"
- "M" ".gitattributes"
- "D" ".github/workflows/build.yml"
- "A" ".github/workflows/ci.yml"
- "A" ".github/workflows/release.yml"
- "M" ".gitignore"
- "A" "API.md"
- "A" "APT_REPOSITORY.md"
- "A" "CHANGELOG.md"
- "A" "CONTRIBUTING.md"
- "A" "INSTALL.md"
- "A" "LICENSE"
- "M" "README.md"
- "A" "RELEASE_PROCESS.md"
- "A" "SECURITY.md"
- "A" "SUPPORTED_DISTRIBUTIONS.md"
- "D" "Start LanternScope.cmd"
- "A" "Start Orbisentry.cmd"
- "A" "TROUBLESHOOTING.md"
- "A" "UNINSTALL.md"
- "A" "UPDATE.md"
- "M" "android/app/build.gradle.kts"
- "M" "android/app/src/main/AndroidManifest.xml"
- "M" "android/app/src/main/java/com/lanternscope/app/MainActivity.kt"
- "A" "android/app/src/main/res/drawable/orbisentry_icon.xml"
- "A" "android/app/src/test/java/com/lanternscope/app/FormatTest.kt"
- "M" "android/settings.gradle.kts"
- "M" "backend/interfaces.py"
- "M" "backend/inventory.py"
- "M" "backend/main.py"
- "A" "backend/version.py"
- "M" "docs/API.md"
- "A" "docs/BUILD_STATUS.md"
- "A" "docs/GITHUB_SETUP_GUIDE.md"
- "M" "docs/generate-icons.py"
- "D" "docs/installation.md"
- "M" "docs/openapi.json"
- "D" "docs/revised-status.md"
- "M" "docs/smoke-test.py"
- "M" "launch.py"
- "M" "packaging/build-deb.py"
- "A" "packaging/cli.py"
- "D" "packaging/lanternscope"
- "D" "packaging/lanternscope.service"
- "A" "packaging/orbisentry"
- "A" "packaging/orbisentry.service"
- "A" "packaging/release-notes.py"
- "M" "packaging/test-deb.py"
- "M" "scripts/diagnose-linux.py"
- "A" "web/eslint.config.js"
- "M" "web/index.html"
- "M" "web/package-lock.json"
- "M" "web/package.json"
- "M" "web/public/icon-192.png"
- "M" "web/public/icon-512.png"
- "M" "web/public/icon.svg"
- "M" "web/public/manifest.webmanifest"
- "M" "web/public/sw.js"
- "M" "web/src/DiscoveryViews.tsx"
- "A" "web/src/format.ts"
- "M" "web/src/main.tsx"
- "A" "web/tests/format.test.js"
