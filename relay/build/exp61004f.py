import json

D = "__INSERT_TABLE__"
KEY = "hilbert61004"
NAME = "hilbert"
REF = "pldb.io/concepts/hilbert.html"


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\": out.append("\\\\")
        elif ch == '"': out.append('\\"')
        elif ch == "\n": out.append("\\n")
        elif ch == "\r": out.append("\\r")
        elif ch == "\t": out.append("\\t")
        elif o < 32 or o >= 127: out.append(f"\\x{o:02x}")
        else: out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    return [s[i : i + size] for i in range(0, len(s), size)] if s else []


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    for ch in _chunk(left):
        lines.append('print("' + _esc_dq(ch) + '")')
    lines.append('print("' + D + '")')
    for ch in _chunk(right):
        lines.append('print("' + _esc_dq(ch) + '")')
    res = Source("\n".join(lines) + "\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@HILB_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@HILB_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "Math & logic language (propositional entailment, d/dx, integrals, summation, matrices, functions) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "P -> Q\n"
        "Q -> R\n"
        "(P -> R)?\n"
        "(R -> P)?\n"
        "~R\n"
        "(~P)?\n",
        "TRUE\nUNDEFINED\nTRUE\n",
    ),
    (
        "d/dx(cos(x))\n"
        "d/dx(x^3 + 2*x)\n",
        "(-sin(x))\n((3 * (x ^ 2)) + 2)\n",
    ),
    (
        "(1 2 3; 4 5 6) * (1 2 3)\n"
        "sum[k=1,10] k\n",
        "(14 32)\n55\n",
    ),
    (
        "f(x, y) = x^2 + y\n"
        "f(3, 5)\n"
        "S(sin(x) dx)[0..pi]\n",
        "14\n2\n",
    ),
]

bad = [
    "(1 2; 3)\n",
    "missing_fn(1)\n",
    "1 / 0\n",
    "d/dx(\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004f.py", KEY], tests, REF)
