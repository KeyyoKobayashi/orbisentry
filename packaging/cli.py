"""Command-line entry point for the installed local dashboard."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "backend"))
from version import VERSION

def main():
    parser = argparse.ArgumentParser(prog="orbisentry", description="Run the local Orbisentry dashboard")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--version", action="store_true", help="show the installed version")
    options.add_argument("--status", action="store_true", help="check the local dashboard health")
    args = parser.parse_args()
    if args.version:
        print("Orbisentry " + VERSION)
        return
    if args.status:
        try:
            with urllib.request.urlopen("http://127.0.0.1:8765/api/v1/health", timeout=3) as response:
                result = json.load(response)
            if result.get("product") != "Orbisentry":
                raise ValueError("Another application is using the port")
            print("Orbisentry is running, version " + result["version"])
        except (OSError, ValueError, KeyError):
            print("Orbisentry is not responding on 127.0.0.1:8765", file=sys.stderr)
            raise SystemExit(1)
        return
    os.chdir(root / "backend")
    os.execv(sys.executable, [sys.executable, "-m", "uvicorn", "main:app",
                             "--host", "127.0.0.1", "--port", "8765"])

if __name__ == "__main__":
    main()
