import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(f'1. TYPE "{_esc(a)}{D}{_esc(b)}"\n2. HALT\n')
    t.raw = raw
    t.k = "runcible60010"
    return t


def _pick_tag(s, base):
    tag = base
    while tag in s:
        tag = "_" + tag + "_"
    return tag


def js_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__JS_D__")
    return (
        f"let d='{D}';"
        f"std.out.puts({json.dumps(s.replace(D, tag))}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__PY_D__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, tag))}.replace({repr(tag)}, d), end='')\n"
    )


wrap = {"runcible60010": emit}
labels = {
    "runcible60010": [
        "RUNCIBLE",
        "Numbered IBM 650 algebraic statements, THRU, IF/GO TO, arrays and TYPE/PUNCH / QuickJS",
    ]
}

tests = [
    (
        "REM Sum squares 1..4 using THRU\n"
        "1. Y1 = 0\n"
        "2. THRU 4 VARY I1 = 1, 4\n"
        "3.   Y1 = Y1 + I1 * I1\n"
        "4.   C1 = Y1\n"
        "5. PUNCH C1\n"
        "6. HALT\n",
        "30\n",
    ),
    (
        "1. N = 5\n"
        "2. F = 1\n"
        "10. IF N .EQUALS. 0 GO TO 20\n"
        "11. F = F * N\n"
        "12. N = N - 1\n"
        "13. GO TO 10\n"
        "20. TYPE \"F=\", F\n"
        "30. STOP\n",
        "F=120",
    ),
    (
        "1. Y(1) = 7\n"
        "2. Y(2) = 6\n"
        "3. Y(3) = (Y(1) * Y(2)) + 2^3\n"
        "4. TYPE Y(3)\n"
        "5. END\n",
        "50",
    ),
]

bad = [
    "1. GO TO 999\n2. HALT\n",
    "1. X = 10 / 0\n2. HALT\n",
    "1. TYPE \"unterminated\n",
]


def register(reg):
    reg(
        "runcible60010",
        "qjs",
        ["--std", "--script", "/tools/exp60010e_runcible60010.js"],
        tests,
        "pldb.io/concepts/runcible.html",
    )
