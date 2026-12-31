D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_c(s, esc_single=False, esc_lbrace=False):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"' and not esc_single:
            out.append('\\"')
        elif ch == "'" and esc_single:
            out.append("\\'")
        elif ch == '{' and esc_lbrace:
            out.append('\\{')
        elif ch == '}' and esc_lbrace:
            out.append('\\}')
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


def emit_shpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('shell-plus-plus wrapper requires trailing LF')
    a, b = raw[:-1].split(D)
    return _make_source(
        raw,
        f"print('{_esc_c(a, esc_single=True)}{D}{_esc_c(b, esc_single=True)}')\n",
        'shpp81039',
    )


def emit_cicili(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        '(source "a.c" (make :std #t)\n'
        '  (main\n'
        f'    (printf "%s" "{_esc_c(a)}{D}{_esc_c(b)}")\n'
        '    (return 0)))\n',
        'cicili81039',
    )


def emit_luxya(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('luxya wrapper requires trailing LF')
    a, b = raw[:-1].split(D)
    return _make_source(
        raw,
        f'print "{_esc_c(a)}{D}{_esc_c(b)}";\n',
        'luxya81039',
    )


def emit_lyca(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        'func () > main > () {\n'
        f'    printf("%s", "{_esc_c(a)}{D}{_esc_c(b)}");\n'
        '}\n',
        'lyca81039',
    )


def emit_moe(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(
        raw,
        'main proc () -> int\n'
        '{\n'
        f'  printf("%s", "{_esc_c(a)}{D}{_esc_c(b)}")\n'
        '  return 0\n'
        '}\n',
        'moe81039',
    )


def emit_octoflow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('octoflow wrapper requires trailing LF')
    a, b = raw[:-1].split(D)
    return _make_source(
        raw,
        f'print("{_esc_c(a, esc_lbrace=True)}{D}{_esc_c(b, esc_lbrace=True)}")\n',
        'octoflow81039',
    )


def _firth_emit_segment(seg):
    parts = []
    run = []
    for ch in seg:
        o = ord(ch)
        if ch == '"':
            if run:
                parts.append('." ' + ''.join(run) + '"')
                run.clear()
            parts.append('34 EMIT')
        elif ch == '\n':
            if run:
                parts.append('." ' + ''.join(run) + '"')
                run.clear()
            parts.append('LF')
        elif ch == '\t':
            if run:
                parts.append('." ' + ''.join(run) + '"')
                run.clear()
            parts.append('TAB')
        elif o < 32 or o >= 127:
            if run:
                parts.append('." ' + ''.join(run) + '"')
                run.clear()
            parts.append(f'{o} EMIT')
        else:
            run.append(ch)
    if run:
        parts.append('." ' + ''.join(run) + '"')
    return ' '.join(parts)


def emit_firth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    chunks = []
    sa = _firth_emit_segment(a)
    if sa:
        chunks.append(sa)
    chunks.append('." ' + D + '"')
    sb = _firth_emit_segment(b)
    if sb:
        chunks.append(sb)
    return _make_source(raw, ' '.join(chunks) + '\n', 'firth81039')


def emit_orbit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Orbit wrapper requires trailing LF')
    a, b = raw[:-1].split(D)
    return _make_source(
        raw,
        'import "io"\n'
        f'io.print("{_esc_c(a)}{D}{_esc_c(b)}")\n',
        'orbit81039',
    )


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
    'shpp81039': emit_shpp,
    'cicili81039': emit_cicili,
    'luxya81039': emit_luxya,
    'lyca81039': emit_lyca,
    'moe81039': emit_moe,
    'octoflow81039': emit_octoflow,
    'firth81039': emit_firth,
    'orbit81039': emit_orbit,
}

SPECS = {
    'shpp81039': (
        'shell-plus-plus',
        'Python/Bash-inspired OOP & functional scripting language (func, lambda, class, comprehensions, slices) / CPython WASI',
        'https://github.com/alexst07/shell-plus-plus',
        [
            (
                'func quicksort(A, lo, hi) {\n'
                '  if lo < hi {\n'
                '    p = partition(A, lo, hi)\n'
                '    A = quicksort(A, lo, p - 1)\n'
                '    A = quicksort(A, p + 1, hi)\n'
                '  }\n'
                '  return A\n'
                '}\n'
                'func partition(A, lo, hi) {\n'
                '  pivot = A[hi]\n'
                '  i = lo\n'
                '  for j in range(lo, hi) {\n'
                '    if A[j] <= pivot {\n'
                '      A[i], A[j] = A[j], A[i]\n'
                '      i = i + 1\n'
                '    }\n'
                '  }\n'
                '  A[i], A[hi] = A[hi], A[i]\n'
                '  return i\n'
                '}\n'
                'a = [9, 3, 7, 1, 5]\n'
                'print(quicksort(a, 0, len(a) - 1))\n'
                'print([x * 2 for x in range(1, 6) if x % 2 == 0])\n',
                '[1, 3, 5, 7, 9]\n[4, 8]\n',
            ),
            (
                'class Complex {\n'
                '  func __init__(r, i) {\n'
                '    this.r = r\n'
                '    this.i = i\n'
                '  }\n'
                '  func __add__(n) {\n'
                '    return Complex(n.r + this.r, n.i + this.i)\n'
                '  }\n'
                '  func __print__() {\n'
                '    return "{string(this.r)} + {string(this.i)}i"\n'
                '  }\n'
                '}\n'
                'c = Complex(2, 3) + Complex(1, 2)\n'
                'print(c)\n'
                'vec = ["apple", "orange"]\n'
                'print(vec.map(lambda x: x.to_upper()))\n',
                '3 + 5i\n[APPLE, ORANGE]\n',
            ),
            (
                'func test(a, b = 5) {\n'
                '  return {"sum": a + b, "sub": a - b}\n'
                '}\n'
                'fn = "/bin/bash".replace(\'bash\', \'sh\')\n'
                'print("{fn}:{test(6)[\'sum\']}:{\'abcdef\'[2:4]}")\n',
                '/bin/sh:11:cd\n',
            ),
            (
                emit_shpp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print("unterminated\n',
            'print(missing_variable)\n',
            'x = 10 / 0\n',
        ],
    ),
    'cicili81039': (
        'cicili',
        'S-expression C-with-macros systems language (source, letin ownership, vectors, matchn, struct) / CPython WASI',
        'https://github.com/saman-pasha/cicili',
        [
            (
                '(source "hello.c" (make :std #t :compile #t :link #t)\n'
                '  (main\n'
                '    (letin ((v (new vector (cast (const int []) \'{ 1 2 3 4 5 }))))\n'
                '      (push_vector v 6)\n'
                '      (printf "len %zu, last %d, miss %d\\n"\n'
                '              (len_vector v)\n'
                '              (matchn (nth_vector 5 v) (just x (cof x)) (nothing -1))\n'
                '              (matchn (nth_vector 9 v) (just x (cof x)) (nothing -1))))))\n',
                'len 6, last 6, miss -1\n',
            ),
            (
                '(source "rec.c" (make :std #t)\n'
                '  (func fact ((int n)) (out int)\n'
                '    (if (<= n 1) (return 1) (return (* n (fact (- n 1))))))\n'
                '  (func fib ((int n)) (out int)\n'
                '    (if (<= n 1) (return n) (return (+ (fib (- n 1)) (fib (- n 2))))))\n'
                '  (main\n'
                '    (printf "%d:%d\\n" (fact 6) (fib 7))\n'
                '    (return 0)))\n',
                '720:13\n',
            ),
            (
                '(source "loop.c" (make :std #t)\n'
                '  (struct Point (int x) (int y))\n'
                '  (main\n'
                '    (let ((p (new Point 3 4)) (acc 0))\n'
                '      (for ((var i 0) (< i 4) (set i (+ i 1)))\n'
                '        (set acc (+ acc i)))\n'
                '      (printf "sum=%d\\n" (+ acc (+ (field p x) (field p y)))))\n'
                '    (return 0)))\n',
                'sum=13\n',
            ),
            (
                emit_cicili('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '(source "bad.c" (make :std #t)\n'
            '  (main\n'
            '    (letin ((a (new vector \'{ 1 2 })) (b (move a)))\n'
            '      (printf "%zu\\n" (len_vector a)))))\n',
            '(source "bad.c" (main (printf "hi"))\n',
            '(source "bad.c" (func f ((int x)) (out int) (return x)))\n',
        ],
    ),
    'luxya81039': (
        'luxya',
        'Lox-derived tree-walking language (let/const, for-only loops, strict true, lists, extends/super) / CPython WASI',
        'https://github.com/franeklubi/luxya',
        [
            (
                'class Language {\n'
                '  constructor(name) {\n'
                '    this.name = name;\n'
                '  }\n'
                '  say_language() {\n'
                '    print this.name;\n'
                '  }\n'
                '}\n'
                'class Luxya extends Language {\n'
                '  constructor() {\n'
                '    super("luxya");\n'
                '  }\n'
                '  say_language() {\n'
                '    print "***";\n'
                '    super.say_language();\n'
                '    print "***";\n'
                '  }\n'
                '}\n'
                'const lux = Luxya();\n'
                'lux.say_language();\n',
                '***\nluxya\n***\n',
            ),
            (
                'let xs = [10, 20, 30, 40];\n'
                'let sum = 0;\n'
                'for let i = 0; i < 4; i = i + 1 {\n'
                '  if i % 2 == 0 {\n'
                '    sum = sum + xs[i];\n'
                '  }\n'
                '}\n'
                'print sum + xs.(1 + 2);\n',
                '80\n',
            ),
            (
                'fun make_adder(k) {\n'
                '  return fun (x) { return x + k; };\n'
                '}\n'
                'fun apply(n, f) {\n'
                '  return f(n);\n'
                '}\n'
                'const add5 = make_adder(5);\n'
                'print apply(add5(3), fun (x) { return x * x; });\n',
                '64\n',
            ),
            (
                emit_luxya('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'const x = 5; x = 6;\n',
            'while true { print 1; }\n',
            'class A { constructor() {} }\nlet a = A();\na.constructor();\n',
        ],
    ),
    'lyca81039': (
        'lyca',
        'LLVM-oriented OOP/template language (func (args) > name > (ret), tmpl, constructor <, make <) / CPython WASI',
        'https://github.com/kzh/lyca',
        [
            (
                'func () > main > () {\n'
                '    List list = make List < ();\n'
                '    list.append(make Node < (10));\n'
                '    list.append(make Node < (4));\n'
                '    list.append(make Node < (3));\n'
                '    list.print();\n'
                '}\n'
                'tmpl List {\n'
                '    Node head;\n'
                '    int length;\n'
                '    constructor < () {\n'
                '        this.length = 0;\n'
                '    }\n'
                '    func (Node node) > append > () {\n'
                '        if (this.length == 0) {\n'
                '            this.head = node;\n'
                '        } else {\n'
                '            Node last = this.get(this.length - 1);\n'
                '            last.next = node;\n'
                '        }\n'
                '        this.length = this.length + 1;\n'
                '    }\n'
                '    func (int depth) > get > (Node) {\n'
                '        Node node = this.head;\n'
                '        for (; depth != 0; depth = depth - 1) {\n'
                '            node = node.next;\n'
                '        }\n'
                '        return node;\n'
                '    }\n'
                '    func () > print > () {\n'
                '        Node node = this.head;\n'
                '        for (int i = 0; i != this.length; i = i + 1) {\n'
                '            printf("Index: %d Value: %d \\n", i, node.value);\n'
                '            node = node.next;\n'
                '        }\n'
                '    }\n'
                '}\n'
                'tmpl Node {\n'
                '    Node next;\n'
                '    int value;\n'
                '    constructor < (int val) {\n'
                '        this.value = val;\n'
                '    }\n'
                '}\n',
                'Index: 0 Value: 10 \nIndex: 1 Value: 4 \nIndex: 2 Value: 3 \n',
            ),
            (
                'func (int n) > fib > (int) {\n'
                '    if (n <= 1) { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'func (int n) > fact > (int) {\n'
                '    if (n <= 1) { return 1; }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'func () > main > () {\n'
                '    printf("fib=%d fact=%d\\n", fib(8), fact(5));\n'
                '}\n',
                'fib=21 fact=120\n',
            ),
            (
                'tmpl Counter {\n'
                '    int val;\n'
                '    constructor < (int start) { this.val = start; }\n'
                '    func (int delta) > add > () { this.val = this.val + delta; }\n'
                '    func () > get > (int) { return this.val; }\n'
                '}\n'
                'func () > main > () {\n'
                '    Counter c = make Counter < (5);\n'
                '    for (int i = 1; i <= 4; i = i + 1) {\n'
                '        c.add(i);\n'
                '    }\n'
                '    printf("cnt=%d\\n", c.get());\n'
                '}\n',
                'cnt=15\n',
            ),
            (
                emit_lyca('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'func (int x) > helper > (int) { return x; }\n',
            'func () main () { printf("hi"); }\n',
            'func () > main > () { printf("%d", missing); }\n',
        ],
    ),
    'moe81039': (
        'Moe',
        'Statically-typed imperative language (proc, struct, enum, pointers &/@, labeled break/continue, operator overload) / CPython WASI',
        'https://github.com/EvCholesky/Moe',
        [
            (
                'main proc () -> int\n'
                '{\n'
                '  hits := 0\n'
                '  #label Outer\n'
                '  for y:=0; y<10; ++y\n'
                '  {\n'
                '    for x:=0; x<10; ++x\n'
                '    {\n'
                '      if x == 4 { continue Outer }\n'
                '      if y == 4 { break Outer }\n'
                '      hits += 1\n'
                '    }\n'
                '  }\n'
                '  switch hits\n'
                '  {\n'
                '    case 16:\n'
                '      printf("ok:%d\\n", hits)\n'
                '    else:\n'
                '      printf("bad:%d\\n", hits)\n'
                '  }\n'
                '  return 0\n'
                '}\n',
                'ok:16\n',
            ),
            (
                'SPoint struct\n'
                '{\n'
                '  m_x, m_y, m_z: int\n'
                '}\n'
                'DoThing proc (nFoo: int = 10, nBar := 11) -> int\n'
                '{\n'
                '  return nFoo * 2 + nBar\n'
                '}\n'
                'main proc () -> int\n'
                '{\n'
                '  pos := :SPoint {`m_z 3}\n'
                '  p := &pos.m_z\n'
                '  n := DoThing(`nBar 45, `nFoo 22)\n'
                '  printf("%d:%d\\n", pos.m_z, n)\n'
                '  return 0\n'
                '}\n',
                '3:89\n',
            ),
            (
                'SOMEENUM enum\n'
                '{\n'
                '  Ack := 0,\n'
                '  Bah := Ack + 1,\n'
                '  Ugh,\n'
                '}\n'
                'SVec2 struct { x, y: int }\n'
                'operator + (a: SVec2, b: SVec2) -> SVec2\n'
                '{\n'
                '  return :SVec2 { a.x + b.x, a.y + b.y }\n'
                '}\n'
                'main proc () -> int\n'
                '{\n'
                '  aN: [4] int\n'
                '  v := :SVec2 { 1, 2 } + :SVec2 { 3, 4 }\n'
                '  printf("%d:%d:%d\\n", SOMEENUM.Ugh, aN.count, v.x + v.y)\n'
                '  return 0\n'
                '}\n',
                '2:4:10\n',
            ),
            (
                emit_moe('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'main proc () -> int\n{\n  k immutable := 10\n  k = 20\n  return 0\n}\n',
            'helper proc () -> int { return 1 }\n',
            'main proc () -> int { printf("unclosed"\n',
        ],
    ),
    'octoflow81039': (
        'octoflow',
        'GPU-native functional & pipeline language (fn..end, |>, filter/map_each/reduce, gpu_fill/add/scale/sum, try) / CPython WASI',
        'https://github.com/octoflow-lang/octoflow',
        [
            (
                'let a = gpu_fill(1.0, 100)\n'
                'let b = gpu_fill(2.0, 100)\n'
                'let c = gpu_add(a, b)\n'
                'let d = gpu_scale(c, 0.5)\n'
                'print("Total: {gpu_sum(d)}")\n',
                'Total: 150\n',
            ),
            (
                'let nums = [1, 2, 3, 4, 5, 6, 7, 8]\n'
                'let evens = nums |> filter(fn(x) x % 2 == 0 end)\n'
                'let squared = map_each(evens, fn(x) x * x end)\n'
                'let total = reduce(squared, 0, fn(acc, x) acc + x end)\n'
                'print("Sum of even squares: {total}")\n',
                'Sum of even squares: 120\n',
            ),
            (
                'let ok_res = try(20 / 5)\n'
                'let bad_res = try(10 / 0)\n'
                'if ok_res.ok and not bad_res.ok\n'
                '  print("ok={ok_res.value};err=" + bad_res.error)\n'
                'else\n'
                '  print("unexpected")\n'
                'end\n',
                'ok=4;err=division by zero\n',
            ),
            (
                emit_octoflow('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'let f = fn(x) x + 1\n',
            'print(missing_var)\n',
            'print(10 / 0)\n',
        ],
    ),
    'firth81039': (
        'firth',
        'Forth-inspired stack language (func/;/IF/ENDIF/FOR/LOOP/BEGIN/WHILE/VAR/CONST/." /EMIT) / CPython WASI',
        'https://github.com/mseminatore/firth',
        [
            (
                'func fibonacci DUP\n'
                '    0<> IF DUP 1\n'
                '            <> IF\n'
                '                0 1 ROT 1- 0 FOR DUP ROT + LOOP NIP\n'
                '            ENDIF\n'
                '        ENDIF\n'
                ';\n'
                '9 fibonacci PRINT LF\n',
                '34\n',
            ),
            (
                '10 CONST TEN\n'
                'VAR acc\n'
                '0 acc !\n'
                '1 BEGIN DUP 6 < WHILE DUP acc @ + acc ! 1+ REPEAT DROP\n'
                'acc @ TEN + 7 /MOD . BL . LF\n',
                '3 4\n',
            ),
            (
                'func sqr_sum OVER SQR SWAP SQR + ;\n'
                '3 4 sqr_sum 10 2 5 */ + .\n'
                'BL ." Firth" 33 EMIT LF\n',
                '29 Firth!\n',
            ),
            (
                emit_firth('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '1 +\n',
            '5 0 /\n',
            'func broken 1 2 +\n',
        ],
    ),
    'orbit81039': (
        'Orbit',
        'Concurrent bytecode-VM language (trait, class impl, pub init/func, switch, defer, try/catch, spawn/channels) / CPython WASI',
        'https://github.com/orbitlang/Orbit',
        [
            (
                'import "io"\n'
                'trait Greeter {\n'
                '  pub func greet()\n'
                '}\n'
                'class Person impl Greeter {\n'
                '  pub var name\n'
                '  pub init(name) {\n'
                '    self.name = name\n'
                '  }\n'
                '  pub func greet() {\n'
                '    return "Hello, " + self.name + "!"\n'
                '  }\n'
                '}\n'
                'func main() {\n'
                '  p := new Person("Orbit")\n'
                '  io.print(p.greet())\n'
                '}\n'
                'main()\n',
                'Hello, Orbit!\n',
            ),
            (
                'import "io"\n'
                'func run_items() {\n'
                '  defer io.print("done")\n'
                '  acc := 0\n'
                '  for x in [1, 2, 3, 4] {\n'
                '    if x % 2 == 0 {\n'
                '      acc = acc + x\n'
                '    } elif x == 3 {\n'
                '      acc = acc + 10\n'
                '    } else {\n'
                '      acc = acc + 1\n'
                '    }\n'
                '  }\n'
                '  switch acc {\n'
                '    case 17 { io.print("acc=17") }\n'
                '    default { io.print("other") }\n'
                '  }\n'
                '}\n'
                'run_items()\n',
                'acc=17\ndone\n',
            ),
            (
                'import "io"\n'
                'ch := chan()\n'
                'spawn { ch <- 42 }\n'
                'v := <- ch\n'
                'try {\n'
                '  panic("oops")\n'
                '} catch err {\n'
                '  io.print(r"raw:" + err + ":" + v)\n'
                '}\n',
                'raw:oops:42\n',
            ),
            (
                emit_orbit('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'io.print("no import")\n',
            'panic("uncaught")\n',
            'func bad(x) { return x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81039a.py', k], tests, ref)
