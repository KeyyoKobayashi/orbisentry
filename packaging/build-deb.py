"""Build an Ubuntu 24.04 amd64 package from a completed web build."""
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"

def main():
    if sys.platform != "linux" or sys.version_info[:2] != (3, 12) or platform.machine() != "x86_64":
        raise SystemExit("Build on Linux x86_64 with Python 3.12.")
    if not (ROOT / "web/dist/index.html").is_file():
        raise SystemExit("Build the web application first.")
    output = ROOT / "artifacts"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        stage = Path(temporary) / "package"
        lib = stage / "usr/lib/lanternscope"
        lib.mkdir(parents=True)
        backend = lib / "backend"
        backend.mkdir()
        for source in (ROOT / "backend").glob("*.py"):
            shutil.copy2(source, backend / source.name)
        shutil.copytree(ROOT / "web/dist", lib / "web/dist")
        subprocess.run([sys.executable, "-m", "pip", "install", "--only-binary=:all:",
                        "--no-compile", "--target", str(lib / "vendor"),
                        "-r", str(ROOT / "backend/requirements.txt")], check=True)
        config = stage / "etc/lanternscope"
        config.mkdir(parents=True)
        for name in ("applications.json", "interfaces.json"):
            shutil.copy2(ROOT / "config" / name, config / name)
        binary = stage / "usr/bin/lanternscope"
        binary.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "packaging/lanternscope", binary)
        binary.chmod(0o755)
        units = stage / "usr/lib/systemd/user"
        units.mkdir(parents=True)
        shutil.copy2(ROOT / "packaging/lanternscope.service", units)
        wants = units / "default.target.wants"
        wants.mkdir()
        (wants / "lanternscope.service").symlink_to("../lanternscope.service")
        meta = stage / "DEBIAN"
        meta.mkdir()
        (meta / "control").write_text(
            f"Package: lanternscope\nVersion: {VERSION}\nArchitecture: amd64\n"
            "Maintainer: LanternScope contributors <noreply@example.invalid>\n"
            "Depends: python3 (>= 3.12), python3 (<< 3.13)\n"
            "Description: Local read-only server monitoring dashboard\n"
            " Includes a web dashboard and a systemd user service.\n", encoding="utf-8")
        (meta / "conffiles").write_text("/etc/lanternscope/applications.json\n/etc/lanternscope/interfaces.json\n", encoding="utf-8")
        destination = output / f"lanternscope_{VERSION}_amd64.deb"
        subprocess.run(["dpkg-deb", "--build", "--root-owner-group", str(stage), str(destination)], check=True)
        print(destination)

if __name__ == "__main__":
    main()
