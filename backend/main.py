from contextlib import asynccontextmanager
from pathlib import Path
import asyncio
import logging
import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from monitor import overview, os_identity, disks, network, docker_containers, physical_disks, services
from host_info import tailscale_status, boot_entries
from logs import application_logs, log_sources
from interfaces import interface_inventory
from inventory import application_inventory, docker_resources
from history import HistoryStore, Thresholds, HistoryPoint, Event
from schemas import Snapshot, OperatingSystem, Disk, NetworkInterface, Inventory
from version import VERSION

data_dir = os.environ.get("ORBISENTRY_DATA_DIR")
store = HistoryStore(Path(data_dir or Path(__file__).resolve().parent.parent / "data") / "monitoring.sqlite3")

async def sample_loop():
    while True:
        try:
            snapshot = await asyncio.to_thread(overview)
            await asyncio.to_thread(store.record, snapshot)
            inventory = await asyncio.to_thread(docker_containers)
            await asyncio.to_thread(store.record_containers, inventory, snapshot["timestamp"])
        except Exception:
            logging.getLogger("orbisentry").exception("Unable to record monitoring sample")
        await asyncio.sleep(30)

@asynccontextmanager
async def lifespan(app):
    await asyncio.to_thread(store.initialize)
    task = asyncio.create_task(sample_loop())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

app = FastAPI(title="Orbisentry", version=VERSION, lifespan=lifespan)

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "product": "Orbisentry", "version": VERSION, "mode": "read-only"}

@app.get("/api/v1/system/overview", response_model=Snapshot)
def system_overview():
    return overview()

@app.get("/api/v1/system/os", response_model=OperatingSystem)
def system_os():
    return os_identity()

@app.get("/api/v1/system/disks", response_model=list[Disk])
def system_disks():
    return disks()

@app.get("/api/v1/system/network", response_model=list[NetworkInterface])
def system_network():
    return network()

@app.get("/api/v1/system/block-devices")
def block_devices():
    return physical_disks()

@app.get("/api/v1/system/services")
def system_services():
    return services()

@app.get("/api/v1/system/tailscale")
def system_tailscale():
    return tailscale_status()

@app.get("/api/v1/os/boot-entries")
def os_boot_entries():
    return boot_entries()

@app.get("/api/v1/log-sources")
def available_log_sources():
    return log_sources()

@app.get("/api/v1/logs")
def logs(kind: str = Query(pattern="^(container|service)$"), target: str = Query(min_length=1, max_length=256)):
    try:
        return application_logs(kind, target)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

@app.get("/api/v1/interfaces")
def interfaces():
    return interface_inventory()

@app.get("/api/v1/docker/containers", response_model=Inventory)
def containers():
    return docker_containers()

@app.get("/api/v1/applications")
def applications():
    return application_inventory()

@app.get("/api/v1/docker/resources")
def resources():
    return docker_resources()

@app.get("/api/v1/monitoring/thresholds", response_model=Thresholds)
def get_thresholds():
    return store.thresholds()

@app.put("/api/v1/monitoring/thresholds", response_model=Thresholds)
def put_thresholds(value: Thresholds):
    store.set_thresholds(value)
    return value

@app.get("/api/v1/monitoring/history", response_model=list[HistoryPoint])
def monitoring_history(hours: int = Query(default=1, ge=1, le=168)):
    return store.history(hours * 3600)

@app.get("/api/v1/monitoring/events", response_model=list[Event])
def monitoring_events():
    return store.events()

@app.websocket("/api/v1/ws/metrics")
async def metrics(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await asyncio.to_thread(overview)
            await ws.send_json(Snapshot.model_validate(data).model_dump())
            await asyncio.sleep(5)
    except (WebSocketDisconnect, RuntimeError):
        return

web_root = Path(__file__).resolve().parent.parent / "web"
web_dist = web_root / "dist"
if not (web_dist / "index.html").is_file():
    web_dist = web_root / "bundled"
if web_dist.is_dir():
    app.mount("/", StaticFiles(directory=web_dist, html=True), name="web")
