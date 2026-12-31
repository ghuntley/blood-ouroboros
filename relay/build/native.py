import esos
"""Optional macOS developer comparison. Only for reviewed seeds from this package."""

from test import run, R, sha
from pathlib import Path
import json, subprocess, sys, tempfile


def native(n, program):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "prog"
        p.write_bytes(program)
        from test import G
        if "/tools/esohost/main.py" in G[n]["args"]:
            return subprocess.run(["python3.14","-B",str(R/"tools/esohost/main.py"),n],cwd=td,input=program,capture_output=True,check=True,timeout=90).stdout
        if n in ("blc","whitespace","subleq"):
            return subprocess.run(["/usr/bin/ruby","--disable-gems",str(R/"tools"/(n+".rb"))],cwd=td,input=program,capture_output=True,check=True,timeout=90).stdout
        if n=="shen":
            return subprocess.run(["node",str(R/"build/jsports/shen-reference.cjs")],cwd=td,input=program,capture_output=True,check=True,timeout=60).stdout
        if n=="java":
            from checkjava import native_java
            return native_java(program)
        if n=="rust":
            from checkrust import native_rust
            return native_rust(program)
        if n in ("sed","ed","m4"):
            cmd={"sed":["/usr/bin/sed","-f",str(p)],"ed":["/bin/ed","-s"],"m4":["/usr/bin/m4",str(p)]}[n]
            return subprocess.run(cmd,cwd=td,input=program if n=="ed" else b"\n",capture_output=True,check=True,timeout=30).stdout
        if n == "go":
            p=p.rename(Path(td)/"main.go")
            subprocess.run(["go","build","-o","out",str(p)],cwd=td,check=True,capture_output=True,timeout=90)
            # Go's built-in print writes to standard error under gc.
            # Runtime print can short-write to a pipe on macOS. Use a regular file.
            with tempfile.TemporaryFile() as err:
                r=subprocess.run([td+"/out"],cwd=td,input=b"",check=True,stdout=subprocess.PIPE,stderr=err,timeout=60)
                if r.stdout:raise ValueError("unexpected stdout")
                err.seek(0)
                return err.read()
        if n in ["c", "cpp"]:
            subprocess.run(
                [
                    "clang++" if n == "cpp" else "clang",
                    "-std=c++17" if n == "cpp" else "-std=c11",
                    "-x",
                    "c++" if n == "cpp" else "c",
                    str(p),
                    "-o",
                    td + "/exe",
                ],
                cwd=td,
                check=True,
            )
            argv = [td + "/exe"]
        else:
            argv = {
                "01_": [sys.executable,"-B",str(R/"build/bits/reference/pi01_.py"),str(p),"-","main"],
                "bc": ["/usr/bin/bc","-q",str(p)],
                "tcl": ["/usr/bin/tclsh", str(p)],
                "ruby": ["/usr/bin/ruby", "--disable-gems", str(p)],
                "python": [sys.executable, str(p)],
                "sh": ["/bin/sh", str(p)],
                "dc": ["/usr/bin/dc", str(p)],
                "awk": ["/usr/bin/awk", "-f", str(p)],
                "js": [
                    "node",
                    "-e",
                    "globalThis.std={out:{puts:x=>process.stdout.write(x)}};require(process.argv[1])",
                    str(p),
                ],
            }[n]
        return subprocess.run(
            argv, cwd=td, input=b"", check=True, capture_output=True, timeout=60
        ).stdout


