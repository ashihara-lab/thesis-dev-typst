"""Local installation inventory for accidental damage detection.

Publisher archive hashes are the trust anchors; this inventory is generated
only from verified installations. It is not protection against a malicious
local user who can also rewrite the inventory.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import sys

MANIFEST = ".integrity.json"


def source_backed_cache(path):
    """Only caches with a real corresponding source file are regenerable."""
    if path.is_symlink() or not path.is_file() or path.suffix != ".pyc" or path.parent.name != "__pycache__":
        return False
    try:
        source = Path(importlib.util.source_from_cache(str(path)))
    except ValueError:
        return False
    return source.is_file() and not source.is_symlink()


def snapshot(root, *, allow_python_cache=False):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise RuntimeError(f"Invalid runtime directory: {root}")
    entries = {}
    for current, dirs, files in os.walk(root, followlinks=False):
        current = Path(current)
        for name in sorted(dirs + files):
            p = current / name
            rel = p.relative_to(root).as_posix()
            if rel == MANIFEST or (allow_python_cache and source_backed_cache(p)):
                continue
            if p.is_symlink():
                entries[rel] = ["link", os.readlink(p)]
            elif p.is_file():
                with p.open("rb") as stream:
                    entries[rel] = ["file", hashlib.file_digest(stream, "sha256").hexdigest()]
            elif not p.is_dir():
                raise RuntimeError(f"Unexpected runtime entry: {p}")
    return entries


def seal(root, *, allow_python_cache=False):
    root = Path(root)
    manifest = root / MANIFEST
    if manifest.exists():
        raise RuntimeError(f"Refusing to replace existing inventory: {manifest}")
    entries = snapshot(root, allow_python_cache=allow_python_cache)
    if not entries:
        raise RuntimeError(f"Empty runtime: {root}")
    # The caller publishes the staged directory only after this succeeds.
    with manifest.open("x", encoding="utf-8") as stream:
        json.dump({"schema": 2, "python_cache_policy": allow_python_cache, "entries": entries}, stream, ensure_ascii=True, sort_keys=True)
        stream.write("\n")


def verify(root, *, allow_python_cache=False):
    root = Path(root)
    manifest = root / MANIFEST
    if not manifest.is_file() or manifest.is_symlink():
        raise RuntimeError(f"Missing runtime inventory: {manifest}; rebuild this component")
    recorded = json.loads(manifest.read_text(encoding="utf-8"))
    if recorded.get("schema") != 2 or recorded.get("python_cache_policy") != allow_python_cache or not isinstance(recorded.get("entries"), dict) or not recorded["entries"]:
        raise RuntimeError(f"Invalid inventory: {manifest}")
    expected = recorded["entries"]
    actual = snapshot(root, allow_python_cache=allow_python_cache)
    missing = sorted(expected.keys() - actual.keys())
    changed = sorted(p for p in expected.keys() & actual.keys() if expected[p] != actual[p])
    extra = sorted(actual.keys() - expected.keys())
    if missing or changed or extra:
        raise RuntimeError(f"Runtime integrity mismatch in {root}: "
                           f"missing={missing[:5]}, changed={changed[:5]}, extra={extra[:5]}")
    print(f"Verified {len(expected)} runtime entries: {root.name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("seal", "verify"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--python-cache", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "seal":
            seal(args.root, allow_python_cache=args.python_cache)
        else:
            verify(args.root, allow_python_cache=args.python_cache)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Runtime integrity failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
