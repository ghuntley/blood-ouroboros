import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        elif ch == '\0': out.append('\\0')
        elif o < 32 or o >= 127: out.append(f'\\x{o:02x}')
        else: out.append(ch)
    return ''.join(out)


def emit_lambdapi(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print "{_c_esc(a)}{D}{_c_esc(b)}";\n')
    s.raw = raw; s.k = 'lambdapi62010'
    return s


def emit_numerica(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print "{_c_esc(a)}{D}{_c_esc(b)}";\n')
    s.raw = raw; s.k = 'numerica62010'
    return s


def emit_qpl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'print "{_c_esc(a)}{D}{_c_esc(b)}";\n')
    s.raw = raw; s.k = 'qpl62010'
    return s


def emit_pl516(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'BEGIN\n  WRITE("{_c_esc(a)}{D}{_c_esc(b)}");\nEND.\n')
    s.raw = raw; s.k = 'pl51662010'
    return s


def emit_robex(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    s = Source(f'PARTNO / TBL\nPRINT / "{_c_esc(a)}{D}{_c_esc(b)}"\n')
    s.raw = raw; s.k = 'robex62010'
    return s


def _marker(s):
    i = 0
    while f'@@MK{i}@@' in s:
        i += 1
    return f'@@MK{i}@@'


def py_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t):
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    'lambdapi62010': ['Lambdapi', 'Deducteam lambda-Pi calculus modulo rewriting proof assistant / CPython WASI'],
    'numerica62010': ['Numerica', 'Van Hentenryck nonlinear global optimization & equation solver / CPython WASI'],
    'qpl62010': ['QPL', 'Selinger Quantum Programming Language with unitary gates & measurement / CPython WASI'],
    'pl51662010': ['PL516', 'Bell & Wichmann NPL Honeywell DDP-516 structured systems language / CPython WASI'],
    'robex62010': ['ROBEX', 'RWTH Aachen EXAPT-derived offline robot spatial language / CPython WASI'],
}

wrap = {
    'lambdapi62010': emit_lambdapi,
    'numerica62010': emit_numerica,
    'qpl62010': emit_qpl,
    'pl51662010': emit_pl516,
    'robex62010': emit_robex,
}

