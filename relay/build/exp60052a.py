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
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_aplus(raw):
    left, right = raw.split(D)
    parts = ['(load "init")\n']
    for ch in _chunk(left):
        parts.append('(write "' + _esc_dq(ch) + '")\n')
    parts.append('(write "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(write "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'aplus60052')


def emit_alcool(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('let _ = print_string "' + _esc_dq(ch) + '" ;;\n')
    parts.append('let _ = print_string "' + D + '" ;;\n')
    for ch in _chunk(right):
        parts.append('let _ = print_string "' + _esc_dq(ch) + '" ;;\n')
    if not parts:
        parts.append('let _ = print_string "" ;;\n')
    return _make_source(raw, ''.join(parts), 'alcool60052')


def emit_atoll(raw):
    left, right = raw.split(D)
    parts = []
    seq = 100
    for ch in _chunk(left):
        parts.append(f'{seq:05d} DISPLAY "' + _esc_dq(ch) + '"\n')
        seq += 100
    parts.append(f'{seq:05d} DISPLAY "' + D + '"\n')
    seq += 100
    for ch in _chunk(right):
        parts.append(f'{seq:05d} DISPLAY "' + _esc_dq(ch) + '"\n')
        seq += 100
    parts.append(f'{seq:05d} STOP\n')
    return _make_source(raw, ''.join(parts), 'atoll60052')


def emit_basel(raw):
    left, right = raw.split(D)
    parts = ['begin\n']
    for ch in _chunk(left):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('  write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  write("' + _esc_dq(ch) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'basel60052')


def emit_cassandre(raw):
    left, right = raw.split(D)
    parts = ['unit Emit(;);\nperm\n']
    for ch in _chunk(left):
        parts.append('  display("' + _esc_dq(ch) + '");\n')
    parts.append('  display("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  display("' + _esc_dq(ch) + '");\n')
    parts.append('pend\nuend\n')
    return _make_source(raw, ''.join(parts), 'cassandre60052')


def _cfd_emit_chunk(lbl, s):
    if not s:
        return ''
    fmt_items = []
    write_args = []
    buf = []

    def flush_buf():
        if buf:
            fmt_items.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush_buf()
            fmt_items.append('/')
        elif o < 32 or o >= 127:
            flush_buf()
            fmt_items.append('A1')
            write_args.append(f'CHAR({o})')
        else:
            buf.append(ch)
    flush_buf()
    fmt_items.append('$')
    args_str = ' ' + ', '.join(write_args) if write_args else ''
    return f"WRITE (6, {lbl}){args_str}\n{lbl} FORMAT({','.join(fmt_items)})\n"


def emit_cfd(raw):
    left, right = raw.split(D)
    parts = []
    lbl = 100
    for ch in _chunk(left):
        parts.append(_cfd_emit_chunk(lbl, ch))
        lbl += 1
    parts.append(f"WRITE (6, {lbl})\n{lbl} FORMAT('{D}',$)\n")
    lbl += 1
    for ch in _chunk(right):
        parts.append(_cfd_emit_chunk(lbl, ch))
        lbl += 1
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'cfd60052')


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
    'aplus60052': emit_aplus,
    'alcool60052': emit_alcool,
    'atoll60052': emit_atoll,
    'basel60052': emit_basel,
    'cassandre60052': emit_cassandre,
    'cfd60052': emit_cfd,
}

