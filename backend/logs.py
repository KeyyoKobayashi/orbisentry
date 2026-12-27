"""Application log retrieval from locally discovered containers and services."""
import re
from host_info import command
from monitor import docker_containers, services
from inventory import registrations

def application_service_names() -> set[str]:
    registered, _ = registrations()
    names = {name for app in registered for name in app.services}
    inventory = services()
    keywords = ("nextcloud", "keycloud", "protections", "mariadb", "redis", "portainer")
    names.update(s["name"] for s in inventory["services"]
                 if any(k in s["name"].lower() for k in keywords))
    return names

def log_sources() -> dict:
    containers = docker_containers()
    return {"sources": [
        *[{"kind": "container", "target": c["id"], "label": c["name"]} for c in containers["containers"]],
        *[{"kind": "service", "target": name, "label": name} for name in sorted(application_service_names())]
    ]}

def application_logs(kind: str, target: str) -> dict:
    if kind == "container":
        inventory = docker_containers()
        matches = [c for c in inventory["containers"] if c["id"] == target]
        if not inventory["available"] or not matches:
            raise LookupError("Container unavailable")
        from host_info import shutil
        executable = shutil.which("docker")
        if not executable:
            raise LookupError("Docker unavailable")
        import subprocess
        try:
            result = subprocess.run([executable, "logs", "--timestamps", "--tail", "200", target],
                                    capture_output=True, text=True, timeout=10, errors="replace")
            if result.returncode:
                return {"available": False, "lines": [], "reason": "Container logs unavailable"}
            output = result.stdout + result.stderr
        except (OSError, subprocess.SubprocessError):
            return {"available": False, "lines": [], "reason": "Container logs unavailable"}
    elif kind == "service":
        inventory = services()
        if not inventory["available"] or target not in application_service_names() or not any(s["name"] == target for s in inventory["services"]):
            raise LookupError("Service unavailable")
        output = command("journalctl", ["--no-pager", "--output=short-iso", "--lines=200", "--unit", target])
        if output is None:
            return {"available": False, "lines": [], "reason": "Service logs unavailable"}
    else:
        raise LookupError("Unsupported log source")
    return {"available": True, "reason": None, "lines": output[-131072:].splitlines()[-200:]}
