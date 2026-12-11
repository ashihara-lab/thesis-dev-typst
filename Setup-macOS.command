#!/bin/bash
# Run from Finder or: bash Setup-macOS.command
set -u
cd -- "$(dirname -- "$0")" || exit 1
python=""
# Prefer a current Python; allow existing 3.9 as a compatibility fallback.
for minimum in 11 9; do
for candidate in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3 "$HOME"/.local/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, int(sys.argv[1])))' "$minimum" 2>/dev/null; then
        python="$candidate"
        break 2
    fi
done
done
if [ -z "$python" ]; then
    echo "No usable Python 3.9+ found. Install from https://www.python.org/downloads/macos/"
    exit 1
fi
echo "Using Python: $("$python" --version) ($python)"
"$python" tools/setup_student.py "$@"
status=$?
if [ "$status" -ne 0 ]; then
    echo "Setup failed. See the message above and rerun."
fi
exit "$status"
