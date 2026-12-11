"""Maintainer-only packaging of a committed template revision.

Create a deterministic source ZIP (same Python/zlib version) from git blobs,
not from arbitrary files in the worktree. Never include acquired fonts,
executables, untracked files, caches or build outputs.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROOT = {"README.md", "LICENSE", "VERSION", "AGENTS.md",
                ".gitignore", ".gitattributes", ".editorconfig",
                "toolchain.json", "toolchain-checksums.json",
                "Setup-macOS.command", "Setup-Windows.cmd", "Open-macOS.command", "Open-Windows.cmd", "portable-lock.json", "portable-python.tsv"}
ALLOWED_DIRS = {"src", "docs", "tools", "tests", ".vscode", ".github"}
DOCUMENTATION_IMAGES = {"docs/gatekeeper-settings.png", "docs/gatekeeper-confirmation.png"}
ALLOWED_SUFFIXES = {".typ", ".bib", ".csl", ".md", ".py", ".json", ".svg", ".yml", ".yaml"}
REQUIRED = {"LICENSE", "VERSION", "README.md", "AGENTS.md", "toolchain.json",
            "toolchain-checksums.json", "tools/project.py", "src/main.typ",
            "src/guide.typ", ".vscode/settings.json", ".github/workflows/build.yml",
            "Setup-macOS.command", "Setup-Windows.cmd", "Open-macOS.command", "Open-Windows.cmd",
            "portable-lock.json", "portable-python.tsv", "tools/portable-bootstrap.sh",
            "tools/portable-bootstrap.cmd", "tools/portable_editor.py", "tools/runtime_integrity.py",
            "tools/bundle_buttons.py", "tools/build-buttons/package.json", "tools/build-buttons/extension.js", "tools/build-buttons/README.md"}

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def source_entries():
    files = {}
    for entry in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, object_id = metadata.decode("ascii").split()
        path = raw_path.decode("utf-8")
        p = PurePosixPath(path)
        if mode not in ("100644", "100755") or kind != "blob":
            raise RuntimeError(f"Unexpected non-regular tracked entry: {path}")
        if not (path in ALLOWED_ROOT or path in DOCUMENTATION_IMAGES or path in {"tools/portable-bootstrap.sh", "tools/portable-bootstrap.cmd", "tools/build-buttons/extension.js", "tests/test_build_buttons.js"} or
                (p.parts[0] in ALLOWED_DIRS and p.suffix in ALLOWED_SUFFIXES)):
            raise RuntimeError(f"Unexpected tracked path; review before packaging: {path}")
        if any(part in ("build", "fonts", ".tools", "__pycache__", ".git") for part in p.parts):
            raise RuntimeError(f"Forbidden distribution path: {path}")
        files[path] = git("cat-file", "blob", object_id)
    required = REQUIRED | DOCUMENTATION_IMAGES
    assert required <= files.keys(), required - files.keys()
    for path in DOCUMENTATION_IMAGES:
        if not files[path].startswith(b"\x89PNG\r\n\x1a\n"):
            raise RuntimeError(f"Invalid documentation PNG: {path}")
    return files

def package(output_dir):
    files = source_entries()
    version = files["VERSION"].decode("ascii").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-rc\.\d+)?", version):
        raise RuntimeError(f"Invalid release version: {version}")
    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / f"thesis-dev-typst-{version}.zip"
    prefix = f"thesis-dev-typst-{version}"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(f"{prefix}/{path}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if path in {"Setup-macOS.command", "Open-macOS.command", "tools/portable-bootstrap.sh"} else 0o100644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data, compresslevel=9)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == {f"{prefix}/{path}" for path in files}
    manifest = {"version": version, "commit": git("rev-parse", "HEAD").decode().strip(),
                "source_files": len(files),
                "archive": archive.name, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}
    (output_dir / "source-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("PACKAGE_MANIFEST=" + json.dumps(manifest, sort_keys=True))
    return archive

if __name__ == "__main__":
    package(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "build/release")
