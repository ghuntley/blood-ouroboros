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


def emit_chronolog(raw):
    left, right = raw.split(D)
    calls = ['write("' + _esc_dq(c) + '")' for c in _chunk(left)]
    calls.append('write("' + D + '")')
    calls.extend('write("' + _esc_dq(c) + '")' for c in _chunk(right))
    return _make_source(raw, '?- ' + ', '.join(calls) + '.\n', 'chronolog61002')


def emit_cspk(raw):
    left, right = raw.split(D)
    parts = ['begin\n']
    for c in _chunk(left):
        parts.append('  put list("' + _esc_dq(c) + '");\n')
    parts.append('  put list("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  put list("' + _esc_dq(c) + '");\n')
    parts.append('end;\n')
    return _make_source(raw, ''.join(parts), 'cspk61002')


def emit_darwin(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('printf("%s", "' + _esc_dq(c) + '");\n')
    parts.append('printf("%s", "' + D + '");\n')
    for c in _chunk(right):
        parts.append('printf("%s", "' + _esc_dq(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'darwin61002')


def emit_desmos(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('emit("' + _esc_dq(c) + '")\n')
    parts.append('emit("' + D + '")\n')
    for c in _chunk(right):
        parts.append('emit("' + _esc_dq(c) + '")\n')
    return _make_source(raw, ''.join(parts), 'desmos61002')


def emit_dmalgol(raw):
    left, right = raw.split(D)
    parts = ['BEGIN\n']
    for c in _chunk(left):
        parts.append('  WRITE("' + _esc_dq(c) + '");\n')
    parts.append('  WRITE("' + D + '");\n')
    for c in _chunk(right):
        parts.append('  WRITE("' + _esc_dq(c) + '");\n')
    parts.append('END.\n')
    return _make_source(raw, ''.join(parts), 'dmalgol61002')


def emit_elegant(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('emit("' + _esc_dq(c) + '");\n')
    parts.append('emit("' + D + '");\n')
    for c in _chunk(right):
        parts.append('emit("' + _esc_dq(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'elegant61002')


def emit_fickle(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('write("' + _esc_dq(c) + '");\n')
    parts.append('write("' + D + '");\n')
    for c in _chunk(right):
        parts.append('write("' + _esc_dq(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'fickle61002')


def emit_globalscript(raw):
    left, right = raw.split(D)
    binds = []
    idx = 0
    for c in _chunk(left):
        binds.append(f'x{idx} = print "' + _esc_dq(c) + '"')
        idx += 1
    binds.append(f'x{idx} = print "{D}"')
    idx += 1
    for c in _chunk(right):
        binds.append(f'x{idx} = print "' + _esc_dq(c) + '"')
        idx += 1
    return _make_source(raw, 'let ' + '; '.join(binds) + ' in 0\n', 'globalscript61002')


def emit_isac(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('emit("' + _esc_dq(c) + '");\n')
    parts.append('emit("' + D + '");\n')
    for c in _chunk(right):
        parts.append('emit("' + _esc_dq(c) + '");\n')
    return _make_source(raw, ''.join(parts), 'isac61002')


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
    'chronolog61002': emit_chronolog,
    'cspk61002': emit_cspk,
    'darwin61002': emit_darwin,
    'desmos61002': emit_desmos,
    'dmalgol61002': emit_dmalgol,
    'elegant61002': emit_elegant,
    'fickle61002': emit_fickle,
    'globalscript61002': emit_globalscript,
    'isac61002': emit_isac,
}


SPECS = {
    'chronolog61002': (
        'Chronolog',
        'Orgun & Wadge temporal logic programming (first/next/prev Horn clauses, unification, @t queries) / CPython WASI',
        'https://pldb.io/concepts/chronolog.html',
        [
            (
                '% Fibonacci sequence across discrete time steps\n'
                'first fib(0).\n'
                'first next fib(1).\n'
                'next next fib(Z) :- fib(X), next fib(Y), Z is X + Y.\n'
                '?- fib(F) @ 7.\n',
                'F=13\n',
            ),
            (
                'first state(10).\n'
                'next state(Y) :- state(X), Y is X * 2 + 1.\n'
                '?- state(S) @ 3.\n',
                'S=87\n',
            ),
            (
                'first signal(start).\n'
                'next signal(active) :- signal(start).\n'
                'next signal(done) :- signal(active).\n'
                '?- signal(X), next signal(Y), next next signal(Z) @ 0.\n',
                'X=start, Y=active, Z=done\n',
            ),
            (
                'first msg("t0").\n'
                'next msg("t1") :- msg("t0").\n'
                '?- msg(M), write(M), nl @ 1.\n',
                't1\n',
            ),
        ],
        [
            'first p(1).\n?- p(2) @ 0.\n',
            'unterminated("str).\n',
        ],
    ),
    'cspk61002': (
        'CSP/k',
        'Holt et al. concurrent PL/I subset with Hoare monitors, condition variables (wait/signal), and processes / CPython WASI',
        'https://en.wikipedia.org/wiki/SP/k',
        [
            (
                '/* Producer-consumer bounded buffer with Hoare monitor */\n'
                'monitor Buf;\n'
                '  var count, slot : integer;\n'
                '  var full, empty : condition;\n'
                '  procedure put_item(x : integer);\n'
                '  begin\n'
                '    if count = 1 then wait(full);\n'
                '    slot := x;\n'
                '    count := 1;\n'
                '    signal(empty);\n'
                '  end put_item;\n'
                '  procedure get_item(tag : string);\n'
                '  begin\n'
                '    if count = 0 then wait(empty);\n'
                '    put list(tag, slot);\n'
                '    put skip;\n'
                '    count := 0;\n'
                '    signal(full);\n'
                '  end get_item;\n'
                'begin\n'
                '  count := 0;\n'
                '  slot := 0;\n'
                'end Buf;\n'
                'process Consumer;\n'
                'begin\n'
                '  Buf.get_item("GOT:");\n'
                '  Buf.get_item("GOT:");\n'
                'end Consumer;\n'
                'process Producer;\n'
                'begin\n'
                '  Buf.put_item(11);\n'
                '  Buf.put_item(22);\n'
                'end Producer;\n',
                'GOT:11\nGOT:22\n',
            ),
            (
                'monitor Counter;\n'
                '  var n : integer;\n'
                '  procedure inc(k : integer);\n'
                '  begin\n'
                '    n := n + k;\n'
                '  end inc;\n'
                '  procedure show();\n'
                '  begin\n'
                '    put list("N=", n);\n'
                '    put skip;\n'
                '  end show;\n'
                'begin\n'
                '  n := 10;\n'
                'end Counter;\n'
                'begin\n'
                '  Counter.inc(5);\n'
                '  Counter.inc(27);\n'
                '  Counter.show();\n'
                'end;\n',
                'N=42\n',
            ),
            (
                'var i, s : integer;\n'
                'begin\n'
                '  s := 0;\n'
                '  for i := 1 to 6 do\n'
                '    if (i mod 2) = 0 then s := s + i * i;\n'
                '  put list("EVEN_SQ=", s);\n'
                '  put skip;\n'
                'end;\n',
                'EVEN_SQ=56\n',
            ),
            (
                'begin\n'
                '  put list("A", 1, true);\n'
                '  put skip;\n'
                'end;\n',
                'A1true\n',
            ),
        ],
        [
            'begin\n  wait(c);\nend;\n',
            'begin\n  x := unknown_var;\nend;\n',
        ],
    ),
    'darwin61002': (
        'Darwin',
        'ETH Zurich bioinformatics language (proc, args/nargs/procname, Complement/Translate, printf) / CPython WASI',
        'https://en.wikipedia.org/wiki/Darwin_(programming_language)',
        [
            (
                'sum_args := proc()\n'
                '  local i, s;\n'
                '  s := 0;\n'
                '  for i from 1 to nargs do\n'
                '    s := s + args[i];\n'
                '  od;\n'
                '  printf("%s(%d)=%d\\n", procname, nargs, s);\n'
                'end:\n'
                'sum_args(10, 20, 12);\n',
                'sum_args(3)=42\n',
            ),
            (
                'dna := \'ATGGCTTAG\':\n'
                'printf("%s|%s\\n", ReverseComplement(dna), Translate(dna));\n',
                'CTAAGCCAT|MA*\n',
            ),
            (
                'fact := proc(n)\n'
                '  if n <= 1 then return(1) fi;\n'
                '  return(n * fact(n - 1));\n'
                'end:\n'
                'printf("%d\\n", fact(6));\n',
                '720\n',
            ),
            (
                'xs := [3, 6, 9]:\n'
                'printf("%a len=%d\\n", xs, length(xs));\n',
                '[3, 6, 9] len=3\n',
            ),
        ],
        [
            'printf("%d", missing_var);',
            'x := [1, 2]; x[5];',
        ],
    ),
    'desmos61002': (
        'Desmos',
        'Desmos math/graphing language (implicit mul, 1-indexed ranges, comprehensions, sum/prod, lists) / CPython WASI',
        'https://en.wikipedia.org/wiki/Desmos_(graphing)',
        [
            (
                'f(x) = 2x^2 - 3x + 1\n'
                'f(5)\n',
                '36\n',
            ),
            (
                'L = [1...6]\n'
                'total(L[L > 3]^2)\n',
                '77\n',
            ),
            (
                'sum(n=1...5, n^2) + prod(k=1...4, k)\n',
                '79\n',
            ),
            (
                'C = [2x for x = [1...6] {x > 2}]\n'
                'print(C, length(C), C[2])\n',
                '[6, 8, 10, 12] 4 8\n',
            ),
        ],
        [
            'L = [1, 2]\nL[5]\n',
            '1 / 0\n',
        ],
    ),
    'dmalgol61002': (
        'DMALGOL',
        'Burroughs MCP/DMSII Data Management ALGOL (DATABASE/DATASET, FIND/STORE/MODIFY/DELETE, ALLOW/DISALLOW) / CPython WASI',
        'https://en.wikipedia.org/wiki/Burroughs_ALGOL',
        [
            (
                'DATABASE EMPDB (\n'
                '  DATASET EMP (ID INTEGER, NAME STRING, PAY INTEGER);\n'
                ');\n'
                'BEGIN\n'
                '  ALLOW EMPDB\n'
                '    CREATE EMP (ID := 1, NAME := "ADA", PAY := 100);\n'
                '    STORE EMP;\n'
                '    CREATE EMP (ID := 2, NAME := "BOB", PAY := 150);\n'
                '    STORE EMP;\n'
                '    FIND EMP WHERE ID = 1;\n'
                '    MODIFY EMP SET PAY := EMP.PAY + 25;\n'
                '    WRITELN(EMP.NAME, ":", EMP.PAY, " N=", COUNT(EMP));\n'
                '  DISALLOW;\n'
                'END.\n',
                'ADA:125 N=2\n',
            ),
            (
                'DATABASE INV (\n'
                '  DATASET ITEM (SKU INTEGER, QTY INTEGER);\n'
                ');\n'
                'BEGIN\n'
                '  CREATE ITEM (SKU := 10, QTY := 5); STORE ITEM;\n'
                '  CREATE ITEM (SKU := 20, QTY := 8); STORE ITEM;\n'
                '  FIND ITEM WHERE SKU = 10;\n'
                '  DELETE ITEM;\n'
                '  WRITELN("LEFT=", COUNT(ITEM));\n'
                'END.\n',
                'LEFT=1\n',
            ),
            (
                'BEGIN\n'
                '  INTEGER I, S;\n'
                '  S := 0;\n'
                '  FOR I := 1 STEP 2 UNTIL 9 DO S := S + I;\n'
                '  WRITELN(S);\n'
                'END.\n',
                '25\n',
            ),
            (
                'BEGIN\n'
                '  PROCEDURE FIB(N);\n'
                '  BEGIN\n'
                '    IF N <= 1 THEN RETURN N;\n'
                '    RETURN FIB(N - 1) + FIB(N - 2);\n'
                '  END;\n'
                '  WRITELN(FIB(8));\n'
                'END.\n',
                '21\n',
            ),
        ],
        [
            'DATABASE D (DATASET R (X INTEGER););\nBEGIN FIND R WHERE X = 99; END.\n',
            'BEGIN WRITELN(UNDEF); END.\n',
        ],
    ),
    'elegant61002': (
        'Elegant',
        'Lex Augusteijn Philips NatLab lazy attribute grammar system (SYNTAX, RULES, inherited/synthesized attrs) / CPython WASI',
        'https://pldb.io/concepts/elegant.html',
        [
            (
                'SYNTAX Arith\n'
                'NONTERMINAL Expr, Term;\n'
                'TERMINAL NUMBER;\n'
                'RULES\n'
                'Expr1 ::= Expr2 "+" Term {\n'
                '  Expr1.val := Expr2.val + Term.val;\n'
                '} | Term {\n'
                '  Expr1.val := Term.val;\n'
                '};\n'
                'Term ::= NUMBER {\n'
                '  Term.val := int(NUMBER.lexeme);\n'
                '};\n'
                'END\n'
                'parse(Arith, Expr, "10 + 20 + 12", val);\n',
                '42\n',
            ),
            (
                '// Inherited attribute + pseudo-circular order independence\n'
                'SYNTAX Scale\n'
                'NONTERMINAL Root, Pair;\n'
                'TERMINAL NUMBER;\n'
                'RULES\n'
                'Root ::= NUMBER Pair {\n'
                '  Pair.factor := int(NUMBER.lexeme);\n'
                '  Root.out := Pair.res;\n'
                '};\n'
                'Pair ::= NUMBER1 NUMBER2 {\n'
                '  Pair.res := Pair.factor * (int(NUMBER1.lexeme) + int(NUMBER2.lexeme));\n'
                '};\n'
                'END\n'
                'parse(Scale, Root, "3 4 5", out);\n',
                '27\n',
            ),
            (
                'SYNTAX Mul\n'
                'NONTERMINAL E;\n'
                'TERMINAL NUMBER;\n'
                'RULES\n'
                'E1 ::= NUMBER "*" E2 { E1.val := int(NUMBER.lexeme) * E2.val; }\n'
                '   | NUMBER { E1.val := int(NUMBER.lexeme); };\n'
                'END\n'
                'parse(Mul, E, "2 * 3 * 7", val);\n',
                '42\n',
            ),
            (
                'emit("ELEGANT-OK\\n");\n',
                'ELEGANT-OK\n',
            ),
        ],
        [
            'SYNTAX S NONTERMINAL A; TERMINAL NUMBER; RULES A ::= NUMBER { A.v := int(NUMBER.lexeme); }; END parse(S, A, "abc", v);',
            'SYNTAX Bad RULES A ::= B; END',
        ],
    ),
    'fickle61002': (
        'Fickle',
        'Drossopoulou et al. dynamic object re-classification OOP (root/state classes, !! state transitions) / CPython WASI',
        'https://pldb.io/concepts/fickle.html',
        [
            (
                'root class Employee {\n'
                '  int salary;\n'
                '}\n'
                'state class Programmer extends Employee {\n'
                '  bool phd;\n'
                '  int promote() {\n'
                '    this !! Manager;\n'
                '    salary++;\n'
                '    return salary;\n'
                '  }\n'
                '}\n'
                'state class Manager extends Employee {\n'
                '  bool mba;\n'
                '  bool hasMba() { return mba; }\n'
                '}\n'
                'Employee e = new Programmer();\n'
                'e.salary = 99;\n'
                'int s = e.promote();\n'
                'print(s, e.hasMba());\n',
                '100 false\n',
            ),
            (
                'root class Account {\n'
                '  int bal;\n'
                '}\n'
                'state class Active extends Account {\n'
                '  void freeze() { this !! Frozen; }\n'
                '  int kind() { return 1; }\n'
                '}\n'
                'state class Frozen extends Account {\n'
                '  int kind() { return 0; }\n'
                '}\n'
                'Account a = new Active();\n'
                'a.bal = 500;\n'
                'print(a.kind(), a.bal);\n'
                'a.freeze();\n'
                'print(a.kind(), a.bal);\n',
                '1 500\n0 500\n',
            ),
            (
                'class Counter {\n'
                '  int n;\n'
                '  int sumTo(int k) {\n'
                '    int i = 1;\n'
                '    while (i <= k) {\n'
                '      n = n + i;\n'
                '      i++;\n'
                '    }\n'
                '    return n;\n'
                '  }\n'
                '}\n'
                'Counter c = new Counter();\n'
                'print(c.sumTo(6));\n',
                '21\n',
            ),
            (
                'write("FICKLE\\n");\n',
                'FICKLE\n',
            ),
        ],
        [
            'root class R { int x; } R r = new R();',
            'state class S { void go() { this !! Missing; } } S s = new S(); s.go();',
        ],
    ),
    'globalscript61002': (
        'Global Script',
        'Pure-functional parenthesis-elision language (lambdas, let bindings, qq{} strings, list ops) / CPython WASI',
        'https://rosettacode.org/wiki/Category:Global_Script',
        [
            (
                '\\ _. print qq{Hello Global Script!\\n}\n',
                'Hello Global Script!\n',
            ),
            (
                'let double = \\x -> x * 2;\n'
                '    xs = map double [1, 2, 3, 4];\n'
                '    total = foldl (\\a b -> a + b) 0 xs\n'
                'in total\n',
                '20\n',
            ),
            (
                'let evens = filter (\\x -> (x / 2) * 2 == x) [1, 2, 3, 4, 5, 6]\n'
                'in println evens\n',
                '[2, 4, 6]\n',
            ),
            (
                'let msg = qq{GS:} ++ show (6 * 7)\n'
                'in println msg\n',
                'GS:42\n',
            ),
        ],
        [
            'let x = 1 in missing_id',
            '1 / 0',
        ],
    ),
    'isac61002': (
        'ISAC',
        'TU Graz Isabelle-for-Calculations tactic-driven CAS script (Script, repeat/try/or, simplify/diff/solve_linear) / CPython WASI',
        'https://pldb.io/concepts/isac.html',
        [
            (
                'Script SolveAndCheck(eq, v) =\n'
                '  let r = solve_linear(eq, v) in\n'
                '  subst(eq, v, r);\n'
                'println(solve_linear("3*x - 12 = 0", "x"), diff("x^3 + 2*x", "x"));\n',
                '4 3*x^2 + 2\n',
            ),
            (
                'Script TryFallback(x) =\n'
                '  (if x < 0 then fail("neg") else x * 2) or (x + 100);\n'
                'println(TryFallback(-5), TryFallback(7));\n',
                '95 14\n',
            ),
            (
                'let s = simplify("0 + (1 * x) + (3 * 4)") in\n'
                'println(s, subst(s, "x", "5"));\n',
                'x + 12 17\n',
            ),
            (
                'emit("ISAC-OK\\n");\n',
                'ISAC-OK\n',
            ),
        ],
        [
            'solve_linear("0*x + 5 = 0", "x");',
            'let x = 1 in unknown_sym;',
        ],
    ),
}

labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
bad = {k: v[4] for k, v in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61002a.py', k], tests, ref)
