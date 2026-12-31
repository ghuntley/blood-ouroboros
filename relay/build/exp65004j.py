import json

D = "__INSERT_TABLE__"
KEY = "ox65004"
NAME = "Ox"
REF = "www.oxmetrics.net/"


class Source(str):
    pass


def _esc_dquote(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "#include <oxstd.oxh>\n"
        "main()\n{\n"
        f"  print({_esc_dquote(left)});\n"
        f'  print("{D}");\n'
        f"  print({_esc_dquote(right)});\n"
        "}\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@OX_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@OX_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Doornik Ox matrix programming language / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "#include <oxstd.oxh>\n"
            "main()\n{\n"
            "  decl A, B, C;\n"
            "  A = <1, 2; 3, 4>;\n"
            "  B = <2, 0; 1, 3>;\n"
            "  C = A * B;\n"
            "  println(C);\n"
            "}\n",
            "4 6\n10 12\n",
        ),
        (
            "main()\n{\n"
            "  decl m = <1, 2, 3; 4, 5, 6>;\n"
            "  println(sumc(m));\n"
            "  println(m');\n"
            "}\n",
            "5 7 9\n1 4\n2 5\n3 6\n",
        ),
        (
            "// Identity & trace loop\n"
            "main()\n{\n"
            "  decl i, tr = 0, U = unit(3) .* 5;\n"
            "  for (i = 0; i < 3; ++i)\n"
            "    tr = tr + U[i][i];\n"
            '  println("tr=", tr);\n'
            "}\n",
            "tr=15\n",
        ),
    ]
}

bad = {
    KEY: [
        "main() { decl A = <1, 2>; decl B = <1, 2>; println(A * B); }\n",
        "helper() { println(1); }\n",
        "main() { println(missing); }\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp65004j_ox.js"], tests[KEY], REF)
