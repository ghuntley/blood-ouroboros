import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "aplgol60029": [
        "APLGOL",
        "Kelley 1972 structured APL: PROCEDURE, BEGIN/END, IF/ELSE, DO WHILE, REPEAT/UNTIL, right-to-left vector ops / Python WASI",
    ]
}


def _esc_aplgol_parts(s):
    if not s:
        return []
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append("''" if ch == "'" else ch)
        else:
            if buf:
                parts.append("'" + "".join(buf) + "'")
                buf = []
            parts.append(f"CHR {o}")
    if buf:
        parts.append("'" + "".join(buf) + "'")
    return parts


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    items = _esc_aplgol_parts(left) + [f"'{D}'"] + _esc_aplgol_parts(right)
    code = f"PROCEDURE WRAP;\nBEGIN\nWRITE {', '.join(items)};\nEND;\nEND PROCEDURE\n"
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="aplgol60029"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"aplgol60029": emit}

tests = [
    (
        "PROCEDURE MAIN;\nBEGIN\n    X <- 2 * 3 + 4;\n    Y <- +/ IOTA 5;\n    WRITE X, ',', Y;\nEND;\nEND PROCEDURE\n",
        "14,15",
    ),
    (
        "PROCEDURE ACCUM;\nBEGIN\n    V <- 10 20 30;\n    W <- 2 * V + 1;\n    I <- 1;\n    S <- 0;\n    DO WHILE I <= RHO W;\n        IF W[I] > 30 THEN\n            S <- S + W[I];\n        I <- I + 1;\n    END;\n    WRITELN S;\nEND;\nEND PROCEDURE\n",
        "104\n",
    ),
    (
        "PROCEDURE REPLOOP;\nBEGIN\n    K <- 1;\n    P <- 1;\n    REPEAT\n        P <- P * K;\n        K <- K + 1;\n    UNTIL K > 5;\n    WRITE P;\nEND;\nEND PROCEDURE\n",
        "120",
    ),
    (
        "PROCEDURE WRAP;\nBEGIN\n    WRITE 'PREFIX', NL, 'a''b', NL, 'SUFFIX', NL;\nEND;\nEND PROCEDURE\n",
        "PREFIX\na'b\nSUFFIX\n",
    ),
]

bad = {
    "aplgol60029": [
        "PROCEDURE BAD; BEGIN WRITE MISSING; END; END PROCEDURE\n",
        "PROCEDURE BAD; BEGIN X <- +/ ; END; END PROCEDURE\n",
        "NO_HEADER;\n",
    ]
}


def register(reg):
    reg(
        "aplgol60029",
        "python",
        ["-B", "/tools/exp60029d.py", "aplgol60029"],
        tests,
        "pldb.io/concepts/aplgol.html",
    )
