import json
import os
import tempfile
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from websockets.sync.client import connect

root = Path(__file__).resolve().parents[1]
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
temporary = tempfile.TemporaryDirectory()
env = dict(os.environ, LANTERNSCOPE_DATA_DIR=temporary.name)
server = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(port)],
    cwd=root / "backend", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
base = f"http://127.0.0.1:{port}"
try:
    for attempt in range(60):
        try:
            urllib.request.urlopen(base + "/api/v1/health", timeout=1).close()
            break
        except OSError:
            if server.poll() is not None:
                raise RuntimeError("Backend exited")
            time.sleep(.25)
    else:
        raise RuntimeError("Backend did not start")
    for endpoint in ("health", "system/overview", "system/os", "system/disks", "system/network", "system/block-devices", "docker/containers", "docker/resources", "applications", "system/services", "monitoring/thresholds", "monitoring/history", "monitoring/events", "system/tailscale", "os/boot-entries", "interfaces", "log-sources"):
        with urllib.request.urlopen(base + "/api/v1/" + endpoint, timeout=10) as response:
            json.load(response)
        print("PASS", endpoint)
    with urllib.request.urlopen(base + "/", timeout=5) as response:
        assert b"LanternScope" in response.read()
    print("PASS dashboard HTML")
    with connect(f"ws://127.0.0.1:{port}/api/v1/ws/metrics", open_timeout=5) as ws:
        snapshot = json.loads(ws.recv(timeout=10))
        assert "os" in snapshot and "cpu" in snapshot
    print("PASS metrics WebSocket")
finally:
    server.terminate()
    server.wait(timeout=10)
    temporary.cleanup()
