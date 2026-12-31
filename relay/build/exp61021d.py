import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(f'BEGIN\n  PRINT("{_esc(a)}{D}{_esc(b)}")\nEND\n')
    t.raw = raw
    t.k = "eol61021"
    return t


def _pick_tag(s, base):
    tag = base
    while tag in s:
        tag = "_" + tag + "_"
    return tag


def js_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__JS_D__")
    return (
        f"let d='{D}';"
        f"std.out.puts({json.dumps(s.replace(D, tag))}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__PY_D__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, tag))}.replace({repr(tag)}, d), end='')\n"
    )


wrap = {"eol61021": emit}
labels = {
    "eol61021": [
        "EOL",
        "Expression-Oriented Language with bilingual Polish/English keywords and string ops / QuickJS",
    ]
}

tests = [
    (
        "BEGIN\n"
        "  STRING s1, s2;\n"
        "  s1 := \"EXPRESSION\";\n"
        "  s2 := \"ORIENTED\";\n"
        "  PRINT(CONCAT(SUBSTR(s1, 0, 3), CONCAT(\"-\", HEAD(s2))), LENGTH(s2));\n"
        "END\n",
        "EXP-O8",
    ),
    (
        "-- Bilingual Polish keywords (POCZATEK/KONIEC/CALKOWITY/JEZELI/DOPOKI/DRUKUJ)\n"
        "POCZATEK\n"
        "  CALKOWITY i, sum;\n"
        "  i := 1;\n"
        "  sum := 0;\n"
        "  DOPOKI i <= 5 WYKONAJ POCZATEK\n"
        "    sum := sum + (JEZELI i > 2 WTEDY i INACZEJ 0);\n"
        "    i := i + 1;\n"
        "  KONIEC;\n"
        "  DRUKUJ(sum);\n"
        "KONIEC\n",
        "12",
    ),
    (
        "BEGIN\n"
        "  PROC rev(s)\n"
        "    IF LENGTH(s) <= 1 THEN s ELSE CONCAT(rev(TAIL(s)), HEAD(s));\n"
        "  PRINT(rev(\"ABCDE\"));\n"
        "END\n",
        "EDCBA",
    ),
]

bad = [
    "BEGIN\n  x := 1;\nEND\n",
    "BEGIN\n  PRINT(HEAD(\"\"));\nEND\n",
    "BEGIN\n  PRINT(1 / 0);\n",
]


def register(reg):
    reg(
        "eol61021",
        "qjs",
        ["--std", "--script", "/tools/exp61021d_eol61021.js"],
        tests,
        "en.wikipedia.org/wiki/Expression-oriented_language",
    )
