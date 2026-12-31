import esos
"""Optional macOS developer comparison. Only for reviewed seeds from this package."""

from test import run, R, sha
from pathlib import Path
import json, subprocess, sys, tempfile


from native import native
from portable import python_ports

data = (R / "seed.blood").read_bytes()
rows = json.loads((R / "manifest.json").read_text())
passed = 0
for row in rows:
    n = row["id"]
    assert sha(data) == row["sha256"]
    if n in python_ports(rows) or n in ("c", "cpp", "ruby", "sh", "awk", "js", "dc", "tcl", "python","01_","bc","go","sed","ed","m4","rust","java","shen","blc","whitespace","subleq"):
        try:
            output = native(n, data)
            passed += int(sha(output) == row["output_sha256"])
            print(
                "PASS" if sha(output) == row["output_sha256"] else "MISMATCH",
                n,
                len(output),
                sha(output),
                flush=True,
            )
        except Exception as e:
            print("ERROR", n, getattr(e, "stderr", b"")[:140], flush=True)
    data = run(n, data)
assert data == (R / "seed.blood").read_bytes()
print("PASS Wasmer closure")

if passed != 21 + len(python_ports(rows)):
    raise SystemExit("Reference checks failed")
