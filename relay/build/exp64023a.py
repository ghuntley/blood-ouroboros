import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ["'"]
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "'":
            out.append("\\'")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append("'")
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(f"{_q(left)} , '{D}' , {_q(right)};\n")
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP640_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP640_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "aplus64023": [
        "A+",
        "Morgan Stanley APL-derived array language (iota, rho, +/, f{x;y}:, vectors) / CPython WASI",
    ]
}

wrap = {"aplus64023": emit}

tests = [
    (
        "v <- 1 + iota 5;\n"
        "'sum=' , ($ +/ v) , '\\n';\n",
        "sum=15\n",
    ),
    (
        "hypot2{a; b}: (a * a) + (b * b);\n"
        "('h=' , ($ hypot2{3; 4}) , ';prod=' , ($ */ 2 3 4) , '\\n');\n",
        "h=25;prod=24\n",
    ),
    (
        "xs <- 10 + 5 * iota 4;\n"
        "evens <- (0 = xs mod 2) # xs;\n"
        "'evens=' , ($ evens) , '\\n';\n",
        "evens=10 20\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "vec=1,2,3"),
        "PREFIX\nvec=1,2,3\nSUFFIX\n",
    ),
]

bad = {
    "aplus64023": [
        "1 % 0;\n",
        "x <- 1 2 + 3 4 5;\n",
        "missing_var + 1;\n",
    ]
}


def register(reg):
    reg(
        "aplus64023",
        "python",
        ["-B", "/tools/exp64023a.py", "aplus64023"],
        tests,
        "en.wikipedia.org/wiki/A+_(programming_language)",
    )
