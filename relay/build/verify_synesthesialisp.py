#!/usr/bin/env python3
"""End-to-end verification suite for SynesthesiaLisp stage."""

import hashlib
import resource
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import exp_synesthesialisp

D = exp_synesthesialisp.D
TOOL = HERE.parent / "tools" / "exp_synesthesialisp.py"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run_tool(src: bytes, timeout: int = 120):
    t0 = time.monotonic()
    p = subprocess.run(
        [sys.executable, "-B", str(TOOL), "synesthesialisp"],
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
    assert TOOL.is_file(), f"Missing tool script: {TOOL}"
    print(f"Tool : {TOOL} ({TOOL.stat().st_size:,} bytes, sha256={sha(TOOL.read_bytes())})")

    _, _, _, pos_tests, neg_tests = exp_synesthesialisp.SPECS["synesthesialisp"]

    # 1. Positive control tests
    for idx, (src, want) in enumerate(pos_tests, 1):
        rc, out, err, dt = run_tool(src.encode("utf-8"))
        assert rc == 0, f"CTRL {idx} failed rc={rc}: {err.decode(errors='replace')}"
        assert out == want.encode("utf-8"), f"CTRL {idx} mismatch: got {out!r}, want {want!r}"
        print(f"PASS ctrl {idx}: {len(out)} B in {dt:.3f}s")

    # 2. Negative / refused tests
    for idx, src in enumerate(neg_tests, 1):
        rc, out, err, dt = run_tool(src.encode("utf-8"))
        assert rc != 0, f"NEG {idx} unexpectedly succeeded with stdout={out!r}"
        assert out == b"", f"NEG {idx} leaked stdout={out!r}"
        first_err = err.decode(errors="replace").strip().splitlines()[0] if err else ""
        print(f"PASS reject {idx}: rc={rc}, stdout=0B ({first_err[:80]})")

    # 3. Torture ASCII round-trip (including {braces}, quotes, backslashes, control chars)
    torture_prefix = "".join(chr(i) for i in range(1, 127)) + "\n\r\t\"'\\${foo}{bar:full}%s#`[]{}()\n"
    torture_raw = torture_prefix + D + torture_prefix[::-1]
    wrapped_torture = exp_synesthesialisp.emit_synesthesialisp(torture_raw)
    tbl_small = make_table(256)
    rc, out, err, dt = run_tool(wrapped_torture.replace(D, tbl_small).encode("ascii"))
    want_torture = torture_raw.replace(D, tbl_small).encode("ascii")
    assert rc == 0 and out == want_torture, f"Torture failed rc={rc}, len={len(out)}/{len(want_torture)}"
    print(f"PASS ascii-torture: {len(out)} B byte-exact in {dt:.3f}s")

    # 4. SynesthesiaLisp -> SynesthesiaLisp self-relay
    inner_raw = '(let [a 1] (str "nested:' + D + '"))\n'
    inner_sl = exp_synesthesialisp.emit_synesthesialisp(inner_raw)
    outer_sl = exp_synesthesialisp.emit_synesthesialisp(inner_sl)
    tbl_nested = make_table(4096)
    rc1, mid, err1, dt1 = run_tool(outer_sl.replace(D, tbl_nested).encode("ascii"))
    assert rc1 == 0 and mid == inner_sl.replace(D, tbl_nested).encode("ascii"), f"SL->SL hop1 failed: {err1}"
    rc2, fin, err2, dt2 = run_tool(mid)
    assert rc2 == 0 and fin == inner_raw.replace(D, tbl_nested).encode("ascii"), f"SL->SL hop2 failed: {err2}"
    print(f"PASS synesthesialisp->synesthesialisp self-relay: {len(fin)} B byte-exact ({dt1:.3f}s + {dt2:.3f}s)")

    # 5. Table size probes up to 14.6 MiB
    sample_target = 'fn main() { println!("' + D + '"); }\n'
    wrapped = exp_synesthesialisp.emit_synesthesialisp(sample_target)
    for size in (4096, 65536, 1048576, 2000001, 14600000):
        tbl = make_table(size)
        src = wrapped.replace(D, tbl).encode("ascii")
        want = sample_target.replace(D, tbl).encode("ascii")
        rc, out, err, dt = run_tool(src)
        assert rc == 0, f"Probe {size} failed rc={rc}: {err.decode(errors='replace')}"
        assert out == want, f"Probe {size} mismatch: got {len(out)} B, want {len(want)} B"
        print(f"PASS probe table={size:>8} B | stage_in={len(src):>8} B -> out={len(out):>8} B | {dt:.3f}s | sha256={sha(out)[:16]}")

    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    peak_mib = ru.ru_maxrss / (1024 * 1024) if sys.platform == "darwin" else ru.ru_maxrss / 1024
    print(f"Peak child RSS: {peak_mib:.1f} MiB")
    print("ALL SYNESTHESIALISP VERIFICATION CHECKS PASSED")


if __name__ == "__main__":
    main()
