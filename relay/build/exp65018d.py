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
        f'print("{_esc_c(before)}");\n'
        f'print("{D}");\n'
        f'print("{_esc_c(after)}");\n'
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
    "zenscript65018": [
        "zenscript",
        "CraftTweaker ZenScript val/var, range loops and functions / CPython WASI",
    ]
}
wrap = {"zenscript65018": emit}
bad = {"zenscript65018": "val k = 1;\nk = 2;\n"}

tests = [
    (
        "var acc = 0;\n"
        "for i in 1 to 10 {\n"
        "    if i % 2 == 0 {\n"
        "        acc += i;\n"
        "    }\n"
        "}\n"
        "println(acc);\n",
        "20\n",
    ),
    (
        "function mulAdd(a as int, b as int) as int {\n"
        "    return a * b + 2;\n"
        "}\n"
        "val res = mulAdd(5, 8);\n"
        "print(res);\n",
        "42",
    ),
    (
        'val items = ["z", "e", "n"];\n'
        'var out = "";\n'
        "for ch in items {\n"
        "    out = out + ch;\n"
        "}\n"
        "print(out + items.length);\n",
        "zen3",
    ),
]


def register(reg):
    reg(
        "zenscript65018",
        "python",
        ["-B", "/tools/exp65018d.py", "zenscript65018"],
        tests,
        "github.com/CraftTweaker/ZenScript",
    )
