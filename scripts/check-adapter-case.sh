#!/usr/bin/env bash
#
# Fail when the adapter case stops fitting the SEN0189 adapter board, its connectors' plugs, its
# switch, its screws or their nuts.
#
# tests/adapter-case/fit.scad draws each fit check as the material that should not exist, so the
# check passes only when the render is EMPTY, and OpenSCAD then writes no file. It runs once with
# each flange type, ties and ears. Runs as `just check-adapter-case`.
set -uo pipefail
: "${OPENSCAD:=openscad}"
# A binary that cannot render anything also reports "nothing rendered".
source "$(dirname "$0")/openscad-canary.sh"
openscad_canary
tmp=$(mktemp -d) && trap 'rm -rf "$tmp"' EXIT
status=0
for mount in ties ears; do
    "$OPENSCAD" -D "mount=\"$mount\"" -o "$tmp/fit-$mount.stl" tests/adapter-case/fit.scad 2>"$tmp/err" >/dev/null
    if grep -qE '^(ERROR|WARNING)|Assertion' "$tmp/err"; then
        echo "FAIL  adapter case fits did not render (mount=$mount)"
        grep -m3 -E '^(ERROR|WARNING)|Assertion' "$tmp/err" | sed 's/^/        /'
        status=1
    elif [ -f "$tmp/fit-$mount.stl" ]; then
        echo "FAIL  adapter case fits (mount=$mount): something stands where it must not; render tests/adapter-case/fit.scad to see it"
        status=1
    else
        echo "ok    adapter case (mount=$mount) fits the board, both plugs, the switch, the screws and the nuts"
    fi
done
exit $status
