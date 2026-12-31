import json

D = "__INSERT_TABLE__"
KEY = "comit60011"
REF = "en.wikipedia.org/wiki/COMIT"

labels = {
    KEY: ["COMIT", "Workspace constituent pattern-matching and rule routing / C WASI"]
}


class Source(str):
    pass


def _escape_comit(s: str) -> str:
    out = []
    for ch in s:
        if ch == "\n":
            out.append("*N")
        elif ch == "\t":
            out.append("*T")
        elif ch == "\r":
            out.append("*R")
        elif ch == " ":
            out.append("*S")
        elif ch in "*+-=/":
            out.append("*" + ch)
        else:
            out.append(ch)
    res = "".join(out)
    if res.isdigit() and res:
        res = "*" + res
    return res


def emit(raw: str) -> Source:
    if not raw.isascii():
        raise ValueError("raw must be ASCII")
    if raw.count(D) != 1:
        raise ValueError("raw must contain __INSERT_TABLE__ exactly once")
    left, right = raw.split(D)
    parts = [p for p in (_escape_comit(left), D, _escape_comit(right)) if p]
    prog = "* * = " + "+".join(parts) + " // *WS\n* END\n"
    src = Source(prog)
    src.raw = raw
    return src


def dyn(d: str, k: str = KEY) -> str:
    return d


def _find_mark(s: str) -> str:
    for i in range(1000):
        m = f"@@M{i}@@"
        if m not in s:
            return m
    raise RuntimeError("no marker found")


def py_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"print(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".replace({json.dumps(mark)}, {json.dumps(D)}), end='')\n"
    )


def js_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"std.out.puts(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".split({json.dumps(mark)}).join({json.dumps(D)}));\n"
    )


wrap = {KEY: emit}

tests = [
    (
        "* * = THE+-+QUICK+-+FOX\n"
        "* THE+$+FOX = 3+2+1 // *WS\n"
        "* END\n",
        "FOX QUICK THE",
    ),
    (
        "* * = A+B+X+A+B+Y\n"
        "LOOP A+B = C // *\n"
        "* * = * // *WS\n"
        "* END\n",
        "CXCY",
    ),
    (
        "* * = RUNS/.V // *S1\n"
        "* * = CAT/.N+-\n"
        "* CAT/.N = DOG/.N // F(OUT)\n"
        "OUT * = * // *Q1 *WS\n"
        "* END\n",
        "DOG RUNS",
    ),
    (
        emit("COMIT\n__INSERT_TABLE__\nDONE\n").replace(D, "a1b2c3X"),
        "COMIT\na1b2c3X\nDONE\n",
    ),
]

bad = {
    KEY: [
        "* HELLO",
        "* A = B // S(NOPE)",
        "* A = 5",
        "* * = A+*",
    ]
}


def register(reg):
    reg(KEY, "exp60011a", [], tests, REF)
