"""Install/check/launch the isolated editor from reviewed, pinned archives."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / ".tools/portable"
EDITOR = BASE / "editor"
DATA = BASE / "editor-data"
EXTENSIONS = BASE / "extensions"

_integrity_spec = importlib.util.spec_from_file_location("runtime_integrity", Path(__file__).with_name("runtime_integrity.py"))
integrity = importlib.util.module_from_spec(_integrity_spec)
_integrity_spec.loader.exec_module(integrity)


def platform_key():
    os_key = {"Darwin": "macos", "Windows": "windows", "Linux": "linux"}[platform.system()]
    arch = {"arm64": "arm64", "aarch64": "arm64", "amd64": "x64", "x86_64": "x64"}[platform.machine().lower()]
    return os_key + "-" + arch


def load_lock():
    lock = json.loads((ROOT / "portable-lock.json").read_text(encoding="utf-8"))
    if lock["schema"] != 1:
        raise RuntimeError("Unsupported portable lock schema")
    for item in lock["platforms"][platform_key()].values():
        if not re.fullmatch(r"[a-f0-9]{64}", item["sha256"]) or not item["url"].startswith("https://"):
            raise RuntimeError("Invalid portable lock")
    if ".".join(map(str, sys.version_info[:3])) != lock["versions"]["python"]:
        raise RuntimeError("Wrong Python version")
    expected = BASE / "python" / ("python.exe" if os.name == "nt" else "bin/python3")
    if Path(sys.executable).resolve() != expected.resolve():
        raise RuntimeError("Portable setup must use its private Python")
    return lock


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(spec, target):
    print(f'Downloading {spec["url"]}', flush=True)
    req = urllib.request.Request(spec["url"], headers={"User-Agent": "thesis-dev-typst-portable"})
    with urllib.request.urlopen(req, timeout=120) as response, target.open("wb") as out:
        if not response.geturl().startswith("https://"):
            raise RuntimeError("Non-HTTPS redirect")
        shutil.copyfileobj(response, out)
    if sha(target) != spec["sha256"]:
        raise RuntimeError(f"SHA-256 mismatch: {target.name}")


def windows_cli(root):
    """Resolve only the verified archive's CLI, including versioned layouts."""
    root = Path(root)
    candidates = [root / "resources/app/out/cli.js"]
    candidates.extend(root.glob("*/resources/app/out/cli.js"))
    matches = [p for p in candidates if p.is_file()]
    if len(matches) != 1 or not (root / "Code.exe").is_file():
        raise RuntimeError(f"Expected one Windows CLI in {root}; found {matches}")
    return [str(root / "Code.exe"), str(matches[0])]


def editor_cli(root=None):
    root = EDITOR if root is None else root
    system = platform.system()
    env = os.environ.copy()
    # Windows env dictionaries are case-sensitive after copying os.environ.
    blocked = {"ELECTRON_RUN_AS_NODE", "NODE_OPTIONS", "NODE_PATH",
               "PYTHONPATH", "PYTHONHOME", "VSCODE_PORTABLE"}
    for key in list(env):
        if key.upper().startswith("VSCODE_") or key.upper() in blocked:
            env.pop(key)
    tmp = BASE / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    for key in ("TMP", "TEMP", "TMPDIR"):
        env[key] = str(tmp)
    if system == "Windows":
        env["ELECTRON_RUN_AS_NODE"] = "1"
        command = windows_cli(root)
    elif system == "Darwin":
        command = [str(root / "Visual Studio Code.app/Contents/Resources/app/bin/code")]
    else:
        command = [str(root / "bin/code")]
    return command + ["--user-data-dir", str(DATA), "--extensions-dir", str(EXTENSIONS)], env


def code(*args, capture=False, timeout=120):
    command, env = editor_cli()
    result = subprocess.run([*command, *args], env=env, cwd=ROOT,
                            text=True, encoding="utf-8", errors="replace",
                            capture_output=capture, timeout=timeout)
    if result.returncode != 0:
        if capture:
            print(result.stdout, file=sys.stderr)
            print(result.stderr, file=sys.stderr)
        result.check_returncode()
    return result


def install_editor(spec):
    marker = EDITOR / ".archive-sha256"
    if EDITOR.exists():
        if marker.is_file() and marker.read_text().strip() == spec["sha256"]:
            return
        raise RuntimeError(f"Invalid editor runtime: {EDITOR}; close editor and remove only this runtime folder before setup")
    with tempfile.TemporaryDirectory(prefix=".editor-stage-", dir=BASE) as name:
        stage = Path(name)
        system = platform.system()
        archive = stage / ("editor.tar.gz" if system == "Linux" else "editor.zip")
        download(spec, archive)
        unpack = stage / "unpacked"
        unpack.mkdir()
        if system == "Darwin":
            subprocess.run(["/usr/bin/ditto", "-x", "-k", str(archive), str(unpack)], check=True)
        elif system == "Windows":
            tar = Path(os.environ["SystemRoot"]) / "System32/tar.exe"
            subprocess.run([str(tar), "-xf", str(archive), "-C", str(unpack)], check=True)
        else:
            subprocess.run(["/bin/tar", "-xzf", str(archive), "-C", str(unpack)], check=True)
            unpack, = (p for p in unpack.iterdir() if p.is_dir())
        if system == "Darwin":
            if not (unpack / "Visual Studio Code.app/Contents/Resources/app/bin/code").is_file():
                raise RuntimeError("Unexpected macOS VS Code archive layout")
            subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                            str(unpack / "Visual Studio Code.app")], check=True)
        elif system == "Windows":
            windows_cli(unpack)
        elif not (unpack / "bin/code").is_file():
            raise RuntimeError("Unexpected Linux VS Code archive layout")
        (unpack / ".archive-sha256").write_text(spec["sha256"] + "\n", encoding="ascii")
        integrity.seal(unpack)
        unpack.rename(EDITOR)


