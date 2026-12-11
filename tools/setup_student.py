"""Student setup: provision local tooling before opening VS Code."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TINYMIST = "myriad-dreamin.tinymist"
BUTTONS = "seunlanlege.action-buttons"


def code_command():
    """Return an argv prefix and environment, without a Windows batch shell."""
    env = os.environ.copy()
    system = platform.system()
    found = shutil.which("code")
    if system == "Windows":
        candidates = []
        if found:
            path = Path(found).resolve()
            candidates.extend([path.parent.parent / "Code.exe", path.parent / "Code.exe"])
        for var in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
            if env.get(var):
                base = Path(env[var])
                candidates.extend([base / "Programs/Microsoft VS Code/Code.exe",
                                   base / "Microsoft VS Code/Code.exe"])
        for executable in candidates:
            cli = executable.parent / "resources/app/out/cli.js"
            if executable.is_file() and cli.is_file():
                env["ELECTRON_RUN_AS_NODE"] = "1"
                return [str(executable), str(cli)], env
    else:
        candidates = [Path(found)] if found else []
        if system == "Darwin":
            candidates.extend(base / "Visual Studio Code.app/Contents/Resources/app/bin/code"
                              for base in (Path("/Applications"), Path.home() / "Applications"))
        for candidate in candidates:
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return [str(candidate)], env
    raise RuntimeError("VS Code CLI not found. Install VS Code from https://code.visualstudio.com/ and rerun setup.")


def run_setup(*, cli_only=False, no_open=False, with_buttons=False):
    if sys.version_info < (3, 9):
        raise RuntimeError("Python 3.9+ required: https://www.python.org/downloads/")
    if sys.version_info < (3, 11):
        print("Note: using an existing legacy Python for compatibility. For new installations use a supported Python 3.11+.", file=sys.stderr)
    command, env = (None, None) if cli_only else code_command()
    # The existing locked, checksum-verified initializer is the sole source
    # of compiler/font installation and initial PDF generation.
    subprocess.run([sys.executable, str(ROOT / "tools/project.py"), "init"],
                   cwd=ROOT, check=True)
    if cli_only:
        return
    installed = subprocess.check_output([*command, "--list-extensions"],
                                        env=env, cwd=ROOT, text=True, encoding="utf-8",
                                        errors="replace", timeout=60)
    ids = {line.strip().lower() for line in installed.splitlines()}
    for extension in [TINYMIST] + ([BUTTONS] if with_buttons else []):
        if extension not in ids:
            subprocess.run([*command, "--install-extension", extension],
                           cwd=ROOT, env=env, check=True, timeout=300)
    print("Setup complete. Open a chapter and use the Tinymist preview icon.", flush=True)
    if not no_open:
        subprocess.run([*command, "--new-window", str(ROOT)],
                       cwd=ROOT, env=env, check=True, timeout=60)
        print("If this folder was already open, reload its VS Code window once.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli-only", action="store_true", help="Initialize without VS Code (CI/headless)")
    parser.add_argument("--no-open", action="store_true", help="Install extensions without opening editor")
    parser.add_argument("--with-buttons", action="store_true", help="Also install optional Action Buttons")
    args = parser.parse_args()
    try:
        run_setup(cli_only=args.cli_only, no_open=args.no_open, with_buttons=args.with_buttons)
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Setup failed: {exc}", file=sys.stderr)
        print("Fix the reported issue and rerun setup. Existing manuscript files are not changed.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