tests = {
    'lambdapi62010': [
        (
            'symbol Bool : TYPE;\n'
            'symbol true : Bool;\n'
            'symbol false : Bool;\n'
            'symbol not : Bool → Bool;\n'
            'rule not true ↪ false\n'
            'with not false ↪ true;\n'
            'assert typable not false : Bool;\n'
            'compute not (not true);\n'
            'compute not true;\n',
            'true\nfalse\n',
        ),
        (
            'symbol Nat : TYPE;\n'
            'symbol z : Nat;\n'
            'symbol s : Nat → Nat;\n'
            'symbol add : Nat → Nat → Nat;\n'
            'rule add z $y ↪ $y\n'
            'with add (s $x) $y ↪ s (add $x $y);\n'
            'assert typable add (s z) (s (s z)) : Nat;\n'
            'compute add (s z) (s (s z));\n',
            's (s (s z))\n',
        ),
        (
            'symbol T : TYPE;\n'
            'symbol ok : T;\n'
            'assert typable ok : T;\n'
            'compute ok;\n',
            'ok\n',
        ),
        (
            emit_lambdapi('LP1\n"__INSERT_TABLE__"\tLP2\n').replace(D, 'k9X'),
            'LP1\n"k9X"\tLP2\n',
        ),
    ],
    'numerica62010': [
        (
            'const {\n  real r2 = 25.0;\n}\n'
            'var {\n  real x in [1.0, 5.0];\n  real y in [1.0, 5.0];\n}\n'
            'solve {\n  x^2 + y^2 == r2;\n  x - y == 1.0;\n}\n',
            'x=4.0000 y=3.0000\n',
        ),
        (
            'var {\n  real x in [0.5, 2.0];\n}\n'
            'solve {\n  exp(x) - 2.0 * x - 1.0 == 0.0;\n}\n',
            'x=1.2564\n',
        ),
        (
            'var {\n  real a in [3.5, 10.0];\n  real b in [1.0, 3.5];\n}\n'
            'solve {\n  a * b == 12.0;\n  a + b == 7.0;\n}\n',
            'a=4.0000 b=3.0000\n',
        ),
        (
            emit_numerica('NU1\n"__INSERT_TABLE__"\\NU2\n').replace(D, 'm8X'),
            'NU1\n"m8X"\\NU2\n',
        ),
    ],
    'qpl62010': [
        (
            'new qbit q := 0;\n'
            'q *= H;\n'
            'q *= Z;\n'
            'q *= H;\n'
            'measure q then { print "0"; } else { print "1"; }\n',
            '1',
        ),
        (
            'new qbit q0 := 0;\n'
            'new qbit q1 := 0;\n'
            'q0 *= X;\n'
            'q0, q1 *= CNOT;\n'
            'measure q0 then { print "A0"; } else { print "A1"; }\n'
            'measure q1 then { print "B0"; } else { print "B1"; }\n',
            'A1B1',
        ),
        (
            'new qbit q := 1;\n'
            'q *= H;\n'
            'q *= H;\n'
            'measure q then { println "zero"; } else { println "one"; }\n',
            'one\n',
        ),
        (
            emit_qpl('QP1\n"__INSERT_TABLE__"\tQP2\n').replace(D, 'n7X'),
            'QP1\n"n7X"\tQP2\n',
        ),
    ],
    'pl51662010': [
        (
            'BEGIN\n'
            '  INTEGER S;\n'
            '  PROCEDURE ACCUM(A, B);\n'
            '  VALUE A, B; INTEGER A, B;\n'
            '  BEGIN\n'
            '    A := A + B;\n'
            '  END;\n'
            '  S := 0;\n'
            '  FOR B := 1 STEP 1 UNTIL 5 DO\n'
            '  BEGIN\n'
            '    ACCUM(S, B);\n'
            '    S := A;\n'
            '  END;\n'
            '  PRINT("SUM=", S);\n'
            'END.\n',
            'SUM=15\n',
        ),
        (
            'BEGIN\n'
            '  INTEGER X, Y;\n'
            '  X := 30000; Y := 5000;\n'
            '  A := X + Y;\n'
            '  WRITE("C=", C, " A=", A);\n'
            'END.\n',
            'C=1 A=-30536',
        ),
        (
            'BEGIN\n'
            '  INTEGER X, Y;\n'
            '  COMMENT "Check IF/ELSE";\n'
            '  X := 12; Y := 42;\n'
            '  IF X < Y THEN PRINT(Y) ELSE PRINT(X);\n'
            'END.\n',
            '42\n',
        ),
        (
            emit_pl516('PL1\n"__INSERT_TABLE__"\\PL2\n').replace(D, 'p6X'),
            'PL1\n"p6X"\\PL2\n',
        ),
    ],
    'robex62010': [
        (
            'PARTNO / CELL01\n'
            'UNITS / MM\n'
            'TABLE = PLANE / 0, 0, 10, 0, 0, 1\n'
            'BOX = BLOCK / 50, 60, 0, 20, 20, 15\n'
            'MOVE / BOX, UNDERSIDE, AGAINST, TABLE, TOP\n'
            'REPORT / BOX\n',
            'CELL01:BOX@(50.0,60.0,10.0)MM\n',
        ),
        (
            'PARTNO / STACK\n'
            'UNITS / MM\n'
            'BASE = BLOCK / 10, 20, 0, 40, 40, 25\n'
            'CAP = BLOCK / 10, 20, 0, 20, 20, 5\n'
            'MOVE / CAP, UNDERSIDE, AGAINST, BASE, TOP\n'
            'REPORT / CAP\n',
            'STACK:CAP@(10.0,20.0,25.0)MM\n',
        ),
        (
            'PARTNO / MSG\n'
            'PRINT / "EXAPT-OK"\n',
            'EXAPT-OK',
        ),
        (
            emit_robex('RB1\n"__INSERT_TABLE__"\tRB2\n').replace(D, 'r5X'),
            'RB1\n"r5X"\tRB2\n',
        ),
    ],
}

bad = {
    'lambdapi62010': 'symbol A : TYPE; symbol x : A; assert typable x : TYPE;',  # type error
    'numerica62010': 'var { real x in [10.0, 20.0]; } solve { x^2 - 4.0 == 0.0; }',  # out of bounds
    'qpl62010': 'q *= H;',  # undeclared qubit
    'pl51662010': 'BEGIN X := 1; END.',  # undeclared integer X
    'robex62010': 'MOVE / GHOST, UNDERSIDE, AGAINST, TABLE, TOP',  # unknown object
}

refs = {
    'lambdapi62010': 'lambdapi.readthedocs.io/en/latest/',
    'numerica62010': 'pldb.io/concepts/numerica.html',
    'qpl62010': 'mscs.dal.ca/~selinger/qpl/',
    'pl51662010': 'pldb.io/concepts/pl516.html',
    'robex62010': 'pldb.io/concepts/robex.html',
}


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp62010a.py', k], tests[k], refs[k])
