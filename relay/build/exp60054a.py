D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    if not s:
        return ''
    # Fast path when no special characters exist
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


def emit_aldwych(raw):
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append('.fwrite("' + _esc_dq(ch) + '")')
    calls.append('.fwrite("' + D + '")')
    for ch in _chunk(right):
        calls.append('.fwrite("' + _esc_dq(ch) + '")')
    text = 'main == Screen <- aio\\stdio(), Screen\n  ' + '\n  '.join(calls) + ';\n'
    return _make_source(raw, text, 'aldwych60054')


def emit_ambits(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for ch in _chunk(left):
        parts.append('  PRINT("' + _esc_dq(ch) + '");\n')
    parts.append('  PRINT("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  PRINT("' + _esc_dq(ch) + '");\n')
    parts.append('END.\n')
    return _make_source(raw, ''.join(parts), 'ambits60054')


def emit_art(raw):
    left, right = raw.split(D)
    args = []
    for ch in _chunk(left):
        args.append('"' + _esc_dq(ch) + '"')
    args.append('"' + D + '"')
    for ch in _chunk(right):
        args.append('"' + _esc_dq(ch) + '"')
    text = '(defrule emit-table\n  =>\n  (printout t\n    ' + '\n    '.join(args) + '))\n(run)\n'
    return _make_source(raw, text, 'art60054')


def _augment_emit_chunk(lbl, s):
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
    return f"      WRITE (6, {lbl}){args_str}\n{lbl:5d} FORMAT({','.join(fmt_items)})\n"


def emit_augment(raw):
    left, right = raw.split(D)
    parts = ['      PROGRAM EMIT\n']
    lbl = 100
    for ch in _chunk(left):
        parts.append(_augment_emit_chunk(lbl, ch))
        lbl += 1
    parts.append(f"      WRITE (6, {lbl})\n{lbl:5d} FORMAT('{D}',$)\n")
    lbl += 1
    for ch in _chunk(right):
        parts.append(_augment_emit_chunk(lbl, ch))
        lbl += 1
    parts.append('      END\n')
    return _make_source(raw, ''.join(parts), 'augment60054')


def emit_beads(raw):
    if not raw.endswith('\n'):
        raise ValueError('beads-lang log requires trailing LF')
    body = raw[:-1]
    left, right = body.split(D)
    parts = ['"' + _esc_dq(ch) + '"' for ch in _chunk(left)]
    parts.append('"' + D + '"')
    parts.extend('"' + _esc_dq(ch) + '"' for ch in _chunk(right))
    text = "beads 1 program 'Emit'\ncalc main_init\n    log " + ' & '.join(parts) + '\n'
    return _make_source(raw, text, 'beads60054')


def emit_brisk(raw):
    left, right = raw.split(D)
    parts = ['putStr "' + _esc_dq(ch) + '"' for ch in _chunk(left)]
    parts.append('putStr "' + D + '"')
    parts.extend('putStr "' + _esc_dq(ch) + '"' for ch in _chunk(right))
    text = 'main = ' + ' >> '.join(parts) + '\n'
    return _make_source(raw, text, 'brisk60054')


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
    'aldwych60054': emit_aldwych,
    'ambits60054': emit_ambits,
    'art60054': emit_art,
    'augment60054': emit_augment,
    'beads60054': emit_beads,
    'brisk60054': emit_brisk,
}


