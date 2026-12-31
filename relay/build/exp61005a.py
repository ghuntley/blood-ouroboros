import json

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
        elif ch == '\b':
            out.append('\\b')
        elif ch == '\f':
            out.append('\\f')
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
        elif ch == '\b':
            out.append('\\b')
        elif ch == '\f':
            out.append('\\f')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _make_source(raw, text, k):
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_cial(raw):
    a, b = raw.split(D)
    return _make_source(raw, ':- write("' + _esc_dq(a) + D + _esc_dq(b) + '").\n', 'cial61005')


def emit_cssl(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'PROGRAM EMIT\nINITIAL\n  WRITE "' + _esc_dq(a) + D + _esc_dq(b) + '"\nEND\nEND\n', 'cssl61005')


def emit_detab65(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'PROCEDURE DIVISION.\nMAIN.\n  DISPLAY "' + _esc_dq(a) + D + _esc_dq(b) + '" WITH NO ADVANCING.\n', 'detab6561005')


def emit_ease(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'PREAMBLE\nEND\nMAIN\n  DISPLAY "' + _esc_dq(a) + D + _esc_dq(b) + '"\nEND\n', 'ease61005')


def emit_ellpack(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'FORTRAN.\n  WRITE "' + _esc_dq(a) + D + _esc_dq(b) + '"\nEND.\n', 'ellpack61005')


def emit_xuml(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'invoke LOG::log(message: "' + _esc_dq(a) + D + _esc_dq(b) + '");\n', 'xuml61005')


def emit_formes(raw):
    a, b = raw.split(D)
    return _make_source(raw, '(princ "' + _esc_dq(a) + D + _esc_dq(b) + '")\n', 'formes61005')


def emit_imp72(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'BEGIN\n  OUTSTR("' + _esc_dq(a) + D + _esc_dq(b) + '");\nEND\n', 'imp7261005')


def emit_isps(raw):
    a, b = raw.split(D)
    return _make_source(raw, 'EMIT := BEGIN\n  WRITE("' + _esc_dq(a) + D + _esc_dq(b) + '")\nEND\n', 'isps61005')


def emit_kaleidoscope90(raw):
    a, b = raw.split(D)
    return _make_source(raw, "Transcript show: '" + _esc_sq(a) + D + _esc_sq(b) + "';\n", 'kaleidoscope9061005')


def dyn(d, k='cial61005'):
    return _esc_sq(d) if k == 'kaleidoscope9061005' else _esc_dq(d)


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


