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
    ea = _esc(a).replace("%", "%%")
    eb = _esc(b).replace("%", "%%")
    t = Source(f'init {{\n  printf("{ea}{D}{eb}");\n}}\n')
    t.raw = raw
    t.k = "vpromela63018"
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


wrap = {"vpromela63018": emit}
labels = {
    "vpromela63018": [
        "V-Promela",
        "Visual/object-oriented Promela capsules, proctypes, channels, do/if guards and assertions / CPython WASI",
    ]
}

tests = [
    (
        "mtype = { PING, PONG };\n"
        "chan c1 = [1] of { mtype, int };\n"
        "chan c2 = [1] of { mtype, int };\n"
        "capsule Sender(chan outc, chan inc) {\n"
        "  int v;\n"
        "  mtype tag;\n"
        "  outc!PING, 21;\n"
        "  inc?tag, v;\n"
        "  assert(tag == PONG && v == 42);\n"
        "  printf(\"OK:%d\\n\", v);\n"
        "}\n"
        "capsule Echo(chan inc, chan outc) {\n"
        "  int x;\n"
        "  mtype t;\n"
        "  inc?t, x;\n"
        "  outc!PONG, x * 2;\n"
        "}\n"
        "init {\n"
        "  run Sender(c1, c2);\n"
        "  run Echo(c1, c2);\n"
        "}\n",
        "OK:42\n",
    ),
    (
        "active proctype Counter() {\n"
        "  int i = 1;\n"
        "  int s = 0;\n"
        "  do\n"
        "  :: i <= 4 -> s = s + i; i = i + 1;\n"
        "  :: else -> break;\n"
        "  od;\n"
        "  printf(\"%d\", s);\n"
        "}\n",
        "10",
    ),
    (
        "init {\n"
        "  int x = 7;\n"
        "  if\n"
        "  :: x > 5 -> printf(\"GT\");\n"
        "  :: else -> printf(\"LE\");\n"
        "  fi;\n"
        "}\n",
        "GT",
    ),
]

bad = [
    "init { assert(1 == 2); }",
    "chan c = [1] of { int }; init { int x; c?x; }",
    "init { printf(\"unclosed); }",
]


def register(reg):
    reg(
        "vpromela63018",
        "python",
        ["-B", "/tools/exp63018f.py", "vpromela63018"],
        tests,
        "pldb.io/concepts/v-promela.html",
    )
