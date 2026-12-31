import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    t = Source(text)
    t.raw = raw
    t.k = k
    return t


def _esc_c(s):
    if not s:
        return ''
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _esc_sq(s):
    if not s:
        return ''
    return (
        s.replace('\\', '\\\\')
        .replace("'", "\\'")
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_boo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f"print '{_esc_sq(a)}{D}{_esc_sq(b)}',\n", 'boo64007')


def emit_felix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f'print$ "{_esc_c(a)}{D}{_esc_c(b)}";\n', 'felix64007')


def emit_p(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        f'machine Main {{ start state Init {{ entry {{ print "{_esc_c(a)}{D}{_esc_c(b)}"; }} }} }}\n',
        'p64007',
    )


def emit_ddp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        f'Binde "Duden/Ausgabe" ein.\nSchreibe "{_esc_c(a)}{D}{_esc_c(b)}".\n',
        'ddp64007',
    )


def emit_mlir(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        'module {\n'
        '  func.func @main() {\n'
        f'    vector.print str "{_esc_c(a)}{D}{_esc_c(b)}" punctuation <no_punctuation>\n'
        '    func.return\n'
        '  }\n'
        '}\n',
        'mlir64007',
    )


labels = {
    'boo64007': ['Boo', 'Python-inspired statically typed CLI OOP language (def, print, interpolation) / CPython WASI'],
    'felix64007': ['Felix', 'Skaller ML/C++/CSP language (fun, proc, union, match, println$) / CPython WASI'],
    'p64007': ['P', 'Microsoft/Berkeley asynchronous state-machine language (machine, state, event, send, goto) / CPython WASI'],
    'ddp64007': ['DDP', 'Die Deutsche Programmiersprache (German-prose vars, functions, loops, Schreibe) / CPython WASI'],
    'mlir64007': ['MLIR', 'LLVM Multi-Level Intermediate Representation (func, arith, scf, vector dialects) / CPython WASI'],
}

wrap = {
    'boo64007': emit_boo,
    'felix64007': emit_felix,
    'p64007': emit_p,
    'ddp64007': emit_ddp,
    'mlir64007': emit_mlir,
}

bad = {
    'boo64007': [
        'def f(x as int) as int:\nreturn x + 1\n',
        'print unknown_var\n',
    ],
    'felix64007': [
        'val x = 10;\nx = 20;\nprintln$ x;\n',
        'println$ unknown_ident;\n',
    ],
    'p64007': [
        'machine Main { start state S { entry { assert false, "boom"; } } }\n',
        'machine Main { state NoStart { entry { print "hi"; } } }\n',
    ],
    'ddp64007': [
        'Binde "Duden/Ausgabe" ein.\nSchreibe unbekannt auf eine Zeile.\n',
        'Die Zahl x ist 5\n',
    ],
    'mlir64007': [
        'module {\n  func.func @main() {\n    vector.print %missing : i64\n    func.return\n  }\n}\n',
        'module {\n  func.func @helper() {\n    func.return\n  }\n}\n',
    ],
}

