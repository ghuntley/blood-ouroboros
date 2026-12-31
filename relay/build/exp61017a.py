import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw):
    assert raw.isascii() and raw.count(D) == 1
    out = Source(code)
    out.raw = raw
    assert out.isascii() and out.count(D) == 1
    return out


def _sq_runs(s):
    out = []
    run = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != "'":
            run.append(ch)
        else:
            if run:
                out.append((True, ''.join(run)))
                run = []
            out.append((False, o))
    if run:
        out.append((True, ''.join(run)))
    return out


def _dq_escape(s):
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
        elif ch == '\0':
            out.append('\\0')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)


def emit_dibol(raw):
    left, right = raw.split(D)
    items = []
    for is_run, v in _sq_runs(left):
        items.append("'" + v + "'" if is_run else f'CHAR({v})')
    items.append("'" + D + "'")
    for is_run, v in _sq_runs(right):
        items.append("'" + v + "'" if is_run else f'CHAR({v})')
    stmts = []
    for i in range(0, len(items), 32):
        stmts.append('    WRITES(8, ' + ', '.join(items[i:i + 32]) + ')')
    code = 'START\nPROC\n    OPEN(8, O, \'TT:\')\n' + '\n'.join(stmts) + '\nEND\n'
    return _make_source(code, raw)


def emit_enchilada(raw):
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('"' + _dq_escape(left) + '" put')
    parts.append('"' + D + '" put')
    if right:
        parts.append('"' + _dq_escape(right) + '" put')
    return _make_source('\n'.join(parts) + '\n', raw)


def emit_facile(raw):
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('print_string "' + _dq_escape(left) + '"')
    stmts.append('print_string "' + D + '"')
    if right:
        stmts.append('print_string "' + _dq_escape(right) + '"')
    return _make_source(';\n'.join(stmts) + '\n', raw)


def emit_frame(raw):
    left, right = raw.split(D)
    lines = ['@@[target("python_3")]', '@@system Emitter {', '  interface:', '    emit()', '  machine:', '    $Ready {', '      emit() {']
    if left:
        lines.append('        write("' + _dq_escape(left) + '")')
    lines.append('        write("' + D + '")')
    if right:
        lines.append('        write("' + _dq_escape(right) + '")')
    lines += ['      }', '    }', '}', 'm = @@Emitter()', 'm.emit()', '']
    return _make_source('\n'.join(lines), raw)


def emit_gpds(raw):
    left, right = raw.split(D)
    items = []
    for is_run, v in _sq_runs(left):
        if is_run:
            items.append("WRITE '" + v + "'")
        else:
            items.append(f'PUTCH {v}')
    items.append("WRITE '" + D + "'")
    for is_run, v in _sq_runs(right):
        if is_run:
            items.append("WRITE '" + v + "'")
        else:
            items.append(f'PUTCH {v}')
    code = (
        '        SIMULATE\n'
        '        GENERATE 1,,,1\n'
        + ''.join('        ' + st + '\n' for st in items)
        + '        TERMINATE 1\n'
        '        START 1\n'
        '        END\n'
    )
    return _make_source(code, raw)


def emit_habit(raw):
    left, right = raw.split(D)
    actions = []
    if left:
        actions.append('putStr "' + _dq_escape(left) + '"')
    actions.append('putStr "' + D + '"')
    if right:
        actions.append('putStr "' + _dq_escape(right) + '"')
    code = 'main = do { ' + '; '.join(actions) + ' }\n'
    return _make_source(code, raw)


def emit_kiev(raw):
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('System.out.print("' + _dq_escape(left) + '");')
    stmts.append('System.out.print("' + D + '");')
    if right:
        stmts.append('System.out.print("' + _dq_escape(right) + '");')
    code = 'public class Main {\n  public static void main(String[] args) {\n    ' + '\n    '.join(stmts) + '\n  }\n}\n'
    return _make_source(code, raw)