SPECS = {
    'aldwych60054': (
        'Aldwych',
        'Concurrent single-writer single-assignment rules, stream matching (? / /?) and aio\\stdio fwrite / CPython WASI',
        'pldb.io/concepts/aldwych.html',
        [
            (
                'main == Screen <- aio\\stdio(),\n'
                '  Screen.fwrite("Sum=" > +z > "\\n"),\n'
                '  x <- 19,\n'
                '  y <- 23,\n'
                '  z <- x + y;\n',
                'Sum=42\n',
            ),
            (
                '#ordmerge(in1, in2) -> out {\n'
                '  in1 = $ | out <- in2 ;\n'
                '  in2 = $ | out <- in1 ;\n'
                '  in1?m1, in2/?m2, m1 <= m2 | ordmerge(in1, in2) -> rest, out <- cons(m1, rest) ;\n'
                '  in1/?m1, in2?m2, m2 < m1 | ordmerge(in1, in2) -> rest, out <- cons(m2, rest) ;\n'
                '}\n'
                'main == Screen <- aio\\stdio(),\n'
                '  ordmerge([1, 4, 7], [2, 3, 8]) -> merged,\n'
                '  Screen.fwrite(toString(merged) > +"\\n");\n',
                '[1, 2, 3, 4, 7, 8]\n',
            ),
            (
                'inc(x) -> y { y <- x + 1 }\n'
                'sq(x) -> y { y <- x * x }\n'
                'main == Screen <- aio\\stdio(),\n'
                '  sq(inc(5)) -> r,\n'
                '  Screen.fwrite("sq(inc(5))=" > +r > "\\n");\n',
                'sq(inc(5))=36\n',
            ),
            (
                emit_aldwych('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'main == x <- 1, x <- 2;\n',
    ),
    'ambits60054': (
        'AMBIT/S',
        'Christensen ALGOL-like string and balanced parenthesized-tree pattern matching, POINTER and EXIST / CPython WASI',
        'en.wikipedia.org/wiki/AMBIT',
        [
            (
                'BEGIN\n'
                '  COMMENT Algebraic zero-identity simplification on parenthesized trees;\n'
                '  DATA "((a + 0) * (b + 0))";\n'
                '  WHILE EXIST((?x + 0)) DO\n'
                '    (?x + 0) ~ ?x;\n'
                '  PRINT(WORKSPACE, "\\n");\n'
                'END.\n',
                '(a * b)\n',
            ),
            (
                'BEGIN\n'
                '  POINTER p;\n'
                '  DATA "( .p x y z )";\n'
                '  LOOP_STEP:\n'
                '  IF EXIST(( $pre .p ?h $post )) THEN\n'
                '    ( $pre .p ?h $post ) ~ ( $pre ?h .p $post )\n'
                '  ELSE\n'
                '    GOTO DONE;\n'
                '  IF EXIST(( $pre .p ?a ?b $post )) THEN GOTO LOOP_STEP;\n'
                '  DONE:\n'
                '  PRINT(WORKSPACE, "\\n");\n'
                'END.\n',
                '(x y .p z)\n',
            ),
            (
                'BEGIN\n'
                '  DATA "(mul (add 2 3) 4)";\n'
                '  (mul (add ?a ?b) ?c) ~ (add (mul ?a ?c) (mul ?b ?c));\n'
                '  PRINT(WORKSPACE, "\\n");\n'
                'END.\n',
                '(add (mul 2 4) (mul 3 4))\n',
            ),
            (
                emit_ambits('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BEGIN\n  DATA "((unbalanced";\nEND.\n',
    ),
    'art60054': (
        'ART',
        'Automated Reasoning Tool Lisp-syntax forward-chaining defrule, deffacts, defschema and printout / CPython WASI',
        'en.wikipedia.org/wiki/Automated_reasoning',
        [
            (
                '(deffacts init\n'
                '  (fact-step 5 1))\n'
                '(defrule step\n'
                '  ?f <- (fact-step ?n ?acc)\n'
                '  (test (> ?n 0))\n'
                '  =>\n'
                '  (retract ?f)\n'
                '  (assert (fact-step (- ?n 1) (* ?acc ?n))))\n'
                '(defrule done\n'
                '  (fact-step 0 ?acc)\n'
                '  =>\n'
                '  (printout t "5!=" ?acc crlf))\n'
                '(run)\n',
                '5!=120\n',
            ),
            (
                '(defschema item (name none) (qty 0))\n'
                '(deffacts stock\n'
                '  (item (name bolt) (qty 12))\n'
                '  (ready))\n'
                '(defrule report-low\n'
                '  (declare (salience 10))\n'
                '  (item (name ?n) (qty ?q))\n'
                '  (not (audited ?n))\n'
                '  =>\n'
                '  (assert (audited ?n))\n'
                '  (printout t ?n ":" ?q crlf))\n'
                '(run)\n',
                'bolt:12\n',
            ),
            (
                '(defrule loop-test\n'
                '  =>\n'
                '  (bind ?i 1)\n'
                '  (bind ?s 0)\n'
                '  (while (<= ?i 4) do\n'
                '    (bind ?s (+ ?s ?i))\n'
                '    (bind ?i (+ ?i 1)))\n'
                '  (if (= ?s 10) then (printout t "sum=" ?s crlf) else (printout t "err" crlf)))\n'
                '(run)\n',
                'sum=10\n',
            ),
            (
                emit_art('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(defrule broken (x) (printout t "no arrow"))\n',
    ),
    'augment60054': (
        'Augment',
        '1974 Crary & Yohe AUGMENT FORTRAN precompiler for nonstandard INTERVAL/COMPLEX arithmetic and WRITE/FORMAT / CPython WASI',
        'pldb.io/concepts/augment.html',
        [
            (
                '*DESCRIBE INTERVAL\n'
                '*END\n'
                '      PROGRAM IVDEMO\n'
                '      INTERVAL X, Y, Z\n'
                '      REAL W\n'
                '      X = [1.0, 2.0]\n'
                '      Y = [3.0, 4.0]\n'
                '      Z = X * Y - [1.0, 1.0]\n'
                '      W = WID(Z)\n'
                '      WRITE (6, 10) Z, W\n'
                '   10 FORMAT(\'Z=\', F4.1, \' W=\', F4.1)\n'
                '      END\n',
                'Z=[2.0, 7.0] W=5.0\n',
            ),
            (
                '      PROGRAM LOOPSUM\n'
                '      INTEGER I, S\n'
                '      S = 0\n'
                '      DO 20 I = 1, 5\n'
                '      IF (I .GT. 2) S = S + I\n'
                '   20 CONTINUE\n'
                '      WRITE (6, 30) S\n'
                '   30 FORMAT(\'S=\', I2)\n'
                '      END\n',
                'S=12\n',
            ),
            (
                '      PROGRAM CPLX\n'
                '      COMPLEX A, B, C\n'
                '      A = (1.0, 2.0)\n'
                '      B = (3.0, -1.0)\n'
                '      C = A * B\n'
                '      WRITE (6, 40) REAL(C), AIMAG(C)\n'
                '   40 FORMAT(\'C=(\', F3.1, \',\', F3.1, \')\')\n'
                '      END\n',
                'C=(5.0,5.0)\n',
            ),
            (
                emit_augment("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        '      PROGRAM BAD\n      INTERVAL A, B, C\n      A = [1.0, 2.0]\n      B = [-1.0, 1.0]\n      C = A / B\n      END\n',
    ),
    'beads60054': (
        'beads-lang',
        'Edward de Jong Beads reactive State-Action-Model calc main_init, loop across/reps, & concat and log / CPython WASI',
        'beadslang.org',
        [
            (
                "beads 1 program 'Binary Digits'\n"
                'calc main_init\n'
                '    loop across:[5, 50, 9000] val:v\n'
                '        log to_str(v, base:2)\n',
                '101\n110010\n10001100101000\n',
            ),
            (
                "beads 1 program 'Powers'\n"
                'calc main_init\n'
                '    var acc = 0\n'
                '    loop reps:4 count:n\n'
                '        acc = acc + n ^ 2\n'
                '    if acc = 30\n'
                '        log "sum=" & to_str(acc)\n'
                '    else\n'
                '        log "bad"\n',
                'sum=30\n',
            ),
            (
                "beads 1 program 'Fib'\n"
                'calc fib(n)\n'
                '    if n <= 1\n'
                '        return n\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                'calc main_init\n'
                '    log "fib8=" & to_str(fib(8))\n',
                'fib8=21\n',
            ),
            (
                emit_beads('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        "beads 1 program 'Broken'\ncalc other\n    log 1\n",
    ),
    'brisk60054': (
        'Brisk',
        'Bristol lazy functional Haskell-like language with infinite streams, pattern matching, where/let and putStr / CPython WASI',
        'pldb.io/concepts/brisk.html',
        [
            (
                'fibs = 0 : 1 : zipWith (+) fibs (tail fibs)\n'
                'main = print (take 8 fibs)\n',
                '[0,1,1,2,3,5,8,13]\n',
            ),
            (
                'qsort [] = []\n'
                'qsort (p:xs) = qsort [x | x <- xs, x < p] ++ [p] ++ qsort [x | x <- xs, x >= p]\n'
                'main = print (qsort [5, 1, 4, 2, 3])\n',
                '[1,2,3,4,5]\n',
            ),
            (
                'score xs = foldr (+) 0 (map (* 2) (filter (> 2) xs))\n'
                'main = putStrLn (show (score [1..5]))\n',
                '24\n',
            ),
            (
                emit_brisk('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'main = print (head [])\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60054a.py', k], tests, ref)
