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
import stat
import socket
import time
import plistlib
import subprocess
import sys
import tempfile
import urllib.request

# On Windows preserve the short drive alias; resolving it can restore MAX_PATH failures.
ROOT = (Path(__file__).absolute() if os.name == "nt" else Path(__file__).resolve()).parents[1]
BASE = ROOT / ".tools/portable"
EDITOR = BASE / "editor"
DATA = BASE / "editor-data"
EXTENSIONS = BASE / "extensions"

_integrity_spec = importlib.util.spec_from_file_location("runtime_integrity", Path(__file__).with_name("runtime_integrity.py"))
integrity = importlib.util.module_from_spec(_integrity_spec)
_integrity_spec.loader.exec_module(integrity)
_buttons_spec = importlib.util.spec_from_file_location("bundle_buttons", Path(__file__).with_name("bundle_buttons.py"))
buttons = importlib.util.module_from_spec(_buttons_spec)
_buttons_spec.loader.exec_module(buttons)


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


def short_macos_paths(base):
    """Stable, private, short aliases shared by GUI and every build task.

    Keep real user data in the workspace. Never canonicalize the returned
    alias paths: AF_UNIX limits apply to the lexical socket address.
    """
    base = Path(base).resolve()
    token = hashlib.sha256(os.fsencode(base)).hexdigest()[:24]
    short = Path("/tmp") / f"thesis-{os.getuid()}-{token}"
    try:
        short.mkdir(mode=0o700)
    except FileExistsError:
        pass
    info = short.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise RuntimeError(f"Unsafe IPC alias directory: {short}")
    for name, target in (("data", base / "editor-data"), ("tmp", base / "tmp"),
                         ("shared", base / "editor-shared")):
        target.mkdir(parents=True, exist_ok=True)
        link = short / name
        try:
            link.symlink_to(target, target_is_directory=True)
        except FileExistsError:
            pass
        if not link.is_symlink() or os.readlink(link) != str(target):
            raise RuntimeError(f"Unsafe or mismatched IPC alias: {link}")
    return short / "data", short / "tmp", short / "shared"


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
    data, tmp, shared = DATA, BASE / "tmp", BASE / "editor-shared"
    if system == "Darwin":
        data, tmp, shared = short_macos_paths(BASE)
    else:
        tmp.mkdir(parents=True, exist_ok=True)
        shared.mkdir(parents=True, exist_ok=True)
    for key in ("TMP", "TEMP", "TMPDIR"):
        env[key] = str(tmp)
    if system == "Windows":
        env["ELECTRON_RUN_AS_NODE"] = "1"
        command = windows_cli(root)
    elif system == "Darwin":
        command = [str(root / "Visual Studio Code.app/Contents/Resources/app/bin/code")]
    else:
        command = [str(root / "bin/code")]
    return command + ["--user-data-dir", str(data), "--extensions-dir", str(EXTENSIONS),
                      "--shared-data-dir", str(shared)], env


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


def launch_editor():
    if platform.system() != "Darwin":
        code("--new-window", str(ROOT))
        return
    # Use the native app binary that succeeded in the physical Mac test.
    command, env = editor_cli()
    app = EDITOR / "Visual Studio Code.app"
    with (app / "Contents/Info.plist").open("rb") as stream:
        name = plistlib.load(stream)["CFBundleExecutable"]
    if Path(name).name != name:
        raise RuntimeError("Invalid app executable name")
    data = Path(command[command.index("--user-data-dir") + 1])
    log = BASE / "gui-startup.log"
    print(f"Launching dedicated VS Code; startup log: {log}", flush=True)
    with log.open("ab") as stream:
        process = subprocess.Popen([str(app / "Contents/MacOS" / name), *command[1:],
                                    "--new-window", str(ROOT)],
                                   cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                   stdout=stream, stderr=stream, start_new_session=True)
    # A successful CLI exit alone was insufficient. Require a reachable
    # dedicated main IPC endpoint, including when another private window exists.
    for _ in range(100):
        for endpoint in data.glob("*-main.sock"):
            if not endpoint.is_socket():
                continue
            with socket.socket(socket.AF_UNIX) as client:
                client.settimeout(0.1)
                try:
                    client.connect(str(endpoint))
                except OSError:
                    continue
            print("Dedicated VS Code IPC endpoint is ready.", flush=True)
            return
        if process.poll() not in (None, 0):
            break
        time.sleep(0.1)
    raise RuntimeError(f"VS Code did not establish its IPC endpoint; see {log}")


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