SPECS = {
    'aplus60052': (
        'A++',
        'Loczewski ARS (Abstraction, Reference, Synthesis) lambda calculus, define, closures and init primitives / CPython WASI',
        'en.wikipedia.org/wiki/A++',
        [
            (
                '(load "init")\n'
                '(define fac (lambda (n) (if (equaln n one) one (mult n (fac (sub n one))))))\n'
                '(print (fac 5))\n',
                '120\n',
            ),
            (
                '(define compose (lambda (f g) (lambda (x) (f (g x)))))\n'
                '(define inc (lambda (x) (add x 1)))\n'
                '(define sq (lambda (x) (mult x x)))\n'
                '(print ((compose sq inc) 4))\n',
                '25\n',
            ),
            (
                '(define p (cons 10 (cons 20 nil)))\n'
                '(write (add (car p) (car (cdr p))))\n',
                '30',
            ),
            (
                emit_aplus('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(define bad (lambda (x) missing_ref))\n(bad 1)\n',
    ),
    'alcool60052': (
        'Alcool-90',
        'Rouaix ML extension with safe run-time overloading, dictionary dispatch, dynamic/pack and let rec / CPython WASI',
        'foldoc.org/Alcool-90',
        [
            (
                'overload show : \'a -> string ;;\n'
                'overload show : int = fun n -> "int:" ^ (string_of_int n) ;;\n'
                'overload show : string = fun s -> "str:" ^ s ;;\n'
                'let describe x = show x ;;\n'
                'let _ = print_string ((describe 42) ^ "|" ^ (describe "ml")) ;;\n',
                'int:42|str:ml',
            ),
            (
                'let rec fact n = if n <= 1 then 1 else n * fact (n - 1) ;;\n'
                'overload comb : \'a -> int ;;\n'
                'let _ = overload comb : int = fun x -> fact x in print_int (comb 5) ;;\n'
                'let _ = print_newline () ;;\n',
                '120\n',
            ),
            (
                'overload measure : \'a -> int ;;\n'
                'overload measure : string = fun s -> 1 ;;\n'
                'overload measure : int = fun n -> n + 10 ;;\n'
                'let d = dynamic "ok" ;;\n'
                'let _ = print_int ((measure d) + (measure (pack 5 to int))) ;;\n',
                '16',
            ),
            (
                emit_alcool('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'overload show : int = fun n -> string_of_int n ;;\nlet _ = print_string (show true) ;;\n',
    ),
    'atoll60052': (
        'ATOLL',
        'NASA/IBM Saturn V Acceptance, Test Or Launch Language: stimulus APPLY, READ, VERIFY tolerances and GO TO / CPython WASI',
        'en.wikipedia.org/wiki/ATOLL',
        [
            (
                '00100 APPLY 40 TO S1_TANK_PRESS\n'
                '00200 READ S1_TANK_PRESS INTO P_VAL\n'
                '00300 VERIFY P_VAL WITHIN 35 TO 45 ELSE GO TO FAIL_SEQ\n'
                '00400 DISPLAY "STAGE1 GO P=", P_VAL, "\\n"\n'
                '00500 STOP\n'
                '00600 FAIL_SEQ:\n'
                '00700 ABORT "NO-GO"\n',
                'STAGE1 GO P=40\n',
            ),
            (
                '00100 SET T TO 3\n'
                '00200 LOOP:\n'
                '00300 DISPLAY "T-", T, " "\n'
                '00400 COMPUTE T = T - 1\n'
                '00500 WAIT 1\n'
                '00600 IF T > 0 THEN GO TO LOOP\n'
                '00700 DISPLAY "IGNITION TIME=", TIME, "\\n"\n'
                '00800 STOP\n',
                'T-3 T-2 T-1 IGNITION TIME=3\n',
            ),
            (
                '00100 APPLY 12 TO BUS_V\n'
                '00200 READ BUS_V INTO V\n'
                '00300 IF V < 24 THEN GO TO BOOST\n'
                '00400 DISPLAY "NOMINAL\\n"\n'
                '00500 STOP\n'
                '00600 BOOST:\n'
                '00700 COMPUTE V = V * 2 + 4\n'
                '00800 VERIFY V WITHIN 27 TO 29 ELSE ABORT\n'
                '00900 DISPLAY "RECOVERED V=", V, "\\n"\n'
                '01000 STOP\n',
                'RECOVERED V=28\n',
            ),
            (
                emit_atoll('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '00100 APPLY 10 TO SENSOR\n00200 READ SENSOR INTO X\n00300 VERIFY X WITHIN 20 TO 30 ELSE ABORT\n',
    ),
    'basel60052': (
        'BASEL',
        'Cheatham/Fischer/Jorrand 1968 ELF Base Language with loc references, val(), procedures and Algol-style loops / CPython WASI',
        'pldb.io/concepts/basel.html',
        [
            (
                'begin\n'
                '  int x := 10;\n'
                '  loc int p := loc(x);\n'
                '  proc add_to(r, d) begin\n'
                '    r <- val(r) + d;\n'
                '  end;\n'
                '  add_to(p, 32);\n'
                '  writeln("x=", x);\n'
                'end\n',
                'x=42\n',
            ),
            (
                'begin\n'
                '  int a := 84;\n'
                '  int b := 30;\n'
                '  while b != 0 do\n'
                '    int t := a % b;\n'
                '    a := b;\n'
                '    b := t;\n'
                '  od;\n'
                '  writeln(a);\n'
                'end\n',
                '6\n',
            ),
            (
                'begin\n'
                '  proc fib(n) begin\n'
                '    if n <= 1 then return n; else return fib(n - 1) + fib(n - 2); fi;\n'
                '  end;\n'
                '  int sum := 0;\n'
                '  for i := 1 to 6 do\n'
                '    sum := sum + fib(i);\n'
                '  od;\n'
                '  writeln(sum);\n'
                'end\n',
                '20\n',
            ),
            (
                emit_basel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'begin\n  int x := 5;\n  writeln(val(x));\nend\n',
    ),
    'cassandre60052': (
        'CASSANDRE',
        'Mermet & Lustman 1967 Grenoble RTL HDL with unit/uend, perm/pend, on clock/noc, states and <- register transfers / CPython WASI',
        'pldb.io/concepts/cassandre.html',
        [
            (
                'unit Counter(;);\n'
                'register C(3);\n'
                'on clock\n'
                '  C <- C + 1;\n'
                '  display(C, ",");\n'
                'noc\n'
                'uend\n'
                'simulate Counter cycles 4;\n',
                '0,1,2,3,',
            ),
            (
                'unit FSM(;);\n'
                'register ACC(8);\n'
                'state S0, S1, S2;\n'
                'initial S0;\n'
                'on clock\n'
                '  state S0:\n'
                '    ACC <- 10;\n'
                '    goto S1;\n'
                '  state S1:\n'
                '    ACC <- ACC + 5;\n'
                '    goto S2;\n'
                '  state S2:\n'
                '    display("ACC=", ACC, "\\n");\n'
                'noc\n'
                'uend\n'
                'simulate FSM cycles 3;\n',
                'ACC=15\n',
            ),
            (
                'unit Inc(a; y);\n'
                'signal a, y;\n'
                'perm\n'
                '  y <- a + 1;\n'
                'pend\n'
                'uend\n'
                'unit Top(;);\n'
                'register R(8);\n'
                'external Inc u1;\n'
                'perm\n'
                '  u1.a <- R;\n'
                'pend\n'
                'on clock\n'
                '  R <- u1.y;\n'
                '  display(R, " ");\n'
                'noc\n'
                'uend\n'
                'simulate Top cycles 3;\n',
                '0 1 2 ',
            ),
            (
                emit_cassandre('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'unit Bad(;);\nstate S0;\non clock\n  goto MISSING_STATE;\nnoc\nuend\nsimulate Bad cycles 1;\n',
    ),
    'cfd60052': (
        'CFD',
        'Stevens 1975 ILLIAC IV SIMD Fortran-like language with CU/PE memory, (*) vectors, PE masking and (* + k) routing / CPython WASI',
        'dl.acm.org/doi/10.1145/390015.808426',
        [
            (
                'PE INTEGER V(*)\n'
                'CU INTEGER A, B\n'
                'V(*) = * + 1\n'
                'IF (V(*) .GT. 3) V(*) = V(*) * 2\n'
                'A = V(1)\n'
                'B = V(4)\n'
                'WRITE (6, 10) A, B\n'
                "10 FORMAT('V1=', I1, ' V4=', I2)\n"
                'END\n',
                'V1=2 V4=10\n',
            ),
            (
                'PE INTEGER A(*), B(*)\n'
                'CU INTEGER I, S\n'
                'A(*) = *\n'
                'B(*) = A(* + 1)\n'
                'S = 0\n'
                'DO 20 I = 0, 3\n'
                '  S = S + B(I)\n'
                '20 CONTINUE\n'
                'WRITE (6, 30) S\n'
                "30 FORMAT('SUM=', I2)\n"
                'END\n',
                'SUM=10\n',
            ),
            (
                'PE REAL X(*)\n'
                'CU REAL R0, R1\n'
                'X(*) = 10.0\n'
                'IF (* .EQ. 0) THEN\n'
                '  X(*) = X(*) + 5.5\n'
                'ELSE\n'
                '  X(*) = X(*) - 2.5\n'
                'ENDIF\n'
                'R0 = X(0)\n'
                'R1 = X(1)\n'
                'WRITE (6, 40) R0, R1\n'
                "40 FORMAT(F4.1, ',', F3.1)\n"
                'END\n',
                '15.5,7.5\n',
            ),
            (
                emit_cfd("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'CU INTEGER X\nWRITE (6, 999) X\nEND\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60052a.py', k], tests, ref)
