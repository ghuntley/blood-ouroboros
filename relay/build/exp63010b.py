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
        "PROC START() $(\n"
        f"  WRITES({_q(left)})\n"
        f'  WRITES("{D}")\n'
        f"  WRITES({_q(right)})\n"
        "$)\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP630_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP630_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "stab1163010": [
        "STAB-11",
        "University of Strathclyde BCPL-derived PDP-11/STAB12 systems language (PROC, VALOF, RESULTIS, VEC) / CPython WASI",
    ]
}

wrap = {"stab1163010": emit}

tests = [
    (
        "MANIFEST $( LIMIT = 5 $)\n"
        "PROC SUM(N) $(\n"
        "  LET ACC = 0\n"
        "  FOR I = 1 TO N DO ACC := ACC + I\n"
        "  RESULTIS ACC\n"
        "$)\n"
        "PROC START() $(\n"
        "  WRITEN(SUM(LIMIT))\n"
        "$)\n",
        "15",
    ),
    (
        "PROC FACT(N) $(\n"
        "  TEST N <= 1 THEN RESULTIS 1 ELSE RESULTIS N * FACT(N - 1)\n"
        "$)\n"
        "PROC START() $(\n"
        "  LET R = VALOF $( RESULTIS FACT(4) + 18 $)\n"
        "  WRITEN(R)\n"
        "$)\n",
        "42",
    ),
    (
        "PROC START() $(\n"
        "  LET V = VEC 3\n"
        "  V!0 := 65\n"
        "  V!1 := 66\n"
        "  WRITEC(V!0)\n"
        "  WRITEC(V!1)\n"
        "$)\n",
        "AB",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "stab1163010": [
        "PROC START() $( WRITEN(1 / 0) $)\n",
        "PROC OTHER() $( WRITEN(1) $)\n",
        'PROC START() $( WRITES("unclosed) $)\n',
    ]
}

ref = "www.computerconservationsociety.org/resurrection/res39.htm"


def register(reg):
    reg("stab1163010", "python", ["-B", "/tools/exp63010b.py", "stab1163010"], tests, ref)
