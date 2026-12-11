"""Exercise the relocated private runtime and build from a non-ASCII path.

No fresh downloads are expected; network proxies are deliberately unusable.
This tests offline code paths, not a physical network disconnection.
"""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    with tempfile.TemporaryDirectory(prefix="thesis-portable-") as temp:
        moved = Path(temp) / "学位論文 portable workspace"
        moved.mkdir()
        for name in ("src", "tools", ".tools", "fonts", ".vscode"):
            shutil.copytree(ROOT / name, moved / name, symlinks=True)
        for name in ("portable-lock.json", "portable-python.tsv", "toolchain.json",
                     "toolchain-checksums.json", "Setup-macOS.command", "Setup-Windows.cmd"):
            shutil.copy2(ROOT / name, moved / name)
        exe = moved / ".tools/portable/python" / ("python.exe" if os.name == "nt" else "bin/python3")
        assert exe.is_file()
        env = os.environ.copy()
        for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            env[name] = "http://127.0.0.1:1"
        for name in ("NO_PROXY", "no_proxy"):
            env[name] = ""
        # Poison host Python and editor selection; native runtime paths must win.
        if os.name != "nt":
            env["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
        else:
            env["PATH"] = str(Path(env["SystemRoot"]) / "System32")
        subprocess.run([str(exe), "-I", "tools/portable_editor.py", "--check-only"],
                       cwd=moved, env=env, check=True, timeout=180)
        subprocess.run([str(exe), "-I", "tools/project.py", "build", "thesis", "--strict"],
                       cwd=moved, env=env, check=True, timeout=120)
        assert digest(moved / "build/thesis.pdf") == digest(ROOT / "build/thesis.pdf")
        subprocess.run([str(exe), "-I", "tools/project.py", "chapter", "--file",
                        "src/chapters/01-introduction.typ"], cwd=moved, env=env,
                       check=True, timeout=120)
        assert (moved / "build/chapters/01-introduction.pdf").is_file()
        print("Relocated runtime, restricted PATH, unavailable network proxy, full and chapter builds passed.")


if __name__ == "__main__":
    main()
