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


def _abc80_emit_text(parts, s, lno):
    for chunk in _chunk(s):
        items = []
        buf = []

        def flush():
            if buf:
                items.append('"' + ''.join(buf) + '"')
                buf.clear()

        for ch in chunk:
            o = ord(ch)
            if ch == '"' or o < 32 or o >= 127:
                flush()
                items.append(f'CHR$({o})')
            else:
                buf.append(ch)
        flush()
        if items:
            parts.append(f'{lno} PRINT ' + ';'.join(items) + ';\n')
            lno += 10
    return lno


def emit_abc80(raw):
    left, right = raw.split(D)
    parts = []
    lno = 10
    lno = _abc80_emit_text(parts, left, lno)
    parts.append(f'{lno} PRINT "{D}";\n')
    lno += 10
    lno = _abc80_emit_text(parts, right, lno)
    parts.append(f'{lno} END\n')
    return _make_source(raw, ''.join(parts), 'abc8060057')


def _actiii_emit_text(parts, s):
    for chunk in _chunk(s):
        buf = []

        def flush():
            if buf:
                parts.append("daprt'" + ''.join(buf) + "''\n")
                buf.clear()

        for ch in chunk:
            o = ord(ch)
            if ch == '\n':
                flush()
                parts.append("cr''\n")
            elif ch == "'" or o < 32 or o >= 127:
                flush()
                parts.append(f"cprt'{o}''\n")
            else:
                buf.append(ch)
        flush()


def emit_actiii(raw):
    left, right = raw.split(D)
    parts = []
    _actiii_emit_text(parts, left)
    parts.append(f"daprt'{D}''\n")
    _actiii_emit_text(parts, right)
    parts.append("stop''\n")
    return _make_source(raw, ''.join(parts), 'actiii60057')


def emit_alfl(raw):
    left, right = raw.split(D)
    exprs = ['"' + _esc_dq(c) + '"' for c in _chunk(left)]
    exprs.append('"' + D + '"')
    exprs.extend('"' + _esc_dq(c) + '"' for c in _chunk(right))
    body = ' ++ '.join(exprs)
    return _make_source(raw, f'let msg = {body} in put msg\n', 'alfl60057')