def extension_root(lock, extension_id="myriad-dreamin.tinymist"):
    """Identify a pinned extension directory, not mutable registry files."""
    publisher, name = extension_id.split(".", 1)
    expected = lock["versions"]["tinymist"] if extension_id != buttons.ID else buttons.package()["version"]
    matches = []
    for path in EXTENSIONS.iterdir():
        if not path.is_dir() or not path.name.lower().startswith(extension_id + "-"):
            continue
        package = json.loads((path / "package.json").read_text(encoding="utf-8"))
        if (package.get("publisher", "").lower(), package.get("name", "").lower(),
                package.get("version")) == (publisher, name, expected):
            matches.append(path)
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one pinned {extension_id} directory, found {matches}")
    return matches[0]


def expected_extensions(lock):
    return {"myriad-dreamin.tinymist@" + lock["versions"]["tinymist"],
            buttons.ID + "@" + buttons.package()["version"]}


def verify_runtime(lock):
    # Run before invoking the editor for detailed diagnostics.
    integrity.verify(BASE / "python", allow_python_cache=True)
    integrity.verify(EDITOR)
    integrity.verify(extension_root(lock))
    local = extension_root(lock, buttons.ID)
    integrity.verify(local)
    buttons.verify_installed(local)


def check(lock, *, deep=False):
    spec = lock["platforms"][platform_key()]
    marker = EDITOR / ".archive-sha256"
    if not marker.is_file() or marker.read_text().strip() != spec["editor"]["sha256"]:
        raise RuntimeError("Editor not initialized; run setup")
    for path in (BASE / "python", EDITOR, extension_root(lock), extension_root(lock, buttons.ID)):
        if not (path / integrity.MANIFEST).is_file():
            raise RuntimeError(f"Missing runtime inventory in {path}; rebuild this component")
    if deep:
        verify_runtime(lock)
    version = code("--version", capture=True).stdout.splitlines()[0].strip()
    if version != lock["versions"]["editor"]:
        raise RuntimeError(f"Unexpected editor version: {version}")
    if extension_ids() != expected_extensions(lock):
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
        ids = extension_ids()
        expected = expected_extensions(lock)
        # Allow the explicitly known earlier bundled extension during setup updates.
        previous_local = {buttons.ID + "@0.1.0"}
        if ids - expected - previous_local:
            raise RuntimeError("Unexpected extensions in the dedicated directory; review before repair")
        tinymist = "myriad-dreamin.tinymist@" + lock["versions"]["tinymist"]
        if tinymist not in ids:
            with tempfile.TemporaryDirectory(prefix=".vsix-stage-", dir=BASE) as name:
                path = Path(name) / "tinymist.vsix"
                download(spec["tinymist"], path)
                code("--install-extension", str(path), timeout=300)
                integrity.seal(extension_root(lock))
        local = buttons.ID + "@" + buttons.package()["version"]
        if local not in ids:
            with tempfile.TemporaryDirectory(prefix=".buttons-stage-", dir=BASE) as name:
                path = Path(name) / "thesis-build-buttons.vsix"
                buttons.build(path)
                code("--install-extension", str(path), "--do-not-sync", "--force", timeout=120)
                installed = extension_root(lock, buttons.ID)
                buttons.verify_installed(installed)
                integrity.seal(installed)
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
            launch_editor()
    except (OSError, KeyError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Portable setup failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    # Diagnostics must not fail on non-ASCII manuscript paths or host locales.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
