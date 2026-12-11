"""Windows-only: exercise setup and repeat startup from an actual deep path.

The test owns a disposable directory and any SUBST mapping created for it.
It does not change machine-wide long-path settings or open an interactive GUI.
"""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(args, *, cwd, env=None, timeout=900):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                            text=True, errors="replace", timeout=timeout)
    print(result.stdout, flush=True)
    print(result.stderr, flush=True)
    result.check_returncode()
    return result.stdout


def bootstrap(root, option, env=None):
    return run([os.environ["COMSPEC"], "/d", "/c",
                r"tools\portable-bootstrap.cmd", option], cwd=root, env=env)


def mapping(output):
    match = re.search(r"Using short workspace alias: ([A-Z]:\\)", output)
    assert match, "Bootstrap did not report an automatic short path"
    return Path(match[1])


def main():
    assert os.name == "nt"
    subst = Path(os.environ["SystemRoot"]) / "System32/subst.exe"
    before = subprocess.check_output([str(subst)], errors="replace", text=True)
    existing = {m[1].upper() for m in re.finditer(r"(?im)^([A-Z]):\\:", before)}
    with tempfile.TemporaryDirectory(prefix="thesis-long-path-") as tmp:
        physical = Path(tmp) / "release candidate with spaces" / ("nested-" + "x" * 45)
        physical.mkdir(parents=True)
        assert len(str(physical)) > 100
        for name in ("src", "tools", ".vscode"):
            shutil.copytree(ROOT / name, physical / name)
        for name in ("portable-lock.json", "portable-python.tsv", "toolchain.json",
                     "toolchain-checksums.json", "Setup-Windows.cmd", "Open-Windows.cmd"):
            shutil.copy2(ROOT / name, physical / name)
        alias = None
        try:
            output = run([os.environ["COMSPEC"], "/d", "/c",
                          "Setup-Windows.cmd", "--no-open"], cwd=physical)
            alias = mapping(output)
            assert os.path.samefile(alias, physical)
            exe = alias / ".tools/portable/python/python.exe"
            assert exe.is_file()
            assert (physical / "build/thesis.pdf").is_file()
            env = os.environ.copy()
            for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
                env[name] = "http://127.0.0.1:1"
            env["NO_PROXY"] = ""
            env["PATH"] = str(Path(os.environ["SystemRoot"]) / "System32")
            assert mapping(bootstrap(physical, "--check-only", env)) == alias
            assert mapping(bootstrap(physical, "--diagnose", env)) == alias
            run([str(exe), "-I", "-B", "tools/project.py", "build", "thesis", "--strict"],
                cwd=alias, env=env, timeout=120)
            run([str(exe), "-I", "-B", "tools/project.py", "chapter", "--file",
                 str(alias / "src/chapters/01-introduction.typ")],
                cwd=alias, env=env, timeout=120)
            assert (physical / "build/chapters/01-introduction.pdf").is_file()
            # Simulate a lost login-session mapping; no editor process is running.
            assert not re.search(r"(?im)^" + re.escape(alias.drive) + r"\\:", before)
            run([str(subst), alias.drive, "/D"], cwd=ROOT, timeout=30)
            alias = None
            alias = mapping(bootstrap(physical, "--check-only", env))
            assert os.path.samefile(alias, physical)
            print("Deep Windows workspace: fresh setup, alias reuse, diagnostics, "
                  "chapter/full builds and alias recreation passed.", flush=True)
        finally:
            # Delete only a mapping to the disposable test directory.
            # Recover the mapping even if bootstrap stopped before returning stdout.
            current = subprocess.check_output([str(subst)], errors="replace", text=True)
            for match in re.finditer(r"(?im)^([A-Z]):\\:", current):
                if match[1].upper() in existing:
                    continue
                candidate = Path(match[1] + ":\\")
                if candidate.exists() and os.path.samefile(candidate, physical):
                    try:
                        for name in (".tools", "fonts", "build"):
                            target = candidate / name
                            if target.is_dir():
                                shutil.rmtree(target)
                    finally:
                        subprocess.run([str(subst), candidate.drive, "/D"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
