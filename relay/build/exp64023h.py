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
    t = Source(f'main {_q(left)} ++ "{D}" ++ {_q(right)}\n')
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
    "bruijn64023": [
        "Bruijn",
        "Marvin Borner pure De Bruijn indexed lambda calculus ([0], [[1]], mixfix ++) / CPython WASI",
    ]
}

wrap = {"bruijn64023": emit}

tests = [
    (
        "id [0]\n"
        "true [[1]]\n"
        "false [[0]]\n"
        "c2 [[1 (1 0)]]\n"
        "c3 [[1 (1 (1 0))]]\n"
        "cadd [[[[3 1 (2 1 0)]]]]\n"
        "main (true (cadd c2 c3) false)\n",
        "5",
    ),
    (
        "sqr [mul 0 0]\n"
        "cond [[[2 1 0]]]\n"
        'main "sq=" ++ (to-str (cond (lt (+3) (+7)) (sqr (+5)) (+0))) ++ "\\n"\n',
        "sq=25\n",
    ),
    (
        "k [[1]]\n"
        "s [[[2 0 (1 0)]]]\n"
        "i (s k k)\n"
        'main (i "ski=" ++ (to-str (add (+10) (+32))) ++ "\\n")\n',
        "ski=42\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "de-bruijn-idx"),
        "PREFIX\nde-bruijn-idx\nSUFFIX\n",
    ),
]

bad = {
    "bruijn64023": [
        "other (+1)\n",
        "main 0\n",
        "main (div (+5) (+0))\n",
    ]
}


def register(reg):
    reg(
        "bruijn64023",
        "python",
        ["-B", "/tools/exp64023h.py", "bruijn64023"],
        tests,
        "github.com/marvinborner/bruijn",
    )
