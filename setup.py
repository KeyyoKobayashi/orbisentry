"""Interactive, user-local Orbisentry setup for a source checkout."""
from pathlib import Path
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import webbrowser
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
WEB = ROOT / "web"
BOOKMARKS = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "orbisentry" / "dashboards.json"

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

def install_node():
    if sys.platform != "linux" or not shutil.which("apt-get"):
        raise RuntimeError("This optional installer requires Ubuntu or Debian with apt-get.")
    command = ["apt-get", "install", "nodejs", "npm"]
    if os.geteuid() != 0:
        require("sudo")
        command.insert(0, "sudo")
    run(command)
    try:
        require_node()
        print("Node.js and npm are ready for frontend development.")
    except RuntimeError as exc:
        print("Installed distribution packages may be too old for frontend development:", exc)
        print("Normal dashboard use does not require Node.js.")


def dashboard_url(value):
    value = value.strip()
    if any(character.isspace() for character in value):
        raise RuntimeError("Dashboard addresses cannot contain spaces.")
    if "://" not in value:
        value = "http://" + value
    try:
        parts = urlsplit(value)
        port = parts.port
        if parts.scheme not in ("http", "https") or not parts.hostname or parts.username or parts.password:
            raise ValueError
        if parts.query or parts.fragment or parts.path not in ("", "/") or (port is not None and not 1 <= port <= 65535):
            raise ValueError
    except ValueError:
        raise RuntimeError("Enter a dashboard address such as http://192.168.1.10:9000.") from None
    return urlunsplit((parts.scheme, parts.netloc, "/", "", ""))


def load_dashboards():
    if not BOOKMARKS.exists():
        return []
    try:
        entries = json.loads(BOOKMARKS.read_text(encoding="utf-8"))
        if not isinstance(entries, list) or any(not isinstance(e, dict) or
                not isinstance(e.get("name"), str) or not isinstance(e.get("url"), str) for e in entries):
            raise ValueError
        return [{"name": e["name"], "url": dashboard_url(e["url"])} for e in entries]
    except (ValueError, RuntimeError) as exc:
        raise RuntimeError("Saved dashboard file could not be read. Check " + str(BOOKMARKS)) from exc


def save_dashboards(entries):
    BOOKMARKS.parent.mkdir(parents=True, exist_ok=True)
    BOOKMARKS.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def dashboards():
    entries = load_dashboards()
    while True:
        print("\nDashboard addresses")
        print("  1. Local default — http://127.0.0.1:8765/")
        for index, entry in enumerate(entries, 2):
            print(f"  {index}. {entry['name']} — {entry['url']}")
        print("  a. Add an existing dashboard address")
        print("  r. Remove a saved address")
        print("  0. Back")
        try:
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "a":
                name = input("Dashboard name: ").strip()
                if not name:
                    print("A name is required.")
                    continue
                url = dashboard_url(input("Dashboard URL or IP:port: "))
                entries.append({"name": name, "url": url})
                save_dashboards(entries)
            elif choice == "r":
                number = int(input("Saved entry number to remove: "))
                if 2 <= number <= len(entries) + 1:
                    entries.pop(number - 2)
                    save_dashboards(entries)
                else:
                    print("Choose a saved entry number.")
            elif choice == "1" or (choice.isdigit() and 2 <= int(choice) <= len(entries) + 1):
                url = "http://127.0.0.1:8765/" if choice == "1" else entries[int(choice) - 2]["url"]
                print("Open:", url)
                if not webbrowser.open(url):
                    print("No browser was available. Open the address manually.")
                return
            else:
                print("Choose a listed option.")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        except (RuntimeError, ValueError) as exc:
            print("Address error:", exc)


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
    print(f"Monitoring this machine: {socket.gethostname()}")
    print(f"Open http://127.0.0.1:{port} . Press Ctrl+C to stop.")
    print("To view another existing dashboard, use menu option 7.")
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


ACTIONS = {"install": install, "build": build, "start": start, "test": test, "status": status,
           "install-node": install_node, "dashboards": dashboards}
MENU = [("Install Python dependencies", "install"), ("Start dashboard", "start"),
        ("Rebuild dashboard (developer option)", "build"), ("Run tests", "test"), ("Show setup status", "status"),
        ("Install Node.js and npm (optional)", "install-node"), ("Open or manage dashboard addresses", "dashboards")]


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
            print("Usage: bash setup [install|build|start [port]|test|status|install-node|dashboards]", file=sys.stderr)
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
            print(f"Choose a number from 0 to {len(MENU)}.")


if __name__ == "__main__":
    sys.exit(main())
