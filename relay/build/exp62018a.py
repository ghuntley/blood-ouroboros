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


def emit_llhd(raw):
    left, right = raw.split(D)
    parts = ['entity @top () -> () {\n']
    for ch in _chunk(left):
        parts.append(f'  io.write "{_esc_dq(ch)}"\n')
    parts.append(f'  io.write "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  io.write "{_esc_dq(ch)}"\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'llhd62018')


def emit_marvin(raw):
    left, right = raw.split(D)
    parts = ['void main() {\n']
    for ch in _chunk(left):
        parts.append(f'  write("{_esc_dq(ch)}");\n')
    parts.append(f'  write("{D}");\n')
    for ch in _chunk(right):
        parts.append(f'  write("{_esc_dq(ch)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'marvin62018')


def emit_meta5(raw):
    left, right = raw.split(D)
    parts = ['.SYNTAX EMIT\nEMIT =\n']
    for ch in _chunk(left):
        parts.append(f'  .OUT("{_esc_dq(ch)}")\n')
    parts.append(f'  .OUT("{D}")\n')
    for ch in _chunk(right):
        parts.append(f'  .OUT("{_esc_dq(ch)}")\n')
    parts.append(';\n.END\n')
    return _make_source(raw, ''.join(parts), 'meta562018')


def emit_obj1(raw):
    left, right = raw.split(D)
    parts = [f'"{_esc_dq(ch)}"' for ch in _chunk(left)]
    parts.append(f'"{D}"')
    parts.extend(f'"{_esc_dq(ch)}"' for ch in _chunk(right))
    return _make_source(raw, f"WRITE({', '.join(parts)}).\n", 'obj162018')


def emit_ontic(raw):
    left, right = raw.split(D)
    parts = ['(princ\n']
    for ch in _chunk(left):
        parts.append(f'  "{_esc_dq(ch)}"\n')
    parts.append(f'  "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  "{_esc_dq(ch)}"\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'ontic62018')


def emit_planner73(raw):
    left, right = raw.split(D)
    parts = ['(THPRINT\n']
    for ch in _chunk(left):
        parts.append(f'  "{_esc_dq(ch)}"\n')
    parts.append(f'  "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'  "{_esc_dq(ch)}"\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'planner7362018')


def emit_prophet(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'TYPE "{_esc_dq(ch)}";\n')
    parts.append(f'TYPE "{D}";\n')
    for ch in _chunk(right):
        parts.append(f'TYPE "{_esc_dq(ch)}";\n')
    return _make_source(raw, ''.join(parts), 'prophet62018')


def emit_roscoe(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(f'SEND "{_esc_dq(ch)}"\n')
    parts.append(f'SEND "{D}"\n')
    for ch in _chunk(right):
        parts.append(f'SEND "{_esc_dq(ch)}"\n')
    parts.append('STOP\n')
    return _make_source(raw, ''.join(parts), 'roscoe62018')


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
    'llhd62018': emit_llhd,
    'marvin62018': emit_marvin,
    'meta562018': emit_meta5,
    'obj162018': emit_obj1,
    'ontic62018': emit_ontic,
    'planner7362018': emit_planner73,
    'prophet62018': emit_prophet,
    'roscoe62018': emit_roscoe,
}

SPECS = {
    'llhd62018': (
        'llhd',
        'Low-Level Hardware Description SSA IR with entity, proc, sig, prb, drv after delay and wait / CPython WASI',
        'llhd.io',
        [
            (
                'proc @acc (i1$ %clk, i32$ %q) -> () {\n'
                'entry:\n'
                '  %c = prb i1$ %clk\n'
                '  %v = prb i32$ %q\n'
                '  %limit = const i32 3\n'
                '  %done = eq i32 %v, %limit\n'
                '  br %done, %stop, %step\n'
                'step:\n'
                '  %one = const i32 1\n'
                '  %nv = add i32 %v, %one\n'
                '  io.print %nv\n'
                '  %dt = const time 1ns\n'
                '  drv i32$ %q, %nv after %dt\n'
                '  %nc = not i1 %c\n'
                '  drv i1$ %clk, %nc after %dt\n'
                '  wait %entry for %clk\n'
                'stop:\n'
                '  halt\n'
                '}\n'
                'entity @top () -> () {\n'
                '  %z1 = const i1 0\n'
                '  %z32 = const i32 0\n'
                '  %clk = sig i1 %z1\n'
                '  %q = sig i32 %z32\n'
                '  inst @acc (%clk, %q) -> ()\n'
                '}\n',
                '1\n2\n3\n',
            ),
            (
                'proc @alu (i32$ %a, i32$ %b) -> () {\n'
                'entry:\n'
                '  %av = prb i32$ %a\n'
                '  %bv = prb i32$ %b\n'
                '  %s = add i32 %av, %bv\n'
                '  %p = mul i32 %s, %bv\n'
                '  io.print %p\n'
                '  halt\n'
                '}\n'
                'entity @top () -> () {\n'
                '  %c4 = const i32 4\n'
                '  %c3 = const i32 3\n'
                '  %sa = sig i32 %c4\n'
                '  %sb = sig i32 %c3\n'
                '  inst @alu (%sa, %sb) -> ()\n'
                '}\n',
                '21\n',
            ),
            (
                'entity @top () -> () {\n'
                '  %a = const i32 10\n'
                '  %b = const i32 6\n'
                '  %d = sub i32 %a, %b\n'
                '  io.print %d\n'
                '}\n',
                '4\n',
            ),
            (
                emit_llhd('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'entity @top () -> () {\n  inst @missing () -> ()\n}\n',
            'proc @bad () -> () {\n  %x = nope i32 1\n}\n',
        ],
    ),
    'marvin62018': (
        'MARVIN',
        'DCI (Data, Context, Interaction) role-oriented OOP with class, context, role, entry and bind / CPython WASI',
        'fulloo.info/doku.php?id=marvin',
        [
            (
                'class Account {\n'
                '  int balance;\n'
                '  Account(int b) { balance = b; }\n'
                '  void add(int x) { balance += x; }\n'
                '  void sub(int x) { balance -= x; }\n'
                '}\n'
                'context Transfer {\n'
                '  role Source : Account {\n'
                '    void withdraw(int amt) { self.sub(amt); }\n'
                '    entry void execute(int amt) {\n'
                '      Destination.deposit(amt);\n'
                '      Source.withdraw(amt);\n'
                '    }\n'
                '  }\n'
                '  role Destination : Account {\n'
                '    void deposit(int amt) { self.add(amt); }\n'
                '  }\n'
                '}\n'
                'void main() {\n'
                '  Account a = new Account(100);\n'
                '  Account b = new Account(50);\n'
                '  Transfer tx = new Transfer();\n'
                '  tx.Source = a;\n'
                '  tx.Destination = b;\n'
                '  tx.execute(30);\n'
                '  Console.WriteLine(a.balance + ":" + b.balance);\n'
                '}\n',
                '70:80\n',
            ),
            (
                'class Counter {\n'
                '  int n;\n'
                '  Counter(int init) { n = init; }\n'
                '}\n'
                'context Step {\n'
                '  role Target : Counter {\n'
                '    entry void bump(int k) {\n'
                '      int i = 0;\n'
                '      while (i < k) { self.n += 2; i += 1; }\n'
                '    }\n'
                '  }\n'
                '}\n'
                'void main() {\n'
                '  Counter c = new Counter(10);\n'
                '  Step s = new Step();\n'
                '  s.Target = c;\n'
                '  s.bump(5);\n'
                '  Console.WriteLine(c.n);\n'
                '}\n',
                '20\n',
            ),
            (
                'void main() {\n'
                '  int x = 6 * 7;\n'
                '  Console.WriteLine("RES=" + x);\n'
                '}\n',
                'RES=42\n',
            ),
            (
                emit_marvin('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'void main() { Console.WriteLine(missing); }\n',
            'class A { int x; }\nvoid main() { A a = new A(); a.nope(); }\n',
        ],
    ),
    'meta562018': (
        'META 5',
        'Oppenheim & Haggerty 1966 backtracking syntax-directed compiler-compiler with stack .PUSH/.POP and .OUT / CPython WASI',
        'foldoc.org/META+5',
        [
            (
                '.SYNTAX EXPR\n'
                'EXPR = TERM $ (\'+\' TERM .OUT(\'ADD \' .NL) / \'-\' TERM .OUT(\'SUB \' .NL)) ;\n'
                'TERM = .NUM .OUT(\'PUSH \' * .NL) ;\n'
                '.END\n'
                '---\n'
                '3 + 4 - 1',
                'PUSH 3\nPUSH 4\nADD \nPUSH 1\nSUB \n',
            ),
            (
                '.SYNTAX ASSIGN\n'
                'ASSIGN = .ID .PUSH \'=\' .NUM .OUT(\'SET \' .POP \'=\' * .NL) ;\n'
                '.END\n'
                '---\n'
                'foo = 42',
                'SET foo=42\n',
            ),
            (
                '.SYNTAX ALT\n'
                'ALT = (\'a\' \'b\' .OUT(\'AB\')) / (\'a\' \'c\' .OUT(\'AC\')) ;\n'
                '.END\n'
                '---\n'
                'a c',
                'AC',
            ),
            (
                emit_meta5('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '.SYNTAX S\nS = \'x\' \'y\' ;\n.END\n---\nx z',
            '.SYNTAX S\nS = UNDEFINED_RULE ;\n.END\n',
        ],
    ),
    'obj162018': (
        'OBJ1',
        'Goguen & Tardo 1979 algebraic specification with SORTS, OPNS, mixfix operators, EQNS and REDUCE / CPython WASI',
        'cseweb.ucsd.edu/~goguen/sys/obj.html',
        [
            (
                'OBJ NAT IS\n'
                '  SORTS Nat .\n'
                '  OPNS\n'
                '    zero : -> Nat .\n'
                '    s : Nat -> Nat .\n'
                '    _+_ : Nat Nat -> Nat .\n'
                '  VARS M N : Nat .\n'
                '  EQNS\n'
                '    eq zero + N = N .\n'
                '    eq s(M) + N = s(M + N) .\n'
                '  REDUCE s(s(zero)) + s(zero) .\n'
                'ENDO\n',
                's(s(s(zero)))\n',
            ),
            (
                'OBJ STACK IS\n'
                '  SORTS Elem Stack .\n'
                '  OPNS\n'
                '    a : -> Elem .\n'
                '    b : -> Elem .\n'
                '    empty : -> Stack .\n'
                '    push : Elem Stack -> Stack .\n'
                '    pop : Stack -> Stack .\n'
                '    top : Stack -> Elem .\n'
                '  VARS X : Elem . S : Stack .\n'
                '  EQNS\n'
                '    eq pop(push(X, S)) = S .\n'
                '    eq top(push(X, S)) = X .\n'
                '  REDUCE top(pop(push(b, push(a, empty)))) .\n'
                'ENDO\n',
                'a\n',
            ),
            (
                'OBJ MUL IS\n'
                '  SORTS Nat .\n'
                '  OPNS\n'
                '    zero : -> Nat .\n'
                '    s : Nat -> Nat .\n'
                '    _+_ : Nat Nat -> Nat .\n'
                '    _*_ : Nat Nat -> Nat .\n'
                '  VARS M N : Nat .\n'
                '  EQNS\n'
                '    eq zero + N = N .\n'
                '    eq s(M) + N = s(M + N) .\n'
                '    eq zero * N = zero .\n'
                '    eq s(M) * N = N + (M * N) .\n'
                '  REDUCE s(s(zero)) * s(s(s(zero))) .\n'
                'ENDO\n',
                's(s(s(s(s(s(zero))))))\n',
            ),
            (
                emit_obj1('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'OBJ BAD IS SORTS A . OPNS f : B -> A . ENDO\n',
            'OBJ LOOP IS SORTS S . OPNS f : S -> S . VARS X : S . EQNS eq f(X) = f(X) . REDUCE f(X) . ENDO\n',
        ],
    ),
    'ontic62018': (
        'Ontic',
        'McAllester 1987 MIT taxonomic forward-chaining ZFC proof and inference language / CPython WASI',
        'dspace.mit.edu/handle/1721.1/6052',
        [
            (
                '(def-concept Thing)\n'
                '(def-concept Lattice Thing)\n'
                '(def-concept BooleanLattice Lattice)\n'
                '(assert (is-a B1 BooleanLattice))\n'
                '(verify (is-a B1 Thing))\n'
                '(query (is-a B1 Lattice))\n'
                '(query (is-a B2 Thing))\n',
                'PROVED\nTRUE\nFALSE\n',
            ),
            (
                '(def-concept Node)\n'
                '(def-relation edge)\n'
                '(rule ((edge ?x ?y) (edge ?y ?z)) (edge ?x ?z))\n'
                '(assert (edge a b))\n'
                '(assert (edge b c))\n'
                '(assert (edge c d))\n'
                '(verify (edge a d))\n',
                'PROVED\n',
            ),
            (
                '(let ((x 6) (y 7))\n'
                '  (princ "P=" (* x y))\n'
                '  (terpri))\n',
                'P=42\n',
            ),
            (
                emit_ontic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(def-concept A)\n(def-concept B)\n(assert (is-a x A))\n(verify (is-a x B))\n',
            '(def-concept A UnknownParent)\n',
        ],
    ),
    'planner7362018': (
        'PLANNER-73',
        'Carl Hewitt 1973 MIT goal-directed procedural theorem prover with THASSERT, THGOAL, THCONSE, THANTE and backtracking / CPython WASI',
        'pldb.io/concepts/planner-73.html',
        [
            (
                '(THASSERT (ON A B))\n'
                '(THASSERT (ON B TABLE))\n'
                '(THCONSE (x y) (ABOVE ?x ?y)\n'
                '  (THGOAL (ON ?x ?y)))\n'
                '(THCONSE (x y z) (ABOVE ?x ?z)\n'
                '  (THGOAL (ON ?x ?y))\n'
                '  (THGOAL (ABOVE ?y ?z)))\n'
                '(THGOAL (ABOVE A ?top))\n'
                '(THPRINTLN "TOP=" ?top)\n',
                'TOP=B\n',
            ),
            (
                '(THCONSE (x) (REACH ?x)\n'
                '  (THGOAL (EDGE start ?x))\n'
                '  (THGOAL (SAFE ?x)))\n'
                '(THASSERT (EDGE start n1))\n'
                '(THASSERT (EDGE start n2))\n'
                '(THASSERT (SAFE n2))\n'
                '(THGOAL (REACH ?target))\n'
                '(THPRINTLN ?target)\n',
                'n2\n',
            ),
            (
                '(THANTE (x y) (PARENT ?x ?y)\n'
                '  (THASSERT (CHILD ?y ?x)))\n'
                '(THASSERT (PARENT alice bob))\n'
                '(THGOAL (CHILD bob ?p))\n'
                '(THPRINTLN ?p)\n',
                'alice\n',
            ),
            (
                emit_planner73('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(THASSERT (ON A B))\n(THGOAL (ON B A))\n',
            '(THGOAL (UNCLOSED\n',
        ],
    ),
    'prophet62018': (
        'PROPHET',
        'BBN/NIH 1974 biomedical table-manipulation language with MAKE TABLE, ADD ROW, FOR EACH ROW and SUM/MEAN / CPython WASI',
        'pldb.io/concepts/prophet.html',
        [
            (
                'MAKE TABLE SAMPLES (ID TEXT, DOSE NUMBER, EFFECT NUMBER);\n'
                'ADD ROW TO SAMPLES ("S1", 10, 25);\n'
                'ADD ROW TO SAMPLES ("S2", 20, 55);\n'
                'ADD ROW TO SAMPLES ("S3", 30, 70);\n'
                'DISPLAY "MEAN=", MEAN(SAMPLES, EFFECT), ",SUM=", SUM(SAMPLES, DOSE);\n',
                'MEAN=50,SUM=60\n',
            ),
            (
                'MAKE TABLE CELLS (NAME TEXT, VAL NUMBER);\n'
                'ADD ROW TO CELLS ("A", 5);\n'
                'ADD ROW TO CELLS ("B", 15);\n'
                'ADD ROW TO CELLS ("C", 20);\n'
                'SET TOTAL = 0;\n'
                'FOR EACH ROW OF CELLS WHERE VAL > 10 DO\n'
                '  SET TOTAL = TOTAL + VAL;\n'
                'END;\n'
                'DISPLAY TOTAL;\n',
                '35\n',
            ),
            (
                'MAKE TABLE LOG (TAG TEXT, V NUMBER);\n'
                'ADD ROW TO LOG ("X", 42);\n'
                'DISPLAY "CNT=", COUNT(LOG);\n',
                'CNT=1\n',
            ),
            (
                emit_prophet('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'MAKE TABLE T (A NUMBER);\nADD ROW TO T ("not_num");\n',
            'DISPLAY MISSING_VAR;\n',
        ],
    ),
    'roscoe62018': (
        'ROSCOE',
        'CA-ROSCOE RPF 1979 mainframe interactive scripting language with line numbers, PROC/CALL, DO WHILE, IF/ENDIF and WRITE / CPython WASI',
        'pldb.io/concepts/roscoe.html',
        [
            (
                '001000 LET I = 1\n'
                '002000 LET SUM = 0\n'
                '003000 DO WHILE I <= 5\n'
                '004000   SET SUM = SUM + I\n'
                '005000   SET I = I + 1\n'
                '006000 ENDDO\n'
                '007000 WRITE \'SUM=\', SUM\n'
                '008000 STOP\n',
                'SUM=15\n',
            ),
            (
                'PROC GREET\n'
                '  IF SCORE >= 50 THEN\n'
                '    WRITE \'PASS\'\n'
                '  ELSE\n'
                '    WRITE \'FAIL\'\n'
                '  ENDIF\n'
                'ENDPROC\n'
                'LET SCORE = 85\n'
                'CALL GREET\n'
                'STOP\n',
                'PASS\n',
            ),
            (
                'LET A = 6\n'
                'LET B = 7\n'
                'WRITE A * B\n',
                '42\n',
            ),
            (
                emit_roscoe("a'b\"c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\"c\nd\nZ",
            ),
        ],
        [
            'CALL MISSING_PROC\n',
            'IF 1 = 1 THEN\n  WRITE \'UNCLOSED\'\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62018a.py', k], tests, ref)
