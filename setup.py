"""Interactive, user-local Orbisentry setup for a source checkout."""
from pathlib import Path
import importlib.util
import os
import re
import shutil
import socket
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
WEB = ROOT / "web"

def dashboard_present():
    return any((WEB / directory / "index.html").is_file() for directory in ("dist", "bundled"))


def run(args, cwd=ROOT):
    print("+", " ".join(map(str, args)), flush=True)
    command = list(map(str, args))
    if command[0] in ("npm", "node"):
        command[0] = shutil.which(command[0]) or command[0]
    subprocess.run(command, cwd=cwd, check=True)


def require(*programs):
    missing = [program for program in programs if not shutil.which(program)]
    if missing:
        raise RuntimeError("Missing prerequisites: " + ", ".join(missing) +
                           ". See INSTALL.md.")


def require_node():
    require("node", "npm")
    version = subprocess.check_output(["node", "--version"], text=True).strip()
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", version)
    if not match or tuple(map(int, match.groups())) < (22, 18, 0):
        raise RuntimeError("Node.js 22.18 or newer is required. Found " + version)


def require_venv():
    if not PYTHON.is_file():
        raise RuntimeError("Project Python environment missing. Run setup first.")

def require_venv_support():
    if not importlib.util.find_spec("venv") or not importlib.util.find_spec("ensurepip"):
        raise RuntimeError("Python venv support is missing. On Ubuntu, install python3-venv, then retry setup.")


def venv_has_pip():
    if not PYTHON.is_file():
        return False
    try:
        return subprocess.run([str(PYTHON), "-m", "pip", "--version"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except OSError:
        return False


def build():
    require_node()
    run(["npm", "ci", "--no-audit", "--no-fund"], WEB)
    run(["npm", "run", "build"], WEB)


def install():
    if not dashboard_present():
        require_node()
    if VENV.exists() and not PYTHON.is_file():
        raise RuntimeError("Existing .venv is not usable on this platform. Use a fresh Linux checkout.")
    if not venv_has_pip():
        require_venv_support()
        try:
            run([sys.executable, "-m", "venv", VENV])
        except subprocess.CalledProcessError as exc:
            raise RuntimeError("Could not create the Python environment. Install your distribution's Python venv package and retry.") from exc
    run([PYTHON, "-m", "pip", "install", "-r", ROOT / "backend/requirements.txt"])
    if not dashboard_present():
        build()
    print("Setup complete. Choose Start dashboard next.")


def parse_port(value):
    try:
        port = int(value)
    except (ValueError, TypeError):
        raise RuntimeError("Port must be a number from 1 to 65535.") from None
    if not 1 <= port <= 65535:
        raise RuntimeError("Port must be a number from 1 to 65535.")
    return port


def start(port=8765):
    port = parse_port(port)
    require_venv()
    if not dashboard_present():
        raise RuntimeError("Dashboard files missing. Run setup or build first.")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", port))
    except OSError as exc:
        raise RuntimeError(f"Cannot use local port {port}. Choose another port. ({exc})") from exc
    print(f"Open http://127.0.0.1:{port} . Press Ctrl+C to stop.")
    try:
        run([PYTHON, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", str(port)],
            ROOT / "backend")
    except KeyboardInterrupt:
        print("\nDashboard stopped.")


def test():
    require_venv()
    run([PYTHON, "-m", "unittest", "discover", "-s", "tests"])
    run([PYTHON, "-m", "unittest", "discover", "-s", "tests"], ROOT / "backend")
    try:
        require_node()
    except RuntimeError as exc:
        print("Skipping frontend tests:", exc)
        return
    run(["npm", "run", "lint"], WEB)
    run(["npm", "test"], WEB)


def status():
    print("Project:", ROOT)
    print("Python environment:", "present" if PYTHON.is_file() else "missing")
    print("Web dashboard:", "present" if dashboard_present() else "missing")
    print("Node.js (optional):", shutil.which("node") or "missing")
    print("npm (optional):", shutil.which("npm") or "missing")


ACTIONS = {"install": install, "build": build, "start": start, "test": test, "status": status}
MENU = [("Install Python dependencies", "install"), ("Start dashboard", "start"),
        ("Rebuild dashboard (developer option)", "build"), ("Run tests", "test"), ("Show setup status", "status")]


def invoke(action, port=None):
    try:
        if action == "start" and port is not None:
            start(port)
        else:
            ACTIONS[action]()
        return 0
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        print("Setup error:", exc, file=sys.stderr)
        return 1


def main():
    if len(sys.argv) > 1:
        action = sys.argv[1]
        valid_length = len(sys.argv) == 2 or (action == "start" and len(sys.argv) == 3)
        if not valid_length or action not in ACTIONS:
            print("Usage: bash setup [install|build|start [port]|test|status]", file=sys.stderr)
            return 2
        return invoke(action, sys.argv[2] if len(sys.argv) == 3 else None)
    while True:
        print("\nOrbisentry setup")
        for index, (label, _) in enumerate(MENU, 1):
            print(f"  {index}. {label}")
        print("  0. Exit")
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if choice == "0":
            return 0
        if choice in {str(i) for i in range(1, len(MENU) + 1)}:
            action = MENU[int(choice) - 1][1]
            if action == "start":
                try:
                    port = input("Local port [8765]: ").strip() or "8765"
                except (EOFError, KeyboardInterrupt):
                    print()
                    continue
                invoke(action, port)
            else:
                invoke(action)
        else:
            print("Choose a number from 0 to 5.")


if __name__ == "__main__":
    sys.exit(main())
