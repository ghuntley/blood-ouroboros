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


def _esc_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_atrat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Atrat wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _esc_c_double(left).replace('{', '{{').replace('}', '}}')
    er = _esc_c_double(right).replace('{', '{{').replace('}', '}}')
    prog = f'fn main() -> i32:\n    print("{el}{D}{er}")\n    return 0\n'
    return _make_source(raw, prog, 'atrat82008')


def emit_ys(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'print("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
    return _make_source(raw, prog, 'ys82008')


def emit_kaulin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kaulin wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'tulosta("{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'kaulin82008')


def emit_adonis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('adonis wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'fn main() {{\n  puts("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n}}\n'
    return _make_source(raw, prog, 'adonis82008')


def emit_nixp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _esc_c_double(left).replace('${', '\\${')
    er = _esc_c_double(right).replace('${', '\\${')
    prog = f'"{el}{D}{er}"\n'
    return _make_source(raw, prog, 'nixp82008')


def emit_execore(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Execore wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print "{_esc_c_double(left)}{D}{_esc_c_double(right)}"\n'
    return _make_source(raw, prog, 'execore82008')


def emit_tulia(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tulia wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'fun main() {{\n    println("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n}}\n'
    return _make_source(raw, prog, 'tulia82008')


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
    'atrat82008': emit_atrat,
    'ys82008': emit_ys,
    'kaulin82008': emit_kaulin,
    'adonis82008': emit_adonis,
    'nixp82008': emit_nixp,
    'execore82008': emit_execore,
    'tulia82008': emit_tulia,
}

SPECS = {
    'atrat82008': (
        'atrat-lang',
        'Atrat indentation-based systems language (struct, enum, impl, match, for, let/var, string interpolation) / CPython WASI',
        'https://github.com/jawadCircuit/atrat-lang',
        [
            (
                'enum Shape:\n'
                '    Circle(f64)\n'
                '    Rect(f64, f64)\n'
                '    Point\n\n'
                'impl Shape:\n'
                '    fn area(&self) -> f64:\n'
                '        match self:\n'
                '            Circle(r) -> 3.141592653589793 * r * r\n'
                '            Rect(w, h) -> w * h\n'
                '            Point -> 0.0\n\n'
                'fn main() -> i32:\n'
                '    let name = "atrat"\n'
                '    var total = 0.0\n'
                '    let shapes = [Shape.Circle(1.0), Shape.Rect(2.0, 3.0), Shape.Point]\n'
                '    for s in &shapes:\n'
                '        total += s.area()\n'
                '    print("{name}: total area = {total}")\n'
                '    return 0\n',
                'atrat: total area = 9.141592653589793\n',
            ),
            (
                'fn fib(n: i32) -> i32:\n'
                '    if n <= 1:\n'
                '        return n\n'
                '    elif n == 2:\n'
                '        return 1\n'
                '    else:\n'
                '        return fib(n - 1) + fib(n - 2)\n\n'
                'fn main() -> i32:\n'
                '    var i = 1\n'
                '    var acc = 0\n'
                '    while i <= 5:\n'
                '        acc += i\n'
                '        i += 1\n'
                '    let f = fib(10)\n'
                '    print("fib10={f} sum={acc}")\n'
                '    return 0\n',
                'fib10=55 sum=15\n',
            ),
            (
                'struct Vec2:\n'
                '    x: i32\n'
                '    y: i32\n\n'
                'fn main() -> i32:\n'
                '    let v = Vec2 { x: 10, y: 20 }\n'
                '    let n2 = v.x * v.x + v.y * v.y\n'
                '    print("v={v.x},{v.y} norm2={n2}")\n'
                '    return 0\n',
                'v=10,20 norm2=500\n',
            ),
            (
                emit_atrat('A"B\\C\n{ok}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'A"B\\C\n{ok}\nZ\n',
            ),
        ],
        [
            'fn main() -> i32:\n    let x = 1\n    x = 2\n    return 0\n',
            'fn main() -> i32:\n    print("{missing}")\n    return 0\n',
            'fn broken(\n',
        ],
    ),
    'ys82008': (
        'ys',
        'Y script dynamically typed scripting language (fn, |x| closures, ranges, comprehensions, match, try/catch) / CPython WASI',
        'https://github.com/voidpx/ys',
        [
            (
                'fn fib(n) {\n'
                '    if n <= 1 { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'println(fib(20))\n',
                '6765\n',
            ),
            (
                'fn counter() {\n'
                '    let n = 0\n'
                '    fn inc() { n = n + 1 }\n'
                '    fn get() { return n }\n'
                '    inc(); inc()\n'
                '    return get()\n'
                '}\n'
                'let sq = [x * x for x in 0..6 if x % 2 == 0]\n'
                'let tot = (1..5).iter().collect(|| 0, |acc, x| acc + x)\n'
                'println(counter(), sq, tot)\n',
                '2 [ 0, 4, 16 ] 10\n',
            ),
            (
                'let status = 301\n'
                'match status {\n'
                '    200 => println("ok")\n'
                '    301 | 302 => println("redirect")\n'
                '    _ => println("other")\n'
                '}\n'
                'try {\n'
                '    throw "boom"\n'
                '} catch (err) {\n'
                '    println("caught:", err, type(err).name())\n'
                '} finally {\n'
                '    println("done", -1 >>> 60)\n'
                '}\n',
                'redirect\ncaught: boom String\ndone 15\n',
            ),
            (
                emit_ys('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\tZ\n',
            ),
        ],
        [
            'const X = 1\nX = 2\n',
            'throw "uncaught"\n',
            'fn ( {\n',
        ],
    ),
    'kaulin82008': (
        'Kaulin',
        'Kaulin Finnish-keyword interpreted language (funktio, olkoon, toista, tulosta with %{} placeholders) / CPython WASI',
        'https://github.com/ViljamiRii/Kaulin',
        [
            (
                'funktio laske_summa(n) {\n'
                '    olkoon summa = 0;\n'
                '    olkoon tulo = 1;\n'
                '    toista ( olkoon i = 1; i <= n; i += 1 ) {\n'
                '        summa += i;\n'
                '        tulo *= i;\n'
                '    }\n'
                '    tulosta("sum=%{} prod=%{}", summa, tulo)\n'
                '}\n'
                'laske_summa(5)\n',
                'sum=15 prod=120\n',
            ),
            (
                'funktio laske(a, b) {\n'
                '    palauta a * a + b * 2;\n'
                '}\n'
                'olkoon x = 6;\n'
                'olkoon y = 7;\n'
                'tulosta("res=%{}", laske(x, y))\n',
                'res=50\n',
            ),
            (
                '// Line comment\n'
                '/* Multi-line\n'
                '   comment */\n'
                'olkoon kokonais = 0;\n'
                'toista ( olkoon i = 0; i < 4; i += 1 ) {\n'
                '    toista ( olkoon j = 0; j < 3; j += 1 ) {\n'
                '        kokonais += i + j;\n'
                '    }\n'
                '}\n'
                'tulosta("matrix=%{}", kokonais)\n',
                'matrix=30\n',
            ),
            (
                emit_kaulin('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'olkoon x = ;\n',
            'tulosta("%{}", unknown_var)\n',
            'tulosta("a %{} b %{}", 1)\n',
        ],
    ),
    'adonis82008': (
        'adonis-lang',
        'Adonis compiled functional/systems language (struct, persistent, fn, pointers &/*, transaction, puts/putsInt) / CPython WASI',
        'https://github.com/a1exwang/adonis-lang',
        [
            (
                'struct User {\n'
                '  i0: int32\n'
                '  i1: int32\n'
                '  i2: int32\n'
                '}\n'
                'persistent {\n'
                '  p1: User\n'
                '  p2: User\n'
                '  pp4: *int32\n'
                '  pp5: *User\n'
                '}\n'
                'fn plus(i1: int32, i2: int32) int32 {\n'
                '  return i1 + i2;\n'
                '}\n'
                'fn AL__main() {\n'
                '  p1.i0 = p1.i0 + 4;\n'
                '  p1.i2 = p1.i2 + 7;\n'
                '  p2 = p1;\n'
                '  putsInt(plus(p2.i0, p2.i2));\n'
                '  pp4 = &p1.i0;\n'
                '  putsInt(*pp4);\n'
                '  pp5 = &p2;\n'
                '  putsInt((*pp5).i2);\n'
                '}\n',
                '11\n4\n7\n',
            ),
            (
                'fn main() {\n'
                '  x = 1;\n'
                '  y = 1;\n'
                '  transaction(x, y) "tx0" {\n'
                '    x += 1;\n'
                '    transaction(y) "tx1" {\n'
                '      y += 1;\n'
                '    }\n'
                '    y += 1;\n'
                '  }\n'
                '  puts(x);\n'
                '  puts(y);\n'
                '}\n',
                '2\n3\n',
            ),
            (
                'fn main() {\n'
                '  i = 0;\n'
                '  acc = 0;\n'
                '  loop {\n'
                '    if i >= 6 {\n'
                '      break;\n'
                '    }\n'
                '    acc += i * 2;\n'
                '    i += 1;\n'
                '  }\n'
                '  putsInt(acc);\n'
                '}\n',
                '30\n',
            ),
            (
                emit_adonis('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'fn main() { x = 1; putsInt(*x); }\n',
            'struct S { a: int32 } persistent { s: S } fn main() { putsInt(s.nope); }\n',
            'fn helper() { putsInt(1); }\n',
        ],
    ),
    'nixp82008': (
        'nixp',
        'Nixp Lisp/Scheme-inspired typed Nix frontend (let/let*, lambda, attrs/attrs-rec, elem, cond, |>, deftype, ${expr}) / CPython WASI',
        'https://github.com/givikuna/nixp',
        [
            (
                '; Pipe and string interpolation\n'
                '"res=${builtins.toString (|> 1 (builtins.add 2) (builtins.mul 3))}\n"\n',
                'res=9\n',
            ),
            (
                '(let* ([x "foo"] [y x])\n'
                '      (let ([cfg (attrs ([a "bar"] [b 67]))]\n'
                '            [add2 (lambda ([p q]) (+ p q))])\n'
                '           "${x}:${elem "a" cfg}:${builtins.toString (add2 60 7)}\n"))\n',
                'foo:bar:67\n',
            ),
            (
                '(let ([r (attrs-rec ([x y] [y 42]))]\n'
                '      [xs (list 1 2)]\n'
                '      [ys (list 3 4)])\n'
                '     (with r\n'
                '           (cond (== x 42)\n'
                '                 "${builtins.toString x}:${builtins.toString (builtins.length (++ xs ys))}\n"\n'
                '                 "bad\n")))\n',
                '42:4\n',
            ),
            (
                emit_nixp('a"b\\c\n${ok}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n${ok}\nZ\n',
            ),
        ],
        [
            '(let ([x "foo"] [y x]) (+ x y))\n',
            '(assert false "fail")\n',
            '(let ([x 1]) (+ x 2\n',
        ],
    ),
    'execore82008': (
        'Execore_Language',
        'Execore off-side indentation statically typed language (int/float/char/str/list, def, for/if, slicing, ord/chr, print) / CPython WASI',
        'https://github.com/Execorn/Execore_Language',
        [
            (
                'def factorial(n)\n'
                '    if n <= 1\n'
                '        return 1\n'
                '    return n * factorial(n - 1)\n\n'
                'int number = 6\n'
                'int result = factorial(number)\n'
                'print "Factorial of", number, "is:", result\n',
                'Factorial of 6 is: 720\n',
            ),
            (
                'list items\n'
                'items.append(10)\n'
                'items.append(20)\n'
                'items.append(30)\n'
                'list sub = items[1:3]\n'
                'print "Sublist:", sub\n'
                'for val in sub\n'
                '    print "Value:", val\n',
                'Sublist: [20, 30]\nValue: 20\nValue: 30\n',
            ),
            (
                'str greeting = "Execore"\n'
                'print greeting[0:3]\n'
                'print "-" * 5\n'
                'char letter = \'A\'\n'
                'int ascii_code = ord(letter)\n'
                'print "ASCII:", ascii_code, "Next:", chr(ascii_code + 1)\n',
                'Exe\n-----\nASCII: 65 Next: B\n',
            ),
            (
                emit_execore('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'int x = "hello"\n',
            'x = 5\n',
            'def f()\nreturn 1\n',
        ],
    ),
    'tulia82008': (
        'Tulia',
        'Tulia statically typed language with regions & cor/wait cooperative tasks (fun, const/var, for <- .., f"...", println) / CPython WASI',
        'https://github.com/tulia-lang/Tulia',
        [
            (
                'fun is_prime(n: i64) -> bool {\n'
                '    for d <- 2..n {\n'
                '        if d * d > n { break; }\n'
                '        if n % d == 0 { return false; }\n'
                '    }\n'
                '    return n > 1;\n'
                '}\n\n'
                'fun count_primes(from: i64, to: i64) -> i64 {\n'
                '    var count = 0;\n'
                '    for n <- from..to {\n'
                '        if is_prime(n) { count += 1; }\n'
                '    }\n'
                '    return count;\n'
                '}\n\n'
                'fun main() {\n'
                '    const low = cor count_primes(0, 500);\n'
                '    const high = cor count_primes(500, 1_000);\n'
                '    println(f"{wait low + wait high} primes below 1,000");\n'
                '}\n',
                '168 primes below 1,000\n',
            ),
            (
                'fun sum_to(n: i64) -> i64 {\n'
                '    if n <= 0 { return 0; }\n'
                '    return n + sum_to(n - 1);\n'
                '}\n\n'
                'fun main() {\n'
                '    var acc = 0;\n'
                '    region {\n'
                '        for k <- 1..=5 {\n'
                '            acc += k * 2;\n'
                '        }\n'
                '    }\n'
                '    println(f"sum={sum_to(6)} reg={acc}");\n'
                '}\n',
                'sum=21 reg=30\n',
            ),
            (
                'fun main() {\n'
                '    var i = 0;\n'
                '    var total = 0;\n'
                '    while i < 10 {\n'
                '        i += 1;\n'
                '        if i % 2 == 0 { continue; }\n'
                '        total += i;\n'
                '    }\n'
                '    println(f"odd={total}");\n'
                '}\n',
                'odd=25\n',
            ),
            (
                emit_tulia('a"b\\c\n{ok}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n{ok}\nZ\n',
            ),
        ],
        [
            'fun main() { const x = 1; x = 2; }\n',
            'fun f() -> i64 { return 1; }\n',
            'fun main() { println("hi" }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82008a.py', k], tests, ref)
