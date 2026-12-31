import json

D = "__INSERT_TABLE__"
KEY = "ti5763029"
NAME = "TI-57"
REF = "rosettacode.org/wiki/Category:TI-57"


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
        f"OUT {_esc_dquote(left)}\n"
        f'OUT "{D}"\n'
        f"OUT {_esc_dquote(right)}\n"
        "R/S\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@TI57_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@TI57_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "TI-57 programmable AOS calculator language / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "; Factorial of 6 via DSZ loop on register 0\n"
            "6 STO 0\n"
            "1 STO 1\n"
            "LBL 1\n"
            "RCL 0\n"
            "Prd 1\n"
            "DSZ\n"
            "GTO 1\n"
            "RCL 1\n"
            "PRT\n"
            "R/S\n",
            "720\n",
        ),
        (
            "; AOS operator precedence & parentheses + hypotenuse\n"
            "3 x^2 + 4 x^2 = sqrt PRT\n"
            "2 + 3 * 4 = PRT\n"
            "R/S\n",
            "5\n14\n",
        ),
        (
            "10 x<>t\n"
            "0 STO 2\n"
            "LBL 0\n"
            "RCL 2 + 3 = STO 2\n"
            "x>=t GTO 2\n"
            "GTO 0\n"
            "LBL 2\n"
            "SBR 5\n"
            "PRT\n"
            "R/S\n"
            "LBL 5\n"
            "* 2 =\n"
            "RTN\n",
            "24\n",
        ),
    ]
}

bad = {
    KEY: [
        "GTO 9\nR/S\n",
        "1 / 0 =\nR/S\n",
        "STO 9\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp63029b_ti57.js"], tests[KEY], REF)
