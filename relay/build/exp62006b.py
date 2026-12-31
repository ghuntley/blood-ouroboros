"""Build contract for exp620 lane 06 (QuickJS WASI): Liana, PROC, Q-GERT, rise, SabreTalk."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_liana(raw):
    left, right = raw.split(D)
    parts = ['main { (w = new window).show;\n']
    for ch in _chunk(left):
        parts.append('  w << "' + _esc_dq(ch) + '";\n')
    parts.append('  w << "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('  w << "' + _esc_dq(ch) + '";\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'liana62006')


def _proc_emit_part(s):
    parts = []
    buf = []

    def flush():
        if buf:
            text = ''.join(buf)
            for ch in _chunk(text):
                parts.append(f'O {ch}+\n')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch in '\n\r\t+' or o < 32 or o >= 127:
            flush()
            parts.append(f'T {o}\n')
        else:
            buf.append(ch)
    flush()
    return ''.join(parts)


def emit_proc(raw):
    left, right = raw.split(D)
    body = 'PQN\n' + _proc_emit_part(left) + f'O {D}+\n' + _proc_emit_part(right) + 'X\n'
    return _make_source(raw, body, 'proc62006')


def emit_qgert(raw):
    left, right = raw.split(D)
    parts = ['GEN, EMIT, TABLE, 1979, 1;\n']
    for ch in _chunk(left):
        parts.append('PRINT, "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT, "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT, "' + _esc_dq(ch) + '";\n')
    parts.append('FIN;\n')
    return _make_source(raw, ''.join(parts), 'qgert62006')


def emit_rise(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit("' + _esc_dq(ch) + '");\n')
    parts.append('emit("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('emit("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'rise62006')


def emit_sabretalk(raw):
    left, right = raw.split(D)
    parts = ['EMIT: PROCEDURE;\n']
    for ch in _chunk(left):
        parts.append('  PUT EDIT("' + _esc_dq(ch) + '")(A);\n')
    parts.append('  PUT EDIT("' + D + '")(A);\n')
    for ch in _chunk(right):
        parts.append('  PUT EDIT("' + _esc_dq(ch) + '")(A);\n')
    parts.append('END EMIT;\n')
    return _make_source(raw, ''.join(parts), 'sabretalk62006')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


wrap = {
    'liana62006': emit_liana,
    'proc62006': emit_proc,
    'qgert62006': emit_qgert,
    'rise62006': emit_rise,
    'sabretalk62006': emit_sabretalk,
}

SPECS = {
    'liana62006': (
        'Liana',
        'Base Technology OO language: class inheritance, zero-arg methods without (), window << output and paint/main / QuickJS WASI',
        'jacobfilipp.com/DrDobbs/articles/DDJ/1993/9310/9310e/9310e.htm',
        [
            (
                'class Linkable {\n'
                '  Linkable next;\n'
                '  Linkable GetNext { return next; }\n'
                '  SetNext(Linkable n) { next = n; }\n'
                '  Print { w << "base\\n"; }\n'
                '};\n'
                'class MyPoint : Linkable {\n'
                '  int x, y;\n'
                '  MyPoint(int xx, int yy) { x = xx; y = yy; }\n'
                '  Print { w << "Point (" + x + "," + y + ")\\n"; }\n'
                '};\n'
                'class MyNumber : Linkable {\n'
                '  int value;\n'
                '  MyNumber(int v) { value = v; }\n'
                '  Print { w << "Integer " + value + "\\n"; }\n'
                '};\n'
                'class MyList : Linkable {\n'
                '  Linkable head, tail;\n'
                '  int count;\n'
                '  AddToList(Linkable item) {\n'
                '    count++;\n'
                '    if (!head) { head = tail = item; }\n'
                '    else { tail.SetNext(item); tail = item; }\n'
                '  }\n'
                '  Print {\n'
                '    for (int i = 0, Linkable x = head; i < count; i++, x = x.GetNext)\n'
                '      x.Print;\n'
                '  }\n'
                '};\n'
                'main {\n'
                '  (w = new window).show;\n'
                '  MyList list1 = new MyList;\n'
                '  MyNumber n1 = new MyNumber(10);\n'
                '  MyPoint p1 = new MyPoint(2, 3);\n'
                '  list1.AddToList(n1);\n'
                '  list1.AddToList(p1);\n'
                '  list1.Print;\n'
                '}\n',
                'Integer 10\nPoint (2,3)\n',
            ),
            (
                'paint { w << "Hello " << (6 * 7); }\n',
                'Hello 42',
            ),
            (
                'int fact(int n) { if (n <= 1) return 1; return n * fact(n - 1); }\n'
                'main { printf("F=%d\\n", fact(5)); }\n',
                'F=120\n',
            ),
            (
                emit_liana('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'main { x = undefinedVar; }\n',
    ),
    'proc62006': (
        'PROC procedure language',
        'Pick/MultiValue PQN terminal control buffer script: buffers, MV, +/- arithmetic, IF/GO branching and OI/O/T output / QuickJS WASI',
        'en.wikipedia.org/wiki/PROC_procedure_language',
        [
            (
                '001 PQN\n'
                '002 C Accumulate sum 1..5 in #1 using loop label 10\n'
                '003 MV #1 0\n'
                '004 MV #2 1\n'
                '10\n'
                '006 IF #2 > 5 GO 20\n'
                '007 +1 #2\n'
                '008 C Add loop step\n'
                '009 +2 #1\n'
                '010 GO 10\n'
                '20\n'
                '012 OI SUM=+\n'
                '013 D #1\n'
                '014 T 10\n'
                '015 X\n',
                'SUM=10\n',
            ),
            (
                'PQN\n'
                '[1\n'
                'HSELECT CUSTOMERS\n'
                'IF % 0 GO 99\n'
                'P\n'
                'OI OK\n'
                'X\n'
                '99\n'
                'OI EMPTY\n'
                'X\n',
                'OK\n',
            ),
            (
                'PQN\n'
                'MV %1 "WORLD"\n'
                'O HELLO +\n'
                'D %1\n'
                'T 33\n'
                'X\n',
                'HELLO WORLD!',
            ),
            (
                emit_proc('a"b\\c+\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c+\nd\nZ',
            ),
        ],
        'BADHEADER\nOI FAIL\nX\n',
    ),
    'qgert62006': (
        'Q-GERT',
        'Pritsker discrete-event queueing network simulation: SOURCE/QUEUE/REGULAR/SINK nodes, CONST/UNIF/EXPO activities and SIMULATE / QuickJS WASI',
        'pldb.io/concepts/q-gert.html',
        [
            (
                'GEN, ANALYST, SINGLE_SERVER, 1979, 1;\n'
                'LIMITS, 3, 2, 20;\n'
                'NODE, 1, SOURCE, 4, 2.0;\n'
                'NODE, 2, QUEUE, , , 1;\n'
                'NODE, 3, SINK;\n'
                'ACTIVITY, 1, 1, 2, CONST, 0.0;\n'
                'ACTIVITY, 2, 2, 3, CONST, 3.0;\n'
                'END;\n'
                'SIMULATE;\n'
                'PRINT, STAT;\n'
                'FIN;\n',
                'COMPLETIONS=4 AVG_TIME=4.50 MAX_Q=1\n',
            ),
            (
                'GEN, ANALYST, TWO_SERVERS, 1979, 1;\n'
                'LIMITS, 3, 2, 20;\n'
                'NODE, 1, SOURCE, 4, 1.0;\n'
                'NODE, 2, QUEUE, , , 2;\n'
                'NODE, 3, SINK;\n'
                'ACTIVITY, 1, 1, 2, CONST, 1.0;\n'
                'ACTIVITY, 2, 2, 3, CONST, 2.0;\n'
                'END;\n'
                'SIMULATE;\n'
                'PRINT, STAT;\n'
                'FIN;\n',
                'COMPLETIONS=4 AVG_TIME=3.00 MAX_Q=0\n',
            ),
            (
                'GEN, ANALYST, PROBABILISTIC, 1979, 1;\n'
                'NODE, 1, SOURCE, 10, 1.0;\n'
                'NODE, 2, REGULAR;\n'
                'NODE, 3, SINK;\n'
                'ACTIVITY, 1, 1, 2, CONST, 1.0;\n'
                'ACTIVITY, 2, 2, 3, UNIF, 1.0, 3.0, 1.0;\n'
                'END;\n'
                'SIMULATE;\n'
                'PRINT, "DONE:", STAT;\n'
                'FIN;\n',
                'DONE:COMPLETIONS=10 AVG_TIME=3.14 MAX_Q=0\n',
            ),
            (
                emit_qgert('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'NODE, 1, BOGUS;\nFIN;\n',
    ),
    'rise62006': (
        'rise',
        'Steuwer Lift-style functional data-parallel pattern language: fun, |> pipes, map, reduce, zip, slide and transpose / QuickJS WASI',
        'pldb.io/concepts/rise.html',
        [
            (
                'def dot = fun(a : N.float, b : N.float =>\n'
                '  zip(a)(b) |> map(fun(p => fst(p) * snd(p))) |> reduce((+), 0)\n'
                ');\n'
                'dot([1, 2, 3], [4, 5, 6]) |> print;\n',
                '32\n',
            ),
            (
                'def mat = [[1, 2, 3], [4, 5, 6]];\n'
                'mat |> transpose |> map(reduce((+), 0)) |> print;\n',
                '[5, 7, 9]\n',
            ),
            (
                'generate(5, fun(i => i + 1)) |> slide(3, 1) |> map(reduce((+), 0)) |> print;\n',
                '[6, 9, 12]\n',
            ),
            (
                emit_rise('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'map(unknownFn)([1, 2, 3]) |> print;\n',
    ),
    'sabretalk62006': (
        'SabreTalk',
        'IBM/American Airlines S/360 TPF PL/I dialect: PROCEDURE, DECLARE BINARY/BASED, DO loops, START/BACKC and PUT EDIT / QuickJS WASI',
        'en.wikipedia.org/wiki/SabreTalk',
        [
            (
                'SAMPLE: PROCEDURE;\n'
                '  DECLARE ARRAY(10) DECIMAL(5) BASED(POINTUR);\n'
                '  DECLARE COUNTER BINARY(15) ALIGNED;\n'
                '  DECLARE TOTAL BINARY(31) ALIGNED;\n'
                '  START(POINTUR = #RG1);\n'
                '  TOTAL = 0;\n'
                '  LOOP: DO COUNTER = 0 TO 10 BY 2;\n'
                '    TOTAL = TOTAL + ARRAY(COUNTER);\n'
                '  END LOOP;\n'
                '  BACKC(#RAC = TOTAL);\n'
                'END SAMPLE;\n',
                'RAC=360\n',
            ),
            (
                'FACTORIAL: PROCEDURE;\n'
                '  DECLARE N BINARY(15);\n'
                '  DECLARE RES BINARY(31);\n'
                '  RES = 1;\n'
                '  DO N = 2 TO 6;\n'
                '    RES = RES * N;\n'
                '  END;\n'
                '  PUT EDIT("FACT=", RES)(A, F(4));\n'
                'END FACTORIAL;\n',
                'FACT=720',
            ),
            (
                'STRDEMO: PROCEDURE;\n'
                '  DECLARE MSG CHARACTER(10) INITIAL("SABRETALK");\n'
                '  PUT LIST(SUBSTR(MSG, 1, 5), LENGTH(MSG));\n'
                '  PUT SKIP;\n'
                'END STRDEMO;\n',
                'SABRE 9\n',
            ),
            (
                emit_sabretalk('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BAD: PROCEDURE; PUT EDIT("unclosed"; END BAD;\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp62006b_{k}.js'], tests, ref)
