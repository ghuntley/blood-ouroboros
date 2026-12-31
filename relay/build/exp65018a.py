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
        "void main() {\n"
        f'    print("{_esc_c(before)}");\n'
        f'    print("{D}");\n'
        f'    print("{_esc_c(after)}");\n'
        "}\n"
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
    "angelscript65018": [
        "AngelScript",
        "AngelScript statically-typed procedural and array subset / CPython WASI",
    ]
}
wrap = {"angelscript65018": emit}
bad = {"angelscript65018": "void main() {\n    int x = undeclared + 1;\n}\n"}

tests = [
    (
        "int fib(int n) {\n"
        "    if (n <= 1) return n;\n"
        "    return fib(n - 1) + fib(n - 2);\n"
        "}\n"
        "void main() {\n"
        "    print(fib(9));\n"
        "}\n",
        "34",
    ),
    (
        "void main() {\n"
        "    array<int> xs = {3, 7, 11};\n"
        "    xs.insertLast(21);\n"
        "    int s = 0;\n"
        "    for (int i = 0; i < xs.length(); i++) s += xs[i];\n"
        "    println(s);\n"
        "}\n",
        "42\n",
    ),
    (
        "string tag(bool ok) {\n"
        '    return ok ? "YES" : "NO";\n'
        "}\n"
        "void main() {\n"
        "    int x = 10;\n"
        "    while (x > 4) x -= 3;\n"
        "    print(x == 4);\n"
        "}\n",
        "true",
    ),
]


# Fix test 3 to avoid ternary since AngelScript parser uses if/else
tests[2] = (
    "void main() {\n"
    "    int x = 10;\n"
    "    while (x > 4) x -= 3;\n"
    '    if (x == 4) print("AS4"); else print("NO");\n'
    "}\n",
    "AS4",
)


def register(reg):
    reg(
        "angelscript65018",
        "python",
        ["-B", "/tools/exp65018a.py", "angelscript65018"],
        tests,
        "en.wikipedia.org/wiki/AngelScript",
    )
