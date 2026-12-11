"""Verify repeated builds on this runner and emit hashes for cross-OS comparison."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
names = ("guide.pdf", "thesis.pdf", "cover.pdf", "spine.pdf")
def snapshot():
    return {name: hashlib.sha256((root / "build" / name).read_bytes()).hexdigest() for name in names}

before = snapshot()
subprocess.run([sys.executable, str(root / "tools/project.py"), "build", "--strict"], cwd=root, check=True)
after = snapshot()
assert before == after, f"Repeated build differs: {before} != {after}"
(root / "build" / "pdf-sha256.json").write_text(json.dumps(after, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("Repeated build SHA-256 equality verified.")
print(json.dumps(after, sort_keys=True))
