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
        if os.name == "nt":
            long_root = Path(temp) / ("long-workspace-" + "x" * 90)
            long_root.mkdir()
            (long_root / "tools").mkdir()
            shutil.copy2(ROOT / "Setup-Windows.cmd", long_root)
            shutil.copy2(ROOT / "tools/portable-bootstrap.cmd", long_root / "tools")
            # Reject before lock lookup, network access or runtime creation.
            failed = subprocess.run([os.environ["COMSPEC"], "/d", "/c",
                                     "Setup-Windows.cmd", "--no-open"],
                                    cwd=long_root, capture_output=True, timeout=30)
            assert failed.returncode != 0
            assert b"Windows workspace path is too long" in failed.stderr, failed.stderr
            assert not (long_root / ".tools").exists()
            print("Long Windows workspace rejected before initialization.")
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
            env["PATH"] = str(Path(os.environ["SystemRoot"]) / "System32")
        subprocess.run([str(exe), "-I", "-B", "tools/portable_editor.py", "--check-only"],
                       cwd=moved, env=env, check=True, timeout=180)
        subprocess.run([str(exe), "-I", "-B", "tools/project.py", "build", "thesis", "--strict"],
                       cwd=moved, env=env, check=True, timeout=120)
        assert digest(moved / "build/thesis.pdf") == digest(ROOT / "build/thesis.pdf")
        subprocess.run([str(exe), "-I", "-B", "tools/project.py", "chapter", "--file",
                        "src/chapters/01-introduction.typ"], cwd=moved, env=env,
                       check=True, timeout=120)
        assert (moved / "build/chapters/01-introduction.pdf").is_file()
        print("Relocated runtime, restricted PATH, unavailable network proxy, full and chapter builds passed.")
        # Re-running setup with a valid environment must not fetch anything.
        subprocess.run([str(exe), "-I", "-B", "tools/portable_editor.py", "--no-open"],
                       cwd=moved, env=env, check=True, timeout=240)
        print("Repeated setup passed with unavailable network proxy.")
        # Check-only must fail closed rather than fetching replacement assets.
        font = moved / "fonts/NotoSerifCJKjp-Regular.otf"
        original = font.read_bytes()
        font.write_bytes(b"corrupted test fixture")
        failed = subprocess.run([str(exe), "-I", "-B", "tools/portable_editor.py", "--check-only"],
                                cwd=moved, env=env, capture_output=True, timeout=180)
        assert failed.returncode != 0, failed.stdout
        assert b"SHA-256 mismatch" in failed.stderr
        assert font.read_bytes() == b"corrupted test fixture"
        # Explicit setup repairs just the bad locked asset; manuscript remains unchanged.
        sources = {p.relative_to(moved): digest(p) for p in (moved / "src").rglob("*") if p.is_file()}
        subprocess.run([str(exe), "-I", "-B", "tools/portable_editor.py", "--no-open"],
                       cwd=moved, check=True, timeout=240)
        assert font.read_bytes() == original
        assert all(digest(moved / name) == value for name, value in sources.items())
        assert digest(moved / "build/thesis.pdf") == digest(ROOT / "build/thesis.pdf")
        print("Corruption rejected without downloads; explicit setup restored locked font and preserved manuscript.")
        # An ordinary unfinished manuscript must not prevent environment repair.
        chapter = moved / "src/chapters/01-introduction.typ"
        chapter.write_text("#this_function_does_not_exist()", encoding="utf-8")
        unfinished = digest(chapter)
        font.write_bytes(b"corrupted test fixture")
        subprocess.run([str(exe), "-I", "-B", "tools/portable_editor.py", "--no-open"],
                       cwd=moved, check=True, timeout=240)
        assert digest(chapter) == unfinished
        assert font.read_bytes() == original
        print("Repair succeeds even with an unfinished manuscript.")
        # Detect a modified extension file without running an unverified editor.
        extension, = (moved / ".tools/portable/extensions").glob("myriad-dreamin.tinymist-*")
        package = extension / "package.json"
        package.write_bytes(package.read_bytes() + b"\n ")
        failed = subprocess.run([str(exe), "-I", "-B", "tools/portable_editor.py", "--diagnose"],
                                cwd=moved, env=env, capture_output=True, timeout=180)
        assert failed.returncode != 0
        assert b"Runtime integrity mismatch" in failed.stderr, failed.stderr
        print("Detailed diagnosis rejected a modified installed extension file.")


if __name__ == "__main__":
    main()
