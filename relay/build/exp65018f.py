import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s):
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


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    code = (
        "def main =\n"
        "  do IO {\n"
        f'    IO.print("{_esc_c(before)}")\n'
        f'    IO.print("{D}")\n'
        f'    IO.print("{_esc_c(after)}")\n'
        "  }\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k=None):
    return d


def py_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "print(" + json.dumps(body) + ".replace(" + json.dumps(tok) + ', "' + D + '"), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "std.out.puts(" + json.dumps(body) + ".split(" + json.dumps(tok) + ').join("' + D + '"));\n'


labels = {
    "formality65018": [
        "formality",
        "Moonad Formality affine bindings, ADT case matching and do IO / CPython WASI",
    ]
}
wrap = {"formality65018": emit}
bad = {"formality65018": "def main = case B0 | B1 => 1\n"}

tests = [
    (
        "def to_num(n) =\n"
        "  case n\n"
        "  | Zero => 0\n"
        "  | Succ(m) => 1 + to_num(m)\n"
        "def main = to_num(Succ(Succ(Succ(Zero))))\n",
        "3",
    ),
    (
        "def flip(b) =\n"
        "  case b\n"
        '  | B0 => "1"\n'
        '  | B1 => "0"\n'
        "def main =\n"
        "  do IO {\n"
        "    let x = flip(B0)\n"
        "    IO.print(x + flip(B1))\n"
        "  }\n",
        "10",
    ),
    (
        "def add(x, y) = x + y\n"
        "def main =\n"
        "  dup f = (k) add(k, 21);\n"
        "  f(21)\n",
        "42",
    ),
]


def register(reg):
    reg(
        "formality65018",
        "python",
        ["-B", "/tools/exp65018f.py", "formality65018"],
        tests,
        "github.com/moonad/formality-base",
    )
