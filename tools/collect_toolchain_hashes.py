"""Maintainer-only inventory from upstream versioned release assets.

Review the resulting manifest before committing. This command never edits a lock
file or executes downloaded binaries. It is not a replacement for signatures or
independent upstream provenance verification.
"""
import hashlib
import io
import json
import os
import urllib.request
import tarfile
import zipfile
from pathlib import PurePosixPath
from project import LOCK, VERSION, download

def sha(data):
    return hashlib.sha256(data).hexdigest()

def executable(data, name, ext):
    if ext == "zip":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            entries = [e for e in archive.namelist() if PurePosixPath(e).name == name and not e.endswith("/")]
            assert len(entries) == 1, entries
            return archive.read(entries[0])
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:xz") as archive:
        entries = [e for e in archive.getmembers() if e.isfile() and PurePosixPath(e.name).name == name]
        assert len(entries) == 1, entries
        return archive.extractfile(entries[0]).read()

def main():
    headers = {"User-Agent": "thesis-dev-typst-inventory", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(
        f"https://api.github.com/repos/typst/typst/releases/tags/v{VERSION}", headers=headers)
    with urllib.request.urlopen(request, timeout=120) as response:
        release = json.load(response)
    manifest = {"typst": VERSION, "assets": {}, "fonts": {}}
    for asset in release["assets"]:
        name = asset["name"]
        allowed = {
            f"typst-{arch}-{target}.{ext}"
            for arch in ("x86_64", "aarch64")
            for target, ext in (("apple-darwin", "tar.xz"), ("unknown-linux-musl", "tar.xz"), ("pc-windows-msvc", "zip"))
        }
        if name not in allowed:
            continue
        url = asset["browser_download_url"]
        data = download(url)
        digest = sha(data)
        published = asset.get("digest")
        if published and published != "sha256:" + digest:
            raise RuntimeError(f"Upstream digest mismatch: {name}")
        ext = "zip" if name.endswith(".zip") else "tar.xz"
        binary = executable(data, "typst.exe" if ext == "zip" else "typst", ext)
        manifest["assets"][name] = {"archive_sha256": digest, "binary_sha256": sha(binary), "upstream_digest_verified": bool(published)}
    assert manifest["assets"], "No recognized upstream assets"
    for spec in LOCK["fonts"]:
        base = f'https://raw.githubusercontent.com/notofonts/noto-cjk/{spec["tag"]}/{spec["directory"]}'
        for name in spec["files"]:
            data = download(f"{base}/OTF/Japanese/{name}")
            assert data[:4] in (b"OTTO", b"\x00\x01\x00\x00"), name
            manifest["fonts"][name] = sha(data)
        license_url = f"{base}/LICENSE" if spec["directory"] == "Serif" else f'https://raw.githubusercontent.com/notofonts/noto-cjk/{spec["tag"]}/LICENSE'
        manifest["fonts"][f'{spec["tag"]}-LICENSE.txt'] = sha(download(license_url))
    print("TOOLCHAIN_MANIFEST=" + json.dumps(manifest, sort_keys=True))

if __name__ == "__main__":
    main()
