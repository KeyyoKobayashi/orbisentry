"""Build an Ubuntu amd64 package from a completed web build."""
import argparse
import platform
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = runpy.run_path(str(ROOT / "backend/version.py"))["VERSION"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vendor-dir", type=Path, help="Use a prebuilt Linux dependency directory")
    args = parser.parse_args()
    if sys.platform != "linux" or platform.machine() != "x86_64":
        raise SystemExit("Build on Ubuntu x86_64.")
    release = platform.freedesktop_os_release()
    target = (release.get("ID"), release.get("VERSION_ID"), sys.version_info[:2])
    if target not in (("ubuntu", "24.04", (3, 12)), ("ubuntu", "26.04", (3, 14))):
        raise SystemExit("Build on Ubuntu 24.04/Python 3.12 or Ubuntu 26.04/Python 3.14.")
    python_minor = sys.version_info.minor
    version = VERSION if python_minor == 12 else VERSION + "+ubuntu26.04"
    if not (ROOT / "web/dist/index.html").is_file():
        raise SystemExit("Build the web application first.")
    output = ROOT / "artifacts"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        stage = Path(temporary) / "package"
        lib = stage / "opt/orbisentry"
        lib.mkdir(parents=True)
        shutil.copy2(ROOT / "packaging/cli.py", lib / "cli.py")
        backend = lib / "backend"
        backend.mkdir()
        for source in (ROOT / "backend").glob("*.py"):
            shutil.copy2(source, backend / source.name)
        shutil.copytree(ROOT / "web/dist", lib / "web/dist")
        if args.vendor_dir:
            shutil.copytree(args.vendor_dir, lib / "vendor")
        else:
            subprocess.run([sys.executable, "-m", "pip", "install", "--only-binary=:all:",
                            "--no-compile", "--target", str(lib / "vendor"),
                            "-r", str(ROOT / "backend/requirements.txt")], check=True)
        config = stage / "etc/orbisentry"
        config.mkdir(parents=True)
        for name in ("applications.json", "interfaces.json"):
            shutil.copy2(ROOT / "config" / name, config / name)
        binary = stage / "usr/bin/orbisentry"
        binary.parent.mkdir(parents=True)
        shutil.copy2(ROOT / "packaging/orbisentry", binary)
        binary.chmod(0o755)
        units = stage / "usr/lib/systemd/user"
        units.mkdir(parents=True)
        shutil.copy2(ROOT / "packaging/orbisentry.service", units)
        wants = units / "default.target.wants"
        wants.mkdir()
        (wants / "orbisentry.service").symlink_to("../orbisentry.service")
        meta = stage / "DEBIAN"
        meta.mkdir()
        (meta / "control").write_text(
            f"Package: orbisentry\nVersion: {version}\nArchitecture: amd64\n"
            "Maintainer: Orbisentry contributors <noreply@example.invalid>\n"
            f"Depends: python3 (>= 3.{python_minor}), python3 (<< 3.{python_minor + 1})\n"
            "Description: Local read-only server monitoring dashboard\n"
            " Includes a web dashboard and a systemd user service.\n", encoding="utf-8")
        (meta / "conffiles").write_text("/etc/orbisentry/applications.json\n/etc/orbisentry/interfaces.json\n", encoding="utf-8")
        for path in stage.rglob("*"):
            if not path.is_symlink():
                path.chmod(0o755 if path.is_dir() or path == binary else 0o644)
        destination = output / f"orbisentry_{version}_amd64.deb"
        subprocess.run(["dpkg-deb", "--build", "--root-owner-group", str(stage), str(destination)], check=True)
        print(destination)

if __name__ == "__main__":
    main()
