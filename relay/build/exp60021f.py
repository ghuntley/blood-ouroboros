import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ['"']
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
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(f'write({_q(left)}, "{D}", {_q(right)});\n')
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP600_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP600_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "eden60021": [
        "Eden",
        "Warwick Empirical Modelling definitive dependencies (is), actions (proc) and func / CPython WASI",
    ]
}

wrap = {"eden60021": emit}

tests = [
    (
        "a = 2;\n"
        "b = 5;\n"
        "c is a * b + 32;\n"
        "a = 4;\n"
        "writeln(c);\n",
        "52\n",
    ),
    (
        "func max2 { para x, y; auto r; if (x > y) r = x; else r = y; return r; }\n"
        "x = 10;\n"
        "y = 20;\n"
        "h is max2(x, y);\n"
        "proc watch : h { writeln(\"H=\", h); }\n"
        "y = 25;\n"
        "x = 42;\n",
        "H=25\nH=42\n",
    ),
    (
        "L = [10, 20, 30];\n"
        "M = L // [40];\n"
        "write(#M, \":\", M[4]);\n",
        "4:40",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "eden60021": [
        "x is x + 1;\n",
        "L = [1, 2]; write(L[0]);\n",
        "write(\"unclosed);\n",
    ]
}

ref = "warwick.ac.uk/fac/sci/dcs/research/em/welcome/"


def register(reg):
    reg("eden60021", "python", ["-B", "/tools/exp60021f.py", "eden60021"], tests, ref)
