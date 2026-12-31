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
    t = Source(f'begin\n  write("{_esc(a)}{D}{_esc(b)}");\nend\n')
    t.raw = raw
    t.k = "silage63018"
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


wrap = {"silage63018": emit}
labels = {
    "silage63018": [
        "Silage",
        "DSP applicative stream-dataflow language with @ delays, single-assignment and loops / QuickJS",
    ]
}

tests = [
    (
        "! 4-cycle IIR accumulator y = x + y@1\n"
        "cycles 4;\n"
        "in x = [1, 2, 3, 4];\n"
        "func main() = begin\n"
        "  y@1 = 0;\n"
        "  y = x + y@1;\n"
        "  write(y, \",\");\n"
        "end\n",
        "1,3,6,10,",
    ),
    (
        "! Out-of-order single-assignment equations + conditional if..fi\n"
        "cycles 1;\n"
        "begin\n"
        "  z = if b > 5 then a + b else a - b fi;\n"
        "  b = 7;\n"
        "  a = 35;\n"
        "  write(z);\n"
        "end\n",
        "42",
    ),
    (
        "! FIR-style unrolled stream sum using (i = 0 .. 2) ::\n"
        "cycles 1;\n"
        "begin\n"
        "  (i = 0 .. 2) :: begin\n"
        "    t[i] = (i + 1) * 10;\n"
        "  end\n"
        "  sum = t[0] + t[1] + t[2];\n"
        "  write(sum);\n"
        "end\n",
        "60",
    ),
]

bad = [
    "cycles 1;\nbegin\n  x = 1;\n  x = 2;\nend\n",
    "cycles 1;\nbegin\n  a = b + 1;\n  b = a + 1;\nend\n",
    "cycles 1;\nbegin\n  x = 1 / 0;\nend\n",
]


def register(reg):
    reg(
        "silage63018",
        "qjs",
        ["--std", "--script", "/tools/exp63018b_silage63018.js"],
        tests,
        "ieeexplore.ieee.org/document/115583",
    )
