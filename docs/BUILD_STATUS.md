# Orbisentry 2.0.0 development build

The following checks were completed locally.

| Check | Result |
| --- | --- |
| Backend unit tests | 21 passed |
| Local HTTP and WebSocket smoke tests | Passed |
| Web lint, unit tests and production build | Passed, 2 unit tests |
| Android unit tests and debug build | Passed |
| Android release build | Passed, unsigned |
| Ubuntu 26.04 amd64 package | Built under WSL; extracted package CLI and HTTP smoke test passed |

The local package and debug APK are in the ignored `artifacts` directory. Their SHA-256 checksums are recorded in `artifacts/SHA256SUMS`.

Full system installation, service lifecycle, upgrades and removal have not been validated. Ubuntu 24.04, Kali and other architectures remain unverified. The new GitHub workflows have not run remotely. Previous workflows reported startup failures.

No production release or signed APT repository is available. The package uses a systemd user service and binds the application to the local machine. Android debug builds are for testing.
