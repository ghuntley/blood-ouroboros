D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_c_str(s):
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


def _esc_fay_str(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '{':
            out.append('\\{')
        elif ch == '}':
            out.append('\\}')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\u{{{o:02x}}}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_tu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_c_str(left) + D + _esc_c_str(right)
    code = f'use fmt\nfn main() {{\n    fmt.printf("%s", "{body}")\n}}\n'
    return _make_source(raw, code, 'tu81041')


def emit_rubix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_c_str(left) + D + _esc_c_str(right)
    code = f'fn main() {{\n    print_str("{body}");\n    return 0;\n}}\n'
    return _make_source(raw, code, 'rubix81041')


def emit_fayrant(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fayrant-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_fay_str(left) + D + _esc_fay_str(right)
    code = f'print("{body}");\n'
    return _make_source(raw, code, 'fayrant81041')


def emit_ettayi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ettayi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c_str(left) + D + _esc_c_str(right)
    code = f'"{body}" para;\n'
    return _make_source(raw, code, 'ettayi81041')


def emit_numerobis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('numerobis wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c_str(left) + D + _esc_c_str(right)
    code = f'echo("{body}")\n'
    return _make_source(raw, code, 'numerobis81041')


def emit_margaret(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('margaret wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c_str(left) + D + _esc_c_str(right)
    code = f'puts: "{body}",\n'
    return _make_source(raw, code, 'margaret81041')


def emit_inscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('inscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c_str(left) + D + _esc_c_str(right)
    code = f'print("{body}")\n'
    return _make_source(raw, code, 'inscript81041')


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
    'tu81041': emit_tu,
    'rubix81041': emit_rubix,
    'fayrant81041': emit_fayrant,
    'ettayi81041': emit_ettayi,
    'numerobis81041': emit_numerobis,
    'margaret81041': emit_margaret,
    'inscript81041': emit_inscript,
}

# =============================================================================
# Positive & Negative Test Suites
# =============================================================================

_TU_TEST_1 = (
    'use fmt\n'
    'use exception\n'
    'g = ""\n'
    'fn work() {\n'
    '    defer { g += "D" }\n'
    '    try {\n'
    '        throw new exception.Exception("boom")\n'
    '    } catch (e) {\n'
    '        g += "C"\n'
    '        fmt.println(e.getMessage())\n'
    '    } finally {\n'
    '        g += "F"\n'
    '    }\n'
    '}\n'
    'fn main() {\n'
    '    work()\n'
    '    fmt.println("ok", g)\n'
    '}\n'
)

_TU_TEST_2 = (
    'use fmt\n'
    'api Animal { fn name() fn talk() fn do() { fmt.printf("%s:%s;", this.name(), this.talk()) } }\n'
    'mem Dog {} impl Animal for Dog { fn name() { return "dog" } fn talk() { return "woof" } }\n'
    'mem Cat {} impl Animal for Cat { fn name() { return "cat" } fn talk() { return "meow" } }\n'
    'fn main() {\n'
    '    ani<Animal> = new Cat{}\n'
    '    ani.do()\n'
    '    ani = new Dog{}\n'
    '    ani.do()\n'
    '}\n'
)

_TU_TEST_3 = (
    'use fmt\n'
    'fn make_adder(k) { return fn(x) { return x + k } }\n'
    'fn main() {\n'
    '    add5 = make_adder(5)\n'
    '    m = {"a": 10, "b": add5(27)}\n'
    '    match m["b"] {\n'
    '        32 | 33 : fmt.println("hit", m["a"] + m["b"])\n'
    '        _ : fmt.println("miss")\n'
    '    }\n'
    '}\n'
)

_RUBIX_TEST_1 = (
    'struct Point { x: int, y: int }\n'
    'fn hypot_squared(p: Point): int { return p.x * p.x + p.y * p.y; }\n'
    'fn main() {\n'
    '    let pt = Point { x: 3, y: 4 };\n'
    '    print(hypot_squared(pt));\n'
    '    return 0;\n'
    '}\n'
)

_RUBIX_TEST_2 = (
    'fn fib(n: int): int {\n'
    '    if (n <= 1) { return n; }\n'
    '    return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'fn main() {\n'
    '    let arr = alloc(40);\n'
    '    for (let i = 0; i < 5; i = i + 1) {\n'
    '        arr[i] = fib(i + 4);\n'
    '    }\n'
    '    print(arr[4]);\n'
    '    free(arr, 40);\n'
    '    return 0;\n'
    '}\n'
)

_RUBIX_TEST_3 = (
    'fn sum8(a: int, b: int, c: int, d: int, e: int, f: int, g: int, h: int): int {\n'
    '    return a + b + c + d + e + f + g + h;\n'
    '}\n'
    'fn main() {\n'
    '    let primes = [2, 3, 5, 7, 11];\n'
    '    print_str("S="); print(sum8(1, 2, 3, 4, 5, 6, 7, primes[4]));\n'
    '    return 0;\n'
    '}\n'
)

_FAY_TEST_1 = (
    'func factorial_rec(x) {\n'
    '  if (x < 1) { return 1; }\n'
    '  return x * factorial_rec(x - 1);\n'
    '}\n'
    'print("Rec: {factorial_rec(5)}");\n'
)

_FAY_TEST_2 = (
    'class Vec2d {\n'
    '  constructor(x, y) { this.x = x; this.y = y; }\n'
    '  func plus(other) { return Vec2d(this.x + other.x, this.y + other.y); }\n'
    '  func str() { return "Vec[{this.x},{this.y}]"; }\n'
    '}\n'
    'var v1 = Vec2d(3, 4);\n'
    'var v2 = Vec2d(4, 5);\n'
    'var v3 = v1.plus(v2);\n'
    'print("{v1.str()}+{v3.str()}");\n'
)

_FAY_TEST_3 = (
    'var a = 4 \\ 2;\n'
    'var b = 0x10;\n'
    'var s = "ok" ++ "!";\n'
    'print("{a},{b},{s}");\n'
)

_ETT_TEST_1 = (
    'ivananu x = 5;\n'
    'anenki (x > 10) {\n'
    '  "Big" para;\n'
    '} allenki (x == 5) {\n'
    '  "Five" para;\n'
    '} avasanam {\n'
    '  "Other" para;\n'
    '}\n'
)

_ETT_TEST_2 = (
    'ivananu acc = 1;\n'
    'ivananu i = 1;\n'
    'cheyuka (i <= 5) {\n'
    '  acc = acc * i;\n'
    '  i = i + 1;\n'
    '}\n'
    'acc para;\n'
)

_ETT_TEST_3 = (
    'sathyavastha ok = True;\n'
    'ivananu total = 0;\n'
    'ithinulil (k = 1; k <= 4; k = k + 1) {\n'
    '  total = total + k;\n'
    '}\n'
    'anenki (ok) {\n'
    '  total para;\n'
    '}\n'
)

_NBIS_TEST_1 = (
    'dimension Length\n'
    'unit m: Length\n'
    'unit km = 1000 m\n'
    'echo(500 m -> km)\n'
)

_NBIS_TEST_2 = (
    'fibonacci!(n: Int): Int = {\n'
    '    if n <= 1 then return n\n'
    '    return fibonacci(n - 1) + fibonacci(n - 2)\n'
    '}\n'
    'echo(fibonacci(10))\n'
)

_NBIS_TEST_3 = (
    'struct Fruit { name: Str, count: Int = 3 }\n'
    'f = Fruit("Mango")\n'
    'total = 0\n'
    'for i in 1..4 do { total = total + i }\n'
    'echo(f.name)\n'
    'echo(total + f.count)\n'
)

_MARG_TEST_1 = (
    '$Margaret -- #fact: n => {\n'
    '  if: n <= 1 then: { 1 } else: { n * (fact: n - 1) },\n'
    '},\n'
    'puts: (fact: 5),\n'
)

_MARG_TEST_2 = (
    '%[0b1010, 0x10, 0o10] each: { elem |\n'
    '  puts: elem,\n'
    '},\n'
)

_MARG_TEST_3 = (
    'y = ("hi" length) * 7,\n'
    '$true && !$false not not if_false: { puts: "bad", },\n'
    'puts: y,\n'
)

_INS_TEST_1 = (
    'enum Event { Pickup(item: string, val: int), Ping }\n'
    'fn handle(e: Event) {\n'
    '    match e {\n'
    '        case Pickup(name, v) if v > 50 { print(f"Rare:{name}:{v}") }\n'
    '        case Pickup(name, v) { print(f"Got:{name}") }\n'
    '        case _ { print("Other") }\n'
    '    }\n'
    '}\n'
    'handle(Pickup("Gem", 99))\n'
)

_INS_TEST_2 = (
    'fn double(x: int) -> int { return x * 2 }\n'
    'fn add3(x: int) -> int { return x + 3 }\n'
    'const MAX = comptime { 10 + 5 }\n'
    'let res = MAX |> double |> add3\n'
    'print(res)\n'
)

_INS_TEST_3 = (
    'struct Ship { hp: int = 100 }\n'
    'struct PlayerShip extends Ship {\n'
    '    shots: int = 0,\n'
    '    fn fire() -> string {\n'
    '        self.shots += 1\n'
    '        return f"S#{self.shots}:{self.hp}"\n'
    '    }\n'
    '}\n'
    'let p = PlayerShip { hp: 80 }\n'
    'print(p.fire())\n'
)

SPECS = {
    'tu81041': (
        'tu',
        'Systems and application language (fn/class/mem/api/impl/match/defer/try) / CPython WASI',
        'https://github.com/tu-lang/tu',
        [
            (_TU_TEST_1, 'boom\nok CFD\n'),
            (_TU_TEST_2, 'cat:meow;dog:woof;'),
            (_TU_TEST_3, 'hit 42\n'),
            (emit_tu('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'use fmt\nfn helper() { fmt.println("no main") }\n',
            'use fmt\nfn main() { x = 1 / 0 }\n',
            'use fmt\nfn main() { fmt.println("unclosed"\n',
        ],
    ),
    'rubix81041': (
        'Rubix-lang',
        'Pure x86-64 assembly systems language (.ix, struct, for, alloc/free, print_str) / CPython WASI',
        'https://github.com/tek-sys-hub/Rubix-lang',
        [
            (_RUBIX_TEST_1, '25\n'),
            (_RUBIX_TEST_2, '21\n'),
            (_RUBIX_TEST_3, 'S=39\n'),
            (emit_rubix('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'fn helper() { print(1); }\n',
            'fn main() { let a = [1, 2]; print(a[5]); return 0; }\n',
            'fn main() { let x = 1 / 0; return 0; }\n',
        ],
    ),
    'fayrant81041': (
        'fayrant-lang',
        'Dynamically-typed interpreted language (~ comments, class, {interp}, \\ rev-div, print) / CPython WASI',
        'https://github.com/Florian3k/fayrant-lang',
        [
            (_FAY_TEST_1, 'Rec: 120\n'),
            (_FAY_TEST_2, 'Vec[3,4]+Vec[7,9]\n'),
            (_FAY_TEST_3, '0.5,16,ok!\n'),
            (emit_fayrant('a"b\\c{}\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{}\nZ\n'),
        ],
        [
            'print(undefined_var);\n',
            'print(1 / 0);\n',
            'var x = "unterminated;\n',
        ],
    ),
    'ettayi81041': (
        'ettayi',
        'Malayalam/Manglish imperative language (ivananu, para;, anenki/allenki/avasanam, cheyuka) / CPython WASI',
        'https://github.com/Apollo-Blaze/ettayi',
        [
            (_ETT_TEST_1, 'Five\n'),
            (_ETT_TEST_2, '120\n'),
            (_ETT_TEST_3, '10\n'),
            (emit_ettayi('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'ivananu x = 5\n',
            'missing_var para;\n',
            '(1 / 0) para;\n',
        ],
    ),
    'numerobis81041': (
        'numerobis',
        'Statically-typed physical-units language (dimension/unit, ->, func!, struct, echo) / CPython WASI',
        'https://github.com/rphle/numerobis',
        [
            (_NBIS_TEST_1, '0.5 km\n'),
            (_NBIS_TEST_2, '55\n'),
            (_NBIS_TEST_3, 'Mango\n9\n'),
            (emit_numerobis('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'dimension Length\ndimension Mass\nunit m: Length\nunit kg: Mass\necho(1 m + 1 kg)\n',
            'echo(10 / 0)\n',
            'if true then {\n',
        ],
    ),
    'margaret81041': (
        'margaret',
        'Smalltalk/Ruby-inspired message-passing OOP language ($Obj -- #msg:, blocks, puts:) / CPython WASI',
        'https://github.com/Oblivious-Oblivious/margaret',
        [
            (_MARG_TEST_1, '120\n'),
            (_MARG_TEST_2, '10\n16\n8\n'),
            (_MARG_TEST_3, '14\n'),
            (emit_margaret('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'puts: unknown_var,\n',
            'puts: (1 / 0),\n',
            'exit: 2,\n',
        ],
    ),
    'inscript81041': (
        'inscript',
        'Statically-typed game scripting language (let/const, struct/extends, enum/match, |>, f-strings) / CPython WASI',
        'https://github.com/authorss81/inscript',
        [
            (_INS_TEST_1, 'Rare:Gem:99\n'),
            (_INS_TEST_2, '33\n'),
            (_INS_TEST_3, 'S#1:80\n'),
            (emit_inscript('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'let x = 10 / 0\n',
            'print(missing_name)\n',
            'fn bad( { print(1) }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81041a.py', k], tests, ref)
