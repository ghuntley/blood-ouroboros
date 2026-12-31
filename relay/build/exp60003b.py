import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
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
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def _newp_chunks(s):
    parts = []
    cur = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o >= 127:
            if cur:
                parts.append('"' + "".join(cur) + '"')
                cur = []
            parts.append(f"CHR({o})")
        else:
            cur.append(c)
    if cur:
        parts.append('"' + "".join(cur) + '"')
    return parts


def emit_newp(raw):
    a, b = _check_raw(raw)
    stmts = ["BEGIN"]
    for chunk in _newp_chunks(a):
        stmts.append(f"DISPLAY({chunk});")
    stmts.append(f'DISPLAY("{D}");')
    for chunk in _newp_chunks(b):
        stmts.append(f"DISPLAY({chunk});")
    stmts.append("END.\n")
    t = Source("\n".join(stmts))
    t.raw = raw
    return t


def emit_vee(raw):
    a, b = _check_raw(raw)
    lines = ['(saveFormat "7.0")']
    dev_id = 0
    conns = []
    sink_id = (1 if a else 0) + 1 + (1 if b else 0)
    if a:
        lines.append(
            f'(device {dev_id} TEXTCONSTANT (implementation (value Text (data "{_esc_cstr(a)}"))))'
        )
        conns.append(f"(connect D{dev_id}:1 D{sink_id}:1)")
        dev_id += 1
    lines.append(
        f'(device {dev_id} TEXTCONSTANT (implementation (value Text (data "{D}"))))'
    )
    conns.append(f"(connect D{dev_id}:1 D{sink_id}:1)")
    dev_id += 1
    if b:
        lines.append(
            f'(device {dev_id} TEXTCONSTANT (implementation (value Text (data "{_esc_cstr(b)}"))))'
        )
        conns.append(f"(connect D{dev_id}:1 D{sink_id}:1)")
        dev_id += 1
    lines.append(f'(device {sink_id} TOSTDOUT (properties (name "To Std Out")))')
    lines.extend(conns)
    t = Source("\n".join(lines) + "\n")
    t.raw = raw
    return t


def emit_mpsx(raw):
    a, b = _check_raw(raw)
    lines = ["PROGRAM", "INITIALZ"]
    if a:
        lines.append("WRITE('" + a.replace("'", "''") + "')")
    lines.append(f"WRITE('{D}')")
    if b:
        lines.append("WRITE('" + b.replace("'", "''") + "')")
    lines.extend(["EXIT", "PEND\n"])
    t = Source("\n".join(lines))
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP600_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "newp60003": emit_newp,
    "vee60003": emit_vee,
    "mpsx60003": emit_mpsx,
}

labels = {
    "newp60003": [
        "NEWP",
        "Burroughs/Unisys MCP Algol-derived systems language / QuickJS",
    ],
    "vee60003": [
        "Agilent VEE",
        "Keysight/Agilent VEE .vee S-expression dataflow graph / QuickJS",
    ],
    "mpsx60003": [
        "MPSX",
        "IBM MPSX control language and two-phase simplex LP solver / QuickJS",
    ],
}

