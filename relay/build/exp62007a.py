D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    if not s:
        return ''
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
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_lagoona(raw):
    left, right = raw.split(D)
    parts = ['MODULE Emit;\nIMPORT Out;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  Out.String("' + _esc_dq(ch) + '");\n')
    parts.append('  Out.String("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  Out.String("' + _esc_dq(ch) + '");\n')
    parts.append('END Emit.\n')
    return _make_source(raw, ''.join(parts), 'lagoona62007')


def emit_lido(raw):
    left, right = raw.split(D)
    parts = ['RULE: Root ::= COMPUTE\n']
    for ch in _chunk(left):
        parts.append('  printf("' + _esc_dq(ch).replace('%', '%%') + '");\n')
    parts.append('  printf("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("' + _esc_dq(ch).replace('%', '%%') + '");\n')
    parts.append('END;\n')
    return _make_source(raw, ''.join(parts), 'lido62007')


def emit_lotus123(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('{WRITE "' + _esc_dq(ch) + '"}\n')
    parts.append('{WRITE "' + D + '"}\n')
    for ch in _chunk(right):
        parts.append('{WRITE "' + _esc_dq(ch) + '"}\n')
    return _make_source(raw, ''.join(parts), 'lotus12362007')


def emit_metoo(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'metoo62007')


def emit_pari(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print1("' + _esc_dq(ch) + '");\n')
    parts.append('print1("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print1("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'pari62007')


def _plsii_emit_chunk(s):
    if not s:
        return ''
    args = []
    fmts = []
    buf = []

    def flush():
        if buf:
            args.append("'" + ''.join(buf).replace("'", "''") + "'")
            fmts.append('A')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush()
            fmts.append('SKIP')
        elif o < 32 or o >= 127:
            flush()
            args.append(f'CHAR({o})')
            fmts.append('A')
        else:
            buf.append(ch)
    flush()
    return f"  PUT EDIT({', '.join(args)}) ({', '.join(fmts)});\n"


def emit_plsii(raw):
    left, right = raw.split(D)
    parts = ['EMIT: PROC OPTIONS(MAIN);\n']
    for ch in _chunk(left):
        parts.append(_plsii_emit_chunk(ch))
    parts.append(f"  PUT EDIT('{D}') (A);\n")
    for ch in _chunk(right):
        parts.append(_plsii_emit_chunk(ch))
    parts.append('END EMIT;\n')
    return _make_source(raw, ''.join(parts), 'plsii62007')


def emit_polytoil(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'polytoil62007')


def emit_qsystems(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'qsystems62007')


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
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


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
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'lagoona62007': emit_lagoona,
    'lido62007': emit_lido,
    'lotus12362007': emit_lotus123,
    'metoo62007': emit_metoo,
    'pari62007': emit_pari,
    'plsii62007': emit_plsii,
    'polytoil62007': emit_polytoil,
    'qsystems62007': emit_qsystems,
}


SPECS = {
    'lagoona62007': (
        'Lagoona',
        'Component-oriented Oberon descendant with standalone MESSAGE, RECORD and METHOD FOR dispatch / CPython WASI',
        'en.wikipedia.org/wiki/Lagoona_(programming_language)',
        [
            (
                'MODULE Shapes;\n'
                'IMPORT Out;\n'
                'MESSAGE Area(scale: INTEGER): INTEGER;\n'
                'TYPE\n'
                '  Rect = RECORD w, h: INTEGER END;\n'
                '  Square = RECORD s: INTEGER END;\n'
                'VAR r: Rect; q: Square;\n'
                'METHOD Area FOR Rect(scale: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  RETURN self.w * self.h * scale\n'
                'END Area;\n'
                'METHOD Area FOR Square(scale: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  RETURN self.s * self.s * scale\n'
                'END Area;\n'
                'BEGIN\n'
                '  r.w := 3; r.h := 4; q.s := 5;\n'
                '  Out.Int(r.Area(2), 0); Out.String(","); Out.Int(q.Area(1), 0); Out.Ln\n'
                'END Shapes.\n',
                '24,25\n',
            ),
            (
                'MODULE LoopSum;\n'
                'IMPORT Out;\n'
                'VAR i, sum: INTEGER;\n'
                'BEGIN\n'
                '  sum := 0;\n'
                '  FOR i := 1 TO 10 BY 2 DO\n'
                '    sum := sum + i\n'
                '  END;\n'
                '  Out.String("sum="); Out.Int(sum, 0); Out.Ln\n'
                'END LoopSum.\n',
                'sum=25\n',
            ),
            (
                'MODULE ProcTest;\n'
                'IMPORT Out;\n'
                'PROCEDURE Fib(n: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  IF n <= 1 THEN RETURN n ELSE RETURN Fib(n - 1) + Fib(n - 2) END\n'
                'END Fib;\n'
                'BEGIN\n'
                '  Out.Int(Fib(7), 0); Out.Ln\n'
                'END ProcTest.\n',
                '13\n',
            ),
            (
                emit_lagoona('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'MODULE Bad; BEGIN Out.Int(missing, 0) END Other.\n',
    ),
    'lido62007': (
        'LIDO',
        'Eli/LIGA attribute grammar with RULE, SYMBOL inheritance, SYNT/INH dependency resolution and printf / CPython WASI',
        'eli-project.sourceforge.net/elionline/lidoref_toc.html',
        [
            (
                '// @tree (Prog (Add (Num 10) (Mul (Num 3) (Num 4))))\n'
                'ATTR val: int;\n'
                'RULE: Prog ::= Add COMPUTE\n'
                '  printf("val=%d\\n", Add.val);\n'
                'END;\n'
                'RULE: Add ::= Num Mul COMPUTE\n'
                '  Add.val = Num.val + Mul.val;\n'
                'END;\n'
                'RULE: Mul ::= Num Num COMPUTE\n'
                '  Mul.val = Num[1].val * Num[2].val;\n'
                'END;\n'
                'RULE: Num ::= INT COMPUTE\n'
                '  Num.val = INT.val;\n'
                'END;\n',
                'val=22\n',
            ),
            (
                '// @tree (Top (Mid (Leaf)))\n'
                'CLASS SYMBOL Tagged COMPUTE\n'
                '  SYNT.tag = 99;\n'
                'END;\n'
                'TREE SYMBOL Top INHERITS Tagged END;\n'
                'RULE: Top ::= Mid COMPUTE\n'
                '  Mid.depth = 1;\n'
                'END;\n'
                'RULE: Mid ::= Leaf COMPUTE\n'
                '  Leaf.depth = Mid.depth + 1;\n'
                'END;\n'
                'RULE: Leaf ::= COMPUTE\n'
                '  printf("d=%d tag=%d\\n", Leaf.depth, INCLUDING(Top.tag));\n'
                'END;\n',
                'd=2 tag=99\n',
            ),
            (
                'RULE: Root ::= COMPUTE\n'
                '  SYNT.a = 6;\n'
                '  SYNT.b = 7;\n'
                '  printf("prod=%d\\n", THIS.c) <- THIS.c;\n'
                '  SYNT.c = THIS.a * THIS.b;\n'
                'END;\n',
                'prod=42\n',
            ),
            (
                emit_lido('a"b\\c\nd\n%s\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\n%s\nZ',
            ),
        ],
        'RULE: Root ::= COMPUTE SYNT.a = THIS.b; SYNT.b = THIS.a; END;\n',
    ),
    'lotus12362007': (
        'Lotus 123 Macro Scripting',
        'Lotus 1-2-3 cell/named-range macro VM with {LET}, {FOR}, {IF}, {BRANCH}, @SUM and {WRITE} / CPython WASI',
        'rosettacode.org/wiki/Category:Lotus_123_Macro_Scripting',
        [
            (
                '\\0: {LET total, 0}~ {FOR idx, 1, 5, 1, ADD_IT}\n'
                '{WRITELN "total=" & total}\n'
                '{QUIT}\n'
                'ADD_IT: {LET total, total + idx * 2}~\n'
                '{RETURN}\n',
                'total=30\n',
            ),
            (
                '\\0: {LET x, 12}~ {LET y, 8}~\n'
                '{IF x>y}{BRANCH BIGGER}\n'
                '{WRITELN "small"}\n'
                '{QUIT}\n'
                'BIGGER: {WRITELN "sum=" & @SUM(x, y, 5)}\n'
                '{QUIT}\n',
                'sum=25\n',
            ),
            (
                '\\0: {LET n, 1}~\n'
                'LOOP: {IF n>4}{BRANCH DONE}\n'
                '{WRITE n & ","}\n'
                '{LET n, n+1}~\n'
                '{BRANCH LOOP}\n'
                'DONE: {WRITELN "ok"}\n',
                '1,2,3,4,ok\n',
            ),
            (
                emit_lotus123('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '\\0: {BRANCH MISSING}\n',
    ),
    'metoo62007': (
        'me too',
        'Henderson & Minkowitz executable VDM/LispKit specification language with set/seq/map, comprehensions and eval / CPython WASI',
        'foldoc.org/me+too',
        [
            (
                'add_item(x, s) == if x member s then s else s union {x}\n'
                'eval add_item(4, {1, 2, 3} inter {2, 3, 4})\n',
                '{2, 3, 4}\n',
            ),
            (
                'evens == {x * 2 | x <- {1, 2, 3, 4}, x mod 2 = 0}\n'
                'm == {1 -> 10, 2 -> 20}\n'
                'eval evens\n'
                'eval dom(m) union rng(m)\n',
                '{4, 8}\n{1, 2, 10, 20}\n',
            ),
            (
                'rev(s) == if len(s) = 0 then [] else rev(tl(s)) ++ [hd(s)]\n'
                'eval rev([10, 20, 30])\n',
                '[30, 20, 10]\n',
            ),
            (
                emit_metoo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'eval hd([])\n',
    ),
    'pari62007': (
        'Pari',
        'PARI/GP number-theory CAS with forprime, vecsort, factor, isprime, fibonacci and printf/print1 / CPython WASI',
        'en.wikipedia.org/wiki/PARI/GP',
        [
            (
                'forprime(p=2, 15, print1(p, ","));\n'
                'print("");\n',
                '2,3,5,7,11,13,\n',
            ),
            (
                'v = [4, 1, 3, 1, 2];\n'
                's = vecsort(v, , 1);\n'
                'print("s=", s, " fib=", fibonacci(10));\n',
                's=[1, 2, 3, 4] fib=55\n',
            ),
            (
                'f(n) = { local(a); a = factor(n); return(length(a)) };\n'
                'printf("nf=%d p=%d\\n", f(360), isprime(97));\n',
                'nf=3 p=1\n',
            ),
            (
                emit_pari('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'print(1 / 0);\n',
    ),
    'plsii62007': (
        'PL/S-II',
        'IBM PL/S-II systems programming language with PROC, DCL, DO loops, IF/THEN/ELSE and PUT EDIT/SKIP / CPython WASI',
        'pldb.io/concepts/pl-s-ii.html',
        [
            (
                'CALC: PROC OPTIONS(MAIN);\n'
                '  DCL (I, SUM) FIXED BIN(31) INIT(0);\n'
                '  DO I = 1 TO 6;\n'
                '    IF I ^= 3 THEN SUM = SUM + I;\n'
                '  END;\n'
                '  PUT EDIT(\'SUM=\', SUM) (A, F(2), SKIP);\n'
                'END CALC;\n',
                'SUM=18\n',
            ),
            (
                'FACTORIAL: PROC(N) RETURNS(FIXED BIN(31));\n'
                '  DCL N FIXED BIN(31);\n'
                '  IF N <= 1 THEN RETURN(1);\n'
                '  RETURN(N * FACTORIAL(N - 1));\n'
                'END FACTORIAL;\n'
                'MAIN_P: PROC OPTIONS(MAIN);\n'
                '  PUT EDIT(\'5!=\', FACTORIAL(5)) (A, F(3), SKIP);\n'
                'END MAIN_P;\n',
                '5!=120\n',
            ),
            (
                'WLOOP: PROC OPTIONS(MAIN);\n'
                '  DCL K FIXED BIN(31) INIT(1);\n'
                '  DO WHILE(K <= 3);\n'
                '    PUT EDIT(K) (F(1));\n'
                '    K = K + 1;\n'
                '  END;\n'
                '  PUT SKIP;\n'
                'END WLOOP;\n',
                '123\n',
            ),
            (
                emit_plsii("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'BAD: PROC OPTIONS(MAIN); X = 1; END OTHER;\n',
    ),
    'polytoil62007': (
        'PolyTOIL',
        'Kim Bruce polymorphic OOP language with MyType covariant self-typing, binary methods and write / CPython WASI',
        'pldb.io/concepts/polytoil.html',
        [
            (
                'class Point = object\n'
                '  val mutable x: Int := 0;\n'
                '  val mutable y: Int := 0;\n'
                '  method getX(): Int = x;\n'
                '  method getY(): Int = y;\n'
                '  method moveTo(nx: Int, ny: Int): MyType = begin x := nx; y := ny; self end;\n'
                '  method samePos(other: MyType): Bool = (x = other.getX()) & (y = other.getY());\n'
                'end;\n'
                'class ColorPoint extends Point = object\n'
                '  val mutable c: String := "red";\n'
                '  method setColor(nc: String): MyType = begin c := nc; self end;\n'
                '  method getColor(): String = c;\n'
                'end;\n'
                'val a := new ColorPoint.moveTo(3, 4).setColor("blue");\n'
                'val b := new ColorPoint.moveTo(3, 4);\n'
                'writeln(a.getColor() ++ ":" ++ toString(a.samePos(b)));\n',
                'blue:true\n',
            ),
            (
                'val mutable i := 1;\n'
                'val mutable s := 0;\n'
                'while i <= 5 do begin s := s + i; i := i + 1 end;\n'
                'writeln("s=" ++ toString(s));\n',
                's=15\n',
            ),
            (
                'class Counter = object\n'
                '  val mutable n: Int := 10;\n'
                '  method inc(d: Int): MyType = begin n := n + d; self end;\n'
                '  method valOf(): Int = n;\n'
                'end;\n'
                'val c := new Counter.inc(5).inc(7);\n'
                'writeln(c.valOf());\n',
                '22\n',
            ),
            (
                emit_polytoil('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'class P = object val x: Int := 1; method setX(v: Int): Int = begin x := v; x end; end;\nnew P.setX(2);\n',
    ),
    'qsystems62007': (
        'Q-systems',
        'Colmerauer Q-graph ordered-tree rewriting formalism with == rules, * variables and WRITE / CPython WASI',
        'en.wikipedia.org/wiki/Q-systems',
        [
            (
                'INPUT Det(the) + N(cat) + V(runs);\n'
                'TREATMENT parse:\n'
                '  Det(D*) + N(W*) == NP(Det(D*), N(W*));\n'
                '  NP(A*, B*) + V(Y*) == S(NP(A*, B*), VP(V(Y*)));\n'
                'END;\n'
                'WRITELN(QGRAPH);\n',
                'S(NP(Det(the), N(cat)), VP(V(runs)))\n',
            ),
            (
                'INPUT AIRPORT;\n'
                'AIRPORT == N(AIRPORT, /, C, LOC);\n'
                'N(W*, /, C, LOC) == NOUN(W*, LOC) [W* /= TRAIN];\n'
                'WRITELN(QGRAPH);\n',
                'NOUN(AIRPORT, LOC)\n',
            ),
            (
                'INPUT A(1) + B(2) + A(1);\n'
                'TREATMENT reduce:\n'
                '  A(X*) + B(Y*) + A(X*) == PAIR(X*, Y*);\n'
                'END;\n'
                'WRITELN(QGRAPH);\n',
                'PAIR(1, 2)\n',
            ),
            (
                emit_qsystems('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'INPUT A + B; TREATMENT bad: A == X*; END;\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62007a.py', k], tests, ref)
