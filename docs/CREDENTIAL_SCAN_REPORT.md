# Orbisentry Credential Scan Report

- **Date:** 2026-12-28
- **Tool:** Gitleaks 8.30.1

## Working tree scan

Command:

```powershell
gitleaks dir --redact .
```

- **Result:** PASS
- **Approximate data scanned:** 41.39 MB
- **Findings:** No recognized leaks found

## Git history scan

Command:

```powershell
gitleaks git --redact .
```

- **Result:** PASS
- **Commits scanned:** 4
- **Findings:** No recognized leaks found
- **Exit code:** 0

## Scan scope and limitations

The scan was run locally on 2026-12-28 before the subsequent README, runner-diagnostic and documentation commits. Those later commits were not included in the four-commit history scan. Gitleaks detects recognized secret patterns; it is not a complete application security audit and does not verify runtime security, dependencies, permissions, package contents or production configuration.

Run both commands again against the final checkout before creating a binary release.

## Publication

The Orbisentry source was subsequently pushed to the public GitHub repository. This report does not certify the Debian package or Android APK for production release.
