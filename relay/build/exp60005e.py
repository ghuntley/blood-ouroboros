import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _ch_escape(s):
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
        parts.append('OUT.(STRING.("' + _ch_escape(a) + '"))\n')
    parts.append('OUT.(STRING.("' + D + '"))\n')
    if b:
        parts.append('OUT.(STRING.("' + _ch_escape(b) + '"))\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def dyn(d, k="chimera60005"):
    return _ch_escape(d)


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
    "chimera60005": [
        "Chimera",
        "Chimera object-expansion and lambda-passing esoteric language (OBJECT, ::[PARAM] -> (\\x -> ...), ?, INTEGER, STRING, OUT) / C17 WASI",
    ]
}

wrap = {"chimera60005": emit}

tests = [
    (
        'A.(::[HELLO] -> (\\x -> STRING.("Bonjour!")))\n'
        "A.(::[INTEGER.(?)] -> (\\x -> x + INTEGER.(1)))\n"
        "OUT.(A.(HELLO))\n"
        'OUT.(STRING.(" "))\n'
        "OUT.(A.(INTEGER.(41)))\n",
        "Bonjour! 42",
    ),
    (
        "FACT.(::[INTEGER.(0)] -> (\\x -> INTEGER.(1)))\n"
        "FACT.(::[INTEGER.(?)] -> (\\n -> n * FACT.(n - INTEGER.(1))))\n"
        "OUT.(FACT.(INTEGER.(6)))\n",
        "720",
    ),
    (
        "A.(::[?] -> (\\x -> x * INTEGER.(2)))\n"
        "B.(::[?] -> (\\x -> x + INTEGER.(10)))\n"
        "C.(::[?] -> (\\x -> A + B))\n"
        "OUT.(C.(INTEGER.(5)).(INTEGER.(5)))\n",
        "25",
    ),
]

bad = [
    "OUT.(A.(B)",
    "INTEGER.(::[?] -> (\\x -> x))",
    "OUT.(INTEGER.(1) / INTEGER.(0))",
]


def register(reg):
    reg("chimera60005", "exp60005e", [], tests, "esolangs.org/wiki/Chimera")
