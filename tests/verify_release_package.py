"""Rebuild a source distribution without repository history or cached tooling."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from package_release import DOCUMENTATION_IMAGES, package

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

output = Path(sys.argv[1]).resolve()
reference = Path(sys.argv[2]).resolve()
first = package(output)
with tempfile.TemporaryDirectory(prefix="typst-release-") as temporary:
    temp = Path(temporary)
    second = package(temp / "repeat")
    assert sha(first) == sha(second), "Repeated source ZIP differs"
    with zipfile.ZipFile(first) as archive:
        archive.extractall(temp / "extract")
    root, = (temp / "extract").iterdir()
    for name in (".git", "build", ".tools", "fonts"):
        assert not (root / name).exists(), name
    assert (root / "Setup-macOS.command").is_file()
    assert (root / "Setup-Windows.cmd").is_file()
    assert (root / "Open-Windows.cmd").is_file()
    assert (root / "portable-lock.json").is_file()
    assert (root / "portable-python.tsv").is_file()
    manual = (root / "docs/setup-macos.md").read_text(encoding="utf-8")
    for name in DOCUMENTATION_IMAGES:
        image = root / name
        assert image.is_file(), name
        assert sha(image) == sha(ROOT / name), f"Documentation image changed: {name}"
        assert image.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), name
        assert f"]({image.name})" in manual, f"Missing manual image link: {name}"
    with zipfile.ZipFile(first) as archive:
        for filename in ("Setup-macOS.command", "Open-macOS.command", "tools/portable-bootstrap.sh"):
            info = archive.getinfo(f"{root.name}/{filename}")
            assert (info.external_attr >> 16) & 0o111, filename
    subprocess.run(["/bin/bash", str(root / "Setup-macOS.command"), "--no-open"], cwd=root, check=True, timeout=900)
    subprocess.run(["/bin/bash", str(root / "tools/portable-bootstrap.sh"), "--check-only"], cwd=root, check=True, timeout=180)
    expected = json.loads((reference / "pdf-sha256.json").read_text(encoding="utf-8"))
    for name, digest in expected.items():
        assert sha(root / "build" / name) == digest, f"Packaged source output differs: {name}"
    for name in ("guide.pdf", "thesis.pdf", "cover.pdf", "spine.pdf"):
        shutil.copy2(root / "build" / name, output / name)
shutil.copy2(reference / "pdf-sha256.json", output / "pdf-sha256.json")
shutil.copy2(reference / "performance/report.json", output / "performance-report.json")
print("Release package passed: clean archive initialization and all four PDF hashes match.")
