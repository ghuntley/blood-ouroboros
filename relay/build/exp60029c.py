import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "corc60029": [
        "CORC",
        "Cornell Computing Language: LET assignment, BEGIN/END blocks, REPEAT N TIMES, IF/GO TO, PRINT / C17 WASI",
    ]
}


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'PRINT "{_esc(left)}{D}{_esc(right)}"\nSTOP\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="corc60029"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"corc60029": emit}

tests = [
    (
        "NOTE CORC Block Repeat\nLET X = 0\nLET S = 0\nLOOP1 BEGIN\n  LET X = X + 1\n  LET S = S + X * X\nLOOP1 END\nREPEAT LOOP1 4 TIMES\nPRINTLN S\nSTOP\n",
        "30\n",
    ),
    (
        'LET A = 1\nLET B = 1\nFIB BEGIN\n  LET C = A + B\n  LET A = B\n  LET B = C\nFIB END\nREPEAT FIB UNTIL B > 20\nPRINT A, ",", B\nSTOP\n',
        "13,21",
    ),
    (
        "LET N = 6\nIF N > 5 THEN LET R = 2 ** 5 + 10\nPRINT R\nSTOP\n",
        "42",
    ),
    (
        'LET I = 0\nL1: LET I = I + 1\nIF I < 3 GO TO L1\nPRINT I\nSTOP\n',
        "3",
    ),
]

bad = {
    "corc60029": [
        "REPEAT MISSING 3 TIMES\n",
        "LET X = UNKNOWN + 1\n",
        "BLK BEGIN\nLET X = 1\n",
        "BOGUSCMD 1\n",
    ]
}


def register(reg):
    reg(
        "corc60029",
        "exp60029c",
        [],
        tests,
        "en.wikipedia.org/wiki/CORC",
    )