SPECS = {
    'boo64007': (
        [
            (
                'def fact(n as int) as int:\n'
                '    if n <= 1:\n'
                '        return 1\n'
                '    return n * fact(n - 1)\n'
                'print "5!=${fact(5)}"\n',
                '5!=120\n',
            ),
            (
                'acc = 0\n'
                'for i in range(1, 7):\n'
                '    unless i % 2 == 0:\n'
                '        acc += i\n'
                '    else:\n'
                '        acc += 0\n'
                'if acc > 8:\n'
                '    print acc\n'
                'else:\n'
                '    print 0\n',
                '9\n',
            ),
            (
                'm = {"a": 10, "b": 20}\n'
                "print 'sum=',\n"
                'print m["a"] + m["b"]\n',
                'sum=30\n',
            ),
        ],
        'http://boo-lang.org/',
    ),
    'felix64007': (
        [
            (
                'union expr = | Lit of int | Add of expr * expr | Mul of expr * expr;\n'
                'fun eval(e: expr): int => match e with\n'
                '  | Lit n => n\n'
                '  | Add (a, b) => eval a + eval b\n'
                '  | Mul (a, b) => eval a * eval b\n'
                'endmatch;\n'
                'println$ eval(Mul(Add(Lit(2), Lit(3)), Lit(4)));\n',
                '20\n',
            ),
            (
                'proc sum_even(n: int) {\n'
                '  var s = 0;\n'
                '  for var i in 1 upto n do\n'
                '    if i % 2 == 0 then\n'
                '      s = s + i;\n'
                '    else\n'
                '      s = s + 0;\n'
                '    endif;\n'
                '  done;\n'
                '  println$ s;\n'
                '}\n'
                'sum_even(6);\n',
                '12\n',
            ),
            (
                'fun fib(n: int): int => if n <= 1 then n else fib(n - 1) + fib(n - 2) endif;\n'
                'print$ "fib=";\n'
                'println$ fib(7);\n',
                'fib=13\n',
            ),
        ],
        'https://github.com/felix-lang/felix',
    ),
    'p64007': (
        [
            (
                'event ePing: int;\n'
                'event ePong: int;\n'
                'machine Pong {\n'
                '  start state Ready {\n'
                '    on ePing do (n: int) {\n'
                '      print format("P{0}:", n);\n'
                '    }\n'
                '  }\n'
                '}\n'
                'machine Main {\n'
                '  var peer: Pong;\n'
                '  start state Init {\n'
                '    entry {\n'
                '      peer = new Pong();\n'
                '      send peer, ePing, 1;\n'
                '      send peer, ePing, 2;\n'
                '      goto Done;\n'
                '    }\n'
                '  }\n'
                '  state Done {\n'
                '    entry { print "OK\\n"; }\n'
                '  }\n'
                '}\n',
                'OK\nP1:P2:',
            ),
            (
                'event eDone;\n'
                'fun sq(x: int): int { return x * x; }\n'
                'machine Main {\n'
                '  start state S0 {\n'
                '    entry { raise eDone; }\n'
                '    on eDone goto S1;\n'
                '  }\n'
                '  state S1 {\n'
                '    entry { print format("sq={0}\\n", sq(6)); }\n'
                '  }\n'
                '}\n',
                'sq=36\n',
            ),
            (
                'machine Main {\n'
                '  var i: int;\n'
                '  var s: int;\n'
                '  start state Loop {\n'
                '    entry {\n'
                '      i = 1;\n'
                '      s = 0;\n'
                '      while (i <= 4) {\n'
                '        if (i % 2 == 1) { s = s + i; }\n'
                '        i = i + 1;\n'
                '      }\n'
                '      print format("{0}", s);\n'
                '    }\n'
                '  }\n'
                '}\n',
                '4',
            ),
        ],
        'https://p-org.github.io/P/',
    ),
    'ddp64007': (
        [
            (
                'Binde "Duden/Ausgabe" ein.\n'
                'Die oeffentliche Funktion fak mit dem Parameter n vom Typ Zahl, gibt eine Zahl zurueck, macht:\n'
                '    Wenn n kleiner als 2 ist, dann:\n'
                '        Gib 1 zurueck.\n'
                '    Gib n mal (fak mit (n minus 1)) zurueck.\n'
                'Schreibe (fak mit 5) auf eine Zeile.\n',
                '120\n',
            ),
            (
                'Binde "Duden/Ausgabe" ein.\n'
                'Die Zahl summe ist 0.\n'
                'Fuer jede Zahl i von 1 bis 6, mache:\n'
                '    Wenn i durch 3 teilbar ist, dann:\n'
                '        Erhoehe summe um i.\n'
                '    Sonst:\n'
                '        Erhoehe summe um 1.\n'
                'Schreibe summe auf eine Zeile.\n',
                '13\n',
            ),
            (
                'Binde "Duden/Ausgabe" ein.\n'
                'Der Text gruss ist "Hallo" verkettet mit " DDP".\n'
                'Schreibe gruss.\n',
                'Hallo DDP',
            ),
        ],
        'https://ddp.le0n.dev/',
    ),
    'mlir64007': (
        [
            (
                'module {\n'
                '  func.func @main() {\n'
                '    %c0 = arith.constant 0 : i64\n'
                '    %c1 = arith.constant 1 : index\n'
                '    %c6 = arith.constant 6 : index\n'
                '    %sum = scf.for %i = %c1 to %c6 step %c1 iter_args(%acc = %c0) -> (i64) {\n'
                '      %sq = arith.muli %i, %i : index\n'
                '      %nxt = arith.addi %acc, %sq : i64\n'
                '      scf.yield %nxt : i64\n'
                '    }\n'
                '    vector.print %sum : i64\n'
                '    func.return\n'
                '  }\n'
                '}\n',
                '55\n',
            ),
            (
                'module {\n'
                '  func.func @fib(%n: i64) -> i64 {\n'
                '    %c1 = arith.constant 1 : i64\n'
                '    %c2 = arith.constant 2 : i64\n'
                '    %cond = arith.cmpi sle, %n, %c1 : i64\n'
                '    %res = scf.if %cond -> (i64) {\n'
                '      scf.yield %n : i64\n'
                '    } else {\n'
                '      %n1 = arith.subi %n, %c1 : i64\n'
                '      %n2 = arith.subi %n, %c2 : i64\n'
                '      %f1 = func.call @fib(%n1) : (i64) -> (i64)\n'
                '      %f2 = func.call @fib(%n2) : (i64) -> (i64)\n'
                '      %s = arith.addi %f1, %f2 : i64\n'
                '      scf.yield %s : i64\n'
                '    }\n'
                '    func.return %res : i64\n'
                '  }\n'
                '  func.func @main() {\n'
                '    %c8 = arith.constant 8 : i64\n'
                '    %ans = func.call @fib(%c8) : (i64) -> (i64)\n'
                '    vector.print %ans : i64\n'
                '    func.return\n'
                '  }\n'
                '}\n',
                '21\n',
            ),
            (
                'module {\n'
                '  func.func @main() {\n'
                '    vector.print str "MLIR:" punctuation <no_punctuation>\n'
                '    vector.print str "OK" punctuation <no_punctuation>\n'
                '    func.return\n'
                '  }\n'
                '}\n',
                'MLIR:OK',
            ),
        ],
        'https://mlir.llvm.org/',
    ),
}


def register(reg):
    for k, (tests, ref) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64007a.py', k], tests, ref)


def js_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'const a = ' + json.dumps(a_marker) + ';\n'
        'const d = "' + D + '";\n'
        'const b = ' + json.dumps(b_marker) + ';\n'
        'std.out.puts(a + d + b);\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'import sys\n'
        'a = ' + repr(a_marker) + '\n'
        'd = "' + D + '"\n'
        'b = ' + repr(b_marker) + '\n'
        '_ = sys.stdout.write(a + d + b)\n'
    )
