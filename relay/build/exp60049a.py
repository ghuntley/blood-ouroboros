D = "__INSERT_TABLE__"


class Source(str):
    pass


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _esc_quoted(s, quote):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == quote:
            out.append("\\" + quote)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_aditi(raw):
    left, right = raw.split(D)
    goals = []
    for ch in _chunk(left):
        goals.append("write('" + _esc_quoted(ch, "'") + "')")
    goals.append("write('" + D + "')")
    for ch in _chunk(right):
        goals.append("write('" + _esc_quoted(ch, "'") + "')")
    text = "?- " + ",\n   ".join(goals) + ".\n"
    return _make_source(raw, text, "aditi60049")


def emit_at3(raw):
    left, right = raw.split(D)
    lines = []
    n = 1
    for ch in _chunk(left):
        lines.append(f'({n}) WRITE "{_esc_quoted(ch, chr(34))}" SERVO 6 .')
        n += 1
    lines.append(f'({n}) WRITE "{D}" SERVO 6 .')
    n += 1
    for ch in _chunk(right):
        lines.append(f'({n}) WRITE "{_esc_quoted(ch, chr(34))}" SERVO 6 .')
        n += 1
    lines.append(f"({n}) STOP .")
    return _make_source(raw, "\n".join(lines) + "\n", "at360049")


def _emit_sq_segments(s, str_fmt, chr_fmt):
    out = []
    buf = []

    def flush():
        if buf:
            out.append(str_fmt("".join(buf).replace("'", "''")))
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 and ch not in ("\n", "\r", "\t") or o >= 127:
            flush()
            out.append(chr_fmt(o))
        else:
            buf.append(ch)
    flush()
    return out


def emit_bistro(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.extend(
            _emit_sq_segments(
                ch,
                lambda txt: f"System.out print: '{txt}'.",
                lambda code: f"System.out printChar: {code}.",
            )
        )
    stmts.append(f"System.out print: '{D}'.")
    for ch in _chunk(right):
        stmts.extend(
            _emit_sq_segments(
                ch,
                lambda txt: f"System.out print: '{txt}'.",
                lambda code: f"System.out printChar: {code}.",
            )
        )
    text = "class Emit {\npublic static main [\n" + "\n".join(stmts) + "\n]\n}\n"
    return _make_source(raw, text, "bistro60049")


def emit_bossam(raw):
    left, right = raw.split(D)
    parts = ["namespace = http://example.org/emit#;\n"]
    for ch in _chunk(left):
        parts.append('print("' + _esc_quoted(ch, '"') + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_quoted(ch, '"') + '");\n')
    return _make_source(raw, "".join(parts), "bossam60049")


def emit_catlas(raw):
    left, right = raw.split(D)
    stmts = ["BEGIN, ATLAS PROGRAM 'EMIT' $"]
    for ch in _chunk(left):
        segs = _emit_sq_segments(
            ch,
            lambda txt: f"'{txt}'",
            lambda code: f"CHR({code})",
        )
        if segs:
            stmts.append("OUTPUT, TO DISPLAY FROM " + ", ".join(segs) + " $")
    stmts.append(f"OUTPUT, TO DISPLAY FROM '{D}' $")
    for ch in _chunk(right):
        segs = _emit_sq_segments(
            ch,
            lambda txt: f"'{txt}'",
            lambda code: f"CHR({code})",
        )
        if segs:
            stmts.append("OUTPUT, TO DISPLAY FROM " + ", ".join(segs) + " $")
    stmts.append("TERMINATE, ATLAS PROGRAM 'EMIT' $")
    return _make_source(raw, "\n".join(stmts) + "\n", "catlas60049")


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    has_marker = marker in left or marker in right
    ctrl = sorted(
        {ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9}
    )

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + "a")
        s = (
            s.replace("\\", marker + "b")
            .replace("'", marker + "q")
            .replace('"', marker + "d")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "String.fromCharCode(34)"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"String.fromCharCode({o})"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "'\"'"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    "aditi60049": emit_aditi,
    "at360049": emit_at3,
    "bistro60049": emit_bistro,
    "bossam60049": emit_bossam,
    "catlas60049": emit_catlas,
}

