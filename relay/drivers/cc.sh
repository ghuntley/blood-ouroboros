#!/bin/sh
set -eu
lang=$1
root=$2
dir=$3
cp "$dir/input" "$dir/main.$lang"
case "$lang" in cpp) extra="-internal-isystem /sys/include/c++/v1 -std=c++17"; libs="-lc++ -lc++abi";; c) extra="-std=c11";libs="";; esac
tool() {
  wasm=$1;shift
  wasmer run --offline --volume "$root/sys:/sys" --volume "$dir:/work" "$root/guests/$wasm.wasm" -- "$@" </dev/null
}
tool clang -cc1 -triple wasm32-unknown-wasi -isysroot /sys $extra -internal-isystem /sys/include -internal-isystem /sys/lib/clang/8.0.1/include -O1 -emit-obj -o /work/main.o /work/main.$lang >&2
tool wasm-ld --no-threads -z stack-size=1048576 -L/sys/lib/wasm32-wasi /sys/lib/wasm32-wasi/crt1.o /work/main.o $libs -lc -o /work/main.wasm >&2
wasmer run --offline "$dir/main.wasm" </dev/null
