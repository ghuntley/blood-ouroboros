import json

D = "__INSERT_TABLE__"
KEY = "squiggol63005"
NAME = "Squiggol"
REF = "en.wikipedia.org/wiki/Bird%E2%80%93Meertens_formalism"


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
        f"write {_esc_dquote(left)}\n"
        f'write "{D}"\n'
        f"write {_esc_dquote(right)}\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@SQUIGGOL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@SQUIGGOL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Bird-Meertens Formalism functional calculus / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "max / (+/ * segs [-2, 1, -3, 4, -1, 2, 1, -5, 4])\n",
            "6\n",
        ),
        (
            "double x = x * 2\n"
            "sq x = x * x\n"
            "(sq . double) * [1, 2, 3]\n"
            "+ \\ [1, 2, 3, 4]\n",
            "[4, 16, 36]\n[0, 1, 3, 6, 10]\n",
        ),
        (
            "-- Filter and concatenation\n"
            "xs = (> 3) <| [1, 5, 2, 8, 3]\n"
            'writeln (++ / ["bmf:", str (reverse xs), " len=", str (length xs)])\n',
            "bmf:[8, 5] len=2\n",
        ),
    ]
}

bad = {
    KEY: [
        "nosuchfunc * [1, 2]\n",
        "1 / [1, 2, 3]\n",
        "(+ / [1, 2\n",
    ]
}


def register(reg):
    reg(
        KEY,
        "qjs",
        ["--std", "--script", "/tools/exp63005a_squiggol.js"],
        tests[KEY],
        REF,
    )