tests = {
    "newp60003": [
        (
            "BEGIN INTEGER I, S; S := 0; "
            "FOR I := 1 STEP 1 UNTIL 6 DO S := S + I; "
            "DISPLAY(S); END.",
            "21",
        ),
        (
            "BEGIN INTEGER X; X := 2; "
            'CASE X OF BEGIN [1] DISPLAY("one"); [2] DISPLAY("two"); [ELSE] DISPLAY("other") END; END.',
            "two",
        ),
        (
            "BEGIN INTEGER F; "
            "PROCEDURE FACT(N); BEGIN IF N <= 1 THEN FACT := 1 ELSE FACT := N * FACT(N - 1); END; "
            "F := FACT(5); DISPLAY(F); END.",
            "120",
        ),
        (
            'BEGIN BOOLEAN OK; OK := TRUE; IF OK AND (6 * 7 = 42) THEN DISPLAY("NEWP OK"); END.',
            "NEWP OK",
        ),
    ],
    "vee60003": [
        (
            '(saveFormat "7.0")\n'
            "(device 0 CONSTANT (implementation (value Int32 (data 6))))\n"
            "(device 1 CONSTANT (implementation (value Int32 (data 7))))\n"
            '(device 2 FORMULA (interface (input 1 (name "A")) (input 2 (name "B"))) (implementation (expr "A * B")))\n'
            "(device 3 TOSTDOUT)\n"
            "(connect D0:1 D2:1)\n(connect D1:1 D2:2)\n(connect D2:1 D3:1)\n",
            "42",
        ),
        (
            '(saveFormat "7.0")\n'
            "(device 0 CONSTANT (implementation (value Int32 (data 10))))\n"
            '(device 1 FORMULA (interface (input 1 (name "A"))) (implementation (expr "if A > 5 then \\"HIGH\\" else \\"LOW\\"")))\n'
            "(device 2 TOSTDOUT)\n"
            "(connect D0:1 D1:1)\n(connect D1:1 D2:1)\n",
            "HIGH",
        ),
        (
            '(saveFormat "7.0")\n'
            '(device 0 TEXTCONSTANT (implementation (value Text (data "VEE:"))))\n'
            "(device 1 CONSTANT (implementation (value Int32 (data 123))))\n"
            '(device 2 FORMULA (interface (input 1 (name "A")) (input 2 (name "B"))) (implementation (expr "A + \\" \\" + str(B)")))\n'
            "(device 3 TOSTDOUT)\n"
            "(connect D0:1 D2:1)\n(connect D1:1 D2:2)\n(connect D2:1 D3:1)\n",
            "VEE: 123",
        ),
        (
            '(saveFormat "7.0")\n'
            '(device 0 TEXTCONSTANT (implementation (value Text (data "A"))))\n'
            '(device 1 TEXTCONSTANT (implementation (value Text (data "B"))))\n'
            "(device 2 TOSTDOUT)\n"
            "(connect D0:1 D2:1)\n(connect D1:1 D2:1)\n",
            "AB",
        ),
    ],
    "mpsx60003": [
        (
            "PROGRAM\nINITIALZ\nSETUP\nPRIMAL\nSOLUTION\nEXIT\nPEND\n"
            "NAME MINLP\nROWS\n N COST\n G C1\n G C2\n G C3\n"
            "COLUMNS\n X1 COST 2 C1 1 C2 1\n X2 COST 3 C1 1 C3 1\n"
            "RHS\n RHS1 C1 4 C2 1 C3 1\nENDATA\n",
            "OBJ=9 X1=3 X2=1\n",
        ),
        (
            "PROGRAM\nINITIALZ\nSETUP('MAX')\nPRIMAL\nSOLUTION\nEXIT\nPEND\n"
            "NAME MAXLP\nROWS\n N PROFIT\n L C1\n L C2\n L C3\n"
            "COLUMNS\n X1 PROFIT 3 C1 1 C2 1\n X2 PROFIT 2 C1 1 C3 1\n"
            "RHS\n RHS1 C1 4 C2 3 C3 2\nENDATA\n",
            "OBJ=11 X1=3 X2=1\n",
        ),
        (
            "PROGRAM\nINITIALZ\nMOVE(XDATA,'MODEL1')\nWRITE(XDATA)\nWRITE(':OK')\nEXIT\nPEND\n",
            "MODEL1:OK",
        ),
        (
            "PROGRAM\nINITIALZ\nWRITE('IT''S OK\n')\nEXIT\nPEND\n",
            "IT'S OK\n",
        ),
    ],
}

bad = {
    "newp60003": [
        'BEGIN DISPLAY("NO DOT"); END',
        "BEGIN X := 1; END.",
        "BEGIN INTEGER X; X := 1 DIV 0; END.",
    ],
    "vee60003": [
        "(device 0 TOSTDOUT)",
        '(saveFormat "7.0")\n(device 0 TOSTDOUT)\n(connect D0:1 D99:1)',
        '(saveFormat "7.0")\n(device 0 FORMULA (implementation (expr "A")))\n(device 1 FORMULA (implementation (expr "A")))\n(connect D0:1 D1:1)\n(connect D1:1 D0:1)',
    ],
    "mpsx60003": [
        "INITIALZ\nPEND",
        "PROGRAM\nINITIALZ\nSETUP\nPRIMAL\nPEND\nNAME BAD\nROWS\n N OBJ\n G C1\n L C2\nCOLUMNS\n X1 OBJ 1 C1 1 C2 1\nRHS\n RHS1 C1 5 C2 2\nENDATA\n",
        "PROGRAM\nINITIALZ\nSETUP\nPEND\nNAME UNCLOSED\nROWS\n N OBJ\n",
    ],
}

refs = {
    "newp60003": "en.wikipedia.org/wiki/NEWP",
    "vee60003": "en.wikipedia.org/wiki/Agilent_VEE",
    "mpsx60003": "pldb.io/concepts/mpsx.html",
}


def register(reg):
    for k in ("newp60003", "vee60003", "mpsx60003"):
        reg(k, "qjs", ["--std", "--script", f"/tools/exp60003b_{k}.js"], tests[k], refs[k])
