import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s):
    out = []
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
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def emit_panon1b(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append('WRITE "' + _c_esc(a) + '"\n')
    parts.append('WRITE "' + D + '"\n')
    if b:
        parts.append('WRITE "' + _c_esc(b) + '"\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_rapidgen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = ["REPORT Wrap"]
    if a:
        lines.append('  PRINTRAW "' + _c_esc(a) + '"')
    lines.append('  PRINTRAW "' + D + '"')
    if b:
        lines.append('  PRINTRAW "' + _c_esc(b) + '"')
    lines.append("END REPORT\n")
    t = Source("\n".join(lines))
    t.raw = raw
    return t


def emit_modef(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["program Wrap;\nbegin\n"]
    if a:
        parts.append('  write("' + _c_esc(a) + '");\n')
    parts.append('  write("' + D + '");\n')
    if b:
        parts.append('  write("' + _c_esc(b) + '");\n')
    parts.append("end.\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_openmusic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    if a:
        args.append('"' + _c_esc(a) + '"')
    args.append('"' + D + '"')
    if b:
        args.append('"' + _c_esc(b) + '"')
    t = Source("(princ " + " ".join(args) + ")\n")
    t.raw = raw
    return t


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "panon1b62028": [
        "PANON-1B",
        "Caracciolo di Forino 1965 Generalized Markov Algorithm string rewriting (^ = CM, labelled GOTO, ->.) / QuickJS WASI",
    ],
    "rapidgen62028": [
        "rapidgen-rpl",
        "RapidGen RPL decision-table and structured report language (REPORT, SELECT, DECISION, PRINT) / QuickJS WASI",
    ],
    "modef62028": [
        "MODEF",
        "Steensgaard-Madsen & Olsen 1984 polymorphic Pascal dialect (func[T], pair[A,B], for/while, write) / QuickJS WASI",
    ],
    "openmusic62028": [
        "OpenMusic",
        "IRCAM OpenMusic Common Lisp / CLOS composition patches (om::defmethod!, arithm-ser, om+, om-scale) / QuickJS WASI",
    ],
}

wrap = {
    "panon1b62028": emit_panon1b,
    "rapidgen62028": emit_rapidgen,
    "modef62028": emit_modef,
    "openmusic62028": emit_openmusic,
}

tests = {
    "panon1b62028": [
        (
            'INPUT "ababa"\n"ab" -> "X"\n"Xa" ->. "Y"\n',
            "XY",
        ),
        (
            '^ = CM "0123456789"\nINPUT "a5b"\n"a^CMb" ->. "[^*]"\n',
            "[5]",
        ),
        (
            'INPUT "123"\nL1: "1" -> "A" GOTO L2\nL2: "2" ->. "B"\n',
            "AB3",
        ),
    ],
    "rapidgen62028": [
        (
            "REPORT Summary\n"
            "  FIELDS ID, Region, Amount\n"
            '  RECORD 1, "NORTH", 100\n'
            '  RECORD 2, "SOUTH", 250\n'
            '  RECORD 3, "NORTH", 150\n'
            '  SELECT WHERE Region = "NORTH"\n'
            "  DECISION Disc\n"
            "    CONDITION Region IS\n"
            '      "NORTH" -> SET Rate = 15\n'
            "      OTHER -> SET Rate = 5\n"
            "    END\n"
            "  PRINT HEADER\n"
            '    PRINT "ID,Rate"\n'
            "  PRINT DETAIL\n"
            '    PRINT ID, ",", Rate\n'
            "  PRINT SUMMARY\n"
            '    PRINT "N=", COUNT(ID), ",SUM=", SUM(Amount)\n'
            "END REPORT\n",
            "ID,Rate\n1,15\n3,15\nN=2,SUM=250\n",
        ),
        (
            "REPORT Rules\n"
            "  FIELDS Tag\n"
            '  RECORD "WEST"\n'
            "  DECISION D1\n"
            "    CONDITION Tag IS\n"
            '      "EAST" -> SET Code = 1\n'
            "      OTHER -> SET Code = 9\n"
            "    END\n"
            "  PRINT DETAIL\n"
            "    PRINT Code\n"
            "END REPORT\n",
            "9\n",
        ),
        (
            'REPORT Direct\n  PRINTRAW "ok-rpl"\nEND REPORT\n',
            "ok-rpl",
        ),
    ],
    "modef62028": [
        (
            "program PolySwap;\n"
            "func swap[A, B](p: pair[A, B]): pair[B, A];\n"
            "begin\n"
            "  swap := mkpair(snd(p), fst(p));\n"
            "end;\n"
            "var q: pair[int, int];\n"
            "begin\n"
            "  q := swap[int, int](mkpair(10, 42));\n"
            "  writeln(fst(q));\n"
            "end.\n",
            "42\n",
        ),
        (
            "program Loops;\n"
            "var i, s: int;\n"
            "begin\n"
            "  s := 0;\n"
            "  for i := 1 to 5 do s := s + i * i;\n"
            "  writeln(s);\n"
            "end.\n",
            "55\n",
        ),
        (
            "program Rec;\n"
            "func fact(n: int): int;\n"
            "begin\n"
            "  if n <= 1 then return 1 else return n * fact(n - 1);\n"
            "end;\n"
            "begin\n"
            "  write(fact(6));\n"
            "end.\n",
            "720",
        ),
    ],
    "openmusic62028": [
        (
            "(om-print (om+ (arithm-ser 1 4 1) 10))\n",
            "(11 12 13 14)\n",
        ),
        (
            "(om::defmethod! double-chord ((c t)) (om* c 2))\n"
            "(om-print (om-scale (double-chord '(1 2 4)) 0 100))\n",
            "(0 33 100)\n",
        ),
        (
            '(let ((m (om-mean \'(10 20 30)))) (princ "mean=" m))\n',
            "mean=20",
        ),
    ],
}

bad = {
    "panon1b62028": [
        '"a" -> "b"\n',
        'INPUT "a"\n"a" -> "b" GOTO MISSING\n',
        'INPUT "a"\n"a" => "b"\n',
    ],
    "rapidgen62028": [
        "REPORT MissingEnd\n",
        'RECORD 1\n',
        "REPORT Bad\n  UNKNOWN 1\nEND REPORT\n",
    ],
    "modef62028": [
        "program Bad; begin writeln(1) end",
        "program Bad; begin x := 1; end.",
        "program Bad; begin writeln(1 div 0); end.",
    ],
    "openmusic62028": [
        "(om+ 1 2",
        "(om/ 10 0)",
        "(unknown-om-fn 1)",
    ],
}

refs = {
    "panon1b62028": "pldb.io/concepts/panon-1b.html",
    "rapidgen62028": "rapidgen.com/rpl/",
    "modef62028": "foldoc.org/MODEF",
    "openmusic62028": "en.wikipedia.org/wiki/OpenMusic",
}


def register(reg):
    for k, ref in refs.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp62028b_{k}.js"], tests[k], ref)
