"""Start the local LanternScope dashboard and open it in the default browser."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8765"

def ready():
    try:
        with urllib.request.urlopen(URL + "/api/v1/health", timeout=2) as response:
            health = json.load(response)
            return health.get("status") == "ok" and health.get("mode") == "read-only"
    except (OSError, ValueError):
        return False

def main():
    if not ready():
        python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not python.exists():
            raise SystemExit("Python environment missing. Follow README.md setup.")
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        with (ROOT / "local-server.log").open("a", encoding="utf-8") as out, (ROOT / "local-server-error.log").open("a", encoding="utf-8") as err:
            process = subprocess.Popen([str(python), "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8765"],
                                       cwd=ROOT / "backend", stdout=out, stderr=err, creationflags=flags)
        for _ in range(30):
            if ready():
                break
            if process.poll() is not None:
                break
            time.sleep(.5)
        if not ready():
            raise SystemExit("Dashboard did not start. See local-server-error.log.")
    if "--no-browser" not in sys.argv:
        webbrowser.open(URL)
    print("LanternScope: " + URL)

if __name__ == "__main__":
    main()
