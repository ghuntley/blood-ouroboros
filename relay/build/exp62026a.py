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


def emit_proverif(raw):
    left, right = raw.split(D)
    parts = ['free stdout: channel [stdout].\nprocess\n']
    for ch in _chunk(left):
        parts.append('  out(stdout, "' + _esc_dq(ch) + '");\n')
    parts.append('  out(stdout, "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  out(stdout, "' + _esc_dq(ch) + '");\n')
    parts.append('  0\n')
    return _make_source(raw, ''.join(parts), 'proverif62026')


def emit_mps(raw):
    left, right = raw.split(D)
    parts = ['NAME EMIT\nTEXT\n']
    for ch in _chunk(left):
        parts.append('  "' + _esc_dq(ch) + '"\n')
    parts.append('  "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  "' + _esc_dq(ch) + '"\n')
    parts.append('ENDATA\n')
    return _make_source(raw, ''.join(parts), 'mps62026')


def emit_plzasm(raw):
    left, right = raw.split(D)
    parts = ['EMIT MODULE\n']
    for ch in _chunk(left):
        parts.append('DATA S "' + _esc_dq(ch) + '"\n')
    parts.append('DATA S "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('DATA S "' + _esc_dq(ch) + '"\n')
    parts.append('MAIN PROCEDURE\n  PRINTDATA S\nEND MAIN\nEND EMIT\n')
    return _make_source(raw, ''.join(parts), 'plzasm62026')


def emit_randabel(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Emit "' + _esc_dq(ch) + '".\n')
    parts.append('Emit "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('Emit "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'randabel62026')


def emit_relationlog(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('?- out("' + _esc_dq(ch) + '").\n')
    parts.append('?- out("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('?- out("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'relationlog62026')


def _sq_items(s, chr_fn):
    items = []
    buf = []

    def flush():
        if buf:
            items.append("'" + ''.join(buf).replace("'", "''") + "'")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            items.append(f'{chr_fn}({o})')
        else:
            buf.append(ch)
    flush()
    return items


def emit_modcap(raw):
    left, right = raw.split(D)
    parts = ['module Emit;\n']
    for ch in _chunk(left):
        items = _sq_items(ch, 'chr')
        if items:
            parts.append('  write(' + ','.join(items) + ');\n')
    parts.append(f"  write('{D}');\n")
    for ch in _chunk(right):
        items = _sq_items(ch, 'chr')
        if items:
            parts.append('  write(' + ','.join(items) + ');\n')
    parts.append('end Emit.\n')
    return _make_source(raw, ''.join(parts), 'modcap62026')


def emit_sba(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('EMIT "' + _esc_dq(ch) + '";\n')
    parts.append('EMIT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('EMIT "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'sba62026')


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
    'proverif62026': emit_proverif,
    'mps62026': emit_mps,
    'plzasm62026': emit_plzasm,
    'randabel62026': emit_randabel,
    'relationlog62026': emit_relationlog,
    'modcap62026': emit_modcap,
    'sba62026': emit_sba,
}

SPECS = {
    'proverif62026': (
        'ProVerif',
        'Bruno Blanchet applied pi-calculus cryptographic protocol verifier with free/fun/reduc/equation/event/query / CPython WASI',
        'prosecco.gforge.inria.fr/personal/bblanche/proverif/manual.pdf',
        [
            (
                'type key.\n'
                'free c: channel.\n'
                'free s: bitstring [private].\n'
                'free k: key [private].\n'
                'fun senc(bitstring, key): bitstring.\n'
                'reduc forall m: bitstring, kk: key; sdec(senc(m, kk), kk) = m.\n'
                'query attacker(s).\n'
                'process out(c, senc(s, k)); 0\n',
                'RESULT not attacker(s) is true.\n',
            ),
            (
                'type key.\n'
                'free c: channel.\n'
                'free s: bitstring [private].\n'
                'free k: key.\n'
                'fun senc(bitstring, key): bitstring.\n'
                'reduc forall m: bitstring, kk: key; sdec(senc(m, kk), kk) = m.\n'
                'query attacker(s).\n'
                'process out(c, senc(s, k)); 0\n',
                'RESULT not attacker(s) is false.\n',
            ),
            (
                'free c: channel.\n'
                'free id: bitstring.\n'
                'event begin(bitstring).\n'
                'event accept(bitstring).\n'
                'query x: bitstring; event(accept(x)) ==> event(begin(x)).\n'
                'let Client = event begin(id); out(c, id); 0.\n'
                'let Server = in(c, x: bitstring); event accept(x); 0.\n'
                'process Client | Server\n',
                'RESULT event(accept(x)) ==> event(begin(x)) is true.\n',
            ),
            (
                emit_proverif('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'free c: channel.\nquery unknown_prop.\nprocess 0\n',
    ),
    'mps62026': (
        'Mathematical Programming System',
        'Standard MPS linear programming format (NAME/OBJSENSE/ROWS/COLUMNS/RHS/BOUNDS/ENDATA) with two-phase Simplex LP solver / CPython WASI',
        'en.wikipedia.org/wiki/MPS_(format)',
        [
            (
                'NAME          PRODMIX\n'
                'OBJSENSE\n'
                '  MAX\n'
                'ROWS\n'
                '  N  PROFIT\n'
                '  L  LABOR\n'
                '  L  MAT\n'
                'COLUMNS\n'
                '  X1  PROFIT  3.0  LABOR  1.0\n'
                '  X1  MAT     2.0\n'
                '  X2  PROFIT  2.0  LABOR  1.0\n'
                '  X2  MAT     1.0\n'
                'RHS\n'
                '  R1  LABOR  4.0  MAT  6.0\n'
                'ENDATA\n',
                'OPTIMAL OBJ=10 X1=2 X2=2\n',
            ),
            (
                'NAME          MINCOST\n'
                'OBJSENSE\n'
                '  MIN\n'
                'ROWS\n'
                '  N  COST\n'
                '  G  DEMAND\n'
                'COLUMNS\n'
                '  A  COST  2.0  DEMAND  1.0\n'
                '  B  COST  5.0  DEMAND  2.0\n'
                'RHS\n'
                '  R  DEMAND  10.0\n'
                'BOUNDS\n'
                '  UP  BND  A  6.0\n'
                'ENDATA\n',
                'OPTIMAL OBJ=22 A=6 B=2\n',
            ),
            (
                'NAME          EQSOL\n'
                'OBJSENSE\n'
                '  MAX\n'
                'ROWS\n'
                '  N  OBJ\n'
                '  E  SUM\n'
                'COLUMNS\n'
                '  U  OBJ  5.0  SUM  1.0\n'
                '  V  OBJ  1.0  SUM  1.0\n'
                'RHS\n'
                '  R  SUM  8.0\n'
                'BOUNDS\n'
                '  LO  B  V  3.0\n'
                'ENDATA\n',
                'OPTIMAL OBJ=28 U=5 V=3\n',
            ),
            (
                emit_mps('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'NAME INFEAS\nROWS\n N OBJ\n L C1\n G C2\nCOLUMNS\n X OBJ 1.0 C1 1.0 C2 1.0\nRHS\n R C1 2.0 C2 5.0\nENDATA\n',
    ),
    'plzasm62026': (
        'PLZ/ASM',
        'Zilog Z80 structured assembly language with MODULE, PROCEDURE, LOCAL, IF..FI, DO..OD, LD/ADD/SUB/CALL/OUT / CPython WASI',
        'crockford.com/zilog/plz.html',
        [
            (
                'math_mod MODULE\n'
                'GLOBAL main PROCEDURE\n'
                'INTERNAL acc WORD\n'
                'add_step PROCEDURE (delta)\n'
                '  LD A, acc\n'
                '  ADD A, delta\n'
                '  LD acc, A\n'
                '  RET\n'
                'END add_step\n'
                'main PROCEDURE\n'
                '  LD acc, 0\n'
                '  LD B, 4\n'
                '  DO\n'
                '    CALL add_step(B)\n'
                '    DEC B\n'
                '    IF Z\n'
                '      EXIT\n'
                '    FI\n'
                '  OD\n'
                '  LD A, acc\n'
                '  OUT (2), A\n'
                'END main\n'
                'END math_mod\n',
                '10\n',
            ),
            (
                'branch_mod MODULE\n'
                'main PROCEDURE\n'
                '  LD A, 15\n'
                '  CP 10\n'
                '  IF C\n'
                '    LD A, 78\n'
                '  ELSE\n'
                '    LD A, 89\n'
                '  FI\n'
                '  OUT (1), A\n'
                '  LD A, 10\n'
                '  OUT (1), A\n'
                'END main\n'
                'END branch_mod\n',
                'Y\n',
            ),
            (
                'stack_mod MODULE\n'
                'main PROCEDURE\n'
                '  LD HL, 42\n'
                '  PUSH HL\n'
                '  LD HL, 0\n'
                '  POP DE\n'
                '  OUT (2), DE\n'
                'END main\n'
                'END stack_mod\n',
                '42\n',
            ),
            (
                emit_plzasm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'bad MODULE\nmain PROCEDURE\n  POP HL\nEND main\nEND bad\n',
    ),
    'randabel62026': (
        'RAND-ABEL',
        'RAND Strategy Assessment Center 2D Decision Table and procedural simulation language / CPython WASI',
        'pldb.io/concepts/rand-abel.html',
        [
            (
                'Declare Surprise: Yes.\n'
                'Declare AirControl: No.\n'
                'Define Order-Hold:\n'
                '  Print "HOLD".\n'
                'End Define.\n'
                'Define Order-Deploy:\n'
                '  Print "DEPLOY".\n'
                'End Define.\n'
                'Table Deploy-Decision:\n'
                '| Surprise | AirControl | Action         |\n'
                '|----------|------------|----------------|\n'
                '| Yes      | Yes        | Perform Order-Deploy. |\n'
                '| Yes      | No         | Perform Order-Hold.   |\n'
                '| No       | *          | Perform Order-Hold.   |\n',
                'HOLD\n',
            ),
            (
                'Declare Total: 0.\n'
                'For I = 1 to 4:\n'
                '  Let Total be Total + I * 2.\n'
                'End For.\n'
                'If Total is greater than 15 then\n'
                '  Print Total.\n'
                'else\n'
                '  Print 0.\n'
                'End If.\n',
                '20\n',
            ),
            (
                'Declare Mode: Alert.\n'
                'Table Posture:\n'
                '| Mode  | Level |\n'
                '|-------|-------|\n'
                '| Calm  | 1     |\n'
                '| Alert | 3     |\n'
                'Print Level.\n',
                '3\n',
            ),
            (
                emit_randabel('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Declare X: Green.\nTable T:\n| X | Out |\n| Red | 1 |\n',
    ),
    'relationlog62026': (
        'Relationlog',
        'Mengchi Liu typed deductive database language for nested tuples and sets with semi-naive fixpoint evaluation / CPython WASI',
        'pldb.io/concepts/relationlog.html',
        [
            (
                'edge(a, b).\n'
                'edge(b, c).\n'
                'edge(c, d).\n'
                'reach(X, Y) :- edge(X, Y).\n'
                'reach(X, Z) :- edge(X, Y), reach(Y, Z).\n'
                '?- reach(a, W).\n',
                'reach(a, b)\nreach(a, c)\nreach(a, d)\n',
            ),
            (
                'dept("CS", [emp("Alice"), emp("Bob")], {"AI", "DB"}).\n'
                'dept("EE", [emp("Carol")], {"VLSI"}).\n'
                'has_topic(D, T) :- dept(D, _, Topics), T in Topics.\n'
                '?- has_topic("CS", T).\n',
                'has_topic(CS, AI)\nhas_topic(CS, DB)\n',
            ),
            (
                'user(alice).\n'
                'user(bob).\n'
                'blocked(bob).\n'
                'active(U) :- user(U), not blocked(U).\n'
                '?- active(U).\n',
                'active(alice)\n',
            ),
            (
                emit_relationlog('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'p(1).\nq(X) :- r(Y), X = Z + 1.\n?- q(A).\n',
    ),
    'modcap62026': (
        'MODCAP',
        'Mark B. Wells MADCAP/MODCAP modular language with first-class sets, sequences, set algebra and procedures / CPython WASI',
        'pldb.io/concepts/modcap.html',
        [
            (
                'module SetAlg;\n'
                '  A := {1, 2, 3};\n'
                '  B := {2, 3, 4};\n'
                '  C := (A U B) \\ (A ^ B);\n'
                '  writeln(\'SYM=\', C, \' #=\', #C);\n'
                'end SetAlg.\n',
                'SYM={1, 4} #=2\n',
            ),
            (
                'module SeqRec;\n'
                '  func fact(n);\n'
                '    if n <= 1 then return 1;\n'
                '    else return n * fact(n - 1);\n'
                '    end;\n'
                '  end fact;\n'
                '  S := <10, 20> ++ <30>;\n'
                '  writeln(fact(5), \':\', S[2], \':\', #S);\n'
                'end SeqRec.\n',
                '120:20:3\n',
            ),
            (
                'module Iter;\n'
                '  sum := 0;\n'
                '  for x in {2, 4, 6} do\n'
                '    sum := sum + x;\n'
                '  end;\n'
                '  writeln(sum);\n'
                'end Iter.\n',
                '12\n',
            ),
            (
                emit_modcap("a'b\nc\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\nc\nZ",
            ),
        ],
        'module Bad;\n  x := {1, 2};\n  writeln(x[1]);\nend Bad.\n',
    ),
    'sba62026': (
        'SBA',
        'Zloof & de Jong IBM System for Business Automation (QBE superset) 2D table queries P./I./D. and condition boxes / CPython WASI',
        'pldb.io/concepts/sba.html',
        [
            (
                'TABLE EMP (NAME, DEPT, SAL);\n'
                'INSERT EMP ("Alice", "Toy", 80);\n'
                'INSERT EMP ("Bob", "Toy", 40);\n'
                'INSERT EMP ("Carol", "Sales", 90);\n'
                '| EMP | NAME  | DEPT | SAL |\n'
                '|     | P._n  | Toy  | _s  |\n'
                '| CONDITION |\n'
                '| _s > 50   |\n',
                'Alice\n',
            ),
            (
                'TABLE EMP (NAME, MGR);\n'
                'TABLE DEPT (NAME, LOC);\n'
                'INSERT EMP ("Dan", "Eve");\n'
                'INSERT DEPT ("Eve", "NYC");\n'
                '| EMP  | NAME | MGR  |\n'
                '|      | P._e | _m   |\n'
                '| DEPT | NAME | LOC  |\n'
                '|      | _m   | P._l |\n',
                'Dan NYC\n',
            ),
            (
                'TABLE INV (ITEM, QTY);\n'
                'INSERT INV ("Pen", 10);\n'
                '| INV | ITEM | QTY |\n'
                '| I.  | "Pad"| 25  |\n'
                '| D.  | "Pen"| 10  |\n'
                '| INV | ITEM | QTY |\n'
                '|     | P._i | P._q|\n',
                'Pad 25\n',
            ),
            (
                emit_sba('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '| MISSING | COL |\n|         | P._x|\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62026a.py', k], tests, ref)
