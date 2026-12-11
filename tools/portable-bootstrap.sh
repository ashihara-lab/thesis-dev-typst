#!/bin/bash
# Native bootstrap: never invoke a system Python or installed editor.
set -euo pipefail
export PATH=/usr/bin:/bin:/usr/sbin:/sbin
cd -- "$(dirname -- "$0")/.."
root="$PWD"
os="$(uname -s)"
arch="$(uname -m)"
case "$os" in
    Darwin)
        os=macos
        if [ "$(sysctl -n hw.optional.arm64 2>/dev/null || true)" = 1 ]; then arch=arm64; fi
        ;;
    Linux) os=linux ;;
    *) echo "Unsupported OS: $os" >&2; exit 1 ;;
esac
case "$arch" in
    arm64|aarch64) arch=arm64 ;;
    x86_64) arch=x64 ;;
    *) echo "Unsupported architecture: $arch" >&2; exit 1 ;;
esac
key="$os-$arch"
lock="$root/portable-python.tsv"
if [ ! -f "$lock" ]; then echo "Missing reviewed portable-python.tsv; use a validated release." >&2; exit 1; fi
line="$(awk -F '\t' -v key="$key" '$1 == key {print; n++} END {if(n != 1) exit 1}' "$lock")"
IFS=$'\t' read -r platform version digest url <<< "$line"
[[ "$digest" =~ ^[a-f0-9]{64}$ && "$url" == https://github.com/astral-sh/python-build-standalone/releases/download/* ]] || exit 1
base="$root/.tools/portable"
target="$base/python"
exe="$target/bin/python3"
marker="$target/.archive-sha256"
mode="${1:-}"
case "$mode" in ""|--no-open|--check-only|--open-only|--diagnose) ;; *) echo "Unknown option: $mode" >&2; exit 1 ;; esac
mkdir -p "$base"
if [ -d "$target" ]; then
    if [ ! -x "$exe" ] || [ ! -f "$marker" ] || [ "$(cat "$marker")" != "$digest" ]; then
        echo "Python runtime incomplete or mismatched: $target. Close the editor and remove only this runtime folder before setup." >&2
        exit 1
    fi
else
    if [[ "$mode" == --check-only || "$mode" == --open-only || "$mode" == --diagnose ]]; then
        echo "Initial setup required. Run Setup-macOS.command on macOS, or bash tools/portable-bootstrap.sh on Linux." >&2; exit 1
    fi
    guard="$base/.python-install-lock"
    mkdir "$guard" || { echo "Another setup may be running: $guard" >&2; exit 1; }
    stage=""
    trap 'if [ -n "$stage" ]; then rm -rf -- "$stage"; fi; rmdir "$guard"' EXIT
    stage="$(mktemp -d "$base/.python-stage.XXXXXXXX")"
    archive="$stage/python.tar.gz"
    curl --fail --location --retry 2 --connect-timeout 20 --max-time 600 --proto '=https' --proto-redir '=https' "$url" -o "$archive"
    if [ "$os" = macos ]; then actual="$(shasum -a 256 "$archive")"; else actual="$(sha256sum "$archive")"; fi
    actual="${actual%% *}"
    [ "$actual" = "$digest" ] || { echo "Python archive SHA-256 mismatch" >&2; exit 1; }
    tar -xzf "$archive" -C "$stage"
    [ -x "$stage/python/bin/python3" ] || { echo "Unexpected Python archive layout" >&2; exit 1; }
    "$stage/python/bin/python3" -I -B -c 'import sys; assert ".".join(map(str,sys.version_info[:3])) == sys.argv[1]' "$version"
    printf '%s\n' "$digest" > "$stage/python/.archive-sha256"
    "$stage/python/bin/python3" -I -B tools/runtime_integrity.py seal "$stage/python" --python-cache
    mv -- "$stage/python" "$target"
fi
"$exe" -I -B -c 'import sys; assert ".".join(map(str,sys.version_info[:3])) == sys.argv[1]' "$version"
if [ -n "$mode" ]; then "$exe" -I -B tools/portable_editor.py "$mode"; else "$exe" -I -B tools/portable_editor.py; fi
