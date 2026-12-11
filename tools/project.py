"""Project-local Typst bootstrap and canonical builds. Python 3.10+."""
from __future__ import annotations
import argparse
import io
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

# On Windows preserve the short drive alias; resolving it can restore MAX_PATH failures.
ROOT = (Path(__file__).absolute() if os.name == "nt" else Path(__file__).resolve()).parents[1]
LOCK = json.loads((ROOT / "toolchain.json").read_text(encoding="utf-8"))
VERSION = LOCK["typst"]
CHECKSUMS = json.loads((ROOT / "toolchain-checksums.json").read_text(encoding="utf-8"))
if CHECKSUMS["typst"] != VERSION:
    raise RuntimeError("Version and checksum manifest do not match.")
BIN = ROOT / ".tools" / VERSION / ("typst.exe" if os.name == "nt" else "typst")
FONTS = ROOT / "fonts"


def download(url: str) -> bytes:
    print(f"Downloading {url}", flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "thesis-dev-typst"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def verify_bytes(data: bytes, expected: str, name: str) -> None:
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise RuntimeError(f"SHA-256 mismatch for {name}: expected {expected}, got {actual}")


def verify_file(path: Path, expected: str) -> None:
    if not path.is_file():
        raise RuntimeError(f"Missing {path}; run setup")
    verify_bytes(path.read_bytes(), expected, str(path))


def locked_asset() -> tuple[str, str, dict]:
    name, ext = asset_name()
    key = f"{name}.{ext}"
    if key not in CHECKSUMS["assets"]:
        raise RuntimeError(f"No verified compiler asset for {key}")
    return name, ext, CHECKSUMS["assets"][key]


def write_atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        stream.write(data)
        tmp = Path(stream.name)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def asset_name() -> tuple[str, str]:
    machine = platform.machine().lower()
    arch = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "aarch64", "aarch64": "aarch64"}.get(machine)
    system = platform.system()
    if not arch:
        raise RuntimeError(f"Unsupported architecture: {machine}")
    target = {"Darwin": "apple-darwin", "Linux": "unknown-linux-musl", "Windows": "pc-windows-msvc"}.get(system)
    if not target:
        raise RuntimeError(f"Unsupported operating system: {system}")
    return f"typst-{arch}-{target}", "zip" if system == "Windows" else "tar.xz"


def valid_existing_asset(path: Path, digest: str) -> bool:
    """Setup may replace a damaged locked asset only after a verified download."""
    if not path.exists():
        return False
    try:
        verify_file(path, digest)
        return True
    except RuntimeError as exc:
        if not path.is_file() or path.is_symlink():
            raise
        print(f"Setup will repair {path}: {exc}", flush=True)
        return False


def install_cli() -> None:
    name, ext, expected = locked_asset()
    if valid_existing_asset(BIN, expected["binary_sha256"]):
        return
    data = download(f"https://github.com/typst/typst/releases/download/v{VERSION}/{name}.{ext}")
    verify_bytes(data, expected["archive_sha256"], f"{name}.{ext}")
    if ext == "zip":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            matches = [x for x in archive.namelist() if Path(x).name == BIN.name and not x.endswith("/")]
            if len(matches) != 1:
                raise RuntimeError("Unexpected executable layout in ZIP")
            binary = archive.read(matches[0])
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:xz") as archive:
            matches = [m for m in archive.getmembers() if m.isfile() and Path(m.name).name == BIN.name]
            if len(matches) != 1:
                raise RuntimeError("Unexpected executable layout in tarball")
            stream = archive.extractfile(matches[0])
            if stream is None:
                raise RuntimeError("Missing executable")
            binary = stream.read()
    verify_bytes(binary, expected["binary_sha256"], BIN.name)
    write_atomic(BIN, binary)
    BIN.chmod(0o755)


