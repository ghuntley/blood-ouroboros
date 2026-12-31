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
    t = Source(
        "p a\n"
        "a:0 (-1)\n"
        "p p\n"
        "p t\n"
        "E t (-1)\n"
        "Z Z0 0\n"
        ". p:H-1 Z:-1 Z0:0 t:0\n"
        f'. H: "{_esc(a)}{D}{_esc(b)}" E:E-1\n'
    )
    t.raw = raw
    t.k = "p1eq76006"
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


wrap = {"p1eq76006": emit}
labels = {
    "p1eq76006": [
        "P1eq",
        "Self-modifying OISC (B = A + 1, branch if unchanged) with sqasm labels & string data / QuickJS",
    ]
}

tests = [
    (
        "# output *p;\n"
        "p a\n"
        "a:0 (-1)\n"
        "p p\n"
        "p t\n"
        "E t (-1)\n"
        "Z Z0 0\n"
        ". p:H-1 Z:-1 Z0:0 t:0\n"
        '. H: "Hello, World!\\n" E:E-1\n',
        "Hello, World!\n",
    ),
    (
        "t1 t1\n"
        "y y\n"
        "t1 t2\n"
        "x t2 end\n"
        "Z Z0 0\n"
        "end: y (-1)\n"
        "Z Z0 (-1)\n"
        ". Z:-1 Z0:0 t1:0 t2:0 x:30 y:20\n",
        "2",
    ),
    (
        "c (-1)\n"
        "c c\n"
        "c chk\n"
        "lim chk done\n"
        "Z Z0 0\n"
        "done: Z Z0 (-1)\n"
        ". c:65 lim:69 chk:0 Z:-1 Z0:0\n",
        "ABCD",
    ),
]

bad = [
    "unknown_label 0 (-1)",
    "0 999 (-1)",
    "1 2 3 4",
]


def register(reg):
    reg(
        "p1eq76006",
        "qjs",
        ["--std", "--script", "/tools/exp76006a_p1eq76006.js"],
        tests,
        "esolangs.org/wiki/P1eq",
    )
