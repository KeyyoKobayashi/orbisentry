# Troubleshooting

- If the page does not load, run `orbisentry --status` and inspect `systemctl --user status orbisentry`.
- For user-service output, use `journalctl --user -u orbisentry`.
- A missing inventory means the local tool or its data was unavailable. Run `python3 scripts/diagnose-linux.py` from the source tree for a read-only host report.
- A package dependency error can indicate an unsupported Ubuntu release or Python version.
- The Android app needs an already available HTTPS backend. A loopback-only server cannot be reached from a phone.
