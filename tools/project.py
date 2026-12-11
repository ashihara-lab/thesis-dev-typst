"""Project-local Typst bootstrap and canonical builds. Python 3.10+."""
from __future__ import annotations
import argparse
import io
import json
import os
import platform
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "toolchain.json").read_text(encoding="utf-8"))
VERSION = LOCK["typst"]
BIN = ROOT / ".tools" / VERSION / ("typst.exe" if os.name == "nt" else "typst")
FONTS = ROOT / "fonts"


def download(url: str) -> bytes:
    print(f"Downloading {url}", flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "thesis-dev-typst"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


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


def install_cli() -> None:
    if BIN.exists():
        return
    name, ext = asset_name()
    data = download(f"https://github.com/typst/typst/releases/download/v{VERSION}/{name}.{ext}")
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
    write_atomic(BIN, binary)
    BIN.chmod(0o755)


def install_fonts() -> None:
    for spec in LOCK["fonts"]:
        base = f'https://raw.githubusercontent.com/notofonts/noto-cjk/{spec["tag"]}/{spec["directory"]}'
        for filename in spec["files"]:
            target = FONTS / filename
            if not target.exists():
                data = download(f"{base}/OTF/Japanese/{filename}")
                if data[:4] not in (b"OTTO", b"\x00\x01\x00\x00"):
                    raise RuntimeError(f"Invalid OpenType font: {filename}")
                write_atomic(target, data)
        license_path = FONTS / f'{spec["tag"]}-LICENSE.txt'
        if not license_path.exists():
            license_url = f"{base}/LICENSE" if spec["directory"] == "Serif" else f'https://raw.githubusercontent.com/notofonts/noto-cjk/{spec["tag"]}/LICENSE'
            write_atomic(license_path, download(license_url))


def check() -> None:
    if not BIN.is_file():
        raise RuntimeError("Run setup first.")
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
    print(f"Typst {VERSION} and required Japanese font families available.")


def build(target: str, strict: bool = False) -> None:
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
        result = subprocess.run([str(BIN), "compile", "--root", str(ROOT), "--ignore-system-fonts",
                                 "--font-path", str(FONTS), str(source), str(output)],
                                cwd=ROOT, capture_output=True)
        sys.stdout.buffer.write(result.stdout)
        sys.stderr.buffer.write(result.stderr)
        result.check_returncode()
        if strict and b"warning:" in result.stderr.lower():
            raise RuntimeError(f"Typst warning in {source.relative_to(ROOT)}")
        with output.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                raise RuntimeError(f"Invalid PDF: {output}")
        print(f"Built {output.relative_to(ROOT)} ({output.stat().st_size} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("setup", "check", "build"))
    parser.add_argument("target", nargs="?", default="all", choices=("all", "guide", "thesis", "cover", "spine", "test"))
    parser.add_argument("--strict", action="store_true", help="Fail on Typst warnings")
    args = parser.parse_args()
    if args.command == "setup":
        install_cli()
        install_fonts()
        check()
    elif args.command == "check":
        check()
    else:
        build(args.target, strict=args.strict)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
