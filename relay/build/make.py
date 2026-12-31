import json, sys, subprocess, tempfile, time
from pathlib import Path
from blocks import construct
from test import R, G, run, sha


def verify():
    full = "--templates" in sys.argv
    order, initial = construct(full)
    if len(set(order)) != len(order):
        raise ValueError("duplicate language")
    data = initial
    seen = set()
    rows = []
    print(len(order), "stages", len(data), "seed bytes")
    for i, n in enumerate(order):
        if sha(data) in seen:
            raise ValueError("premature repeat")
        seen.add(sha(data))
        t = time.monotonic()
        before = data
        data = run(n, data)
        rows.append(
            dict(
                id=n,
                size=len(before),
                sha256=sha(before),
                output_sha256=sha(data),
                **G[n],
            )
        )
        print(
            i + 1,
            n,
            len(before),
            "->",
            len(data),
            round(time.monotonic() - t, 3),
            flush=True,
        )
    if data != initial:
        raise ValueError("bad closure")
    print("PASS", sha(data))
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "input.blood"
        p.write_bytes(initial)
        stock = subprocess.run(
            ["blood", "run", str(p)],
            cwd=td,
            input=b"",
            check=True,
            capture_output=True,
            timeout=90,
        ).stdout
        if sha(stock) != rows[0]["output_sha256"]:
            raise ValueError("stock mismatch")
        print("PASS stock", sha(stock))
    (R / ("seed.blood" if full else "core.blood")).write_bytes(data)
    (R / ("manifest.json" if full else "core.json")).write_text(
        json.dumps(rows, indent=2) + "\n"
    )


if __name__ == "__main__":
    verify()