def configure():
    DATA.mkdir(parents=True, exist_ok=True)
    EXTENSIONS.mkdir(parents=True, exist_ok=True)
    settings = DATA / "User/settings.json"
    settings.parent.mkdir(parents=True, exist_ok=True)
    # The dedicated editor settings are JSON, not the user's global settings.
    current = json.loads(settings.read_text(encoding="utf-8")) if settings.exists() else {}
    current.update({"update.mode": "none", "extensions.autoUpdate": False,
                    "extensions.autoCheckUpdates": False, "telemetry.telemetryLevel": "off",
                    "workbench.enableExperiments": False, "extensions.ignoreRecommendations": True})
    settings.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")


def extension_ids():
    output = code("--list-extensions", "--show-versions", capture=True).stdout
    return {line.strip().lower() for line in output.splitlines() if "@" in line}


def extension_root(lock):
    """Identify only the pinned Tinymist installation, not mutable registry files."""
    expected = lock["versions"]["tinymist"]
    matches = []
    for path in EXTENSIONS.iterdir():
        if not path.is_dir() or not path.name.lower().startswith("myriad-dreamin.tinymist-"):
            continue
        package = json.loads((path / "package.json").read_text(encoding="utf-8"))
        if (package.get("publisher", "").lower(), package.get("name", "").lower(),
                package.get("version")) == ("myriad-dreamin", "tinymist", expected):
            matches.append(path)
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one pinned Tinymist directory, found {matches}")
    return matches[0]


def verify_runtime(lock):
    # Run before invoking the editor for detailed diagnostics.
    integrity.verify(BASE / "python", allow_python_cache=True)
    integrity.verify(EDITOR)
    integrity.verify(extension_root(lock))


def check(lock, *, deep=False):
    spec = lock["platforms"][platform_key()]
    marker = EDITOR / ".archive-sha256"
    if not marker.is_file() or marker.read_text().strip() != spec["editor"]["sha256"]:
        raise RuntimeError("Editor not initialized; run setup")
    for path in (BASE / "python", EDITOR, extension_root(lock)):
        if not (path / integrity.MANIFEST).is_file():
            raise RuntimeError(f"Missing runtime inventory in {path}; rebuild this component")
    if deep:
        verify_runtime(lock)
    version = code("--version", capture=True).stdout.splitlines()[0].strip()
    if version != lock["versions"]["editor"]:
        raise RuntimeError(f"Unexpected editor version: {version}")
    expected = "myriad-dreamin.tinymist@" + lock["versions"]["tinymist"]
    if extension_ids() != {expected}:
        raise RuntimeError("Unexpected isolated extension set; run setup or repair it")
    subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools/project.py"), "check"], cwd=ROOT, check=True)
    print("Portable environment checks passed.", flush=True)


def setup(lock):
    spec = lock["platforms"][platform_key()]
    guard = BASE / ".editor-install-lock"
    guard.mkdir()
    try:
        initialized = BASE / ".initial-build-completed"
        # On subsequent setup, repair tooling independently of unfinished manuscripts.
        command = "setup" if initialized.is_file() else "init"
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools/project.py"), command], cwd=ROOT, check=True)
        install_editor(spec["editor"])
        integrity.verify(EDITOR)
        configure()
        expected = "myriad-dreamin.tinymist@" + lock["versions"]["tinymist"]
        ids = extension_ids()
        if ids != {expected}:
            if ids:
                raise RuntimeError("Unexpected extensions in the dedicated directory; review before repair")
            with tempfile.TemporaryDirectory(prefix=".vsix-stage-", dir=BASE) as name:
                path = Path(name) / "tinymist.vsix"
                download(spec["tinymist"], path)
                code("--install-extension", str(path), timeout=300)
                integrity.seal(extension_root(lock))
        check(lock, deep=True)
        initialized.write_text("1\n", encoding="ascii")
    finally:
        guard.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--no-open", action="store_true")
    group.add_argument("--check-only", action="store_true")
    group.add_argument("--open-only", action="store_true")
    group.add_argument("--diagnose", action="store_true", help="Verify all recorded installed runtime files without downloading")
    args = parser.parse_args()
    try:
        lock = load_lock()
        if args.check_only or args.open_only or args.diagnose:
            check(lock, deep=args.diagnose)
        else:
            setup(lock)
        if not args.no_open and not args.check_only and not args.diagnose:
            code("--new-window", str(ROOT))
    except (OSError, KeyError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Portable setup failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Diagnostics must not fail on non-ASCII manuscript paths or host locales.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
