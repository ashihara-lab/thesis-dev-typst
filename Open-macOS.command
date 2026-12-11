#!/bin/bash
# Offline daily launch; never install or download on open.
exec /bin/bash "$(dirname -- "$0")/tools/portable-bootstrap.sh" --open-only
