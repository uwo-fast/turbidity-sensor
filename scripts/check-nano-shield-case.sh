#!/usr/bin/env bash
#
# Fail when the Nano shield tray stops fitting the DFR0012 shield, its edge parts' plugs and
# wires, its screws or their nuts.
#
# tests/nano-shield-case/fit.scad draws each fit check as the material that should not exist, so
# the check passes only when the render is EMPTY, and OpenSCAD then writes no file. It runs once
# with each flange type, ties and ears. Runs as `just check-nano-shield-case`.
set -uo pipefail
: "${OPENSCAD:=openscad}"
# A binary that cannot render anything also reports "nothing rendered".
source "$(dirname "$0")/openscad-canary.sh"
openscad_canary
tmp=$(mktemp -d) && trap 'rm -rf "$tmp"' EXIT
status=0
for mount in ties ears; do
    "$OPENSCAD" -D "mount=\"$mount\"" -o "$tmp/fit-$mount.stl" tests/nano-shield-case/fit.scad 2>"$tmp/err" >/dev/null
    if grep -qE '^(ERROR|WARNING)|Assertion' "$tmp/err"; then
        echo "FAIL  nano shield tray fits did not render (mount=$mount)"
        grep -m3 -E '^(ERROR|WARNING)|Assertion' "$tmp/err" | sed 's/^/        /'
        status=1
    elif [ -f "$tmp/fit-$mount.stl" ]; then
        echo "FAIL  nano shield tray fits (mount=$mount): something stands where it must not; render tests/nano-shield-case/fit.scad to see it"
        status=1
    else
        echo "ok    nano shield tray (mount=$mount) fits the board, its plugs and wires, the screws and the nuts"
    fi
done
exit $status