def install_fonts() -> None:
    for spec in LOCK["fonts"]:
        base = f'https://raw.githubusercontent.com/notofonts/noto-cjk/{spec["tag"]}/{spec["directory"]}'
        for filename in spec["files"]:
            target = FONTS / filename
            if not valid_existing_asset(target, CHECKSUMS["fonts"][filename]):
                data = download(f"{base}/OTF/Japanese/{filename}")
                if data[:4] not in (b"OTTO", b"\x00\x01\x00\x00"):
                    raise RuntimeError(f"Invalid OpenType font: {filename}")
                verify_bytes(data, CHECKSUMS["fonts"][filename], filename)
                write_atomic(target, data)
            verify_file(target, CHECKSUMS["fonts"][filename])
        license_path = FONTS / f'{spec["tag"]}-LICENSE.txt'
        if not valid_existing_asset(license_path, CHECKSUMS["fonts"][license_path.name]):
            license_url = f"{base}/LICENSE" if spec["directory"] == "Serif" else f'https://raw.githubusercontent.com/notofonts/noto-cjk/{spec["tag"]}/LICENSE'
            data = download(license_url)
            verify_bytes(data, CHECKSUMS["fonts"][license_path.name], license_path.name)
            write_atomic(license_path, data)
        verify_file(license_path, CHECKSUMS["fonts"][license_path.name])


def check() -> None:
    _, _, expected = locked_asset()
    verify_file(BIN, expected["binary_sha256"])
    for filename, digest in CHECKSUMS["fonts"].items():
        verify_file(FONTS / filename, digest)
    actual = subprocess.check_output([str(BIN), "--version"], text=True).split()
    if actual[:2] != ["typst", VERSION]:
        raise RuntimeError(f"Expected Typst {VERSION}, got {actual}")
    for spec in LOCK["fonts"]:
        for filename in spec["files"]:
            if not (FONTS / filename).is_file():
                raise RuntimeError(f"Missing font: {filename}; run setup")
    listing = subprocess.check_output([str(BIN), "fonts", "--ignore-system-fonts", "--font-path", str(FONTS)], text=True, encoding="utf-8")
    for spec in LOCK["fonts"]:
        if spec["family"] not in listing.splitlines():
            raise RuntimeError(f'Font family unavailable: {spec["family"]}')
    print(f"Typst {VERSION}, required font families and all locked SHA-256 checks passed.")


def open_pdf(path: Path) -> None:
    """Display the generated PDF outside the manuscript editor."""
    try:
        system = platform.system()
        if system == "Darwin":
            subprocess.run(["/usr/bin/open", "-b", "com.apple.Preview", str(path)],
                           check=True, timeout=30)
        elif system == "Windows":
            os.startfile(str(path))
        elif system == "Linux":
            subprocess.run(["xdg-open", str(path)], check=True, timeout=30)
        else:
            raise RuntimeError(f"No PDF viewer launcher for {system}")
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"PDF built, but external viewer could not open it: {exc}", file=sys.stderr)
        print(f"Open manually: {path}", file=sys.stderr)


def build(target: str, strict: bool = False, *, view: bool = False) -> None:
    if view and target not in ("thesis", "guide", "cover", "spine"):
        raise RuntimeError("--open requires a single PDF target.")
    check()
    targets = {"guide": ROOT / "src/guide.typ", "thesis": ROOT / "src/main.typ",
               "cover": ROOT / "src/print/cover.typ", "spine": ROOT / "src/print/spine.typ"}
    if target == "test":
        selected = {f"{source.stem}-test": source for source in sorted((ROOT / "tests").glob("*.typ"))}
        if not selected:
            raise RuntimeError("No regression tests found")
        # Generate our own vector PDF fixture before the embedding test.
        selected = {"vector-fixture": ROOT / "tests/fixtures/vector.typ", **selected}
    else:
        selected = targets if target == "all" else {target: targets[target]}
    (ROOT / "build").mkdir(exist_ok=True)
    for name, source in selected.items():
        output = ROOT / "build" / f"{name}.pdf"
        # Publish only after a successful compile and strict diagnostic check.
        with tempfile.TemporaryDirectory(dir=output.parent) as directory:
            temporary = Path(directory) / output.name
            result = subprocess.run([str(BIN), "compile", "--root", str(ROOT), "--ignore-system-fonts",
                                     "--font-path", str(FONTS), str(source), str(temporary)],
                                    cwd=ROOT, capture_output=True)
            sys.stdout.buffer.write(result.stdout)
            sys.stderr.buffer.write(result.stderr)
            result.check_returncode()
            if strict and b"warning:" in result.stderr.lower():
                raise RuntimeError(f"Typst warning in {source.relative_to(ROOT)}")
            with temporary.open("rb") as stream:
                if stream.read(5) != b"%PDF-":
                    raise RuntimeError(f"Invalid PDF: {temporary}")
            temporary.replace(output)
        print(f"Built {output.relative_to(ROOT)} ({output.stat().st_size} bytes)", flush=True)
        if view:
            open_pdf(output)


