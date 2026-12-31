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
        "main {\n"
        f'    io.write("{_esc_c(before)}")\n'
        f'    io.write("{D}")\n'
        f'    io.write("{_esc_c(after)}")\n'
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
    "naab65018": [
        "NAAb",
        "NAAb main block, pattern matching with guards and f-strings / CPython WASI",
    ]
}
wrap = {"naab65018": emit}
bad = {"naab65018": "main {\n    let m = match 9 {\n        1 => 10\n    }\n}\n"}

tests = [
    (
        "main {\n"
        "    let pt = [3, 4]\n"
        "    let msg = match pt {\n"
        '        [0, 0] => "origin"\n'
        '        [x, y] => f"pt({x},{y})"\n'
        "    }\n"
        "    io.write(msg)\n"
        "}\n",
        "pt(3,4)",
    ),
    (
        "fn sum_up(xs) {\n"
        "    let acc = 0\n"
        "    for x in xs {\n"
        "        acc = acc + x\n"
        "    }\n"
        "    return acc\n"
        "}\n"
        "main {\n"
        "    print(sum_up([10, 12, 20]))\n"
        "}\n",
        "42\n",
    ),
    (
        "main {\n"
        "    let code = 503\n"
        "    let kind = match code {\n"
        '        200 => "OK"\n'
        '        n if n >= 500 => f"ERR-{n}"\n'
        '        _ => "OTHER"\n'
        "    }\n"
        "    io.write(kind)\n"
        "}\n",
        "ERR-503",
    ),
]


def register(reg):
    reg(
        "naab65018",
        "python",
        ["-B", "/tools/exp65018e.py", "naab65018"],
        tests,
        "github.com/b-macker/NAAb",
    )
