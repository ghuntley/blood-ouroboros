import json

D = "__INSERT_TABLE__"
KEY = "lola65004"
NAME = "LoLa"
REF = "lola.random-projects.net/"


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
        f"Write({_esc_dquote(left)});\n"
        f'Write("{D}");\n'
        f"Write({_esc_dquote(right)});\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@LOLA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@LOLA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Embeddable game scripting language in Zig / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "var nums = [2, 5, 8, 11];\n"
            "var sum = 0;\n"
            "for (var n in nums) {\n"
            "  if (n > 4) sum += n;\n"
            "}\n"
            'Print("sum=" + ToString(sum));\n',
            "sum=24\n",
        ),
        (
            "function fact(n) {\n"
            "  if (n <= 1) return 1;\n"
            "  return n * fact(n - 1);\n"
            "}\n"
            "Print(fact(7));\n",
            "5040\n",
        ),
        (
            "// while loop & break\n"
            "var i = 0;\n"
            "var out = 1;\n"
            "while (i < 10) {\n"
            "  i += 1;\n"
            "  if (i == 5) break;\n"
            "  out *= 2;\n"
            "}\n"
            "Print(out);\n",
            "16\n",
        ),
    ]
}

bad = {
    KEY: [
        "Print(missingVar);\n",
        "var x = 1\n",
        "undeclared = 5;\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp65004i_lola.js"], tests[KEY], REF)
