import json

D = "__INSERT_TABLE__"
KEY = "plp60007"
NAME = "PL/P"
REF = "en.wikipedia.org/wiki/PL/P"


class Source(str):
    pass


def _plp_expr(s):
    if not s:
        return "''"
    parts = s.split("\n")
    out = []
    for idx, p in enumerate(parts):
        if p:
            out.append("'" + p.replace("'", "''") + "'")
        if idx < len(parts) - 1:
            out.append("BYTE(10)")
    return " || ".join(out) if out else "''"


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "RELAY: PROC OPTIONS(MAIN);\n"
        f"  PUT EDIT ({_plp_expr(left)}) (A);\n"
        f"  PUT EDIT ('{D}') (A);\n"
        f"  PUT EDIT ({_plp_expr(right)}) (A);\n"
        "END RELAY;\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@PLP_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@PLP_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "Prime systems PL/I subset with %REPLACE, IOA$, DO loops and PUT EDIT / C17 WASI"]
}
wrap = {KEY: emit}
bad = [
    "MAIN: PROC; X = 1; END MAIN;",
    "MAIN: PROC; PUT EDIT ('unclosed) (A); END MAIN;",
    "MAIN: PROC; DCL A FIXED BIN; A = 1 / 0; END MAIN;",
]
tests = [
    (
        "%REPLACE LIMIT BY 5;\n"
        "SUMPROG: PROC OPTIONS(MAIN);\n"
        "  DCL I FIXED BIN(15), S FIXED BIN(31) INIT(0);\n"
        "  DO I = 1 TO LIMIT;\n"
        "    S = S + I * I;\n"
        "  END;\n"
        "  CALL IOA$('sum=^d', S);\n"
        "END SUMPROG;\n",
        "sum=55",
    ),
    (
        "MAIN: PROC OPTIONS(MAIN);\n"
        "  FACT: PROC(N) RETURNS(FIXED BIN);\n"
        "    DCL N FIXED BIN;\n"
        "    IF N <= 1 THEN RETURN(1);\n"
        "    ELSE RETURN(N * FACT(N - 1));\n"
        "  END FACT;\n"
        "  DCL MSG CHAR(20) VARYING INIT('fact(6)=');\n"
        "  PUT EDIT(MSG || CHAR(FACT(6)))(A);\n"
        "END MAIN;\n",
        "fact(6)=720",
    ),
    (
        "STR: PROC;\n"
        "  DCL S CHAR(16) INIT('Prime PL/P');\n"
        "  PUT EDIT(SUBSTR(S, 7, 4), INDEX(S, 'PL'))(A, F(2));\n"
        "END STR;\n",
        "PL/P 7",
    ),
]


def register(reg):
    reg(KEY, "exp60007c", [], tests, REF)