def emit_amle(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('TYPE("' + _esc_dq(c) + '");\n')
    parts.append('TYPE("' + D + '");\n')
    for c in _chunk(right):
        parts.append('TYPE("' + _esc_dq(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'amle60057')


def emit_asdl(raw):
    left, right = raw.split(D)
    parts = ['module Emit {\n  chunk = Text(string data)\n}\n']
    for c in _chunk(left):
        parts.append('emit(Text("' + _esc_dq(c) + '").data);\n')
    parts.append('emit(Text("' + D + '").data);\n')
    for c in _chunk(right):
        parts.append('emit(Text("' + _esc_dq(c) + '").data);\n')
    return _make_source(raw, ''.join(parts), 'asdl60057')


def emit_bir(raw):
    left, right = raw.split(D)
    parts = ['init\n']
    for c in _chunk(left):
        parts.append('push "' + _esc_dq(c) + '"\nemit\n')
    parts.append('push "' + D + '"\nemit\n')
    for c in _chunk(right):
        parts.append('push "' + _esc_dq(c) + '"\nemit\n')
    parts.append('exit\n')
    return _make_source(raw, ''.join(parts), 'bir60057')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'abc8060057': emit_abc80,
    'actiii60057': emit_actiii,
    'alfl60057': emit_alfl,
    'amle60057': emit_amle,
    'asdl60057': emit_asdl,
    'bir60057': emit_bir,
}


SPECS = {
    'abc8060057': (
        'ABC 80',
        'Luxor ABC 80 semi-compiling BASIC (% int, $ str, DEF FN, READ/DATA, GOSUB) / CPython WASI',
        'https://en.wikipedia.org/wiki/ABC_80',
        [
            (
                '10 DEF FNS(X) = X * X + 1\n'
                '20 S% = 0\n'
                '30 FOR I% = 1 TO 4 : S% = S% + FNS(I%) : NEXT I%\n'
                '40 PRINT "SUM=";S%\n'
                '50 END\n',
                'SUM=34\n',
            ),
            (
                '10 READ A$, N%\n'
                '20 DATA "ABC80", 3\n'
                '30 GOSUB 100\n'
                '40 END\n'
                '100 PRINT LEFT$(A$, N%);"-";LEN(A$)\n'
                '110 RETURN\n',
                'ABC-5\n',
            ),
            (
                '10 DIM A%(3)\n'
                '20 FOR K% = 0 TO 3 : A%(K%) = K% * 10 : NEXT K%\n'
                '30 IF A%(2) = 20 THEN ? "OK:";A%(3)\n'
                '40 END\n',
                'OK:30\n',
            ),
            (
                '10 X = 5.7\n'
                '20 I% = X\n'
                '30 ON I% - 3 GOTO 50, 60\n'
                '50 PRINT "BRANCH1" : END\n'
                '60 PRINT "BRANCH2" : END\n',
                'BRANCH2\n',
            ),
        ],
        [
            'PRINT "NO LINE NUMBER"\n',
            '10 GOTO 999\n',
        ],
    ),
    'actiii60057': (
        'ACT-III',
        'LGP-30 apostrophe-delimited algebraic compiler (dim, flo/unflo, reverse ; assign, daprt/iprt/cr) / CPython WASI',
        'https://pldb.io/concepts/act-iii.html',
        [
            (
                "s1'dim'a'10''\n"
                "5';'j''\n"
                "0'flo'j';'d.''\n"
                "s3'sqrt'16';'sqrd.''\n"
                "1'unflo'sqrd.'i/'2';'r''\n"
                "daprt'r'=''2000'iprt'r''cr''\n"
                "stop''\n",
                'r=2\n',
            ),
            (
                "1';'i''\n"
                "0';'sum''\n"
                "s1'sum+i';'sum''\n"
                "i+1';'i''\n"
                "if'i'<='5's1''\n"
                "daprt's'u'm'=''iprt'sum''cr''\n"
                "stop''\n",
                'sum=15\n',
            ),
            (
                "s1'dim'v'5''\n"
                "10';'v'1''\n"
                "25';'v'2''\n"
                "v'1+v'2';'tot''\n"
                "use's10''\n"
                "stop''\n"
                "s10'daprt't'o't'=''iprt'tot''cr''\n"
                "ret''\n",
                'tot=35\n',
            ),
            (
                "daprt'h'i''cprt'33''cr''\n"
                "rdxit's99''\n",
                'hi!\n',
            ),
        ],
        [
            "daprt'unclosed\n",
            "unknown'cmd''\n",
        ],
    ),
    'alfl60057': (
        'Alfl',
        'Paul Hudak Yale lazy functional equation language (letrec, pattern matching, thunks, list generators) / CPython WASI',
        'https://foldoc.org/ALFL',
        [
            (
                '| Factorial via equation pattern matching\n'
                'letrec\n'
                '  fact 0 = 1;\n'
                '  fact n = n * fact (n - 1);\n'
                'in fact 6\n',
                '720\n',
            ),
            (
                '| Infinite stream + lazy take + list generator\n'
                'letrec\n'
                '  from n = n : from (n + 1);\n'
                '  take_n 0 xs = nil;\n'
                '  take_n n (x : xs) = x : take_n (n - 1) xs;\n'
                'in [x * x | x <- take_n 6 (from 1), (x rem 2) == 1]\n',
                '[1, 9, 25]\n',
            ),
            (
                'letrec\n'
                '  fold f acc nil = acc;\n'
                '  fold f acc (x : xs) = fold f (f acc x) xs;\n'
                'in fold (\\a b -> a + b) 0 (map (\\x -> x * 2) [1, 2, 3, 4])\n',
                '20\n',
            ),
            (
                'let\n'
                '  greeting = "ALFL" ++ "!" ++ "\\n";\n'
                'in put greeting\n',
                'ALFL!\n',
            ),
        ],
        [
            'let x = 1 in unknown_var',
            'let f 0 = 1 in f 2',
        ],
    ),
    'amle60057': (
        'AML/E',
        'IBM A Manufacturing Language/Entry robotics procedural language (SUBR, MOVE/DMOVE, <...> vectors) / CPython WASI',
        'https://en.wikipedia.org/wiki/A_Manufacturing_Language',
        [
            (
                '-- Peg insertion kinematic simulation\n'
                'PICKUP: SUBR(POS, DELTA);\n'
                '  MOVE(<1, 2, 3>, POS + DELTA);\n'
                '  DMOVE(3, -1.5);\n'
                '  RETURN(QPOS(<1, 2, 3>));\n'
                'END;\n'
                'RES: PICKUP(<10, 20, 5>, <1, 2, 3>);\n'
                'PRINT(RES);\n',
                '<11, 22, 6.5>\n',
            ),
            (
                'TRY_GRASP: SUBR(D, TRIES);\n'
                '  IF TRIES LT 1 THEN RETURN(\'NONE\');\n'
                '  IF D GT 0 THEN BEGIN\n'
                '    G: GRASP(D);\n'
                '    RETURN(G);\n'
                '  END;\n'
                '  RETURN(TRY_GRASP(D + 2, TRIES - 1));\n'
                'END;\n'
                'PRINT(TRY_GRASP(0, 2), QPOS(GRIPPER));\n',
                'OK 2\n',
            ),
            (
                'SUM: 0;\n'
                'I: 1;\n'
                'WHILE I LE 5 DO\n'
                '  SUM: SUM + I * I;\n'
                '  I: I + 1;\n'
                'END;\n'
                'PRINT(SUM);\n',
                '55\n',
            ),
            (
                'V: <4, 8, 12>;\n'
                'TYPE("V2=", V(2), "\\n");\n',
                'V2=8\n',
            ),
        ],
        [
            'MOVE(1);',
            'PRINT(UNDEF_VAR);',
        ],
    ),
    'asdl60057': (
        'ASDL',
        'Zephyr Abstract Syntax Description Language (ADT schemas, ?/*, typed AST construction, binary pickle) / CPython WASI',
        'https://www.cs.princeton.edu/~appel/papers/asdl97.pdf',
        [
            (
                'module Expr {\n'
                '  expr = Num(int val)\n'
                '       | Add(expr left, expr right)\n'
                '       | Block(expr* body, identifier? tag)\n'
                '}\n'
                'let ast = Block([Num(10), Add(Num(20), Num(12))], "main");\n'
                'println(pretty(ast));\n',
                "Block(body=[Num(val=10), Add(left=Num(val=20), right=Num(val=12))], tag='main')\n",
            ),
            (
                'module Tree {\n'
                '  node = Leaf(int n) | Pair(node a, node b)\n'
                '}\n'
                'let t = Pair(Leaf(-3), Leaf(42));\n'
                'let hex = pickle(t);\n'
                'let t2 = unpickle(node, hex);\n'
                'println(pretty(t2));\n',
                'Pair(a=Leaf(n=-3), b=Leaf(n=42))\n',
            ),
            (
                'module Stmt {\n'
                '  stmt = Assign(identifier target, int value) attributes (int line)\n'
                '}\n'
                'let s = Assign("x", 99, 12);\n'
                'println(s.target, s.value, s.line);\n',
                'x 99 12\n',
            ),
            (
                'module Out {\n'
                '  item = Text(string data)\n'
                '}\n'
                'emit(Text("ASDL-OK\\n").data);\n',
                'ASDL-OK\n',
            ),
        ],
        [
            'module Bad { t = A(int x) }\nlet v = A("wrong_type");\n',
            'no_module_header();',
        ],
    ),
    'bir60057': (
        'B-IR',
        'Byte-encoded Intent Representation / TBIR stack-label IR (init, fetch, emit, loop) / CPython WASI',
        'https://articles.imjasonh.com/llm-programming-language.md',
        [
            (
                '# Stream copy loop per B-IR / TBIR spec\n'
                '@input "Hello B-IR!\\n"\n'
                'init\n'
                ':loop\n'
                '  fetch\n'
                '  emit\n'
                '  loop loop\n'
                'exit\n',
                'Hello B-IR!\n',
            ),
            (
                '# Iterative factorial of 5 on stack\n'
                'init\n'
                'push 5\n'
                'push 1\n'
                ':fact\n'
                '  over\n'
                '  jz done\n'
                '  over\n'
                '  mul\n'
                '  swap\n'
                '  push 1\n'
                '  sub\n'
                '  swap\n'
                '  jmp fact\n'
                ':done\n'
                '  emiti\n'
                '  pop\n'
                '  push "\\n"\n'
                '  emit\n'
                'exit\n',
                '120\n',
            ),
            (
                'init\n'
                'push 65\n'
                'dup\n'
                'push 1\n'
                'add\n'
                'swap\n'
                'emit\n'
                'emit\n'
                'push "\\n"\n'
                'emit\n'
                'exit\n',
                'AB\n',
            ),
            (
                'init\n'
                'push 10\n'
                'push 3\n'
                'mod\n'
                'emiti\n'
                'push ":"\n'
                'emit\n'
                'push 7\n'
                'push 4\n'
                'gt\n'
                'emiti\n'
                'exit\n',
                '1:1',
            ),
        ],
        [
            'init\nemit\nexit\n',
            'init\nbad_opcode\nexit\n',
        ],
    ),
}

labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
bad = {k: v[4] for k, v in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60057a.py', k], tests, ref)
