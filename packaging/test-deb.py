"""Exercise an extracted package without installing it on the host."""
import json
import os
import runpy
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

def main():
    package = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        subprocess.run(["dpkg-deb", "-x", str(package), str(root)], check=True)
        lib = root / "opt/orbisentry"
        version = subprocess.check_output([sys.executable, str(lib / "cli.py"), "--version"], text=True)
        expected = runpy.run_path(str(Path(__file__).resolve().parents[1] / "backend/version.py"))["VERSION"]
        assert version.strip() == "Orbisentry " + expected
        env = dict(os.environ, PYTHONPATH=str(lib / "vendor"),
                   ORBISENTRY_CONFIG_DIR=str(root / "etc/orbisentry"),
                   ORBISENTRY_DATA_DIR=str(root / "data"))
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        process = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app",
                                    "--host", "127.0.0.1", "--port", str(port)],
                                   cwd=lib / "backend", env=env,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        base = f"http://127.0.0.1:{port}"
        try:
            for _ in range(80):
                try:
                    with urllib.request.urlopen(base + "/api/v1/health", timeout=1) as response:
                        assert json.load(response)["status"] == "ok"
                    break
                except OSError:
                    if process.poll() is not None:
                        raise RuntimeError("Packaged backend exited")
                    time.sleep(.25)
            else:
                raise RuntimeError("Packaged backend did not start")
            with urllib.request.urlopen(base + "/", timeout=5) as response:
                assert b"Orbisentry" in response.read()
            with urllib.request.urlopen(base + "/api/v1/system/os", timeout=5) as response:
                assert json.load(response)["id"] == "ubuntu"
            print("Packaged backend and web dashboard passed")
        finally:
            process.terminate()
            process.wait(timeout=10)

if __name__ == "__main__":
    main()
