"""Maintainer-only: resolve exact upstream release SHA-256 values.

The output is a CANDIDATE lock. Review and commit it before shipping.
Students must never run this script or derive their own expected digests.
"""
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PYTHON = "3.11.18"
PYTHON_RELEASE = "20261210"
CODE = "1.149.1"
TINYMIST = "0.15.8"
PLATFORMS = {
    "macos-arm64": ("aarch64-apple-darwin", "darwin-arm64", "darwin-arm64"),
    "macos-x64": ("x86_64-apple-darwin", "darwin", "darwin-x64"),
    "windows-x64": ("x86_64-pc-windows-msvc", "win32-x64-archive", "win32-x64"),
    "windows-arm64": ("aarch64-pc-windows-msvc", "win32-arm64-archive", "win32-arm64"),
    "linux-x64": ("x86_64-unknown-linux-gnu", "linux-x64", "linux-x64"),
    "linux-arm64": ("aarch64-unknown-linux-gnu", "linux-arm64", "linux-arm64"),
}


def fetch_json(url):
    headers = {"User-Agent": "thesis-dev-typst-lock-maintainer",
               "Accept": "application/json"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as response:
        return json.load(response)


def digest(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise RuntimeError("Missing or invalid upstream SHA-256")
    return value


def github_assets(repo, tag, names):
    api = f"https://api.github.com/repos/{repo}/releases"
    release = fetch_json(f"{api}/tags/{tag}")
    if release["tag_name"] != tag or release["draft"] or release["prerelease"]:
        raise RuntimeError(f"Unexpected release: {repo} {tag}")
    assets = {}
    for page in range(1, 31):
        batch = fetch_json(f'{api}/{release["id"]}/assets?per_page=100&page={page}')
        for item in batch:
            if item["name"] in names:
                expected_prefix = f"https://github.com/{repo}/releases/download/{tag}/"
                url = item["browser_download_url"]
                if not url.lower().startswith(expected_prefix.lower()):
                    raise RuntimeError(f"Unexpected asset URL: {url}")
                raw = item.get("digest", "")
                if not raw or not raw.startswith("sha256:"):
                    raise RuntimeError(f'No publisher digest: {item["name"]}')
                assets[item["name"]] = {
                    "url": url, "sha256": digest(raw[7:]), "size": item["size"],
                }
        if names <= assets.keys() or len(batch) < 100:
            break
    if names - assets.keys():
        raise RuntimeError(f"Missing upstream assets: {names - assets.keys()}")
    return assets


def resolve():
    python_names = {f"cpython-{PYTHON}+{PYTHON_RELEASE}-{p[0]}-install_only.tar.gz"
                    for p in PLATFORMS.values()}
    extension_names = {f"tinymist-{p[2]}.vsix" for p in PLATFORMS.values()}
    python_assets = github_assets("astral-sh/python-build-standalone", PYTHON_RELEASE, python_names)
    extensions = github_assets("Myriad-Dreamin/tinymist", f"v{TINYMIST}", extension_names)
    platforms = {}
    for key, (python_arch, code_arch, ext_arch) in PLATFORMS.items():
        meta = fetch_json(f"https://update.code.visualstudio.com/api/versions/{CODE}/{code_arch}/stable")
        if meta.get("productVersion") != CODE and meta.get("name") != CODE:
            raise RuntimeError(f"Unexpected VS Code version: {meta}")
        platforms[key] = {
            "python": python_assets[f"cpython-{PYTHON}+{PYTHON_RELEASE}-{python_arch}-install_only.tar.gz"],
            "editor": {"url": f"https://update.code.visualstudio.com/{CODE}/{code_arch}/stable",
                       "sha256": digest(meta["sha256hash"])},
            "tinymist": extensions[f"tinymist-{ext_arch}.vsix"],
        }
    return {"schema": 1, "versions": {"python": PYTHON, "python_release": PYTHON_RELEASE,
                                      "editor": CODE, "tinymist": TINYMIST}, "platforms": platforms}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/resolve_portable_lock.py OUTPUT")
    out = Path(sys.argv[1])
    lock = resolve()
    out.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tsv = out.with_name("portable-python.tsv")
    tsv.write_text("".join("\t".join((key, lock["versions"]["python"], spec["python"]["sha256"], spec["python"]["url"])) + "\n" for key, spec in sorted(lock["platforms"].items())), encoding="utf-8")
    print(f"Candidate lock written: {out}")
