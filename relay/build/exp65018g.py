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
        "function main() : int {\n"
        f'    print("{_esc_c(before)}");\n'
        f'    print("{D}");\n'
        f'    print("{_esc_c(after)}");\n'
        "    return 0;\n"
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
    "sacalon65018": [
        "Sacalon",
        "Sacalon typed functions, const/var declarations and control flow / CPython WASI",
    ]
}
wrap = {"sacalon65018": emit}
bad = {"sacalon65018": "function main() : int {\n    const C: int = 1;\n    C = 2;\n    return 0;\n}\n"}

tests = [
    (
        "function fact(n: int) : int {\n"
        "    if (n <= 1) { return 1; }\n"
        "    return n * fact(n - 1);\n"
        "}\n"
        "function main() : int {\n"
        "    print(fact(6));\n"
        "    return 0;\n"
        "}\n",
        "720",
    ),
    (
        "function main() : int {\n"
        "    const STEP: int = 3;\n"
        "    var acc: int = 0;\n"
        "    for (var i: int = 0; i < 6; i += 1) {\n"
        "        acc += STEP;\n"
        "    }\n"
        "    println(acc);\n"
        "    return 0;\n"
        "}\n",
        "18\n",
    ),
    (
        "function main() : int {\n"
        "    var arr = [4, 7, 9];\n"
        "    var i: int = 0;\n"
        "    var s: int = 0;\n"
        "    while (i < len(arr)) {\n"
        "        s += arr[i];\n"
        "        i += 1;\n"
        "    }\n"
        "    print(s);\n"
        "    return 0;\n"
        "}\n",
        "20",
    ),
]


def register(reg):
    reg(
        "sacalon65018",
        "python",
        ["-B", "/tools/exp65018g.py", "sacalon65018"],
        tests,
        "github.com/sacalon/sacalon",
    )
