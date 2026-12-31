"""Compare optimizations with upstream QuickJS bundles and check real wrappers."""
import argparse
import hashlib
import subprocess
import time

from blocks import D, order, wrap
from test import R, command

cases = {
    "jist": [
        "mark(6*7);",
        "let x = 2; mark(x+3);",
        "/* block */ mark(1); // line\nmark(2);",
        r'mark("A\tB\nC\\\"d");',
        'mark("日本語 🐍");',
        'mark("");',
        'mark("a"); mark("b");',
        "mark((3+2)*4);",
    ],
    "owlet": [
        "(print (* 6 7))",
        '(print (+ "ab" "cd"))',
        '(print "&#65;&#66;")',
        '(print "hello\nworld")',
        '(print "nonascii Å")',
        '(print "")',
        '(print (+ (+ "a" "b") "c"))',
        "(print (+ 1 2))",
    ],
}
bad = {"jist": ["mark(;", 'mark("unfinished', "/*"], "owlet": ["(print (", '(print "unfinished', "(print (+ 1 2)"]}


def run(name, source, baseline):
    cmd = command(name)
    if baseline:
        group = "jsportse" if name == "jist" else "jsportsf"
        root = R / "build" / group
        cmd[cmd.index("--volume") + 1] = str(root) + ":/tools"
        cmd[-1] = "/tools/" + name + ".baseline.js"
        if not (root / (name + ".baseline.js")).is_file():
            raise FileNotFoundError("First build with KEEP_JS_BASELINE=1")
    return subprocess.run(cmd, input=source.encode(), capture_output=True, timeout=240)


def check(name, baseline):
    for valid, sources in [(True, cases[name]), (False, bad[name])]:
        for source in sources:
            p = run(name, source, False)
            if (valid and p.returncode) or (not valid and (not p.returncode or p.stdout or not p.stderr)):
                raise ValueError((name, source, p.returncode, p.stdout[:80], p.stderr[:80]))
            if baseline:
                old = run(name, source, True)
                if (p.returncode, p.stdout) != (old.returncode, old.stdout):
                    raise ValueError((name, source, 'differs from upstream'))
    print("PASS",name,len(cases[name]),"valid and",len(bad[name]),"malformed",flush=True)


def benchmark(name, baseline, size):
    sequence = next(group.split() for _, group in order(True) if name in group.split())
    target = (R / "build" / "anchors" / (sequence[-1] + ".in")).read_text()
    for guest in reversed(sequence[sequence.index(name)+1:-1]):
        target = wrap[guest](target)
    seed = (R / "seed.blood").read_text().split('r#"')[1].split('"#')[0]
    table = (seed * (size // len(seed) + 1))[:size]
    source = wrap[name](target).replace(D, table)
    expected = target.replace(D, table).encode()
    for old in ([True, False] if baseline else [False]):
        start = time.monotonic()
        p = run(name, source, old)
        elapsed = time.monotonic() - start
        if p.returncode or p.stdout != expected:
            raise ValueError((name, old, p.returncode, p.stderr[:120]))
        print("PASS",name,"baseline" if old else "optimized",len(source.encode()),"source bytes",round(elapsed,3),"seconds",hashlib.sha256(p.stdout).hexdigest(),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--size", type=int, default=1048576)
    args = parser.parse_args()
    for name in cases:
        check(name, args.baseline)
        benchmark(name, args.baseline, args.size)
