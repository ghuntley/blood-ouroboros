#!/usr/bin/env python3
"""End-to-end Wasmer 7.6.0 offline verification suite for unmodified Loft Lang (emit Out capture)."""

import hashlib
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import exp_loftlang

D = exp_loftlang.D
GUEST = HERE.parent / "guests" / "loftlang.wasm"
WASMER = shutil.which("wasmer") or str(Path.home() / ".wasmer" / "bin" / "wasmer")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run_guest(src: bytes, timeout: int = 120):
    t0 = time.monotonic()
    p = subprocess.run(
        [WASMER, "run", "--offline", str(GUEST)],
        input=src,
        capture_output=True,
        timeout=timeout,
    )
    dt = time.monotonic() - t0
    return p.returncode, p.stdout, p.stderr, dt


def make_table(size: int) -> str:
    unit = "0123456789abcdef" * 256 + "X"
    return (unit * (size // len(unit) + 1))[:size]


def main():
    assert GUEST.is_file(), f"Missing guest wasm: {GUEST}"
    ver = subprocess.run([WASMER, "--version"], check=True, capture_output=True, text=True).stdout.strip()
    print(f"Runtime : {ver}")
    print(f"Guest   : {GUEST} ({GUEST.stat().st_size:,} bytes, sha256={sha(GUEST.read_bytes())})")

    _, _, _, pos_tests, neg_tests = exp_loftlang.SPECS["loftlang"]

    # 1. Positive control tests
    for idx, (src, want) in enumerate(pos_tests, 1):
        rc, out, err, dt = run_guest(src.encode("utf-8"))
        assert rc == 0, f"CTRL {idx} failed rc={rc}: {err.decode(errors='replace')}"
        assert out == want.encode("utf-8"), f"CTRL {idx} mismatch: got {out!r}, want {want!r}"
        print(f"PASS ctrl {idx}: {len(out)} B in {dt:.3f}s")

    # 2. Negative / refused tests
    for idx, src in enumerate(neg_tests, 1):
        rc, out, err, dt = run_guest(src.encode("utf-8"))
        assert rc != 0, f"NEG {idx} unexpectedly succeeded with stdout={out!r}"
        assert out == b"", f"NEG {idx} leaked stdout={out!r}"
        first_err = err.decode(errors="replace").strip().splitlines()[0] if err else ""
        print(f"PASS reject {idx}: rc={rc}, stdout=0B ({first_err[:80]})")

    # 3. Torture ASCII round-trip
    torture_prefix = "".join(chr(i) for i in range(1, 127)) + "\n\r\t\"'\\${}%s#`[]{}()\n"
    torture_raw = torture_prefix + D + torture_prefix[::-1]
    wrapped_torture = exp_loftlang.emit_loftlang(torture_raw)
    tbl_small = make_table(256)
    rc, out, err, dt = run_guest(wrapped_torture.replace(D, exp_loftlang.encode_table(tbl_small)).encode("ascii"))
    want_torture = torture_raw.replace(D, tbl_small).encode("ascii")
    assert rc == 0 and out == want_torture, f"Torture failed rc={rc}, len={len(out)}/{len(want_torture)}"
    print(f"PASS ascii-torture: {len(out)} B byte-exact in {dt:.3f}s")

    # 4. Table size probes (4K, 64K, 256K, 1M, 2M — testing real unmodified Loft AST scaling)
    sample_target = 'fn main() { println!("' + D + '"); }\n'
    wrapped = exp_loftlang.emit_loftlang(sample_target)
    for size in (4096, 65536, 262144, 1048576, 2000001):
        tbl = make_table(size)
        src = wrapped.replace(D, exp_loftlang.encode_table(tbl)).encode("ascii")
        want = sample_target.replace(D, tbl).encode("ascii")
        rc, out, err, dt = run_guest(src, timeout=180)
        if rc != 0:
            print(f"FAIL probe table={size:>8} B | stage_in={len(src):>8} B | rc={rc} in {dt:.3f}s | {err.decode(errors='replace')[:120]}")
            break
        assert out == want, f"Probe {size} mismatch: got {len(out)} B, want {len(want)} B"
        print(f"PASS probe table={size:>8} B | stage_in={len(src):>8} B -> out={len(out):>8} B | {dt:.3f}s | sha256={sha(out)[:16]}")

    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    peak_mib = ru.ru_maxrss / (1024 * 1024) if sys.platform == "darwin" else ru.ru_maxrss / 1024
    print(f"Peak child RSS (Wasmer 7.6.0): {peak_mib:.1f} MiB")


if __name__ == "__main__":
    main()
