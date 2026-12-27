"""Print the current candidate's changelog section."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1]
version = runpy.run_path(str(root / "backend/version.py"))["VERSION"]
text = (root / "CHANGELOG.md").read_text(encoding="utf-8")
sections = text.split("\n## ")
for section in sections[1:]:
    if section.startswith(version + " "):
        print("## " + section.strip())
        break
else:
    raise SystemExit("No changelog section for " + version)
