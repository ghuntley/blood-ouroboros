import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "cleo69000": [
        "Clear Language for Expressing Orders",
        "Leo Computers 1963 CLEO: MOVE/ADD/SUBTRACT/MULTIPLY/DIVIDE, REPEAT N TIMES, IF/GO TO, PRINT / Python WASI",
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


def dyn(d, k="cleo69000"):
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


wrap = {"cleo69000": emit}

tests = [
    (
        "COMMENT CLEO 1963 business arithmetic\nBEGIN\nMOVE 10 TO ACC\nADD 32 TO ACC\nPRINT ACC\nSTOP\n",
        "42",
    ),
    (
        "LET N = 1\nLET S = 0\nREPEAT 5 TIMES\n  ADD N TO S\n  ADD 1 TO N\nEND REPEAT\nPRINTLN S\nSTOP\n",
        "15\n",
    ),
    (
        'LET X = 3\nMULTIPLY X BY 14\nSUBTRACT 2 FROM X\nIF X > 35 THEN GO TO DONE\nPRINT "bad"\nSTOP\nDONE: PRINT X\nSTOP\n',
        "40",
    ),
]

bad = {
    "cleo69000": [
        "ADD 1 TO UNDEFINED\nSTOP\n",
        "REPEAT 3 TIMES\nLET X = 1\n",
        "BOGUS_OP 1\n",
    ]
}


def register(reg):
    reg(
        "cleo69000",
        "python",
        ["-B", "/tools/exp69000d.py", "cleo69000"],
        tests,
        "pldb.io/concepts/cleo.html",
    )
