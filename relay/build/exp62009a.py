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


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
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
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def dyn(d, k=None):
    return d


def emit_otter(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '").\n')
    parts.append('print("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'otter62009')


def emit_profit(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append("write('" + _esc_sq(ch) + "')")
    items.append("write('" + D + "')")
    for ch in _chunk(right):
        items.append("write('" + _esc_sq(ch) + "')")
    return _make_source(raw, '?- ' + ', '.join(items) + '.\n', 'profit62009')


def emit_mimola(raw):
    left, right = raw.split(D)
    parts = ['PROGRAM Emit;\nBEGIN\n']
    for ch in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('END.\n')
    return _make_source(raw, ''.join(parts), 'mimola62009')


def emit_mooz(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'mooz62009')


def emit_pooli(raw):
    left, right = raw.split(D)
    parts = ['CLASS Main\nBODY\n']
    for ch in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('OD\nEND\n')
    return _make_source(raw, ''.join(parts), 'pooli62009')


def emit_lowl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('  PR "' + _esc_dq(ch) + '"\n')
    parts.append('  PR "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  PR "' + _esc_dq(ch) + '"\n')
    parts.append('  HLT\n')
    return _make_source(raw, ''.join(parts), 'lowl62009')


def emit_perfectscript(raw):
    left, right = raw.split(D)
    parts = ['Application(WordPerfect)\n']
    for ch in _chunk(left):
        parts.append('Type("' + _esc_dq(ch) + '")\n')
    parts.append('Type("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('Type("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'perfectscript62009')


def emit_lambdaobliv(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('  print("' + _esc_dq(ch) + '")')
    items.append('  print("' + D + '")')
    for ch in _chunk(right):
        items.append('  print("' + _esc_dq(ch) + '")')
    return _make_source(raw, 'seq(\n' + ',\n'.join(items) + '\n)\n', 'lambdaobliv62009')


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
    'otter62009': emit_otter,
    'profit62009': emit_profit,
    'mimola62009': emit_mimola,
    'mooz62009': emit_mooz,
    'pooli62009': emit_pooli,
    'lowl62009': emit_lowl,
    'perfectscript62009': emit_perfectscript,
    'lambdaobliv62009': emit_lambdaobliv,
}

SPECS = {
    'otter62009': (
        'Otter',
        'McCune Otter FOL theorem prover: formula_list/list(usable)/list(sos), Skolemization/CNF, unification, and resolution refutation / CPython WASI',
        'https://semanticscholar.org/paper/7cc53381bfb1f0201a356f423e3df8e57fd56178',
        [
            (
                'set(auto).\n'
                'formula_list(usable).\n'
                '  all x (man(x) -> mortal(x)).\n'
                '  man(socrates).\n'
                'end_of_list.\n'
                'formula_list(sos).\n'
                '  -mortal(socrates).\n'
                'end_of_list.\n',
                'PROOF FOUND\n',
            ),
            (
                'list(usable).\n'
                '  -P(x, y) | Q(y, x).\n'
                '  P(a, b).\n'
                'end_of_list.\n'
                'list(sos).\n'
                '  -Q(b, a).\n'
                'end_of_list.\n',
                'PROOF FOUND\n',
            ),
            (
                'list(usable).\n'
                '  P(a).\n'
                'end_of_list.\n'
                'list(sos).\n'
                '  -P(b).\n'
                'end_of_list.\n',
                'SEARCH EXHAUSTED\n',
            ),
            (
                emit_otter('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'list(usable).\n  P(a).\n',
            'list(unknown_pool).\n  P(a).\nend_of_list.\n',
        ],
    ),
    'profit62009': (
        'ProFIT',
        'Erbach ProFIT: sort inheritance hierarchies, typed feature structures (Sort & feat!val), feature unification, and SLD Prolog resolution / CPython WASI',
        'https://semanticscholar.org/paper/7ceaffd3bfd58ee19a8634a1cd200c98c97921e4',
        [
            (
                'word > [noun, verb].\n'
                'agr > [sg, pl].\n'
                'agree(noun & num!N, verb & num!N).\n'
                '?- agree(X & num!sg, Y), write(X), write(\'|\'), write(Y), nl.\n',
                'noun&num!sg|verb&num!sg\n',
            ),
            (
                'entity > [person, org].\n'
                'person > [student, prof].\n'
                'has_role(student & dept!cs, ada).\n'
                '?- has_role(person & dept!D, Who), write(Who), write(\':\'), write(D), nl.\n',
                'ada:cs\n',
            ),
            (
                'append([], Ys, Ys).\n'
                'append([X|Xs], Ys, [X|Zs]) :- append(Xs, Ys, Zs).\n'
                '?- append([a, b], [c], R), write(R), nl.\n',
                '.(a,.(b,.(c,[])))\n',
            ),
            (
                emit_profit("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            'word > [noun, verb].\n?- noun & num!sg = verb & num!sg.\n',
            'foo(1).\n?- foo(2).\n',
        ],
    ),
    'mimola62009': (
        'MIMOLA',
        'Marwedel MIMOLA microprogramming language: PARBEGIN/PAREND simultaneous register transfers, bit shifts, CASE/WHILE, and WRITE / CPython WASI',
        'https://en.wikipedia.org/wiki/MIMOLA',
        [
            (
                'PROGRAM SwapCycle;\n'
                'DECLARE\n'
                '  VAR A, B: Bit(32);\n'
                'BEGIN\n'
                '  A := 10; B := 42;\n'
                '  PARBEGIN\n'
                '    A := B;\n'
                '    B := A;\n'
                '  PAREND;\n'
                '  WRITELN(A, ":", B);\n'
                'END.\n',
                '42:10\n',
            ),
            (
                'PROGRAM Alu;\n'
                'DECLARE\n'
                '  CONST BASE = 5;\n'
                '  VAR ACC, OP: Bit(32);\n'
                'BEGIN\n'
                '  OP := 2;\n'
                '  CASE OP OF\n'
                '    1: ACC := BASE shl 2;\n'
                '    2: ACC := (BASE shl 3) + 2;\n'
                '    ELSE ACC := 0;\n'
                '  END;\n'
                '  WRITELN("ACC=", ACC);\n'
                'END.\n',
                'ACC=42\n',
            ),
            (
                'PROGRAM Loop;\n'
                'DECLARE\n'
                '  VAR i, s: Bit(32);\n'
                'BEGIN\n'
                '  i := 1; s := 0;\n'
                '  WHILE i <= 5 DO\n'
                '  BEGIN\n'
                '    PARBEGIN s := s + i; i := i + 1; PAREND;\n'
                '  END;\n'
                '  WRITELN(s);\n'
                'END.\n',
                '15\n',
            ),
            (
                emit_mimola('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'PROGRAM Conflict;\nDECLARE VAR A: Bit(32);\nBEGIN\n  PARBEGIN A := 1; A := 2; PAREND;\nEND.\n',
            'PROGRAM BadVar;\nBEGIN\n  X := 1;\nEND.\n',
        ],
    ),
    'mooz62009': (
        'MooZ',
        'Meira & Cavalcanti MooZ object-oriented Z: CLASS, SUPERCLASS, INVARIANT, INIT, METHOD with PRE/POST checks / CPython WASI',
        'https://doi.org/10.1007/978-1-4471-3540-1_12',
        [
            (
                'CLASS Account\n'
                'PRIVATE\n'
                '  bal : Int;\n'
                'INVARIANT bal >= 0\n'
                'INIT bal := 100\n'
                'METHOD Deposit(amt : Int)\n'
                '  PRE amt > 0\n'
                '  POST bal\' = old_bal + amt\n'
                '  bal := bal + amt\n'
                'END\n'
                'METHOD Withdraw(amt : Int)\n'
                '  PRE amt > 0 AND bal >= amt\n'
                '  bal := bal - amt\n'
                'END\n'
                'END;\n'
                'a := NEW Account();\n'
                'a.Deposit(20);\n'
                'a.Withdraw(78);\n'
                'PRINTLN("BAL=", a.bal);\n',
                'BAL= 42\n',
            ),
            (
                'CLASS Base\n'
                'PUBLIC x : Int;\n'
                'INIT x := 10\n'
                'END;\n'
                'CLASS Derived SUPERCLASS Base\n'
                'PUBLIC y : Int;\n'
                'INIT y := 32\n'
                'METHOD Sum() res := x + y END\n'
                'END;\n'
                'd := NEW Derived();\n'
                'PRINTLN(d.Sum());\n',
                '42\n',
            ),
            (
                'IF 3 < 5 THEN PRINTLN("Z-OK") ELSE PRINTLN("ERR") END;\n',
                'Z-OK\n',
            ),
            (
                emit_mooz('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'CLASS C PRIVATE x : Int; INVARIANT x >= 0 INIT x := 5 METHOD Dec(d : Int) x := x - d END END;\nc := NEW C(); c.Dec(10);\n',
            'CLASS C PRIVATE x : Int; INIT x := 1 METHOD M(a : Int) PRE a > 0 x := x + a END END;\nc := NEW C(); c.M(0);\n',
        ],
    ),
    'pooli62009': (
        'POOL-I',
        'Pierre America Philips POOL-I parallel object-oriented language: active objects with BODY, SELECT/ANSWER rendezvous, and synchronous ! calls / CPython WASI',
        'https://doi.org/10.1007/BF01211313',
        [
            (
                'CLASS Accumulator\n'
                'VAR total : Int;\n'
                'METHOD add(v : Int) : Int DO\n'
                '  total := total + v;\n'
                '  RETURN total\n'
                'OD;\n'
                'METHOD get() : Int DO\n'
                '  RETURN total\n'
                'OD;\n'
                'BODY\n'
                '  total := 0;\n'
                '  WHILE TRUE DO\n'
                '    SELECT ANSWER(add) OR ANSWER(get) FI\n'
                '  OD\n'
                'OD\n'
                'END\n'
                'CLASS Main\n'
                'VAR acc, r1, r2;\n'
                'BODY\n'
                '  acc := NEW Accumulator();\n'
                '  r1 := acc!add(15);\n'
                '  r2 := acc!add(27);\n'
                '  WRITELN("TOTAL=", acc!get())\n'
                'OD\n'
                'END\n',
                'TOTAL=42\n',
            ),
            (
                'CLASS Multiplier\n'
                'METHOD mul(a, b) DO RETURN a * b OD;\n'
                'BODY\n'
                '  ANSWER(mul)\n'
                'OD\n'
                'END\n'
                'CLASS Main\n'
                'VAR m;\n'
                'BODY\n'
                '  m := NEW Multiplier();\n'
                '  WRITELN(m!mul(6, 7))\n'
                'OD\n'
                'END\n',
                '42\n',
            ),
            (
                'CLASS Main\n'
                'VAR i, s;\n'
                'BODY\n'
                '  i := 1; s := 1;\n'
                '  WHILE i <= 5 DO s := s * i; i := i + 1 OD;\n'
                '  WRITELN("FACT=", s)\n'
                'OD\n'
                'END\n',
                'FACT=120\n',
            ),
            (
                emit_pooli('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'CLASS Dead METHOD ping() DO RETURN 1 OD; BODY ANSWER(ping); ANSWER(ping) OD END\n'
            'CLASS Main VAR d; BODY d := NEW Dead(); d!ping(); d!ping() OD END\n'
            if False else
            'CLASS Dead METHOD ping() DO RETURN 1 OD; BODY WRITELN("NO_ANS") OD END\n'
            'CLASS Main VAR d; BODY d := NEW Dead(); d!ping() OD END\n',
            'CLASS Main BODY WRITELN(missing) OD END\n',
        ],
    ),
    'lowl62009': (
        'LOWL',
        'P.J. Brown LOWL abstract machine for ML/I: A/B registers, linear store, BUMP, CMP/BEQ/BLT, CAL/RTN, and PR/PRC / CPython WASI',
        'https://foldoc.org/LOWL',
        [
            (
                'SUM: CON 0\n'
                'I: CON 1\n'
                'LOOP: LAL I\n'
                '  CMP #5\n'
                '  BGT DONE\n'
                '  ADD SUM\n'
                '  ST SUM\n'
                '  BUMP I\n'
                '  JMP LOOP\n'
                'DONE: PR "SUM="\n'
                '  PR SUM\n'
                '  PRC #10\n'
                '  HLT\n',
                'SUM=15\n',
            ),
            (
                '  LAL #6\n'
                '  CAL MUL7\n'
                '  PR\n'
                '  PRC #10\n'
                '  HLT\n'
                'MUL7: MUL #7\n'
                '  RTN\n',
                '42\n',
            ),
            (
                '  LAL #65\n'
                '  PRC\n'
                '  BUMP\n'
                '  PRC\n'
                '  PRC #10\n'
                '  HLT\n',
                'AB\n',
            ),
            (
                emit_lowl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '  JMP MISSING_LABEL\n  HLT\n',
            '  RTN\n',
        ],
    ),
    'perfectscript62009': (
        'Perfectscript',
        'Corel WordPerfect PerfectScript macro language: Application, Procedure, ForEach/While, If/Else/EndIf, and Type() / CPython WASI',
        'https://personalpages.bradley.edu/~arn/ime117/psmacros/Chapter_11_toc.htm',
        [
            (
                'Application(WordPerfect)\n'
                'Procedure Add(a; b)\n'
                '  Return(a + b)\n'
                'EndProc\n'
                'total := 0\n'
                'ForEach(x; {10; 20; 12})\n'
                '  total := Add(total; x)\n'
                'EndFor\n'
                'If(total = 42)\n'
                '  Type("TOT=" + Str(total))\n'
                '  HardReturn()\n'
                'Else\n'
                '  Type("ERR")\n'
                'EndIf\n',
                'TOT=42\n',
            ),
            (
                'n := 1\n'
                'acc := 1\n'
                'While(n <= 5)\n'
                '  acc := acc * n\n'
                '  n := n + 1\n'
                'EndWhile\n'
                'PrintLn(acc)\n',
                '120\n',
            ),
            (
                'Type("WP")\n'
                'HardReturn()\n',
                'WP\n',
            ),
            (
                emit_perfectscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'If(1 = 1)\n  Type("unclosed")\n',
            'MissingProc(1)\n',
        ],
    ),
    'lambdaobliv62009': (
        'lambda-obliv',
        'Darais et al. POPL 2020 λobliv: pub/sec information-flow labels, constant-time mux(), flip() probability regions, and static leak rejection / CPython WASI',
        'https://dl.acm.org/doi/10.1145/3371118',
        [
            (
                'let secret_bit = sec(true) in\n'
                'let key = sec(42) in\n'
                'let out = mux(secret_bit, key, sec(0)) in\n'
                'declassify(out)\n',
                '42\n',
            ),
            (
                'let coin = flip(1/2) in\n'
                'let masked = mux(coin, sec(10), sec(10)) in\n'
                'println("OBLIV=" ++ show(declassify(masked)))\n',
                'OBLIV=10\n',
            ),
            (
                'let add = fn x : sec Int, y : sec Int => x + y in\n'
                'let r = add(sec(19), sec(23)) in\n'
                'declassify(r)\n',
                '42\n',
            ),
            (
                emit_lambdaobliv('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'let s = sec(true) in if s then 1 else 2\n',
            'let s = sec(42) in print(s)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62009a.py', k], tests, ref)
