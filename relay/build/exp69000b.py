import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "salgol69000": [
        "S-Algol",
        "Morrison & Davie 1979 St Andrews Algol: orthogonal types, structure records, vectors, procedures, write / QuickJS",
    ]
}


def _esc_salgol(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            out.append("''")
        elif ch == '"':
            out.append('\'"')
        elif ch == "\n":
            out.append("'n")
        elif ch == "\r":
            out.append("'r")
        elif ch == "\t":
            out.append("'t")
        elif o < 32 or o >= 127:
            out.append(f"'x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'write "{_esc_salgol(left)}{D}{_esc_salgol(right)}"\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="salgol69000"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"salgol69000": emit}

tests = [
    (
        "! S-Algol struct and vector\nstructure point(int x, y)\nlet p := point(3, 4)\nlet v := vector 1::4 of 0\nfor i = 1 to 4 do v(i) := i * p(x)\nwrite v(4), \",\", p(y), \"'n\"\n",
        "12,4\n",
    ),
    (
        "procedure fact(int n -> int) ;\n  if n <= 1 then 1 else n * fact(n - 1)\nwrite fact(6)\n",
        "720",
    ),
    (
        "let s := 0\nlet k := 1\nrepeat begin s := s + k; k := k + 1 end while k <= 5\nwrite s\n",
        "15",
    ),
]

bad = {
    "salgol69000": [
        "let v := vector 1::2 of 0\nwrite v(5)\n",
        "write missingVar\n",
        "begin let x := 1\n",
    ]
}


def register(reg):
    reg(
        "salgol69000",
        "qjs",
        ["--std", "--script", "/tools/exp69000b_salgol69000.js"],
        tests,
        "en.wikipedia.org/wiki/S-algol",
    )
