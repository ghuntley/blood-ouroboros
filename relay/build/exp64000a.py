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


def _esc_dq_dollar(s):
    return _esc_dq(s).replace('$', '\\$')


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


def emit_d(raw):
    left, right = raw.split(D)
    parts = ['import std.stdio;\nvoid main(){\n']
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'd64000')


def emit_hack(raw):
    left, right = raw.split(D)
    parts = ['function main(): void {\n']
    for ch in _chunk(left):
        parts.append('echo "' + _esc_dq_dollar(ch) + '";\n')
    parts.append('echo "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('echo "' + _esc_dq_dollar(ch) + '";\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'hack64000')


def emit_kcl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '",end="")\n')
    parts.append('print("' + D + '",end="")\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '",end="")\n')
    return _make_source(raw, ''.join(parts), 'kcl64000')


def emit_ceu(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('_puts("' + _esc_dq(ch) + '");\n')
    parts.append('_puts("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('_puts("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'ceu64000')


def emit_logica(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('prints("' + _esc_dq(ch) + '");\n')
    parts.append('prints("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('prints("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'logica64000')


def emit_rhombus(raw):
    left, right = raw.split(D)
    parts = ['#lang rhombus\n']
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '")\n')
    parts.append('print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'rhombus64000')


def emit_cyber(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('prints("' + _esc_dq_dollar(ch) + '")\n')
    parts.append('prints("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('prints("' + _esc_dq_dollar(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'cyber64000')


def emit_pawn(raw):
    left, right = raw.split(D)
    parts = ['main(){\n']
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'pawn64000')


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
    'd64000': emit_d,
    'hack64000': emit_hack,
    'kcl64000': emit_kcl,
    'ceu64000': emit_ceu,
    'logica64000': emit_logica,
    'rhombus64000': emit_rhombus,
    'cyber64000': emit_cyber,
    'pawn64000': emit_pawn,
}


SPECS = {
    'd64000': (
        'D',
        'D systems programming language (structs, classes, dynamic arrays/slices, foreach, UFCs/functions, writef/writeln) / CPython WASI',
        'dlang.org',
        [
            (
                'import std.stdio;\n'
                'struct Vec2 { int x; int y; }\n'
                'int norm2(Vec2 v) { return v.x * v.x + v.y * v.y; }\n'
                'void main() {\n'
                '    Vec2 v = Vec2(3, 4);\n'
                '    writeln("norm2=", v.norm2());\n'
                '}\n',
                'norm2=25\n',
            ),
            (
                'import std.stdio;\n'
                'int fib(int n) {\n'
                '    if (n <= 1) return n;\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'void main() {\n'
                '    int[] xs = [1, 2, 3, 4, 5];\n'
                '    int sum = 0;\n'
                '    foreach (v; xs) { sum += v; }\n'
                '    writeln("sum=", sum, " fib=", fib(7));\n'
                '}\n',
                'sum=15 fib=13\n',
            ),
            (
                'import std.stdio;\n'
                'void main() {\n'
                '    int[] a = [10, 20, 30, 40];\n'
                '    int[] s = a[1 .. 3];\n'
                '    writeln(s.length, ":", s[0], "+", s[1]);\n'
                '}\n',
                '2:20+30\n',
            ),
            (
                emit_d('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'import std.stdio;\nvoid main() { int x = 1 / 0; }\n',
            'import std.stdio;\nvoid main() { unknown_sym; }\n',
        ],
    ),
    'hack64000': (
        'Hack',
        'Meta Hack (HHVM) typed language (<<__EntryPoint>>, shape, vec, dict, |> pipe, ?? null-coalesce, foreach, echo) / CPython WASI',
        'en.wikipedia.org/wiki/Hack_(programming_language)',
        [
            (
                'function sum_vec(vec<int> $xs): int {\n'
                '  $total = 0;\n'
                '  foreach ($xs as $v) { $total = $total + $v; }\n'
                '  return $total;\n'
                '}\n'
                '<<__EntryPoint>>\n'
                'function run_app(): void {\n'
                '  $res = vec[3, 5, 7] |> sum_vec($$);\n'
                '  echo "tot=" . $res . "\\n";\n'
                '}\n',
                'tot=15\n',
            ),
            (
                'function main(): void {\n'
                '  $pt = shape(\'x\' => 6, \'y\' => 8);\n'
                '  $m = dict[\'ok\' => $pt[\'x\'] + $pt[\'y\']];\n'
                '  $fallback = null ?? 5;\n'
                '  echo "sum=" . ($m[\'ok\'] + $fallback) . "\\n";\n'
                '}\n',
                'sum=19\n',
            ),
            (
                'function fact(int $n): int {\n'
                '  if ($n <= 1) { return 1; }\n'
                '  return $n * fact($n - 1);\n'
                '}\n'
                'function main(): void {\n'
                '  echo fact(6) . "\\n";\n'
                '}\n',
                '720\n',
            ),
            (
                emit_hack('a$b"c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a$b"c\\d\nZ',
            ),
        ],
        [
            'function main(): void { $x = 1 / 0; }\n',
            'no header here\n',
        ],
    ),
    'kcl64000': (
        'KCL',
        'KCL CNCF configuration & constraint DSL (schema, inheritance, check constraints, dict/list comprehensions, print) / CPython WASI',
        'github.com/kcl-lang/kcl',
        [
            (
                'schema Server:\n'
                '    name: str\n'
                '    replicas: int = 1\n'
                '    check:\n'
                '        replicas > 0\n'
                '\n'
                's = Server {\n'
                '    name = "api"\n'
                '    replicas = 3\n'
                '}\n'
                'print(s.name, s.replicas)\n',
                'api 3\n',
            ),
            (
                'calc = lambda p, w: p + w * 2\n'
                'tot = calc(8000, 42)\n'
                'assert tot > 8000, "bad total"\n'
                'tier = "high" if sum(range(1, 5)) == 10 else "low"\n'
                'print(tot, tier)\n',
                '8084 high\n',
            ),
            (
                'squares = [x * x for x in [1, 2, 3, 4] if x > 1]\n'
                'cfg = {"go": len("go"), "kcl": len("kcl")}\n'
                'print(squares, cfg["kcl"])\n',
                '[4, 9, 16] 3\n',
            ),
            (
                emit_kcl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'schema S:\n    n: int\n    check:\n        n > 0\nx = S { n = -1 }\n',
            'x = 1 / 0\n',
        ],
    ),
    'ceu64000': (
        'Céu',
        'Céu deterministic synchronous reactive language (input/output events, par/or, par/and, await, emit, loop, _printf/_puts) / CPython WASI',
        'github.com/fsantanna/ceu',
        [
            (
                'input int TICK;\n'
                'var int sum = 0;\n'
                'par/or do\n'
                '    loop do\n'
                '        var int v;\n'
                '        v = await TICK;\n'
                '        sum = sum + v;\n'
                '    end\n'
                'with\n'
                '    emit TICK(4);\n'
                '    emit TICK(6);\n'
                '    emit TICK(5);\n'
                'end\n'
                '_printf("sum=%d\\n", sum);\n',
                'sum=15\n',
            ),
            (
                'input none GO;\n'
                'var int x = 1;\n'
                'par/and do\n'
                '    await GO;\n'
                '    x = x + 10;\n'
                'with\n'
                '    emit GO;\n'
                '    x = x * 2;\n'
                'end\n'
                '_printf("x=%d\\n", x);\n',
                'x=22\n',
            ),
            (
                'input none STEP;\n'
                'var int c = 0;\n'
                'par/or do\n'
                '    loop do\n'
                '        await STEP;\n'
                '        c = c + 1;\n'
                '        if c == 3 then\n'
                '            break;\n'
                '        end\n'
                '    end\n'
                'with\n'
                '    emit STEP;\n'
                '    emit STEP;\n'
                '    emit STEP;\n'
                '    await FOREVER;\n'
                'end\n'
                '_printf("c=%d\\n", c);\n',
                'c=3\n',
            ),
            (
                emit_ceu('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'await UNDECLARED_EVT;\n',
            'par/or do\n    var int a = 1;\nend\n',
        ],
    ),
    'logica64000': (
        'Logica',
        'Google Logica declarative Datalog language (facts, rules, aggregations +=/Max=, negation, @OrderBy, @Show, prints) / CPython WASI',
        'github.com/evgskv/logica',
        [
            (
                'Sale(item: "pen", qty: 2);\n'
                'Sale(item: "pen", qty: 5);\n'
                'Sale(item: "book", qty: 3);\n'
                'Total(item:, total? += qty) :- Sale(item:, qty:);\n'
                '@OrderBy(Total, "item");\n'
                '@Show(Total);\n',
                'Total(item=book, total=3)\nTotal(item=pen, total=7)\n',
            ),
            (
                'Edge("a", "b");\n'
                'Edge("b", "c");\n'
                'Reach(x, y) :- Edge(x, y);\n'
                'Reach(x, z) :- Reach(x, y), Edge(y, z);\n'
                'Reach("a", dst)?;\n',
                'Reach(col0=a, col1=b)\nReach(col0=a, col1=c)\n',
            ),
            (
                'Node(id: 1);\n'
                'Node(id: 2);\n'
                'Node(id: 3);\n'
                'Blocked(id: 2);\n'
                'Active(id:) :- Node(id:), ~Blocked(id:), id > 1;\n'
                '@Show(Active);\n',
                'Active(id=3)\n',
            ),
            (
                emit_logica('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '@Show(MissingPred);\n',
            'Bad(x: 1 / 0);\n',
        ],
    ),
    'rhombus64000': (
        'Rhombus',
        'Racket Rhombus modern expression-oriented language (fun, match/when/~else, +& string concat, for, lists, println/print) / CPython WASI',
        'github.com/racket/rhombus',
        [
            (
                '#lang rhombus\n'
                'fun fact(n):\n'
                '  match n\n'
                '  | 0: 1\n'
                '  | x when x > 0: x * fact(x - 1)\n'
                '  | ~else: 0\n'
                'println("fact5=" +& fact(5))\n',
                'fact5=120\n',
            ),
            (
                '#lang rhombus\n'
                'def mutable acc = 0\n'
                'for (x in 1..5):\n'
                '  acc := acc + x\n'
                'println(acc)\n',
                '10\n',
            ),
            (
                '#lang rhombus\n'
                'fun pair_sum(p):\n'
                '  match p\n'
                '  | [a, b]: a + b\n'
                '  | ~else: -1\n'
                'println(pair_sum([17, 25]))\n',
                '42\n',
            ),
            (
                emit_rhombus('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '#lang rhombus\ndef x = 1\nx := 2\n',
            '#lang rhombus\nprintln(1 / 0)\n',
        ],
    ),
    'cyber64000': (
        'Cyber',
        'Fubark Cyber fast scripting language (type object, methods, func, $(...) interpolation, while/for ranges, print/prints) / CPython WASI',
        'github.com/fubark/cyber',
        [
            (
                'type Counter object:\n'
                '    val int\n'
                '    func inc(self, n int):\n'
                '        self.val += n\n'
                '\n'
                'var c = Counter{val: 10}\n'
                'c.inc(5)\n'
                'c.inc(3)\n'
                'print("val=$(c.val)")\n',
                'val=18\n',
            ),
            (
                'func gcd(a, b):\n'
                '    while b != 0:\n'
                '        var t = a % b\n'
                '        a = b\n'
                '        b = t\n'
                '    return a\n'
                '\n'
                'print("gcd=$(gcd(84, 30))")\n',
                'gcd=6\n',
            ),
            (
                'var tot = 0\n'
                'for 1..=5 -> i:\n'
                '    if i == 3:\n'
                '        continue\n'
                '    tot += i\n'
                'print(tot)\n',
                '12\n',
            ),
            (
                emit_cyber('a$b"c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a$b"c\\d\nZ',
            ),
        ],
        [
            'print(unknown_name)\n',
            'var x = 1 / 0\n',
        ],
    ),
    'pawn64000': (
        'PAWN',
        'CompuPhase PAWN embedded scripting language (public/stock/forward, #define, arrays, for/while, printf/print) / CPython WASI',
        'github.com/compuphase/pawn',
        [
            (
                'stock add_arr(a[], n) {\n'
                '    new s = 0;\n'
                '    for (new i = 0; i < n; i++) {\n'
                '        s += a[i];\n'
                '    }\n'
                '    return s;\n'
                '}\n'
                'main() {\n'
                '    new xs[4] = {2, 4, 6, 8};\n'
                '    printf("sum=%d\\n", add_arr(xs, 4));\n'
                '}\n',
                'sum=20\n',
            ),
            (
                '#define SCALE 10\n'
                'forward pick(x);\n'
                'public pick(x) {\n'
                '    if (x == 1) { return 1 * SCALE; }\n'
                '    else if (x == 2) { return 2 * SCALE; }\n'
                '    else { return 0; }\n'
                '}\n'
                'main() {\n'
                '    printf("pick=%d\\n", pick(2));\n'
                '}\n',
                'pick=20\n',
            ),
            (
                'stock pow2(n) {\n'
                '    new r = 1;\n'
                '    while (n > 0) { r = r * 2; n--; }\n'
                '    return r;\n'
                '}\n'
                'main() {\n'
                '    printf("p=%d\\n", pow2(5));\n'
                '}\n',
                'p=32\n',
            ),
            (
                emit_pawn('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'main() { new x = 1 / 0; }\n',
            'main() { undeclared_var = 5; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64000a.py', k], tests, ref)
