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


def emit_actoolbox(raw):
    left, right = raw.split(D)
    parts = ['(progn\n']
    for ch in _chunk(left):
        parts.append('  (write-string "' + _esc_dq(ch) + '")\n')
    parts.append('  (write-string "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (write-string "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'actoolbox60066')


def emit_address(raw):
    if not raw.endswith('\n'):
        raise ValueError("Address Print requires trailing LF")
    body = raw[:-1]
    left, right = body.split(D)
    args = []
    for ch in _chunk(left):
        args.append('"' + _esc_dq(ch) + '"')
    args.append('"' + D + '"')
    for ch in _chunk(right):
        args.append('"' + _esc_dq(ch) + '"')
    return _make_source(raw, 'Print {' + ', '.join(args) + '}\n', 'address60066')


def emit_allo(raw):
    left, right = raw.split(D)
    parts = ['MODEL EMIT\nVARIABLES X\nOBJECTIVES Z IS Z := X; MINIMIZE Z\nCONSTRAINTS C IS C := X >= 0;\n']
    for ch in _chunk(left):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'allo60066')


def emit_aqasm(raw):
    left, right = raw.split(D)
    parts = ['BEGIN qubits 1\n']
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '"\n')
    parts.append('PRINT "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '"\n')
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'aqasm60066')


def emit_bopl(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('write("' + _esc_dq(ch) + '")')
    stmts.append('write("' + D + '")')
    for ch in _chunk(right):
        stmts.append('write("' + _esc_dq(ch) + '")')
    code = 'class Emit\nend Emit\n' + ';\n'.join(stmts) + '\n'
    return _make_source(raw, code, 'bopl60066')


def dyn(d, k=None):
    return d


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
    'actoolbox60066': emit_actoolbox,
    'address60066': emit_address,
    'allo60066': emit_allo,
    'aqasm60066': emit_aqasm,
    'bopl60066': emit_bopl,
}

