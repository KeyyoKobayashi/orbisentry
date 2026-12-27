#!/usr/bin/env python3
"""Read-only LanternScope host report. Run locally on Linux. No configuration files are printed."""
import json
import platform
import re
import shlex
import shutil
import socket
import subprocess
from pathlib import Path

def run(name, args):
    exe = shutil.which(name)
    if not exe:
        return None
    try:
        p = subprocess.run([exe, *args], capture_output=True, text=True, timeout=10, check=True, errors="replace")
        return p.stdout
    except (OSError, subprocess.SubprocessError):
        return None

def parse_json(text):
    if text is None:
        return None
    try:
        return json.loads(text)
    except ValueError:
        try:
            return [json.loads(line) for line in text.splitlines() if line.strip()]
        except ValueError:
            return None

def rows(text):
    value = parse_json(text)
    return [value] if isinstance(value, dict) else value

def release():
    values = {}
    try:
        for line in Path("/etc/os-release").read_text().splitlines():
            key, sep, value = line.partition("=")
            if sep and key in ("ID", "NAME", "PRETTY_NAME", "VERSION", "VERSION_ID"):
                try:
                    values[key] = " ".join(shlex.split(value))
                except ValueError:
                    pass
    except OSError:
        pass
    return values

def proc_fields(path, allowed):
    values = {}
    try:
        for line in Path(path).read_text().splitlines():
            key, sep, value = line.partition(":")
            if sep and key.strip() in allowed and key.strip() not in values:
                values[key.strip()] = value.strip()
    except OSError:
        pass
    return values

def main():
    if platform.system() != "Linux":
        raise SystemExit("Run this diagnostic on the Linux host.")
    cpu = proc_fields("/proc/cpuinfo", {"model name", "Hardware", "cpu cores"})
    memory = proc_fields("/proc/meminfo", {"MemTotal", "MemAvailable", "SwapTotal", "SwapFree"})
    disks = parse_json(run("lsblk", ["--json", "--bytes", "--output", "NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS,MODEL,TRAN"]))
    addresses = parse_json(run("ip", ["-j", "address", "show"]))
    interfaces = None if not isinstance(addresses, list) else [
        {"name": a.get("ifname"), "state": a.get("operstate"),
         "addresses": [{"address": x.get("local"), "prefix": x.get("prefixlen")}
                       for x in a.get("addr_info", [])]} for a in addresses]
    ts = parse_json(run("tailscale", ["status", "--json"]))
    tail = {"available": False}
    if isinstance(ts, dict):
        own = ts.get("Self") or {}
        tail = {"available": True, "state": ts.get("BackendState"),
                "addresses": own.get("TailscaleIPs") or ts.get("TailscaleIPs") or [],
                "dns_name": own.get("DNSName")}
    fmt = '{"id":{{json .ID}},"name":{{json .Names}},"image":{{json .Image}},"state":{{json .State}},"status":{{json .Status}},"ports":{{json .Ports}}}'
    containers = rows(run("docker", ["ps", "-a", "--format", fmt]))
    projects_raw = parse_json(run("docker", ["compose", "ls", "--all", "--format", "json"]))
    projects = None if not isinstance(projects_raw, list) else [
        {"name": p.get("Name"), "status": p.get("Status")} for p in projects_raw]
    units = rows(run("systemctl", ["list-units", "--all", "--type=service", "--no-pager", "--output=json"]))
    relevant = ("nextcloud", "keycloud", "protections", "mariadb", "redis", "docker", "cockpit", "portainer")
    services = None if not isinstance(units, list) else [
        {"name": u.get("unit"), "active": u.get("active"), "substate": u.get("sub")}
        for u in units if any(word in (u.get("unit") or "").lower() for word in relevant)]
    cockpit = run("dpkg-query", ["-W", "-f=${Status}", "cockpit"])
    try:
        uptime = float(Path("/proc/uptime").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        uptime = None
    report = {
        "distribution": release(), "kernel": platform.release(), "architecture": platform.machine(),
        "hostname": socket.gethostname(), "uptime_seconds": uptime, "cpu": cpu, "logical_cpus": __import__("os").cpu_count(),
        "memory": memory, "storage": disks, "network": interfaces, "tailscale": tail,
        "docker_containers": containers, "compose_projects": projects, "relevant_services": services,
        "cockpit_package_installed": cockpit.strip() == "install ok installed" if cockpit is not None else None,
        "portainer_container_observed": None if not isinstance(containers, list) else any("portainer" in str(c.get("image", "")).lower() for c in containers),
        "nextcloud_container_observed": None if not isinstance(containers, list) else any(
            "nextcloud" in str(c.get("image", "")).lower() or "keycloud" in str(c.get("name", "")).lower() for c in containers),
        "switch_commands": {name: shutil.which(name) for name in ("switch-to-ubuntu", "switch-to-kali")},
    }
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
