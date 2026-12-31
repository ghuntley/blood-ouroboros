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
        "ISPEC WRAP\n"
        f"DISPLAY {_q(left)}\n"
        f'DISPLAY "{D}"\n'
        f"DISPLAY {_q(right)}\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP690_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP690_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "linc69007": [
        "LINC",
        "Burroughs/Unisys LINC 4GL Logic Definition Language (ISPEC, MOVE, COMPUTE, DO.WHEN, LOOP, DISPLAY) / CPython WASI",
    ]
}

wrap = {"linc69007": emit}

tests = [
    (
        ": Sum 1..5 in LINC 4GL\n"
        "ISPEC ACCUM\n"
        "MOVE 0 TO TOTAL\n"
        "MOVE 1 TO IDX\n"
        "LOOP\n"
        "  DO.WHEN IDX > 5\n"
        "    BREAK\n"
        "  END\n"
        "  ADD IDX TO TOTAL\n"
        "  ADD 1 TO IDX\n"
        "END\n"
        'MESSAGE "TOTAL=" & TOTAL\n',
        "TOTAL=15\n",
    ),
    (
        "REPORT INVOICE\n"
        "MOVE 12 TO QTY\n"
        "MOVE 25 TO PRICE\n"
        "COMPUTE GROSS = QTY * PRICE\n"
        "DIVIDE GROSS BY 10 GIVING TAX\n"
        "SUBTRACT 5 FROM TAX\n"
        "MULTIPLY TAX BY 2\n"
        'DISPLAY "TAX2=" & TAX & "\\n"\n',
        "TAX2=50\n",
    ),
    (
        "ISPEC GRADE\n"
        "MOVE 85 TO SCORE\n"
        "DO.WHEN SCORE >= 90\n"
        '  MESSAGE "A"\n'
        "ELSE\n"
        "  DO.WHEN SCORE >= 80\n"
        '    MESSAGE "B"\n'
        "  ELSE\n"
        '    MESSAGE "C"\n'
        "  END\n"
        "END\n",
        "B\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "linc-4gl-ispec"),
        "PREFIX\nlinc-4gl-ispec\nSUFFIX\n",
    ),
]

bad = {
    "linc69007": [
        "UNKNOWN_STMT 1\n",
        "MOVE 1 TO X\nDIVIDE X BY 0 GIVING Y\n",
        "DO.WHEN 1 = 1\n  DISPLAY \"unclosed\"\n",
    ]
}


def register(reg):
    reg(
        "linc69007",
        "python",
        ["-B", "/tools/exp69007c.py", "linc69007"],
        tests,
        "en.wikipedia.org/wiki/LINC_4GL",
    )
