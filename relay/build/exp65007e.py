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
    t = Source(f'! (\\s. s) "{_esc(a)}{D}{_esc(b)}"\n')
    t.raw = raw
    t.k = "plam65007"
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


wrap = {"plam65007": emit}
labels = {
    "plam65007": [
        "plam",
        "Pure untyped lambda calculus interpreter with capture-avoiding reduction / Python",
    ]
}

tests = [
    (
        "Two = \\f x. f (f x)\n"
        "Three = \\f x. f (f (f x))\n"
        "Mult = \\m n f. m (n f)\n"
        "? Mult Two Three\n",
        "\\f x. f (f (f (f (f (f x)))))",
    ),
    (
        "True = \\t f. t\n"
        "False = \\t f. f\n"
        "Not = \\b t f. b f t\n"
        "? Not True\n",
        "\\t f. f",
    ),
    (
        "S = \\x y z. x z (y z)\n"
        "K = \\x y. x\n"
        "? :cbv S K K ok\n",
        "ok",
    ),
]

bad = [
    "\\x. (",
    "? (\\x. x x) (\\x. x x)",
    "? UndefinedMacro",
]


def register(reg):
    reg(
        "plam65007",
        "python",
        ["-B", "/tools/exp65007e.py", "plam65007"],
        tests,
        "github.com/sandrolovnicki/pLam",
    )
