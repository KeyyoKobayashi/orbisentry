# Environment report

The development workspace was Windows. The intended Linux host has not been inspected.

The local builds used Python 3.14, Node.js 24, Android SDK 35 and JDK 21. Docker and systemd integration require validation on the target Linux host.

Run `python3 scripts/diagnose-linux.py` on the host to collect a read-only report. Review the output before sharing it because it includes hostnames, network addresses, mount paths and application names.
