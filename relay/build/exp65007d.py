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
    t = Source(f'write("{_esc(a)}{D}{_esc(b)}")\n')
    t.raw = raw
    t.k = "kerf65007"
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


wrap = {"kerf65007": emit}
labels = {
    "kerf65007": [
        "kerf",
        "Vectorized columnar time-series & SQL language with til/SELECT/def / QuickJS",
    ]
}

tests = [
    (
        "v: (til 5) * 2 + 1;\n"
        "write(sum(v))\n",
        "25",
    ),
    (
        "t: {{kind: [\"a\", \"b\", \"a\", \"a\"], val: [10, 20, 30, 40]}};\n"
        "s: SELECT sum(val) FROM t WHERE kind = \"a\" and val >= 20;\n"
        "write(s)\n",
        "70",
    ),
    (
        "def sq(n) {\n"
        "  if (n <= 1) { return n }\n"
        "  return n * n\n"
        "}\n"
        "write(sq(6))\n",
        "36",
    ),
]

bad = [
    "t: {{a: [1, 2], b: [3]}};",
    "SELECT sum(val) t WHERE val > 0",
    "write(unknown_var)",
]


def register(reg):
    reg(
        "kerf65007",
        "qjs",
        ["--std", "--script", "/tools/exp65007d_kerf65007.js"],
        tests,
        "github.com/kevinlawler/kerf",
    )
