#!/bin/bash
# Run from Finder or: bash Setup-macOS.command
set -u
cd -- "$(dirname -- "$0")" || exit 1
python=""
for candidate in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
        python="$candidate"
        break
    fi
done
if [ -z "$python" ]; then
    echo "Python 3.10+ required. Install from https://www.python.org/downloads/macos/"
    exit 1
fi
"$python" tools/setup_student.py "$@"
status=$?
if [ "$status" -ne 0 ]; then
    echo "Setup failed. See the message above and rerun."
fi
exit "$status"
