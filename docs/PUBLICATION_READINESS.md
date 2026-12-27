# Orbisentry 2.0.0 publication readiness

## Current publication state

- The source repository is public: https://github.com/KeyyoKobayashi/orbisentry
- The `main` branch includes the Orbisentry source and the publication-status README correction.
- The source push is complete. The Debian package, Android APK and a new v2.0.0 GitHub release have not been published.
- No production deployment is approved or performed.
- The existing GitHub `v1.0.0` release belongs to the previous product name.

## Verification completed

| Check | Result |
| --- | --- |
| Source publication | Published to public `main` |
| Gitleaks working-tree scan | PASS on 2026-12-28; approximately 41.39 MB scanned; no recognized leaks found |
| Gitleaks Git-history scan | PASS on 2026-12-28; 4 commits scanned; no recognized leaks found |
| Backend unit tests | 21 passed in the previously recorded local build |
| HTTP and WebSocket smoke tests | Passed in the previously recorded local build |
| Web lint, unit tests and production build | Passed in the previously recorded local build; 2 unit tests |
| Android unit tests and debug build | Passed in the previously recorded local build |
| Android release build | Built unsigned in the previously recorded local build |
| Ubuntu 26.04 amd64 package | Built under WSL; extracted-package CLI and HTTP smoke test passed |
| Full installation / upgrade / removal | Not tested |
| Independent security audit | Not completed |
| Production Android signing | Not configured or verified |
| Signed APT repository | Not published |

The Gitleaks report records the exact scan scope. It covered the working tree and four Git commits at the time of scanning. Later commits were not included in that history scan. Gitleaks is a credential-pattern scanner, not a complete application security audit.

## GitHub Actions investigation

The current CI workflow and a separate minimal runner-probe workflow were both pushed to `main`.

The most recent CI run is [52139695993](https://github.com/KeyyoKobayashi/orbisentry/actions/runs/52139695993). The minimal hosted-runner probe is [52139696084](https://github.com/KeyyoKobayashi/orbisentry/actions/runs/52139696084).

Both failed before any workflow step executed. The job metadata reports `runner_id: 0`, an empty runner name, and no steps. No job logs or artifacts were produced. The minimal probe uses `ubuntu-latest` and only runs a shell echo; it does not checkout the repository, install dependencies, or run Orbisentry code.

This establishes that the current CI blocker is not caused by the application's build or test commands. The available GitHub API data does not expose the underlying runner-allocation error. GitHub Support needs to investigate hosted-runner provisioning for this repository/account. Do not change application code to mask this infrastructure failure.

## Product scope and safety

Orbisentry 2.0.0 is a local, read-only Linux monitoring dashboard. It has no login system and no privileged host-control interface. Do not expose it to an untrusted network. Service management, arbitrary command execution, privileged administration, SSH integration and remote-access configuration are not implemented.

The physical Linux server and its installed services remain unverified. Do not install this candidate on the production KEYDECK server until isolated installation, upgrade, removal and data-preservation tests are complete. Existing Nextcloud data, Docker volumes, GRUB configuration and OS-switch scripts must remain untouched.

## Remaining release gates

1. Resolve GitHub-hosted runner allocation and obtain successful CI runs for Ubuntu 24.04, Ubuntu 26.04 and Android.
2. Re-run credential scanning against the final source tree and full intended history.
3. Complete an independent application security review.
4. Validate package installation, service lifecycle, upgrade, removal and persistence in a disposable Ubuntu environment.
5. Configure and verify production Android signing if a production APK is intended.
6. Review the release artifacts and checksums, then publish a GitHub release only after all gates pass.
7. Treat a signed APT repository as a separate publication task.
8. Obtain separate approval before any production deployment.

**Status: source published; binary release and production deployment remain on hold.**
