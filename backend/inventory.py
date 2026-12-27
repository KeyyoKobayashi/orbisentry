from __future__ import annotations
import json
import os
from concurrent.futures import ThreadPoolExecutor
import shutil
import subprocess
import threading
import time
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError
from monitor import docker_containers, services
from host_info import processes

CONFIG = Path(os.environ.get("LANTERNSCOPE_CONFIG_DIR", Path(__file__).resolve().parent.parent / "config")) / "applications.json"

class Registration(BaseModel):
    id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    projects: list[str] = []
    containers: list[str] = []
    services: list[str] = []
    processes: list[str] = []

class Registry(BaseModel):
    applications: list[Registration] = []

def registrations() -> tuple[list[Registration], str | None]:
    try:
        data = Registry.model_validate_json(CONFIG.read_text(encoding="utf-8-sig"))
        ids = [a.id for a in data.applications]
        if len(set(ids)) != len(ids):
            return [], "Application IDs must be unique"
        return data.applications, None
    except FileNotFoundError:
        return [], None
    except (OSError, ValidationError):
        return [], "Application registry could not be read"

def health(container: dict) -> str:
    state = (container.get("state") or "").lower()
    status = (container.get("status") or "").lower()
    if state != "running":
        return "not running"
    if "(unhealthy)" in status:
        return "unhealthy"
    if "(healthy)" in status:
        return "healthy"
    if "(health: starting)" in status:
        return "starting"
    return "not reported"

def application_inventory() -> dict:
    inventory = docker_containers()
    regs, error = registrations()
    containers = inventory["containers"]
    service_inventory = services()
    units = service_inventory["services"]
    process_rows = processes()
    used = set()
    used_units = set()
    applications = []
    for reg in regs:
        members = [c for c in containers if c.get("name") in reg.containers or
                   (c.get("project") and c["project"] in reg.projects)]
        used.update(c["id"] for c in members)
        matched_units = [u for u in units if u["name"] in reg.services]
        used_units.update(u["name"] for u in matched_units)
        matched_processes = [p for p in process_rows if p["name"] in reg.processes]
        applications.append({"id": reg.id, "name": reg.name, "description": reg.description,
                             "registered": True, "containers": [dict(c, health=health(c)) for c in members],
                             "services": matched_units, "processes": matched_processes})
    groups = {}
    for c in containers:
        if c["id"] not in used:
            key = c.get("project") or c["name"]
            groups.setdefault(key, []).append(c)
    for name, members in groups.items():
        text = " ".join(str(c.get("name", "")) + " " + str(c.get("image", "")) for c in members).lower()
        label = "Nextcloud" if "nextcloud" in text else "Protections Bot" if "protections" in text else name
        applications.append({"id": "discovered:" + name, "name": label, "description": name if label != name else "",
                             "registered": False, "containers": [dict(c, health=health(c)) for c in members],
                             "services": [], "processes": []})
    keywords = ("nextcloud", "keycloud", "protections", "mariadb", "redis", "portainer")
    for unit in units:
        if unit["name"] not in used_units and any(k in unit["name"].lower() for k in keywords):
            applications.append({"id": "service:" + unit["name"], "name": unit["name"],
                "description": unit.get("description") or "", "registered": False,
                "containers": [], "services": [unit], "processes": []})
    registered_names = {name for r in regs for name in r.processes}
    for process in process_rows:
        if process["name"] not in registered_names and "protections" in process["name"].lower():
            applications.append({"id": "process:" + str(process["pid"]), "name": process["name"],
                "description": "Process name match", "registered": False, "containers": [],
                "services": [], "processes": [process]})
    available = inventory["available"] or service_inventory["available"] or bool(process_rows)
    return {"available": available, "reason": None if available else "Application runtimes unavailable",
            "registry_error": error, "applications": applications}

_lock = threading.Lock()
_cache = None
_cache_at = 0.0

def docker_resources() -> dict:
    global _cache, _cache_at
    with _lock:
        now = time.monotonic()
        if _cache is not None and now - _cache_at < 30:
            return _cache
        exe = shutil.which("docker")
        if not exe:
            return {"available": False, "reason": "Docker executable unavailable", "resources": {}}
        commands = {
            "images": ["image", "ls"],
            "networks": ["network", "ls"],
            "volumes": ["volume", "ls"],
            "projects": ["compose", "ls", "--all"],
            "stats": ["stats", "--no-stream", "--all"],
        }
        def collect(item):
            key, args = item
            try:
                proc = subprocess.run([exe, *args, "--format", "{{json .}}"],
                                      capture_output=True, text=True, timeout=8, check=True)
                output = proc.stdout.strip()
                if output.startswith("["):
                    rows = json.loads(output)
                else:
                    rows = [json.loads(line) for line in output.splitlines() if line.strip()]
                fields = {
                    "images": ("Repository", "Tag", "ID", "Size"),
                    "networks": ("Name", "ID", "Driver", "Scope"),
                    "volumes": ("Name", "Driver"),
                    "projects": ("Name", "Status", "ConfigFiles"),
                    "stats": ("ID", "Name", "CPUPerc", "MemUsage", "MemPerc", "NetIO", "BlockIO", "PIDs"),
                }[key]
                return key, {"available": True, "rows": [{f: row.get(f) for f in fields} for row in rows]}
            except (OSError, subprocess.SubprocessError, ValueError, TypeError, AttributeError):
                return key, {"available": False, "rows": []}
        with ThreadPoolExecutor(max_workers=5) as pool:
            resources = dict(pool.map(collect, commands.items()))
        available = any(item["available"] for item in resources.values())
        _cache = {"available": available, "reason": None if available else "Docker resources unavailable", "resources": resources}
        _cache_at = now
        return _cache
