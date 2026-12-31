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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def dyn(d, k=None):
    return d


def _conic_emit_chunk(s):
    if not s:
        return ''
    out = []
    buf = []

    def flush():
        if buf:
            out.append("  write('" + ''.join(buf).replace("'", "''") + "');\n")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            flush()
            out.append(f"  writechar({o});\n")
        else:
            buf.append(ch)
    flush()
    return ''.join(out)


def emit_conic(raw):
    left, right = raw.split(D)
    parts = ['task module Emit;\nbegin\n']
    for ch in _chunk(left):
        parts.append(_conic_emit_chunk(ch))
    parts.append("  write('" + D + "');\n")
    for ch in _chunk(right):
        parts.append(_conic_emit_chunk(ch))
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'conic61001')


def emit_csp80(raw):
    left, right = raw.split(D)
    parts = ['[ Emit ::\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  skip\n]\n')
    return _make_source(raw, ''.join(parts), 'csp8061001')


def emit_electre(raw):
    left, right = raw.split(D)
    parts = ['module Emit {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'electre61001')


def emit_fibonacci(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'fibonacci61001')


def emit_glide(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    parts.append('WRITE "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'glide61001')


def emit_forceone(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('  print("' + _esc_dq(ch) + '")')
    items.append('  print("' + D + '")')
    for ch in _chunk(right):
        items.append('  print("' + _esc_dq(ch) + '")')
    code = 'func main() => seq(\n' + ',\n'.join(items) + '\n)\n'
    return _make_source(raw, code, 'forceone61001')


def emit_codigo(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    parts.append('write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'codigo61001')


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
    'conic61001': emit_conic,
    'csp8061001': emit_csp80,
    'electre61001': emit_electre,
    'fibonacci61001': emit_fibonacci,
    'glide61001': emit_glide,
    'forceone61001': emit_forceone,
    'codigo61001': emit_codigo,
}

SPECS = {
    'conic61001': (
        'CONIC',
        'Imperial College Conic distributed language: task modules, entryport/exitport, group create/link, and synchronous send/reply / CPython WASI',
        'https://doi.org/10.1109/32.24720',
        [
            (
                'task module worker(scale: integer);\n'
                'entryport req: integer reply integer;\n'
                'var x: integer;\n'
                'begin\n'
                '  receive x from req;\n'
                '  reply x * scale to req;\n'
                'end.\n'
                'task module client;\n'
                'exitport out: integer reply integer;\n'
                'var ans: integer;\n'
                'begin\n'
                '  send 7 to out reply ans;\n'
                '  writeln(\'ANS=\', ans);\n'
                'end.\n'
                'group sys;\n'
                'create\n'
                '  w: worker(6);\n'
                '  c: client;\n'
                'link\n'
                '  c.out to w.req;\n'
                'end.\n',
                'ANS=42\n',
            ),
            (
                'task module producer;\n'
                'exitport pipe: integer;\n'
                'var i: integer;\n'
                'begin\n'
                '  for i := 1 to 3 do\n'
                '    send i * 10 to pipe;\n'
                'end.\n'
                'task module consumer;\n'
                'entryport inp: integer;\n'
                'var v, sum, k: integer;\n'
                'begin\n'
                '  sum := 0;\n'
                '  for k := 1 to 3 do\n'
                '  begin\n'
                '    receive v from inp;\n'
                '    sum := sum + v;\n'
                '  end;\n'
                '  writeln(sum);\n'
                'end.\n'
                'group net;\n'
                'create p: producer; c: consumer;\n'
                'link p.pipe to c.inp;\n'
                'end.\n',
                '60\n',
            ),
            (
                'task module solo;\n'
                'var n, acc: integer;\n'
                'begin\n'
                '  acc := 1;\n'
                '  n := 5;\n'
                '  while n > 1 do\n'
                '  begin\n'
                '    acc := acc * n;\n'
                '    n := n - 1;\n'
                '  end;\n'
                '  writeln(\'FACT=\', acc);\n'
                'end.\n',
                'FACT=120\n',
            ),
            (
                emit_conic("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            'task module m1; exitport p: integer; var x: integer; begin send 1 to p; end.\n'
            'task module m2; entryport q: integer; var y: integer; begin receive y from q; end.\n'
            'group dead; create a: m1; b: m2; link a.p to b.q; end.\n'
            if False else
            'task module m1; entryport p: integer; var x: integer; begin receive x from p; end.\n'
            'task module m2; entryport q: integer; var y: integer; begin receive y from q; end.\n'
            'group dead; create a: m1; b: m2; end.\n',
            'task module bad; begin send 1 to missing; end.\n',
        ],
    ),
    'csp8061001': (
        'CSP/80',
        'Hoare / Apt-Francez CSP/80: parallel processes ||, synchronous !/? rendezvous, guarded commands, and distributed termination / CPython WASI',
        'https://en.wikipedia.org/wiki/Communicating_sequential_processes',
        [
            (
                '[ Prod :: Prod := 0; Cons ! 10; Cons ! 20; Cons ! 12\n'
                '||\n'
                '  Cons :: sum := 0;\n'
                '    *[ Prod ? x -> sum := sum + x ];\n'
                '    println("SUM=", sum)\n'
                ']\n',
                'SUM=42\n',
            ),
            (
                '[ P1 :: P2 ! 6; P2 ? r; println("RES=", r)\n'
                '||\n'
                '  P2 :: P1 ? a; P1 ! a * 7\n'
                ']\n',
                'RES=42\n',
            ),
            (
                '[ Alt :: x := 5;\n'
                '  [ x > 10 -> println("BIG")\n'
                '  [] x <= 10 -> println("SMALL")\n'
                '  ]\n'
                ']\n',
                'SMALL\n',
            ),
            (
                emit_csp80('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '[ A :: B ? x || B :: A ? y ]\n',
            '[ A :: x := 5; [ x > 10 -> skip ] ]\n',
        ],
    ),
    'electre61001': (
        'Electre',
        'Elloy & Roux Electre synchronous reactive language: signals, parallel ||, repetition *, weak / and strong # preemption / CPython WASI',
        'https://academic.oup.com/comjnl/article/29/3/229/579943',
        [
            (
                'module Watchdog {\n'
                '  signal stop;\n'
                '  var c := 0;\n'
                '  tick { };\n'
                '  tick { };\n'
                '  tick { stop };\n'
                '  ({\n'
                '    *(c := c + 1; println("T=", c); pause)\n'
                '  } # stop);\n'
                '  println("DONE=", c);\n'
                '}\n',
                'T=1\nT=2\nDONE=2\n',
            ),
            (
                'module WeakAbort {\n'
                '  signal done;\n'
                '  var x := 0;\n'
                '  tick { };\n'
                '  tick { done };\n'
                '  ({\n'
                '    *(x := x + 10; println("X=", x); pause)\n'
                '  } / done);\n'
                '  println("END=", x);\n'
                '}\n',
                'X=10\nX=20\nEND=20\n',
            ),
            (
                'module Parallel {\n'
                '  signal ping;\n'
                '  var a := 0;\n'
                '  (emit ping; a := 1) || (when ping { println("CAUGHT") });\n'
                '  println("A=", a);\n'
                '}\n',
                'CAUGHT\nA=1\n',
            ),
            (
                emit_electre('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'module BadSig { emit undeclared; }\n',
            'module InfLoop { *(emit x) }\n',
        ],
    ),
    'fibonacci61001': (
        'Fibonacci',
        'Albano-Ghelli-Orsini Fibonacci OODB language: NewObject, IsA ... With ... End roles, dynamic extend/drop, and isAlso / CPython WASI',
        'https://semanticscholar.org/paper/3b9aa468a7bd9d75811680a3a3db1a42b73dbdf7',
        [
            (
                'Let PersonObj = NewObject;\n'
                'Let Person = PersonObj IsA With Name : String; Age : Int; End;\n'
                'Let Student = Person IsA With Matricola : Int; End;\n'
                'let p = new PersonObj;\n'
                'extend p to Person(Name = "Ada", Age = 28);\n'
                'println(p.Name, " isStudent=", p isAlso Student);\n'
                'extend p to Student(Matricola = 42);\n'
                'println(p.Name, " id=", p.Matricola, " isStudent=", p isAlso Student);\n'
                'drop p from Student;\n'
                'println("afterDrop=", p isAlso Student);\n',
                'Ada isStudent=false\nAda id=42 isStudent=true\nafterDrop=false\n',
            ),
            (
                'Let ItemObj = NewObject;\n'
                'Let Priced = ItemObj IsA With Price : Int; End;\n'
                'let a = new ItemObj;\n'
                'let b = new ItemObj;\n'
                'extend a to Priced(Price = 15);\n'
                'extend b to Priced(Price = 27);\n'
                'let total = 0;\n'
                'for it in [a, b] do\n'
                '  total := total + it.Price;\n'
                'end;\n'
                'println("TOTAL=", total);\n',
                'TOTAL=42\n',
            ),
            (
                'Let BoxObj = NewObject;\n'
                'Let Labeled = BoxObj IsA With Tag : String; End;\n'
                'let x = new BoxObj;\n'
                'extend x to Labeled(Tag = "OK");\n'
                'x.Tag := "DONE";\n'
                'println(x.Tag);\n',
                'DONE\n',
            ),
            (
                emit_fibonacci('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'Let PersonObj = NewObject;\nLet P = PersonObj IsA With Name : String; End;\nlet p = new PersonObj;\nprintln(p.Name);\n',
            'Let A = MissingObj IsA With x : Int; End;\n',
        ],
    ),
    'glide61001': (
        'GLIDE',
        'Eastman & Henrion 1977 CMU GLIDE CAD language: FORM prototypes, COPY instances, BOX/TRANSLATE/UNION/INTERSECT, VOLUME, and BOUNDS / CPython WASI',
        'https://semanticscholar.org/paper/25cab0356223441ebedd2983044d680286560746',
        [
            (
                'FORM Wall (W = 10, D = 2, H = 3) {\n'
                '  SHAPE := BOX(W, D, H);\n'
                '}\n'
                'COPY Wall AS w1 ();\n'
                'COPY Wall AS w2 (W = 6);\n'
                'w2_shifted := TRANSLATE(w2, 4, 0, 0);\n'
                'ov := INTERSECT(w1, w2_shifted);\n'
                'PRINT VOLUME(w1), VOLUME(ov), BOUNDS(UNION(w1, w2_shifted));\n',
                '60 36 [0,0,0..10,2,3]\n',
            ),
            (
                'FORM Column (S = 2, H = 5) {\n'
                '  SHAPE := BOX(S, S, H);\n'
                '}\n'
                'total := 0;\n'
                'FOR i := 1 TO 3 DO\n'
                '  COPY Column AS c (H = i * 2);\n'
                '  total := total + VOLUME(c);\n'
                'END;\n'
                'PRINT total;\n',
                '48\n',
            ),
            (
                'b := SCALE(BOX(2, 3, 4), 2, 1, 1);\n'
                'PRINT BOUNDS(b), VOLUME(b);\n',
                '[0,0,0..4,3,4] 48\n',
            ),
            (
                emit_glide('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'COPY MissingForm AS x ();\n',
            'PRINT VOLUME(42);\n',
        ],
    ),
    'forceone61001': (
        'ForceOne',
        'Wright & Cormack 1987 Waterloo ForceOne: Hindley-Milner polymorphic type inference, fn/let-polymorphism, higher-order list ops, and recursion / CPython WASI',
        'https://cs.uwaterloo.ca/~gvcormac/theses.html',
        [
            (
                'func double(x) => x * 2\n'
                'func main() =>\n'
                '  let id = fn y => y in\n'
                '  let xs = map(double, [1, 2, 3, 4]) in\n'
                '  let sum = foldl(fn a, b => a + b, 0, xs) in\n'
                '  println(id("SUM=") ++ show(id(sum)))\n',
                'SUM=20\n',
            ),
            (
                'func fact(n) => if n <= 1 then 1 else n * fact(n - 1)\n'
                'func main() => fact(5)\n',
                '120\n',
            ),
            (
                'func count(xs) => if null(xs) then 0 else 1 + count(tail(xs))\n'
                'func main() =>\n'
                '  let n1 = count([10, 20, 30]) in\n'
                '  let n2 = count(["a", "b"]) in\n'
                '  n1 * 10 + n2\n',
                '32\n',
            ),
            (
                emit_forceone('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'func main() => 1 + "not_an_int"\n',
            'func selfApp(x) => x(x)\nfunc main() => 0\n',
        ],
    ),
    'codigo61001': (
        'Codigo',
        'Codigo multilingual pseudocode language (English/Spanish/Portuguese/French control flow, functions, lists, recursion) / CPython WASI',
        'https://codigo.so/',
        [
            (
                'funcion suma(a, b):\n'
                '  retornar a + b\n'
                'fin\n'
                'x = suma(15, 27)\n'
                'si x == 42 entonces:\n'
                '  escribir("OK", x)\n'
                'sino:\n'
                '  escribir("ERR")\n'
                'fin\n',
                'OK 42\n',
            ),
            (
                'funcao fat(n):\n'
                '  se n <= 1 entao:\n'
                '    retornar 1\n'
                '  fin\n'
                '  retornar n * fat(n - 1)\n'
                'fim\n'
                'escreva(fat(5))\n',
                '120\n',
            ),
            (
                'total = 0\n'
                'pour i = 1 a 4 faire:\n'
                '  total = total + i * 2\n'
                'fin\n'
                'afficher(total)\n',
                '20\n',
            ),
            (
                emit_codigo('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'escribir(undefined_var)\n',
            'si 1 == 1 entonces:\n  escribir(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61001a.py', k], tests, ref)
