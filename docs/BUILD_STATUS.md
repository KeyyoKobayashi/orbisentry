# Orbisentry 2.0.0 development build

## Previously recorded local build results

The following checks were completed in the development environment before the latest GitHub Actions investigation.

| Check | Result |
| --- | --- |
| Backend unit tests | 21 passed |
| Local HTTP and WebSocket smoke tests | Passed |
| Web lint, unit tests and production build | Passed; 2 unit tests |
| Android unit tests and debug build | Passed |
| Android release build | Built, unsigned |
| Ubuntu 26.04 amd64 package | Built under WSL; extracted-package CLI and HTTP smoke test passed |

The local package and debug APK were stored in the ignored `artifacts` directory on the development machine. Their checksums were recorded in `artifacts/SHA256SUMS`. These local files are not available as GitHub release assets.

## Outstanding validation

- Full system installation, service lifecycle, upgrades and removal have not been validated.
- Ubuntu 24.04, Kali and other architectures remain unverified.
- Production Android signing has not been configured or verified.
- No independent application security audit has been completed.
- No signed APT repository or v2.0.0 GitHub release has been published.
- The production Linux server remains unverified.

## GitHub Actions status

The source is published on the public `main` branch. The CI workflow and a minimal `ubuntu-latest` runner probe have both been triggered remotely. Both failed before their first step, with no runner assigned and no job logs. The minimal probe does not build or test application code, so the failure points to hosted-runner allocation rather than a demonstrated application defect.

See [PUBLICATION_READINESS.md](PUBLICATION_READINESS.md) for run IDs, scan scope, release gates and deployment boundaries.

No production deployment has been performed. Android debug builds are for testing only.
