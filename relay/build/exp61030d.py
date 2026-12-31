import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        "ACTIVITY Wrap IS\n"
        "  ACTOR: wrapper;\n"
        "  ROLE: emitter;\n"
        "  BODY\n"
        f'    WRITE({_q(left)}, "{D}", {_q(right)});\n'
        "END_ACTIVITY;\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "descartes61030": [
        "Descartes",
        "Urban Hoare tree-structured specification (DIRECT_PRODUCT, DISCRIMINATED_UNION, SEQUENCE, ACTIVITY) / CPython WASI",
    ]
}

wrap = {"descartes61030": emit}

tests = [
    (
        "ENTRY = DIRECT_PRODUCT [ id: INTEGER, label: CHARACTER_STRING ];\n"
        "ENTRIES = SEQUENCE OF ENTRY;\n"
        "ACTIVITY Build IS\n"
        "  ACTOR: eng1;\n"
        "  ROLE: designer;\n"
        "  BODY\n"
        "    items := [[id: 1, label: \"A\"], [id: 2, label: \"B\"]];\n"
        "    FOR it IN items DO\n"
        "      WRITE(it.label, it.id);\n"
        "    END_FOR;\n"
        "END_ACTIVITY;\n",
        "A1B2",
    ),
    (
        "NODE = DISCRIMINATED_UNION ( leaf: INTEGER | msg: CHARACTER_STRING );\n"
        "ACTIVITY Inspect IS\n"
        "  ACTOR: analyst;\n"
        "  ROLE: verifier;\n"
        "  BODY\n"
        "    x := leaf{42};\n"
        "    MATCH x WITH\n"
        "      leaf(v) => WRITE(\"L=\", v);\n"
        "    | msg(s) => WRITE(\"M=\", s);\n"
        "    END_MATCH;\n"
        "END_ACTIVITY;\n",
        "L=42",
    ),
    (
        "REC = DIRECT_PRODUCT [ code: INTEGER, name: CHARACTER_STRING ];\n"
        "ACTIVITY Check IS\n"
        "  ACTOR: qa;\n"
        "  ROLE: auditor;\n"
        "  BODY\n"
        "    r := [code: 7, name: \"OK\"];\n"
        "    IF r.code > 5 THEN\n"
        "      WRITE(r.name, LEN(r.name));\n"
        "    ELSE\n"
        "      WRITE(\"NO\");\n"
        "    END_IF;\n"
        "END_ACTIVITY;\n",
        "OK2",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "descartes61030": [
        "ACTIVITY Bad IS\nBODY\n  WRITE(missing);\nEND_ACTIVITY;\n",
        "ACTIVITY Bad IS\nBODY\n  x := [a: 1];\n  WRITE(x.b);\nEND_ACTIVITY;\n",
        "REC = DIRECT_PRODUCT [ a: INTEGER ];\n",
    ]
}

ref = "pldb.io/concepts/descartes.html"


def register(reg):
    reg("descartes61030", "python", ["-B", "/tools/exp61030d.py", "descartes61030"], tests, ref)