SPECS = {
    'cial61005': (
        'CIAL',
        'Interval constraint logic language extending CLP(R) with linear & interval narrowing solvers / CPython WASI',
        'dblp.org/rec/conf/slp/ChiuL94',
        emit_cial,
        [
            (
                ':- X :: [0, 10], Y :: [0, 10], 2 * X + Y #= 8, X + Y #= 5, write(X), write(","), writeln(Y).\n',
                '3,2\n',
            ),
            (
                'rect(W, H) :- W :: [1, 5], H :: [2, 8], W * H #= 12, W #= 3.\n'
                ':- rect(W, H), write(W), write("x"), write(H).\n',
                '3x4',
            ),
            (
                'pick(X) :- X :: [10, 20], X #= 99.\n'
                'pick(42).\n'
                ':- pick(V), writeln(V).\n',
                '42\n',
            ),
            (
                emit_cial('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        ':- X :: [1, 2], Y :: [1, 2], X + Y #= 10, write("NO").\n',
    ),
    'cssl61005': (
        'CSSL',
        'SCi 1967 Continuous System Simulation Language (INITIAL/DYNAMIC/DERIVATIVE topological sorter + RK4 INTEG) / CPython WASI',
        'doi.org/10.1177/003754976700900601',
        emit_cssl,
        [
            (
                'PROGRAM RAMP\n'
                'INITIAL\n'
                '  x0 = 1.0\n'
                'END\n'
                'DYNAMIC\n'
                '  CINTERVAL CI = 0.5\n'
                '  NSTEPS NS = 4\n'
                '  TFIN = 2.0\n'
                '  DERIVATIVE\n'
                '    y = x * 10.0\n'
                '    x = INTEG(dx, x0)\n'
                '    dx = 2.0 * T\n'
                '  END\n'
                'END\n'
                'TERMINAL\n'
                '  PRINT y\n'
                'END\n'
                'END\n',
                '50\n',
            ),
            (
                'PROGRAM STOP_COND\n'
                'CONSTANT rate = 5.0\n'
                'DYNAMIC\n'
                '  CINTERVAL CI = 0.5\n'
                '  NSTEPS NS = 2\n'
                '  DERIVATIVE\n'
                '    s = INTEG(rate, 0.0)\n'
                '  END\n'
                '  IF (s >= 10.0) TERMT(1)\n'
                'END\n'
                'TERMINAL\n'
                '  WRITE "T=", T, ",S=", s\n'
                'END\n'
                'END\n',
                'T=2,S=10',
            ),
            (
                'PROGRAM COND_TEST\n'
                'INITIAL\n'
                '  a = 3\n'
                '  b = 7\n'
                '  IF (a < b) THEN\n'
                '    PRINT a + b\n'
                '  ELSE\n'
                '    PRINT 0\n'
                '  ENDIF\n'
                'END\n'
                'END\n',
                '10\n',
            ),
            (
                emit_cssl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'PROGRAM BAD\nDYNAMIC\n  TFIN = 1.0\n  DERIVATIVE\n    x = y + 1\n    y = x + 1\n  END\nEND\nEND\n',
    ),
    'detab6561005': (
        'DETAB/65',
        'ACM SIGPLAN 1965 decision table preprocessor for COBOL (NOTE/CONDITION/ACTION/RULES) / CPython WASI',
        'pldb.io/concepts/detab-65.html',
        emit_detab65,
        [
            (
                'DATA DIVISION.\n'
                'WORKING-STORAGE SECTION.\n'
                '77 BAL PIC 999 VALUE 600.\n'
                '77 YRS PIC 99 VALUE 1.\n'
                '77 RATING PIC X(8) VALUE "NONE".\n'
                'PROCEDURE DIVISION.\n'
                'MAIN-LOGIC.\n'
                'DECISION TABLE.\n'
                'NOTE. CREDIT-CHECK.\n'
                'CONDITION.\n'
                '  1. BAL > 500\n'
                '  2. YRS > 2\n'
                'ACTION.\n'
                '  1. MOVE "HIGH" TO RATING\n'
                '  2. MOVE "MED" TO RATING\n'
                '  3. MOVE "LOW" TO RATING\n'
                '  4. DISPLAY RATING\n'
                'RULES.\n'
                '  * R1 R2 R3 R4\n'
                '  - Y  Y  N  N\n'
                '  - Y  N  Y  N\n'
                '  -------------\n'
                '  - X  .  .  .\n'
                '  - .  X  X  .\n'
                '  - .  .  .  X\n'
                '  - X  X  X  X\n'
                'END TABLE.\n',
                'MED\n',
            ),
            (
                'DATA DIVISION.\n'
                'WORKING-STORAGE SECTION.\n'
                '77 HRS PIC 99 VALUE 45.\n'
                '77 PAY PIC 999 VALUE 0.\n'
                'PROCEDURE DIVISION.\n'
                'MAIN.\n'
                'DECISION TABLE.\n'
                'CONDITION.\n'
                '  1. HRS > 40\n'
                '  2. PAY = 0\n'
                'ACTION.\n'
                '  1. COMPUTE PAY = (HRS - 40) * 10\n'
                '  2. PERFORM SHOW-PAY\n'
                'RULES.\n'
                '  - Y N\n'
                '  - - -\n'
                '  -----\n'
                '  - X .\n'
                '  - X X\n'
                'END TABLE.\n'
                'STOP RUN.\n'
                'SHOW-PAY.\n'
                '  DISPLAY PAY WITH NO ADVANCING.\n',
                '50',
            ),
            (
                'DATA DIVISION.\n'
                'WORKING-STORAGE SECTION.\n'
                '77 X PIC 99 VALUE 10.\n'
                'PROCEDURE DIVISION.\n'
                'START.\n'
                '  ADD 5 TO X.\n'
                '  MULTIPLY 3 BY X.\n'
                '  SUBTRACT 3 FROM X.\n'
                '  DISPLAY X.\n',
                '42\n',
            ),
            (
                emit_detab65('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'PROCEDURE DIVISION.\nMAIN.\nDECISION TABLE.\nCONDITION.\n  1. 1 = 1\nACTION.\n  1. DISPLAY "X"\nRULES.\n  - Y N\n  -----\n  - X\nEND TABLE.\n',
    ),
    'ease61005': (
        'EAS-E',
        'Markowitz/Malhotra/Pazel Entity-Attribute-Set language (PREAMBLE, CREATE, FILE IN, FOR EACH) / CPython WASI',
        'pldb.io/concepts/eas-e.html',
        emit_ease,
        [
            (
                'PREAMBLE\n'
                '  EVERY ORDER HAS A CODE, A TOTAL\n'
                '  DEFINE QUEUE AS A FIFO SET\n'
                'END\n'
                'MAIN\n'
                '  CREATE AN ORDER CALLED O1\n'
                '  LET O1.CODE = "A1"\n'
                '  LET O1.TOTAL = 25\n'
                '  FILE O1 IN QUEUE\n'
                '  CREATE AN ORDER CALLED O2\n'
                '  LET O2.CODE = "B2"\n'
                '  LET O2.TOTAL = 90\n'
                '  FILE O2 IN QUEUE\n'
                '  FOR EACH X IN QUEUE WITH X.TOTAL > 50 DO\n'
                '    PRINT X.CODE, X.TOTAL\n'
                '  LOOP\n'
                'END\n',
                'B2 90\n',
            ),
            (
                'PREAMBLE\n'
                '  EVERY DEPT HAS A NAME AND OWNS A STAFF\n'
                '  EVERY EMP HAS A PAY\n'
                'END\n'
                'MAIN\n'
                '  CREATE A DEPT CALLED D\n'
                '  LET D.NAME = "ENG"\n'
                '  CREATE AN EMP CALLED E1\n'
                '  LET E1.PAY = 10\n'
                '  CREATE AN EMP CALLED E2\n'
                '  LET E2.PAY = 32\n'
                '  FILE E1 IN D.STAFF\n'
                '  FILE E2 IN D.STAFF\n'
                '  REMOVE E1 FROM D.STAFF\n'
                '  FOR EACH E IN D.STAFF DO\n'
                '    DISPLAY E.PAY\n'
                '  LOOP\n'
                'END\n',
                '32',
            ),
            (
                'PREAMBLE\n'
                '  EVERY ITEM HAS A VAL\n'
                'END\n'
                'MAIN\n'
                '  CREATE AN ITEM CALLED IT\n'
                '  LET IT.VAL = 7\n'
                '  IF IT.VAL * 6 == 42 THEN\n'
                '    PRINT "OK"\n'
                '  ELSE\n'
                '    PRINT "NO"\n'
                '  ENDIF\n'
                '  DESTROY IT\n'
                'END\n',
                'OK\n',
            ),
            (
                emit_ease('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'PREAMBLE\nEND\nMAIN\n  CREATE AN UNDECLARED CALLED X\nEND\n',
    ),
    'ellpack61005': (
        'ELLPACK',
        'Purdue University elliptic PDE problem-solving language (EQUATION/DOMAIN/BOUNDARY/GRID/SOLUTION) / CPython WASI',
        'pldb.io/concepts/ellpack.html',
        emit_ellpack,
        [
            (
                'EQUATION.\n  UXX + UYY = 0\n'
                'DOMAIN.\n  X .EQ. 0.0 .TO. 1.0\n  Y .EQ. 0.0 .TO. 1.0\n'
                'BOUNDARY.\n  U = 10.0 ON ALL SIDES\n'
                'GRID.\n  4, 4\n'
                'SOLUTION.\n  5 POINT STAR.\n'
                'OUTPUT.\n  PRINT U(2, 2)\n'
                'END.\n',
                '10\n',
            ),
            (
                'EQUATION.\n  UXX + UYY = 0\n'
                'DOMAIN.\n  X .EQ. 0.0 .TO. 1.0\n  Y .EQ. 0.0 .TO. 1.0\n'
                'BOUNDARY.\n  U = X + Y ON ALL SIDES\n'
                'GRID.\n  4, 4\n'
                'SOLUTION.\n  5 POINT STAR.\n'
                'OUTPUT.\n  PRINT U(2, 2)\n'
                'END.\n',
                '1\n',
            ),
            (
                'FORTRAN.\n  PRINT *, 6 * 7\nEND.\n',
                '42\n',
            ),
            (
                emit_ellpack('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'SOLUTION.\nEND.\n',
    ),
    'xuml61005': (
        'Executable UML',
        'Shlaer-Mellor / xtUML Object Action Language (OAL classes, relationships, queries, LOG) / CPython WASI',
        'en.wikipedia.org/wiki/Executable_UML',
        emit_xuml,
        [
            (
                'class Driver { name; }\n'
                'class Car { plate; }\n'
                'rel R1: Driver -> Car;\n'
                'create object instance d of Driver;\n'
                'd.name = "Ada";\n'
                'create object instance c of Car;\n'
                'c.plate = "X1";\n'
                'relate d to c across R1;\n'
                'select one owner related by c->Driver[R1];\n'
                'invoke LOG::writeln(message: owner.name);\n',
                'Ada\n',
            ),
            (
                'class Item { qty; }\n'
                'create object instance a of Item;\n'
                'a.qty = 1;\n'
                'create object instance b of Item;\n'
                'b.qty = 5;\n'
                'create object instance c of Item;\n'
                'c.qty = 4;\n'
                'select many big from instances of Item where (selected.qty > 2);\n'
                'sum = 0;\n'
                'for each x in big\n'
                '  sum = sum + x.qty;\n'
                'end for;\n'
                'invoke LOG::log(message: sum);\n',
                '9',
            ),
            (
                'class A { v; }\n'
                'class B { v; }\n'
                'rel R2: A -> B;\n'
                'create object instance x of A;\n'
                'create object instance y of B;\n'
                'relate x to y across R2;\n'
                'unrelate x from y across R2;\n'
                'select one z related by x->B[R2];\n'
                'if (empty z)\n'
                '  invoke LOG::log(message: "EMPTY");\n'
                'else\n'
                '  invoke LOG::log(message: "FOUND");\n'
                'end if;\n',
                'EMPTY',
            ),
            (
                emit_xuml('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'create object instance x of NoSuchClass;\n',
    ),
    'formes61005': (
        'Formes',
        'IRCAM object- and time-oriented Lisp composition language (process, env, each-time, tnorm) / CPython WASI',
        'foldoc.org/FORMES',
        emit_formes,
        [
            (
                '(de scale-amp () (*= amp 3) (print amp))\n'
                "(process new 'VOICE env: '((duration 1.0) (amp 8)) each-time: '((scale-amp)) children: '())\n"
                "(process new 'SCORE env: '((duration 1.0)) each-time: '() children: '(VOICE))\n"
                "(run 'SCORE 1.0)\n",
                '24\n',
            ),
            (
                '(de show-t () (princ (tnorm) ","))\n'
                "(process new 'P1 env: '((duration 1.0)) each-time: '((show-t)) children: '())\n"
                "(P1 new 'P2 env: '((duration 0.5)))\n"
                "(run 'P2 0.25)\n",
                '0,0.5,',
            ),
            (
                '(de fact (n) (if (= n 0) 1 (* n (fact (- n 1)))))\n'
                '(print (fact 5))\n',
                '120\n',
            ),
            (
                emit_formes('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        "(run 'MISSING_PROCESS)\n",
    ),
    'imp7261005': (
        'IMP72',
        'Irons/Bilofsky extensible systems language (augmented-BNF syntax statements, => cond, octal B) / CPython WASI',
        'pldb.io/concepts/imp72.html',
        emit_imp72,
        [
            (
                '<EXP> ::= ABS ( <A> ) ::= "A<0=>-A ELSE A";\n'
                'BEGIN\n'
                '  INTEGER x := -13;\n'
                '  PRINT(ABS(x) + 15B);\n'
                'END\n',
                '26\n',
            ),
            (
                '<STMT> ::= INC <X> ::= "X := X + 1";\n'
                'BEGIN\n'
                '  INTEGER s := 0, i;\n'
                '  FOR i := 1 STEP 1 UNTIL 4 DO INC s;\n'
                '  OUTSTR(s * 10 + 2);\n'
                'END\n',
                '42',
            ),
            (
                'PROCEDURE fact(n);\n'
                '  RETURN (n <= 1 => 1 ELSE n * fact(n - 1));\n'
                'BEGIN\n'
                '  PRINT(fact(5));\n'
                'END\n',
                '120\n',
            ),
            (
                emit_imp72('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BEGIN\n  OUTSTR(unknown_proc(1));\nEND\n',
    ),
    'isps61005': (
        'ISPS',
        'Barbacci CMU Instruction Set Processor Specifications (bit-sliced registers, DECODE, NEXT, REPEAT) / CPython WASI',
        'doi.org/10.1109/TC.1981.6312154',
        emit_isps,
        [
            (
                '! Simple 16-bit Accumulator Machine\n'
                'CPU := BEGIN\n'
                '** Memory.State **\n'
                '  MP[0:15]<0:15>, AC<0:15>, IR<0:15>\n'
                '  MP[2] = 35 NEXT\n'
                '  MP[3] = 7 NEXT\n'
                '  AC = 0 NEXT\n'
                '  IR = 2 NEXT ! opcode 0, addr 2\n'
                '  RUN := BEGIN\n'
                '    DECODE IR<0:3> => BEGIN\n'
                '      #0 := AC = AC + MP[IR<4:15>],\n'
                '      #1 := AC = AC - MP[IR<4:15>]\n'
                '    END\n'
                '  END NEXT\n'
                '  RUN NEXT\n'
                '  IR = 4099 NEXT ! opcode 1, addr 3\n'
                '  RUN NEXT\n'
                '  WRITELN(AC)\n'
                'END\n',
                '28\n',
            ),
            (
                'LOOPPROC := BEGIN\n'
                '  R<0:7>, SUM<0:7>\n'
                '  R = 255 NEXT\n'
                '  R = R + 2 NEXT ! 8-bit wrap -> 1\n'
                '  SUM = 0 NEXT\n'
                '  CNT := BEGIN\n'
                '    REPEAT BEGIN\n'
                '      SUM = SUM + R NEXT\n'
                '      R = R + 1 NEXT\n'
                '      IF R EQL 4 => LEAVE CNT\n'
                '    END\n'
                '  END NEXT\n'
                '  CNT NEXT\n'
                '  WRITE(SUM)\n'
                'END\n',
                '6',
            ),
            (
                'BITS := BEGIN\n'
                '  W<0:15>\n'
                '  W = 0 NEXT\n'
                '  W<0:3> = #A NEXT\n'
                '  W<12:15> = 5 NEXT\n'
                '  WRITE(W<0:3>, ":", W<12:15>)\n'
                'END\n',
                '10:5',
            ),
            (
                emit_isps('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'BAD := BEGIN\n  R<0:7>\n  R<0:15> = 1\nEND\n',
    ),
    'kaleidoscope9061005': (
        "Kaleidoscope'90",
        'Freeman-Benson & Borning Constraint Imperative Programming language (always, once, while-assert, bidirectional solver) / CPython WASI',
        'pldb.io/concepts/kaleidoscope90.html',
        emit_kaleidoscope90,
        [
            (
                'always: c * 9 / 5 + 32 = f;\n'
                'c = 100;\n'
                'display(f);\n'
                'f = 32;\n'
                'write(c);\n',
                '212\n0',
            ),
            (
                'always: y = x * 10;\n'
                'x = 1;\n'
                'while x < 4 do\n'
                '  x := x + 1;\n'
                'end while;\n'
                'once: z = y + 2;\n'
                'display(z);\n',
                '42\n',
            ),
            (
                'flag = 1;\n'
                'a = 5;\n'
                'while flag = 1 assert b = a * 2 + 1;\n'
                "if b > 10 then Transcript show: 'OK'; else Transcript show: 'NO'; end if;\n",
                'OK',
            ),
            (
                emit_kaleidoscope90("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        'always: x = 1;\nalways: x = 2;\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
refs = {k: ref for k, (_, _, ref, _, _, _) in SPECS.items()}
tests = {k: tlist for k, (_, _, _, _, tlist, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tlist, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61005a.py', k], tlist, ref)
