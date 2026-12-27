from __future__ import annotations
import json
import platform
import shlex
import shutil
import socket
import subprocess
import time
import threading
from pathlib import Path
import psutil

def read_release(path: Path = Path("/etc/os-release")) -> dict[str, str]:
    result = {}
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            try:
                parts = shlex.split(value, comments=False)
                result[key] = " ".join(parts)
            except ValueError:
                continue
    except OSError:
        pass
    return result

def os_identity() -> dict:
    release = read_release() if platform.system() == "Linux" else {}
    boot_id = None
    if platform.system() == "Linux":
        try:
            boot_id = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        except OSError:
            pass
    return {
        "id": release.get("ID", platform.system().lower()),
        "name": release.get("NAME", platform.system()),
        "pretty_name": release.get("PRETTY_NAME", platform.system()),
        "version": release.get("VERSION"),
        "version_id": release.get("VERSION_ID"),
        "id_like": release.get("ID_LIKE"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "hostname": socket.gethostname(),
        "boot_time": psutil.boot_time(),
        "boot_id": boot_id,
    }

def cpu_model() -> str | None:
    if platform.system() == "Linux":
        try:
            for line in Path("/proc/cpuinfo").read_text().splitlines():
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
        except OSError:
            pass
    return platform.processor() or None

def temperatures() -> float | None:
    try:
        sensors = psutil.sensors_temperatures()
        for name in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
            readings = sensors.get(name, [])
            if readings:
                return max(x.current for x in readings if x.current is not None)
    except (AttributeError, OSError, ValueError):
        pass
    return None

def disks() -> list[dict]:
    result = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            result.append({"device": part.device, "mount": part.mountpoint, "filesystem": part.fstype,
                           "total": usage.total, "used": usage.used, "free": usage.free, "percent": usage.percent})
        except (OSError, PermissionError):
            continue
    return result

def network() -> list[dict]:
    stats = psutil.net_if_stats()
    counters = psutil.net_io_counters(pernic=True)
    result = []
    for name, addresses in psutil.net_if_addrs().items():
        io = counters.get(name)
        result.append({"name": name, "up": stats[name].isup if name in stats else None,
                       "addresses": [a.address for a in addresses if a.family in (socket.AF_INET, socket.AF_INET6)],
                       "sent": io.bytes_sent if io else None, "received": io.bytes_recv if io else None})
    return result

_snapshot_lock = threading.Lock()
_snapshot_cache = None
_snapshot_at = 0.0
_previous_net = {}

def overview() -> dict:
    global _snapshot_cache, _snapshot_at, _previous_net
    with _snapshot_lock:
        now = time.monotonic()
        if _snapshot_cache is not None and now - _snapshot_at < 2:
            return _snapshot_cache
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        cpu_percent = psutil.cpu_percent(interval=0.1)
        interfaces = network()
        elapsed = now - _snapshot_at
        for item in interfaces:
            old = _previous_net.get(item["name"])
            for field, rate in (("sent", "sent_per_second"), ("received", "received_per_second")):
                current = item[field]
                item[rate] = max(0, current - old[field]) / elapsed if old and current is not None and old[field] is not None and elapsed > 0 else None
        _previous_net = {item["name"]: item for item in interfaces}
        result = {"timestamp": time.time(), "os": os_identity(), "cpu": {
            "model": cpu_model(), "percent": cpu_percent,
            "cores": psutil.cpu_count(logical=False), "threads": psutil.cpu_count(),
            "temperature": temperatures()},
            "memory": {"total": memory.total, "available": memory.available, "percent": memory.percent},
            "swap": {"total": swap.total, "percent": swap.percent},
            "disks": disks(), "network": interfaces}
        _snapshot_cache, _snapshot_at = result, now
        return result

def physical_disks() -> dict:
    exe = shutil.which("lsblk") if platform.system() == "Linux" else None
    if not exe:
        return {"available": False, "devices": []}
    try:
        proc = subprocess.run([exe, "--json", "--bytes", "--output",
            "NAME,MODEL,SIZE,TYPE,FSTYPE,MOUNTPOINTS,TRAN"], capture_output=True,
            text=True, timeout=5, check=True)
        return {"available": True, "devices": json.loads(proc.stdout).get("blockdevices", [])}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {"available": False, "devices": []}

def docker_containers() -> dict:
    exe = shutil.which("docker")
    if not exe:
        return {"available": False, "reason": "Docker executable unavailable", "containers": []}
    try:
        proc = subprocess.run([exe, "ps", "-a", "--format", '{"ID":{{json .ID}},"Names":{{json .Names}},"Image":{{json .Image}},"State":{{json .State}},"Status":{{json .Status}},"Ports":{{json .Ports}},"Project":{{json (.Label "com.docker.compose.project")}}}'],
                              capture_output=True, text=True, timeout=8, check=True)
        rows = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        return {"available": True, "reason": None, "containers": [
            {"id": r.get("ID"), "name": r.get("Names"), "image": r.get("Image"),
             "state": r.get("State"), "status": r.get("Status"), "ports": r.get("Ports"), "project": r.get("Project") or None} for r in rows]}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {"available": False, "reason": "Docker inventory unavailable", "containers": []}

_services_lock = threading.Lock()
_services_cache = None
_services_at = 0.0

def services() -> dict:
    global _services_cache, _services_at
    if platform.system() != "Linux" or not shutil.which("systemctl"):
        return {"available": False, "reason": "systemd inventory unavailable", "services": []}
    with _services_lock:
        now = time.monotonic()
        if _services_cache is not None and now - _services_at < 30:
            return _services_cache
        exe = shutil.which("systemctl")
        try:
            units = subprocess.run([exe, "list-units", "--all", "--type=service", "--no-pager", "--output=json"],
                                   capture_output=True, text=True, timeout=8, check=True)
            rows = json.loads(units.stdout)
            files = subprocess.run([exe, "list-unit-files", "--type=service", "--no-pager", "--output=json"],
                                   capture_output=True, text=True, timeout=8, check=True)
            states = {r["unit_file"]: r.get("state") for r in json.loads(files.stdout)}
            result = {"available": True, "reason": None, "services": [
                {"name": r.get("unit"), "description": r.get("description"),
                 "active": r.get("active"), "substate": r.get("sub"),
                 "startup": states.get(r.get("unit"))} for r in rows]}
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
            result = {"available": False, "reason": "systemd inventory unavailable", "services": []}
        _services_cache, _services_at = result, now
        return result
