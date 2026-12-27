"""Existing web interfaces. URLs are provided by the operator in a local file."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from pydantic import BaseModel, Field, ValidationError
from host_info import command
from monitor import docker_containers, services

CONFIG = Path(os.environ.get("LANTERNSCOPE_CONFIG_DIR", Path(__file__).resolve().parent.parent / "config")) / "interfaces.json"

class Link(BaseModel):
    kind: str
    url: str

class Links(BaseModel):
    links: list[Link] = []

def valid_url(url: str) -> bool:
    try:
        p = urlsplit(url)
        return p.scheme in ("http", "https") and bool(p.hostname) and not p.username and not p.password
    except ValueError:
        return False

def interface_inventory() -> dict:
    try:
        config = Links.model_validate_json(CONFIG.read_text(encoding="utf-8-sig"))
        error = None
    except FileNotFoundError:
        config, error = Links(), None
    except (OSError, ValidationError):
        config, error = Links(), "Interface configuration could not be read"
    containers = docker_containers()
    units = services()
    result = []
    for kind, title, terms in (("cockpit", "Cockpit", ("cockpit",)),
                               ("portainer", "Portainer", ("portainer",)),
                               ("nextcloud", "Nextcloud", ("nextcloud", "keycloud"))):
        observed = any(any(t in ((c.get("name") or "") + " " + (c.get("image") or "")).lower()
                           for t in terms) for c in containers["containers"])
        observed |= any(any(t in (u["name"] or "").lower() for t in terms) for u in units["services"])
        if kind == "cockpit":
            package = command("dpkg-query", ["-W", "-f=${Status}", "cockpit"])
            observed |= package is not None and package.strip() == "install ok installed"
        urls = [link.url for link in config.links if link.kind == kind and valid_url(link.url)]
        result.append({"kind": kind, "name": title, "observed": True if observed else
                       (False if containers["available"] or units["available"] else None), "urls": urls})
    return {"interfaces": result, "config_error": error}
