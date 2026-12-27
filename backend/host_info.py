"""Read-only host discovery. Return selected fields from local system tools."""
from __future__ import annotations
import json
import platform
import re
import shlex
import shutil
import subprocess
from pathlib import Path

def command(name: str, args: list[str], timeout: int = 8) -> str | None:
    executable = shutil.which(name)
    if not executable:
        return None
    try:
        result = subprocess.run([executable, *args], capture_output=True, text=True,
                                timeout=timeout, check=True, errors="replace")
        return result.stdout
    except (OSError, subprocess.SubprocessError):
        return None

def tailscale_status() -> dict:
    if not shutil.which("tailscale"):
        return {"available": False, "reason": "Tailscale executable unavailable"}
    output = command("tailscale", ["status", "--json"])
    if output is None:
        return {"available": False, "reason": "Tailscale status unavailable"}
    try:
        data = json.loads(output)
        own = data.get("Self") or {}
        return {"available": True, "state": data.get("BackendState"),
                "addresses": own.get("TailscaleIPs") or data.get("TailscaleIPs") or [],
                "dns_name": own.get("DNSName", "").rstrip(".") or None}
    except (ValueError, TypeError, AttributeError):
        return {"available": False, "reason": "Tailscale status could not be read"}

def boot_entries(paths=None) -> dict:
    if platform.system() != "Linux":
        return {"available": False, "reason": "Linux GRUB inventory unavailable", "entries": []}
    paths = paths or [Path("/boot/grub/grub.cfg"), Path("/boot/grub2/grub.cfg")]
    for path in paths:
        try:
            entries = []
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                if not re.match(r"^\s*menuentry\s", line):
                    continue
                try:
                    words = shlex.split(line, comments=True)
                    if len(words) > 1:
                        entries.append(words[1])
                except ValueError:
                    continue
            return {"available": True, "source": str(path), "entries": entries,
                    "switch_commands": {n: shutil.which(n) for n in ("switch-to-ubuntu", "switch-to-kali")}}
        except OSError:
            continue
    return {"available": False, "reason": "No readable GRUB configuration", "entries": [],
            "switch_commands": {n: shutil.which(n) for n in ("switch-to-ubuntu", "switch-to-kali")}}

def processes() -> list[dict]:
    import psutil
    rows = []
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            info = proc.info
            if info.get("name"):
                rows.append({"pid": info["pid"], "name": info["name"]})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return rows
