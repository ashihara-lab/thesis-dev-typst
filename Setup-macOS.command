#!/bin/bash
# Provision only project-owned tools, then open the private editor.
exec /bin/bash "$(dirname -- "$0")/tools/portable-bootstrap.sh" "$@"