SPECS = {
    'actoolbox60066': (
        'AC Toolbox',
        'Algorithmic music composition generators, note structures & Lisp evaluator / CPython WASI',
        'https://pldb.io/concepts/ac-toolbox.html',
        [
            (
                '(defvar g (combine (chromatic \'c4) (line 4 0 3)))\n'
                '(for-example g :number 4 :number-per-line 4)\n'
                '(print-result (average (from 10 20 5)))\n',
                '60 62 64 66\n15\n',
            ),
            (
                '(fill-template \'structured-section s1 1.0\n'
                '  (in-sequence\n'
                '    (a-note 1 \'c4 \'mf 1)\n'
                '    (a-rest 0.5)\n'
                '    (in-parallel (a-note 2 \'e4 \'f 2) (a-note 2 \'g4 \'p 2))))\n'
                '(write-string (convert-to-csound s1))\n',
                'i1 0 1 60 80\ni2 1.5 2 64 96\ni2 1.5 2 67 48\n',
            ),
            (
                '(defun fact (n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(format t "~a:~s~%" (fact 5) (backwards \'(1 2 3)))\n',
                '120:(3 2 1)\n',
            ),
            (
                emit_actoolbox('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '(defun broken (x)',
            '(unknown-ac-function 1 2)',
        ],
    ),
    'address60066': (
        'Address',
        'Yushchenko 1955 indirect-addressing & pointer-rank imperative language / CPython WASI',
        'https://en.wikipedia.org/wiki/Address_programming_language',
        [
            (
                '10 => a; a => b\n'
                'Print{"val=", \'\'b, ", deref2=", DEREF{2, b}}\n',
                'val=10, deref2=10\n',
            ),
            (
                'alpha = 1; beta = 2; gamma = 3;\n'
                '\'alpha = 21; \'beta = 5;\n'
                'a ... P { \'alpha < \'beta } @b | @c\n'
                'b ... \'beta - \'alpha => beta\n'
                'P { \'alpha < \'beta } @a | @c\n'
                'c ... P { \'alpha == \'beta } @d | @e\n'
                'd ... \'alpha => gamma\n'
                'Print {\'gamma}\n'
                '!\n'
                'e ... \'alpha - \'beta => alpha\n'
                '@a\n',
                '1\n',
            ),
            (
                '5 => k\n'
                'SP square { k }\n'
                'Print { "k * k = ", \'k }\n'
                '!\n'
                'square ... null => n\n'
                '\'n * \'n => n\n'
                'return\n',
                'k * k = 25\n',
            ),
            (
                emit_address('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'Print { \'undefined_ptr }',
            'P { 1 == 1 } @missing_label | !',
        ],
    ),
    'allo60066': (
        'ALLO',
        'ICI Bucharest Algebraic Language for Linear Optimization with Simplex LP solver / CPython WASI',
        'https://camo.ici.ro/projects/allo/allo.htm',
        [
            (
                'MODEL PROD_MIX\n'
                'RANGE p = [1, 2];\n'
                'VARIABLES x[p] IS FOR [j IN p] x[j] >= 0.0;\n'
                'OBJECTIVES profit IS profit := 3 * x[1] + 5 * x[2]; MAXIMIZE profit\n'
                'CONSTRAINTS\n'
                '  c1 IS c1 := x[1] <= 4;\n'
                '  c2 IS c2 := 2 * x[2] <= 12;\n'
                '  c3 IS c3 := 3 * x[1] + 2 * x[2] <= 18;\n'
                'END\n',
                'MODEL PROD_MIX\nX[1] = 2.0000\nX[2] = 6.0000\nObjective function value: 36.0000\n',
            ),
            (
                'MODEL ALLOCATION\n'
                'FILE alo = "aloc.dat"\n'
                'DATA alo : 2, 2, 10, 12, 8, 6, 1, 2, 2, 1;\n'
                'INTEGER nrprod READ alo IS nrprod > 0; nrres READ alo IS nrres > 0;\n'
                'RANGE prod = [1, nrprod]; res = [1, nrres];\n'
                'REAL c[prod] READ alo IS FOR [j IN prod] c[j] >= 0;\n'
                'REAL b[res] READ alo IS FOR [i IN res] b[i] >= 0;\n'
                'REAL a[res, prod] READ alo IS FOR [i IN res, j IN prod] a[i, j] >= 0;\n'
                'VARIABLES x[prod] IS FOR [j IN prod] x[j] >= 0;\n'
                'OBJECTIVES profit IS profit := SUM [j IN prod] (c[j] * x[j]); MAXIMIZE profit\n'
                'CONSTRAINTS lim[res] IS FOR [i IN res] lim[i] := SUM [j IN prod] (a[i, j] * x[j]) <= b[i];\n'
                'END\n',
                'MODEL ALLOCATION\nX[1] = 1.3333\nX[2] = 3.3333\nObjective function value: 53.3333\n',
            ),
            (
                'MODEL DIET_MIN\n'
                'RANGE f = [1, 2];\n'
                'VARIABLES y[f] IS FOR [i IN f] y[i] IN [1, 10];\n'
                'OBJECTIVES cost IS cost := MAX(2, 4) * y[1] + ABS(-3) * y[2]; MINIMIZE cost\n'
                'CONSTRAINTS req IS req := y[1] + y[2] >= 5;\n'
                'END\n',
                'MODEL DIET_MIN\nY[1] = 1.0000\nY[2] = 4.0000\nObjective function value: 16.0000\n',
            ),
            (
                emit_allo('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'MODEL INFEAS\nVARIABLES x\nOBJECTIVES z IS z := x; MINIMIZE z\nCONSTRAINTS c1 IS c1 := x >= 10; c2 IS c2 := x <= 5;\nEND\n',
            'MODEL BROKEN\nVARIABLES x\n',
        ],
    ),
    'aqasm60066': (
        'aQasm',
        'Atos Quantum Assembly Language with complex statevector simulator / CPython WASI',
        'https://pldb.io/concepts/aqasm.html',
        [
            (
                'BEGIN qubits 2 cbits 2\n'
                'H q[0]\n'
                'CNOT q[0], q[1]\n'
                'END\n',
                'state: |00>:0.5000 |11>:0.5000\ncbits: 00\n',
            ),
            (
                'BEGIN qubits 3 cbits 3\n'
                'X q[0]\n'
                'X q[1]\n'
                'CCNOT q[0], q[1], q[2]\n'
                'MEAS q[0], q[1], q[2] c[0], c[1], c[2]\n'
                'LOGIC c[0] c[0] ^ c[1]\n'
                'END\n',
                'state: |111>:1.0000\ncbits: 011\n',
            ),
            (
                'DEFINE GATE my_x = [[(0,0) (1,0)] [(1,0) (0,0)]]\n'
                'BEGIN qubits 2 cbits 2\n'
                'my_x q[0]\n'
                'MEAS q[0] c[0]\n'
                '? c[0] : CTRL(S) q[0], q[1]\n'
                '? c[0] : X q[1]\n'
                'DAG(S) q[1]\n'
                'END\n',
                'state: |11>:1.0000\ncbits: 10\n',
            ),
            (
                emit_aqasm('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'BEGIN qubits 2\nH q[5]\nEND\n',
            'BEGIN qubits 1\nCNOT q[0]\n',
        ],
    ),
    'bopl60066': (
        'BOPL',
        'Palsberg & Schwartzbach Basic Object Programming Language with late binding / CPython WASI',
        'https://www.cs.ucla.edu/~palsberg/paper/oopsla91.pdf',
        [
            (
                'class Object end Object\n'
                'class True method isTrue Object new end True\n'
                'class False method isTrue nil end False\n'
                'class Natural\n'
                '  var rep\n'
                '  method isZero if rep then False new else True new\n'
                '  method succ (Natural new) update: self\n'
                '  method update: x rep := x; self\n'
                '  method pred if (self isZero) isTrue then self else rep\n'
                '  method less: i\n'
                '    if (i isZero) isTrue then False new\n'
                '    else if (self isZero) isTrue then True new\n'
                '    else (self pred) less: (i pred)\n'
                'end Natural\n'
                'if (((Natural new succ succ) less: (Natural new succ succ succ)) isTrue) then Natural new succ succ else nil\n',
                'Natural(2)\n',
            ),
            (
                'class Base\n'
                '  var x\n'
                '  method init: v x := v; self\n'
                '  method tag "base"\n'
                'end Base\n'
                'class Sub inherits Base\n'
                '  method tag super tag\n'
                '  method clone (self class new) init: x\n'
                'end Sub\n'
                's := Sub new;\n'
                'c := (s init: "ok") clone;\n'
                'if (c instanceOf Base) then write(c tag, ":", c instanceOf Sub) else write("no")\n',
                'base:<Sub>',
            ),
            (
                'class Node\n'
                '  var head, tail\n'
                '  method setHead: h setTail: t head := h; tail := t; self\n'
                '  method cons: x (self class new) setHead: x setTail: self\n'
                '  method head head\n'
                '  method tail tail\n'
                'end Node\n'
                'xs := (Node new cons: "B") cons: "A";\n'
                'writeln(xs head, xs tail head)\n',
                'AB\n',
            ),
            (
                emit_bopl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'class A end A\n(A new) missingMethod\n',
            'class A end A\nUnknownClass new\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60066a.py', k], tests, ref)
