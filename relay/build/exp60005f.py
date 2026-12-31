import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _lim_escape(s):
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
    opts = []
    if a:
        opts.append('"' + _lim_escape(a) + '"')
    opts.append('"' + D + '"')
    if b:
        opts.append('"' + _lim_escape(b) + '"')
    t = Source("TEXT ; " + " ; ".join(opts) + " $\n")
    t.raw = raw
    return t


def dyn(d, k="limdep60005"):
    return _lim_escape(d)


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
    "limdep60005": [
        "LIMDEP",
        "William Greene LIMDEP econometric scripting language (CREATE, CALC, MATRIX, SAMPLE, LIST, TEXT, PROCEDURE, EXECUTE) / C17 WASI",
    ]
}

wrap = {"limdep60005": emit}

tests = [
    (
        "SAMPLE ; 1-4 $\nCREATE ; x = 10, 20, 30, 40 $\nCREATE ; y = x * 2 + 1 $\n"
        "CALC ; list ; total = sum(y) ; avg = mean(y) $\n",
        "total = 204\navg = 51\n",
    ),
    (
        "CALC ; s = 0 ; i = 1 $\nPROCEDURE $\n  CALC ; s = s + i * i ; i = i + 1 $\nENDPROCEDURE $\n"
        "EXECUTE ; N = 4 $\nCALC ; list ; s $\n",
        "30\n",
    ),
    (
        "SAMPLE ; 1-2 $\nCREATE ; a = 3, 7 $\nLIST ; RHS = a $\n"
        "MATRIX ; List ; m = [1, 2 / 3, 4] * [2, 0 / 1, 2] $\n",
        "a: 3, 7\nm = [4, 4 / 10, 8]\n",
    ),
]

bad = [
    "CALC ; list ; 1 + 2",
    "UNKNOWNCMD ; x = 1 $",
    "CALC ; list ; 1 / 0 $",
]


def register(reg):
    reg("limdep60005", "exp60005f", [], tests, "en.wikipedia.org/wiki/LIMDEP")
