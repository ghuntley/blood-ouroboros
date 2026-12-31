import json
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code: str, raw: str) -> Source:
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "must be pure ASCII"
    return t


def _balanced_brackets(s: str) -> bool:
    depth = 0
    for ch in s:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def _emit_lit_parts(s: str) -> list[str]:
    out = []
    for seg in re.findall(r"[^\[\]]+|[\[\]]", s):
        if seg == "[":
            out.append("91aP")
        elif seg == "]":
            out.append("93aP")
        else:
            out.append("[" + seg + "]P")
    return out


def emit_tedcal(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.extend(_emit_lit_parts(left))
    parts.append("[" + D + "]P")
    if right:
        parts.extend(_emit_lit_parts(right))
    return _make_source("".join(parts), raw)


def dyn(d: str, k: str = "") -> str:
    if _balanced_brackets(d):
        return d
    out = []
    for seg in re.findall(r"[^\[\]]+|[\[\]]", d):
        if seg == "[":
            out.append("]P91aP[")
        elif seg == "]":
            out.append("]P93aP[")
        else:
            out.append(seg)
    return "".join(out)


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


SPECS = {
    "tedcal80058": (
        "TEdcAL",
        "INTERCAL + GNU dc hybrid (arbitrary-precision $/ '/,/&/V/?, !/G/g/Y/y abstain, U swap, labels, Roman I/O) / QuickJS WASI",
        "https://esolangs.org/wiki/TEdcAL",
        emit_tedcal,
        [
            (
                "0 _1$ 3 * R\n"
                "42 23 $ R\n"
                "53 27 ' R\n"
                "11 27 , R\n"
                "7 & R 5 V R 7 ? R\n",
                "-1\n2461\n9\n19\n3\n7\n4\n",
            ),
            (
                "0 o 1994 R 10 o\n"
                "[Hi!] H d R H P 10 a P\n"
                "5 sa (a 99 sa 77 Sa )a la R La R 88 sa la R )a\n"
                "[[ok]P] sa 3 5 !<a 10 a P\n"
                "42 3 :b 3 ;b R\n",
                "MCMXCIV\n4745505\nHi!\n5\n5\n5\nok\n42\n",
            ),
            (
                "U+- 10 3 + R U+- 10 3 + R\n"
                "1 G 5 3 \"1\" + R R 1 g 5 3 \"2\" + R\n"
                "[16 i 10 x [skip]P \"10\" [hit!]P A i 2 Q] x 10 a P\n"
                "[Y+ 4 5 + R y+ 4 5 + R] x\n",
                "7\n13\n3\n5\n8\nhit!\n5\n9\n",
            ),
            (
                "4 k 1 3 / R 0 k\n"
                "17 5 ~ R R\n"
                "2 10 1000 | R\n"
                "[[step,]P 1 + d 4 >a] sa 1 la x 10 a P\n",
                ".3333\n2\n3\n24\nstep,step,step,\n",
            ),
        ],
        [
            "[unterminated",
            "999 x",
            "1 0 / R",
            "+",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp80058a_{k}.js"], tests, ref)
