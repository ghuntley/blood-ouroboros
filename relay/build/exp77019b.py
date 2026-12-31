D = "__INSERT_TABLE__"


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _pick_tag(t):
    tag = "~T0~"
    i = 0
    while tag in t:
        i += 1
        tag = f"~T{i}~"
    return tag


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _emit_cp_text(text):
    stmts = []
    buf = []

    def flush():
        if buf:
            stmts.append('Out.String("' + "".join(buf) + '");')
            buf.clear()

    for ch in text:
        o = ord(ch)
        if ch == "\n":
            flush()
            stmts.append("Out.Ln;")
        elif ch == '"':
            flush()
            stmts.append("Out.Char(22X);")
        elif o < 32 or o == 127:
            flush()
            hx = "%02X" % o
            if hx[0] in "ABCDEF":
                hx = "0" + hx
            stmts.append(f"Out.Char({hx}X);")
        else:
            buf.append(ch)
    flush()
    return stmts


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = _emit_cp_text(left) + [f'Out.String("{D}");'] + _emit_cp_text(right)
    prog = "MODULE Relay;\nIMPORT Out;\nBEGIN\n" + "\n".join(stmts) + "\nEND Relay.\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    "cpascal77019": [
        "COMPONENT PASCAL",
        "Component Pascal (Oberon-2 superset: MODULE, IMPORT, CONST/TYPE/VAR/RECORD, PROCEDURE VAR/IN/OUT, IF/WHILE/REPEAT/FOR/CASE) / QuickJS WASI",
    ]
}

wrap = {"cpascal77019": emit}

tests = {
    "cpascal77019": [
        (
            "MODULE Fact;\n"
            "(** Recursive factorial and FOR loop **)\n"
            "IMPORT Out;\n"
            "VAR i: INTEGER;\n"
            "PROCEDURE Compute(IN n: INTEGER): INTEGER;\n"
            "BEGIN\n"
            "  IF n <= 1 THEN RETURN 1 ELSE RETURN n * Compute(n - 1) END;\n"
            "END Compute;\n"
            "BEGIN\n"
            "  FOR i := 1 TO 5 DO\n"
            "    Out.Int(Compute(i), 0);\n"
            '    IF i < 5 THEN Out.String(",") END;\n'
            "  END;\n"
            "  Out.Ln;\n"
            "END Fact.\n",
            "1,2,6,24,120\n",
        ),
        (
            "MODULE Flow;\n"
            "IMPORT Out;\n"
            "VAR a, b: INTEGER;\n"
            "PROCEDURE Swap(VAR x, y: INTEGER);\n"
            "VAR t: INTEGER;\n"
            "BEGIN\n"
            "  t := x; x := y; y := t;\n"
            "END Swap;\n"
            "BEGIN\n"
            "  a := 3; b := 7;\n"
            "  Swap(a, b);\n"
            "  REPEAT\n"
            "    CASE a OF\n"
            '      7: Out.String("seven:");\n'
            '    | 6: Out.String("six:");\n'
            '    ELSE Out.Int(a, 0);\n'
            "    END;\n"
            "    DEC(a);\n"
            "  UNTIL a < 5;\n"
            "  Out.Char(0AX);\n"
            "END Flow.\n",
            "seven:six:5\n",
        ),
        (
            "MODULE RecDemo;\n"
            "IMPORT StdLog;\n"
            "TYPE Pair = RECORD k, v: INTEGER END;\n"
            "VAR p: Pair; s: ARRAY 4 OF CHAR;\n"
            "BEGIN\n"
            "  p.k := 10; p.v := 2;\n"
            "  INC(p.k, p.v);\n"
            '  ASSERT(p.k = 12);\n'
            '  StdLog.String("ok=" $ "12");\n'
            "  StdLog.Ln;\n"
            "END RecDemo.\n",
            "ok=12\n",
        ),
    ]
}

bad = {
    "cpascal77019": [
        "MODULE Mismatch; IMPORT Out; BEGIN Out.Ln END Other.",
        "MODULE FailAssert; BEGIN ASSERT(1 = 2) END FailAssert.",
        "MODULE NoDot; BEGIN END NoDot",
    ]
}


def register(reg):
    reg(
        "cpascal77019",
        "qjs",
        ["--std", "--script", "/tools/exp77019b_cpascal77019.js"],
        tests["cpascal77019"],
        "pldb.io/concepts/component-pascal.html",
    )