def _unused_tag(s):
    i = 0
    while f'@@T{i}@@' in s:
        i += 1
    return f'@@T{i}@@'


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({json.dumps(body)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {
    'dibol1161017': emit_dibol,
    'enchilada61017': emit_enchilada,
    'facile61017': emit_facile,
    'frame61017': emit_frame,
    'gpds61017': emit_gpds,
    'habit61017': emit_habit,
    'kiev61017': emit_kiev,
}

labels = {
    'dibol1161017': ['DIBOL-11', 'DEC PDP-11 Business Oriented Language / CPython WASI'],
    'enchilada61017': ['Enchilada', 'Immutable term-rewriting concatenative language / CPython WASI'],
    'facile61017': ['Facile', 'ML + CCS synchronous concurrent functional language / CPython WASI'],
    'frame61017': ['frame', 'Frame finite/hierarchical state machine language / CPython WASI'],
    'gpds61017': ['GPDS', 'Xerox Sigma GPSS-compatible discrete-event simulator / CPython WASI'],
    'habit61017': ['habit', 'Pure functional systems language with bitdata / CPython WASI'],
    'kiev61017': ['Kiev', 'Java extension with multimethods, closures, and foreach / CPython WASI'],
}

tests = {
    'dibol1161017': [
        (
            "START\n"
            "RECORD\n"
            "  HELLO, A5, 'Hello'\n"
            "PROC\n"
            "  XCALL FLAGS(7000000, 1)\n"
            "  OPEN(8, O, 'TT:')\n"
            "  WRITES(8, HELLO, '!')\n"
            "END",
            'Hello!',
        ),
        (
            "RECORD\n"
            "  I, D2\n"
            "  S, D3, 0\n"
            "PROC\n"
            "  OPEN(1, O, 'TT:')\n"
            "  FOR I FROM 1 THRU 6\n"
            "    S = S + I\n"
            "  WRITES(1, 'S=', S)\n"
            "END",
            'S=21',
        ),
        (
            "RECORD\n"
            "  X, D2, 4\n"
            "PROC\n"
            "  OPEN(1, O, 'TT:')\n"
            "  CALL DOUBLE\n"
            "  WRITES(1, X)\n"
            "  STOP\n"
            "DOUBLE:,\n"
            "  X = X * 10 + 2\n"
            "  RETURN\n"
            "END",
            '42',
        ),
        (
            "RECORD\n"
            "  N, D2, 1\n"
            "PROC\n"
            "  OPEN(1, O, 'TT:')\n"
            "  DO\n"
            "    BEGIN\n"
            "      WRITES(1, N)\n"
            "      INCR N\n"
            "    END\n"
            "  UNTIL (N > 4)\n"
            "END",
            '1234',
        ),
    ],
    'enchilada61017': [
        (
            '"Hel" "lo" ", " "Enchilada!" put',
            'Hello, Enchilada!',
        ),
        (
            '[ 1 2 3 4 ] [ dup * ] map 0 [ + ] fold print',
            '30',
        ),
        (
            'sq == dup * ;\n6 7 * sq 1700 - drop 6 7 * put',
            '42',
        ),
        (
            '5 3 > [ "YES" ] [ "NO" ] if put\n1 [ 1 + ] 4 times print',
            'YES5',
        ),
    ],
    'facile61017': [
        (
            'let ch = chan () in\n'
            'spawn (send ch (6 * 7));\n'
            'let x = receive ch in\n'
            'print_int x',
            '42',
        ),
        (
            '(* Channel mobility: pass channel c2 over channel c1 *)\n'
            'let c1 = chan () in\n'
            'let c2 = chan () in\n'
            'spawn (let ch = receive c1 in send ch "OK");\n'
            'send c1 c2;\n'
            'print_string (receive c2)',
            'OK',
        ),
        (
            'let rec fact n = if n <= 1 then 1 else n * fact (n - 1) in\n'
            'print_int (fact 6)',
            '720',
        ),
        (
            'let xs = 1 :: 2 :: [3] in\n'
            'print_string ("H=" ^ (if null xs then "0" else "1"));\n'
            'print_int (hd (tl xs))',
            'H=12',
        ),
    ],
    'frame61017': [
        (
            '@@[target("python_3")]\n'
            '@@system Turnstile {\n'
            '  interface:\n'
            '    coin()\n'
            '    push()\n'
            '  machine:\n'
            '    $Locked {\n'
            '      |>| { write("[L]") }\n'
            '      |<| { write("(-L)") }\n'
            '      coin() { write("C") -> $Unlocked }\n'
            '      push() { write("X") }\n'
            '    }\n'
            '    $Unlocked {\n'
            '      |>| { write("[U]") }\n'
            '      push() { write("P") -> $Locked }\n'
            '    }\n'
            '}\n'
            'if __name__ == "__main__":\n'
            '  t = @@Turnstile()\n'
            '  t.push()\n'
            '  t.coin()\n'
            '  t.push()\n',
            '[L]XC(-L)[U]P[L]',
        ),
        (
            '@@system Counter {\n'
            '  interface:\n'
            '    step(n)\n'
            '    value()\n'
            '  machine:\n'
            '    $Active {\n'
            '      step(n) { count = count + n }\n'
            '      value() { ^ count }\n'
            '    }\n'
            '  domain:\n'
            '    var count = 10\n'
            '}\n'
            'c = @@Counter()\n'
            'c.step(12)\n'
            'c.step(20)\n'
            'write(c.value())\n',
            '42',
        ),
        (
            '@@system Gate {\n'
            '  interface:\n'
            '    go()\n'
            '  machine:\n'
            '    $Init {\n'
            '      go() {\n'
            '        if 2 + 2 == 4 {\n'
            '          write("OK")\n'
            '        } else {\n'
            '          write("BAD")\n'
            '        }\n'
            '      }\n'
            '    }\n'
            '}\n'
            'g = @@Gate()\n'
            'g.go()\n',
            'OK',
        ),
    ],
    'gpds61017': [
        (
            "* Two transactions contending for CPU facility\n"
            "        SIMULATE\n"
            "        GENERATE 2,,0,2\n"
            "        SEIZE CPU\n"
            "        WRITELN 'T=',C1\n"
            "        ADVANCE 5\n"
            "        RELEASE CPU\n"
            "        TERMINATE 1\n"
            "        START 2\n"
            "        END",
            'T=0\nT=5\n',
        ),
        (
            "POOL    STORAGE 10\n"
            "        GENERATE 1,,0,2\n"
            "        ENTER POOL,6\n"
            "        WRITE 'E@',C1,' '\n"
            "        ADVANCE 4\n"
            "        LEAVE POOL,6\n"
            "        TERMINATE 1\n"
            "        START 2\n"
            "        END",
            'E@0 E@4 ',
        ),
        (
            "        GENERATE 1,,0,1\n"
            "        ASSIGN 1,10\n"
            "LOOP    WRITE P1\n"
            "        ASSIGN 1,20\n"
            "        TEST E,P1,20,DONE\n"
            "        WRITE ':',P1\n"
            "DONE    TERMINATE 1\n"
            "        START 1\n"
            "        END",
            '10:20',
        ),
        (
            "        GENERATE 1,,0,1\n"
            "        SAVEVALUE 1,42\n"
            "        WRITE 'X=',X1\n"
            "        TERMINATE 1\n"
            "        START 1\n"
            "        END",
            'X=42',
        ),
    ],
    'habit61017': [
        (
            'bitdata Flags = Flags [ z :: Bit 1 | n :: Bit 1 | code :: Bit 6 ]\n'
            'f = Flags [ z = 1 | n = 0 | code = 42 ]\n'
            'main = putStr (show f.z ++ ":" ++ show f.code)',
            '1:42',
        ),
        (
            'bitdata Inst = Add [ 0 :: Bit 2 | rd :: Bit 3 | rs :: Bit 3 ]\n'
            '             | Halt [ 3 :: Bit 2 | code :: Bit 6 ]\n'
            'describe x = case x of {\n'
            '  Add [ rd = d | rs = s ] -> "ADD:" ++ show d ++ "," ++ show s;\n'
            '  Halt [ code = c ] -> "HALT:" ++ show c\n'
            '}\n'
            'main = putStr (describe (Add [ rd = 3 | rs = 5 ]) ++ "|" ++ describe (Halt [ code = 7 ]))',
            'ADD:3,5|HALT:7',
        ),
        (
            'fib 0 = 0\n'
            'fib 1 = 1\n'
            'fib n = fib (n - 1) + fib (n - 2)\n'
            'main = print (fib 8)',
            '21\n',
        ),
        (
            'sumList [] = 0\n'
            'sumList (x:xs) = x + sumList xs\n'
            'main = putStr (show (sumList [10, 20, 12]))',
            '42',
        ),
    ],
    'kiev61017': [
        (
            'class Shape {}\n'
            'class Circle extends Shape {}\n'
            'class Square extends Shape {}\n'
            'public class Main {\n'
            '  static String hit(Shape a, Shape b) { return "S-S"; }\n'
            '  static String hit(Circle a, Square b) { return "C-Q"; }\n'
            '  static String hit(Square a, Circle b) { return "Q-C"; }\n'
            '  public static void main(String[] args) {\n'
            '    Shape c = new Circle();\n'
            '    Shape q = new Square();\n'
            '    System.out.print(hit(c, q) + "|" + hit(q, c) + "|" + hit(c, c));\n'
            '  }\n'
            '}',
            'C-Q|Q-C|S-S',
        ),
        (
            'public class Main {\n'
            '  public static void main(String[] args) {\n'
            '    int base = 10;\n'
            '    var addBase = fun (int x) -> int { return x + base; };\n'
            '    int[] nums = {1, 2, 3};\n'
            '    int sum = 0;\n'
            '    foreach (int v : nums) {\n'
            '      sum = sum + addBase(v);\n'
            '    }\n'
            '    System.out.print("SUM=" + sum);\n'
            '  }\n'
            '}',
            'SUM=36',
        ),
        (
            'public class Main {\n'
            '  static int fact(int n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '  }\n'
            '  public static void main(String[] args) {\n'
            '    System.out.println(fact(5));\n'
            '  }\n'
            '}',
            '120\n',
        ),
    ],
}

bad = {
    'dibol1161017': [
        "PROC\n  WRITES(8, 'unopened')\nEND",
        "RECORD\n  X, D2, 10\nPROC\n  OPEN(1, O, 'TT:')\n  X = X / 0\nEND",
        "PROC\n  OPEN(1, O, 'TT:')\n  WRITES(1, 'missing end'",
    ],
    'enchilada61017': [
        '1 0 / print',
        'drop',
        '[ 1 2',
    ],
    'facile61017': [
        'let ch = chan () in receive ch',
        '1 / 0',
        'let x = 1 in y',
    ],
    'frame61017': [
        '@@system A { machine: $S { go() { -> $Missing } } }\na = @@A()\na.go()',
        '@@system A { machine: $S { go() { write(1 / 0) } } }\na = @@A()\na.go()',
        '@@system A { machine: $S { ',
    ],
    'gpds61017': [
        '        GENERATE 1,,0,1\n        RELEASE UNSEIZED\n        TERMINATE 1\n        START 1\n        END',
        '        GENERATE 1,,0,1\n        ADVANCE -5\n        TERMINATE 1\n        START 1\n        END',
        '        GENERATE 1,,0,1\n        TERMINATE 1\n        END',
    ],
    'habit61017': [
        'bitdata F = F [ x :: Bit 2 ]\nmain = print (F [ x = 9 ])',
        'main = print (1 / 0)',
        'main = print unknownVar',
    ],
    'kiev61017': [
        'public class Main { public static void main(String[] args) { int x = 1 / 0; } }',
        'public class Main { public static void main(String[] args) { System.out.print(missing); } }',
        'public class Main { public static void main(String[] args) {',
    ],
}

refs = {
    'dibol1161017': 'rosettacode.org/wiki/Category:DIBOL-11',
    'enchilada61017': 'pldb.io/concepts/enchilada.html',
    'facile61017': 'link.springer.com/chapter/10.1007/3-540-61604-7_61',
    'frame61017': 'frame-lang.org/',
    'gpds61017': 'pldb.io/concepts/gpds.html',
    'habit61017': 'habit-lang.org/',
    'kiev61017': 'vmlanguages.is-research.de/kiev/',
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(s)) >= 2 for s in zip(*ts)), k
        reg(k, 'python', ['-B', '/tools/exp61017a.py', k], ts, refs[k])