def build_chapter(filename: str, *, view: bool = False) -> None:
    """Compile a single chapter with shared styles and the thesis bibliography."""
    source = Path(filename).resolve()
    try:
        relative = source.relative_to((ROOT / "src/chapters").resolve())
    except ValueError:
        raise RuntimeError("Select a .typ chapter under src/chapters first.") from None
    if source.suffix != ".typ" or not source.is_file():
        raise RuntimeError("Select an existing .typ chapter under src/chapters.")
    # Keep the canonical containment check above, but pass the lexical workspace path to Typst.
    source = ROOT / "src/chapters" / relative
    check()
    output = ROOT / "build/chapters" / relative.with_suffix(".pdf")
    output.parent.mkdir(parents=True, exist_ok=True)
    # Keep the old output untouched on errors, including strict warnings.
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / "chapter.pdf"
        result = subprocess.run([
            str(BIN), "compile", "--root", str(ROOT), "--ignore-system-fonts",
            "--font-path", str(FONTS), str(source), str(temporary),
        ], cwd=ROOT, capture_output=True)
        sys.stdout.buffer.write(result.stdout)
        sys.stderr.buffer.write(result.stderr)
        if result.returncode != 0 or b"warning:" in result.stderr.lower():
            raise RuntimeError("Chapter build failed. References to other chapters require Build thesis.")
        with temporary.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                raise RuntimeError("Invalid chapter PDF.")
        temporary.replace(output)
    print(f"Built {output.relative_to(ROOT)} (standalone review; numbering and citations are local)", flush=True)
    if view:
        open_pdf(output)


def watch(target: str) -> None:
    if target not in ("guide", "thesis"):
        raise RuntimeError("Watch target must be guide or thesis.")
    check()
    source = ROOT / ("src/guide.typ" if target == "guide" else "src/main.typ")
    output = ROOT / "build" / f"{target}.pdf"
    output.parent.mkdir(exist_ok=True)
    subprocess.run([str(BIN), "watch", "--root", str(ROOT), "--ignore-system-fonts",
                    "--font-path", str(FONTS), str(source), str(output)], cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("setup", "check", "build", "init", "watch", "chapter"))
    parser.add_argument("target", nargs="?", default="all", choices=("all", "guide", "thesis", "cover", "spine", "test"))
    parser.add_argument("--strict", action="store_true", help="Fail on Typst warnings")
    parser.add_argument("--file", help="Chapter source file for the chapter command")
    parser.add_argument("--open", dest="view", action="store_true", help="Display a successfully built single PDF")
    args = parser.parse_args()
    if args.view and not (args.command == "chapter" or (args.command == "build" and args.target in ("thesis", "guide", "cover", "spine"))):
        parser.error("--open is supported for chapter or build with a single PDF target")
    if args.command == "chapter":
        if not args.file or args.target != "all":
            parser.error("Use chapter --file src/chapters/NAME.typ")
        build_chapter(args.file, view=args.view)
        return
    if args.file:
        parser.error("--file is only supported for chapter")
    if args.command in ("setup", "init"):
        install_cli()
        install_fonts()
        check()
        if args.command == "init":
            build(args.target, strict=True)
    elif args.command == "check":
        check()
    elif args.command == "watch":
        watch("thesis" if args.target == "all" else args.target)
    else:
        build(args.target, strict=args.strict, view=args.view)


if __name__ == "__main__":
    # Diagnostics must not fail on non-ASCII manuscript paths or host locales.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
