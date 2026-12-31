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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_at(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '@':
            out.append('\\@')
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
    assert raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_abclf(raw):
    left, right = raw.split(D)
    parts = ['(begin\n']
    for ch in _chunk(left):
        parts.append('  (display "' + _esc_dq(ch) + '")\n')
    parts.append('  (display "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (display "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'abclf60060')


def emit_act3(raw):
    left, right = raw.split(D)
    parts = ['(define (emitter)\n  (is-communication (emit) do\n']
    for ch in _chunk(left):
        parts.append('    (print "' + _esc_dq(ch) + '")\n')
    parts.append('    (print "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('    (print "' + _esc_dq(ch) + '")\n')
    parts.append('  ))\n(send (new emitter) (emit))\n')
    return _make_source(raw, ''.join(parts), 'act360060')


def emit_amtran(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    parts.append('PRINT "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('PRINT "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'amtran60060')


def emit_autocoder(raw):
    left, right = raw.split(D)
    data = []
    code = ['       JOB   EMIT\n']
    idx = 0
    for ch in _chunk(left):
        lbl = f'L{idx}'
        idx += 1
        data.append(f'{lbl:<7}DCW   @{_esc_at(ch)}@\n')
        code.append(f'       PUT   {lbl}\n')
    data.append(f'{"TDAT":<7}DCW   @{D}@\n')
    code.append('       PUT   TDAT\n')
    for ch in _chunk(right):
        lbl = f'R{idx}'
        idx += 1
        data.append(f'{lbl:<7}DCW   @{_esc_at(ch)}@\n')
        code.append(f'       PUT   {lbl}\n')
    code.append('       H\n')
    text = ''.join(data) + ''.join(code) + '       END   EMIT\n'
    # Add START label so END START resolves cleanly
    text = ''.join(data) + '       JOB   EMIT\nSTART  CS\n' + ''.join(code[1:]) + '       END   START\n'
    return _make_source(raw, text, 'autocoder60060')


def emit_bertrand(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('display("' + _esc_dq(ch) + '");\n')
    parts.append('display("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('display("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'bertrand60060')


def emit_cclu(raw):
    left, right = raw.split(D)
    parts = ['main = proc ()\n    po: stream := stream$primary_output()\n']
    for ch in _chunk(left):
        parts.append('    stream$puts(po, "' + _esc_dq(ch) + '")\n')
    parts.append('    stream$puts(po, "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('    stream$puts(po, "' + _esc_dq(ch) + '")\n')
    parts.append('end main\n')
    return _make_source(raw, ''.join(parts), 'cclu60060')


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP60060_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "d='__INSERT_TABLE__'\nprint(" + json.dumps(s) + '.replace(' + json.dumps(m) + ',d),end="")\n'


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__EXP60060_D__'
    while m in t:
        m = '_' + m + '_'
    s = t.replace(D, m)
    return "const d='__INSERT_TABLE__';std.out.puts(" + json.dumps(s) + '.split(' + json.dumps(m) + ').join(d));\n'


wrap = {
    'abclf60060': emit_abclf,
    'act360060': emit_act3,
    'amtran60060': emit_amtran,
    'autocoder60060': emit_autocoder,
    'bertrand60060': emit_bertrand,
    'cclu60060': emit_cclu,
}

SPECS = {
    'abclf60060': (
        'ABCL/f',
        'Concurrent OO Lisp/Scheme with active objects (create), futures (!, future) and implicit synchronization / CPython WASI',
        'pldb.io/concepts/abcl-f.html',
        [
            (
                '(define worker\n'
                '  (create\n'
                '    (object ((bias 5))\n'
                '      ((compute-heavy x) (+ (* x x) bias)))))\n'
                '(let ((fut (worker ! compute-heavy 6)))\n'
                '  (print (+ 1 fut)))\n',
                '42\n',
            ),
            (
                '(define (fact n)\n'
                '  (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(let ((f1 (future (fact 5)))\n'
                '      (f2 (future (fact 4))))\n'
                '  (display (+ f1 f2))\n'
                '  (newline))\n',
                '144\n',
            ),
            (
                '(define counter\n'
                '  (create\n'
                '    (object ((n 0))\n'
                '      ((inc d) (set! n (+ n d)) n))))\n'
                '(display (touch (counter ! inc 3)))\n'
                '(display ":")\n'
                '(print (await (! counter inc 4)))\n',
                '3:7\n',
            ),
            (
                emit_abclf('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(let ((obj (create (object () ((ok x) x)))))\n  (await (obj ! missing 1)))\n',
            '(begin (display "unclosed")\n',
        ],
    ),
    'act360060': (
        'Act3',
        'MIT Actor model language with define/is-communication, new, send, become and FIFO actor mailbox scheduling / CPython WASI',
        'foldoc.org/Act3',
        [
            (
                '(define (factorial-worker (with client) (with n))\n'
                '  (is-communication (compute) do\n'
                '    (if (= n 0)\n'
                '      (then do (send client 1))\n'
                '      (else do\n'
                '        (let ((c (new multiplier-customer client n)))\n'
                '          (send (new factorial-worker c (- n 1)) (compute)))))))\n'
                '(define (multiplier-customer (with client) (with n))\n'
                '  (is-communication (result) do\n'
                '    (send client (* n result))))\n'
                '(define (printer)\n'
                '  (is-communication (v) do (println "FACT=" v)))\n'
                '(send (new factorial-worker (new printer) 5) (compute))\n',
                'FACT=120\n',
            ),
            (
                '(define (acc (with sum))\n'
                '  (is-communication (add x) do\n'
                '    (become (new acc (+ sum x))))\n'
                '  (is-communication (show) do\n'
                '    (println "SUM=" sum)))\n'
                '(let ((a (new acc 10)))\n'
                '  (send a (add 5))\n'
                '  (send a (add 27))\n'
                '  (send a (show)))\n',
                'SUM=42\n',
            ),
            (
                '(define (ping (with target) (with left))\n'
                '  (is-communication (step) do\n'
                '    (print left " ")\n'
                '    (if (> left 1)\n'
                '      (then do (send target (step (- left 1))))\n'
                '      (else do (println "DONE")))))\n'
                '(define (relay (with nxt))\n'
                '  (is-communication (step k) do\n'
                '    (become (new ping nxt k))\n'
                '    (send nxt (step))))\n'
                '(let ((p (new ping (new printer_end) 3)))\n'
                '  (send p (step)))\n'.replace('(new printer_end)', '(new sink)')
                .replace('(define (ping', '(define (sink) (is-communication (step k) do (println "END:" k)))\n(define (ping'),
                '3 END:2\n',
            ),
            (
                emit_act3('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '(define (a) (is-communication (hi) do (print "hi")))\n(send (new a) (bye))\n',
            '(define (broken (with x)\n',
        ],
    ),
    'amtran60060': (
        'AMTRAN 70',
        'NASA Marshall conversational math/array translator with RANGE OF, array subscripts, SUBROUTINE, DO and PRINT/TYPE / CPython WASI',
        'pldb.io/concepts/amtran-70.html',
        [
            (
                'ARRAY A(4)\n'
                'RANGE OF I = 1(1)4\n'
                'DO\n'
                '  A(I) = I * I\n'
                'END DO\n'
                'PRINT "SUM=", SUM(A)\n',
                'SUM=30\n',
            ),
            (
                'SUBROUTINE SHOWVAL(K)\n'
                '  IF K > 2 THEN\n'
                '    TYPE "BIG:", K\n'
                '  ELSE\n'
                '    TYPE "SMALL:", K\n'
                '  END IF\n'
                'END SUBROUTINE\n'
                'CALL SHOWVAL(1)\n'
                'CALL SHOWVAL(5)\n',
                'SMALL:1\nBIG:5\n',
            ),
            (
                'X = ARRAY(0, 4, 3)\n'
                'Y = X * 2 + 1\n'
                'PRINT Y(1), ",", Y(2), ",", Y(3)\n',
                '1,5,9\n',
            ),
            (
                emit_amtran('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'PRINT UNKNOWN_VAR\n',
            'DO I = 1(1)5\n  PRINT I\n',
        ],
    ),
    'autocoder60060': (
        'AUTOCODER III',
        'IBM 705/1401 macro-assembler with JOB/ORG/EQU, MACRO/MEND, DCW constants, MCW, arithmetic, branches, PUT/W and H/END / CPython WASI',
        'pldb.io/concepts/autocoder-iii.html',
        [
            (
                '       JOB   SUM\n'
                'SUM    DCW   0\n'
                'COUNT  DCW   5\n'
                'ONE    DCW   1\n'
                'ZERO   DCW   0\n'
                'START  A     COUNT,SUM\n'
                '       S     ONE,COUNT\n'
                '       C     COUNT,ZERO\n'
                '       BH    START\n'
                '       W     SUM\n'
                '       H\n'
                '       END   START\n',
                '15\n',
            ),
            (
                'EMIT2  MACRO A,B\n'
                '       PUT   A\n'
                '       W     B\n'
                '       MEND\n'
                'P1     DCW   @IBM-@\n'
                'P2     DCW   @705@\n'
                '       JOB   MAC\n'
                'START  EMIT2 P1,P2\n'
                '       H\n'
                '       END   START\n',
                'IBM-705\n',
            ),
            (
                'MSG    DCW   @OK@\n'
                'A      DCW   6\n'
                'B      DCW   7\n'
                '       JOB   MUL\n'
                'START  M     B,A\n'
                '       PUT   MSG\n'
                '       W     A\n'
                '       H\n'
                '       END   START\n',
                'OK42\n',
            ),
            (
                emit_autocoder('a@b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a@b\\c\nd\nZ',
            ),
        ],
        [
            '       JOB   NOEND\n       H\n',
            '       JOB   BAD\n       BOGUSOP 1,2\n       END\n',
        ],
    ),
    'bertrand60060': (
        'Bertrand',
        'William Leler 1987 augmented term-rewriting constraint language with equational rewrite rules, solver and display streams / CPython WASI',
        'foldoc.org/Bertrand',
        [
            (
                'midpoint(point(X1, Y1), point(X2, Y2)) => point((X1 + X2) / 2, (Y1 + Y2) / 2);\n'
                'displayln(midpoint(point(2, 4), point(8, 10)));\n',
                'point(5, 7)\n',
            ),
            (
                'solve {\n'
                '  2 * x + 3 == 11;\n'
                '  x + y == 10;\n'
                '}\n'
                'displayln("x=", x, ",y=", y);\n',
                'x=4,y=6\n',
            ),
            (
                'fact(0) => 1;\n'
                'fact(1) => 1;\n'
                'square(N) => N * N;\n'
                'displayln(square(6) + fact(1));\n',
                '37\n',
            ),
            (
                emit_bertrand('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'solve { x + 1 == x + 2; }\n',
            'displayln("unclosed";\n',
        ],
    ),
    'cclu60060': (
        'CCLU',
        'Cambridge Concurrent CLU with cluster/rep, iter/yield, monitor/critical, fork/join, chan and stream$puts / CPython WASI',
        'foldoc.org/Concurrent+CLU',
        [
            (
                'counter = cluster is make, inc, value\n'
                '    rep = int\n'
                '    make = proc (v: int) returns (counter)\n'
                '        return(up(v))\n'
                '    end make\n'
                '    inc = proc (c: counter, d: int) returns (counter)\n'
                '        return(up(down(c) + d))\n'
                '    end inc\n'
                '    value = proc (c: counter) returns (int)\n'
                '        return(down(c))\n'
                '    end value\n'
                'end counter\n'
                'main = proc ()\n'
                '    po: stream := stream$primary_output()\n'
                '    c: counter := counter$make(10)\n'
                '    c := counter$inc(c, 32)\n'
                '    stream$putl(po, int$unparse(counter$value(c)))\n'
                'end main\n',
                '42\n',
            ),
            (
                'evens = iter (n: int) yields (int)\n'
                '    for i: int in int$from_to(1, n) do\n'
                '        if (i - (i / 2) * 2) = 0 then\n'
                '            yield(i)\n'
                '        end\n'
                '    end\n'
                'end evens\n'
                'main = proc ()\n'
                '    po: stream := stream$primary_output()\n'
                '    sum: int := 0\n'
                '    for k: int in evens(6) do\n'
                '        sum := sum + k\n'
                '    end\n'
                '    stream$putl(po, int$unparse(sum))\n'
                'end main\n',
                '12\n',
            ),
            (
                'worker = proc (ch: chan, x: int) returns (int)\n'
                '    chan$send(ch, x * x)\n'
                '    return(x * x)\n'
                'end worker\n'
                'main = proc ()\n'
                '    po: stream := stream$primary_output()\n'
                '    ch: chan := chan$create()\n'
                '    t1: task := fork worker(ch, 5)\n'
                '    t2: task := fork worker(ch, 6)\n'
                '    a: int := join(t1)\n'
                '    b: int := join(t2)\n'
                '    stream$putl(po, int$unparse(chan$recv(ch) + chan$recv(ch)))\n'
                'end main\n',
                '61\n',
            ),
            (
                emit_cclu('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'main = proc ()\n    ch: chan := chan$create()\n    x: int := chan$recv(ch)\nend main\n',
            'main = proc ()\n    x: int := 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp60060a.py', k], tests, ref)
