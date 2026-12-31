import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _logo_escape(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "|":
            out.append("\\|")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append("TYPE |" + _logo_escape(a) + "|\n")
    parts.append("TYPE |" + D + "|\n")
    if b:
        parts.append("TYPE |" + _logo_escape(b) + "|\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def dyn(d, k="objlogo60005"):
    return _logo_escape(d)


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "objlogo60005": [
        "ObjectLOGO",
        "Coral Software / Drescher ObjectLOGO (KINDOF, TALKTO, TELL, ASK, HAVE, HOWTO, USUAL, TO, REPEAT, PRINT/TYPE) / C17 WASI",
    ]
}

wrap = {"objlogo60005": emit}

tests = [
    (
        'MAKE "TALKER []\n'
        'TALKTO :TALKER [HAVE "NAME "GERTRUDE HOWTO SAY :MSG TYPE :NAME TYPE "| SAYS | PRINT :MSG END]\n'
        'MAKE "SHOUTER KINDOF :TALKER\n'
        'TALKTO :SHOUTER [HAVE "NAME "FRED HOWTO SAY :MSG TYPE "|HEY! | USUAL.SAY :MSG END]\n'
        'TELL :SHOUTER [SAY "HELLO]\n',
        "HEY! FRED SAYS HELLO\n",
    ),
    (
        "TO FACT :N\n  IFELSE :N <= 1 [OUTPUT 1] [OUTPUT :N * FACT :N - 1]\nEND\nPRINT FACT 6\n",
        "720\n",
    ),
    (
        'MAKE "ACC 0\nMAKE "I 1\nREPEAT 5 [MAKE "ACC :ACC + :I MAKE "I :I + 1]\nTYPE :ACC\n',
        "15",
    ),
]

bad = [
    "TO BROKEN\nPRINT 1",
    "TELL :MISSING [PRINT 1]",
    "PRINT 1 / 0",
]


def register(reg):
    reg("objlogo60005", "exp60005b", [], tests, "en.wikipedia.org/wiki/ObjectLOGO")
