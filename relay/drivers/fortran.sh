#!/bin/sh
# The upstream WASI interpreter reads /program.f90 and reserves stdin for data.
set -eu
d=$(mktemp -d "${TMPDIR:-/tmp}/rfortran.XXXXXXXX")
trap 'rm -rf "$d"' EXIT
trap 'exit 1' HUP INT TERM
cat > "$d/program.f90"
wasmer run --offline --volume "$d:/" "$1" </dev/null