SPECS = {
    "aditi60049": (
        "Aditi",
        "Aditi-Prolog deductive database (bottom-up semi-naive Datalog, stratified negation, group_by) / CPython WASI",
        "https://pldb.io/concepts/aditi.html",
        [
            (
                "parent(alice, bob).\n"
                "parent(bob, carol).\n"
                "parent(carol, dave).\n"
                "?- mode(ancestor(b, f)).\n"
                "ancestor(X, Y) :- parent(X, Y).\n"
                "ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).\n"
                "?- ancestor(alice, Who).\n",
                "Who=bob\nWho=carol\nWho=dave\n",
            ),
            (
                "dept(eng, alice, 100).\n"
                "dept(eng, bob, 150).\n"
                "dept(sales, carol, 90).\n"
                "blocked(bob).\n"
                "active_sal(D, P, S) :- dept(D, P, S), not blocked(P).\n"
                "?- group_by(active_sal(D, P, S), D, Total = sum(S)), write(D), write('='), writeln(Total).\n",
                "eng=100\nsales=90\n",
            ),
            (
                "edge(1, 2).\n"
                "edge(2, 3).\n"
                "path_len(X, Y, 1) :- edge(X, Y).\n"
                "path_len(X, Z, L) :- edge(X, Y), path_len(Y, Z, L1), L is L1 + 1.\n"
                "?- path_len(1, 3, Len), Len > 1.\n",
                "Len=2\n",
            ),
            (
                emit_aditi("a'b\"c\\d\ne\n__INSERT_TABLE__").replace(D, "Z"),
                "a'b\"c\\d\ne\nZ",
            ),
        ],
        [
            "p(X) :- not p(X).\n?- p(1).\n",
            "?- mode(missing(b, f)).\n?- write(1).\n",
        ],
    ),
    "at360049": (
        "AT-3",
        "UNIVAC MATH-MATIC (AT-3) numbered sentences, VARY loops, algebraic formulas and SERVO output / CPython WASI",
        "https://en.wikipedia.org/wiki/MATH-MATIC",
        [
            (
                "(1) S = 0 .\n"
                "(2) VARY J FROM 1 (1) 5 SENTENCE 3 THRU 4 .\n"
                "(3) S = S + J * J .\n"
                "(4) A(J) = S .\n"
                "(5) WRITE AND EDIT S, A(4) SERVO 6 .\n"
                "(6) STOP .\n",
                "55 30\n",
            ),
            (
                "(10) X = 3 .\n"
                "(20) Y = 4 .\n"
                "(30) H = SQRT(X * X + Y * Y) .\n"
                "(40) IF H > 4 JUMP TO SENTENCE 60 .\n"
                "(50) WRITE AND EDIT 0 SERVO 6 .\n"
                "(55) STOP .\n"
                "(60) WRITE AND EDIT H SERVO 6 .\n"
                "(70) STOP .\n",
                "5\n",
            ),
            (
                "(1) STORAGE T(4) .\n"
                "(2) T(1) = 10 .\n"
                "(3) T(2) = 25 .\n"
                "(4) R = (T(1) + T(2)) / 5 .\n"
                "(5) WRITE AND EDIT R SERVO 6 .\n"
                "(6) STOP .\n",
                "7\n",
            ),
            (
                emit_at3('a"b\\c\nd.e\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd.e\nZ',
            ),
        ],
        [
            "(1) JUMP TO SENTENCE 99 .\n",
            "(1) X = 1 / 0 .\n",
        ],
    ),
    "bistro60049": (
        "Bistro",
        "Smalltalk-over-Java hybrid OOP with classes, blocks, keyword/binary/unary messages and System.out / CPython WASI",
        "https://en.wikipedia.org/wiki/Bistro_(programming_language)",
        [
            (
                "package demo.math;\n"
                "class Accumulator {\n"
                "  int total = 0;\n"
                "  public add: n [ total := total + n. ^ total. ]\n"
                "  public value [ ^ total. ]\n"
                "}\n"
                "public class Main {\n"
                "  public static main [\n"
                "    var acc = Accumulator new.\n"
                "    1 to: 5 do: [ :i | acc add: i ].\n"
                '    "Print total"\n'
                "    System.out println: acc value.\n"
                "  ]\n"
                "}\n",
                "15\n",
            ),
            (
                "class Greeter {\n"
                "  public greet: who count: times [\n"
                "    times timesRepeat: [ Transcript show: who; show: '!' ].\n"
                "    Transcript cr.\n"
                "  ]\n"
                "}\n"
                "class Runner {\n"
                "  public static main [\n"
                "    Greeter new greet: 'Hi' count: 3.\n"
                "  ]\n"
                "}\n",
                "Hi!Hi!Hi!\n",
            ),
            (
                "class Logic {\n"
                "  public static main [\n"
                "    int x = 7;\n"
                "    (x > 5) ifTrue: [ System.out println: (x * 2) ] ifFalse: [ System.out println: 0 ].\n"
                "  ]\n"
                "}\n",
                "14\n",
            ),
            (
                emit_bistro("a'b\"c\\d\ne\n__INSERT_TABLE__").replace(D, "Z"),
                "a'b\"c\\d\ne\nZ",
            ),
        ],
        [
            "class Broken { public static main [ UnknownClass foo. ] }\n",
            "class NoMain { public hello [ ^ 1. ] }\n",
        ],
    ),
    "bossam60049": (
        "Bossam Rule Language",
        "Buchingae Semantic Web RETE forward-chaining rule engine, prefixes, facts, rules and queries / CPython WASI",
        "https://pldb.io/concepts/bossam.html",
        [
            (
                "prefix family = http://family.com/Family#;\n"
                "namespace = http://family.com/Johns#;\n"
                "rulebase kinship {\n"
                "  fact f1 is family:isFatherOf(John, Bob);\n"
                "  fact f2 is family:isBrotherOf(Mark, John);\n"
                "  rule r1 is\n"
                "    if family:isFatherOf(?x, ?y) and family:isBrotherOf(?z, ?x)\n"
                "    then family:isUncleOf(?z, ?y);\n"
                "}\n"
                "query q1 is family:isUncleOf(?u, ?n);\n",
                "q1: ?u=Mark, ?n=Bob\n",
            ),
            (
                "prefix app = http://example.org/app#;\n"
                "fact p1 is app:score(Alice, 85);\n"
                "fact p2 is app:score(Bob, 55);\n"
                "fact b1 is app:exempt(Bob);\n"
                "rule pass1 is\n"
                "  if app:score(?p, ?s) and greaterOrEqual(?s, 70)\n"
                "  then app:passed(?p);\n"
                "rule fail1 is\n"
                "  if app:score(?p, ?s) and lessThan(?s, 70) and not(app:exempt(?p))\n"
                "  then app:failed(?p);\n"
                "query qpass is app:passed(?who);\n",
                "qpass: ?who=Alice\n",
            ),
            (
                "prefix m = http://example.org/math#;\n"
                "fact v1 is m:pair(6, 7);\n"
                "rule rmul is\n"
                "  if m:pair(?a, ?b) and mul(?a, ?b, ?p)\n"
                "  then m:prod(?p) and println(?p);\n",
                "42\n",
            ),
            (
                emit_bossam('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "fact a is p(1);\nfact b is neg p(1);\n",
            "rule bad is if not(q(?x)) then q(?x);\n",
        ],
    ),
    "catlas60049": (
        "C/ATLAS",
        "IEEE 716 Common ATLAS ATE procedural test language (DECLARE, CALCULATE, IF/FOR/WHILE, DEFINE/PERFORM, OUTPUT) / CPython WASI",
        "https://en.wikipedia.org/wiki/Abbreviated_Test_Language_for_All_Systems",
        [
            (
                "BEGIN, ATLAS PROGRAM 'POWER-CHK' $\n"
                "000100 DECLARE, VOLTAGE, CURRENT, POWER, DECIMAL $\n"
                "000200 CALCULATE, VOLTAGE = 12 $\n"
                "000300 CALCULATE, CURRENT = 4 $\n"
                "000400 CALCULATE, POWER = VOLTAGE * CURRENT $\n"
                "000500 IF, POWER GT 40, THEN\n"
                "000600   OUTPUT, TO DISPLAY FROM 'PASS:', POWER, CRLF $\n"
                "000700 ELSE\n"
                "000800   OUTPUT, TO DISPLAY FROM 'FAIL', CRLF $\n"
                "000900 END, IF $\n"
                "TERMINATE, ATLAS PROGRAM 'POWER-CHK' $\n",
                "PASS:48\n",
            ),
            (
                "BEGIN, ATLAS PROGRAM 'LOOP-TEST' $\n"
                "DECLARE, INTEGER, I, ACC $\n"
                "DEFINE, 'STEP', PROCEDURE (X) $\n"
                "  CALCULATE, ACC = ACC + X $\n"
                "END, 'STEP' $\n"
                "CALCULATE, ACC = 0 $\n"
                "FOR, I = 1 THRU 5, THEN\n"
                "  PERFORM, 'STEP' (I) $\n"
                "END, FOR $\n"
                "OUTPUT, TO DISPLAY FROM 'ACC=', ACC, CRLF $\n"
                "TERMINATE, ATLAS PROGRAM 'LOOP-TEST' $\n",
                "ACC=15\n",
            ),
            (
                "BEGIN, ATLAS PROGRAM 'WHILE-ARR' $\n"
                "DECLARE, INTEGER, N, S $\n"
                "DECLARE, INTEGER, V(3) $\n"
                "CALCULATE, V(1) = 10 $\n"
                "CALCULATE, V(2) = 20 $\n"
                "CALCULATE, V(3) = 30 $\n"
                "CALCULATE, N = 1 $\n"
                "CALCULATE, S = 0 $\n"
                "WHILE, N LE 3, THEN\n"
                "  CALCULATE, S = S + V(N) $\n"
                "  CALCULATE, N = N + 1 $\n"
                "END, WHILE $\n"
                "OUTPUT, TO DISPLAY FROM S, CRLF $\n"
                "TERMINATE, ATLAS PROGRAM 'WHILE-ARR' $\n",
                "60\n",
            ),
            (
                emit_catlas("a'b$c\\d\ne\n__INSERT_TABLE__").replace(D, "Z"),
                "a'b$c\\d\ne\nZ",
            ),
        ],
        [
            "BEGIN, ATLAS PROGRAM 'A' $\nTERMINATE, ATLAS PROGRAM 'B' $\n",
            "BEGIN, ATLAS PROGRAM 'UNDECL' $\nCALCULATE, X = 5 $\nTERMINATE, ATLAS PROGRAM 'UNDECL' $\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp60049a.py", k], tests, ref)
