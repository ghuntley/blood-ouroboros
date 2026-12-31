D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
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
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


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


def emit_quetite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'print("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, prog, 'quetite81051')


def emit_stave(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import std.io;\n'
        'fn main() -> i32 {\n'
        f'    io.print("{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'stave81051')


def emit_hobbyscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'io:print("{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n'
    return _make_source(raw, prog, 'hobbyscript81051')


def emit_steav2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('steav2 jongyeytha prints a trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'bongSlanhOun 0;\n'
        f'jongyeytha "{_escape_c_double(left)}{D}{_escape_c_double(right)}";\n'
    )
    return _make_source(raw, prog, 'steav281051')


def emit_riklanguage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RikLanguage print outputs a trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print "{_escape_c_double(left)}{D}{_escape_c_double(right)}"\n'
    return _make_source(raw, prog, 'riklanguage81051')


def emit_djinn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import std::sys;\n'
        'i32 main() {\n'
        f'    Console.printf("%s", "{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'djinn81051')


wrap = {
    'quetite81051': emit_quetite,
    'stave81051': emit_stave,
    'hobbyscript81051': emit_hobbyscript,
    'steav281051': emit_steav2,
    'riklanguage81051': emit_riklanguage,
    'djinn81051': emit_djinn,
}


SPECS = {
    'quetite81051': (
        'quetite',
        'Ruby-like dynamic scripting language (var, fn, obj/init/self, match, try/catch/throw, ranges, print/println) / CPython WASI',
        'https://github.com/qewer33/quetite',
        [
            (
                'var moves = ["rock", "paper", "scissors"]\n'
                'var beats = {"rock": "scissors", "paper": "rock", "scissors": "paper"}\n'
                'var user = "rock"\n'
                'if beats[user] == "scissors" println("win:" + user)\n'
                'println("keys=" + to_str(beats.keys().len()))\n',
                'win:rock\nkeys=3\n',
            ),
            (
                'obj Counter\n'
                '    var total = 0\n'
                '    fn init(start) do\n'
                '        self.total = start\n'
                '    end\n'
                '    fn add(x) do\n'
                '        self.total += x\n'
                '        return self.total\n'
                '    end\n'
                'end\n'
                'var c = Counter(10)\n'
                'for i in 1..=4 do\n'
                '    c.add(i)\n'
                'end\n'
                'print(c.total)\n',
                '20',
            ),
            (
                'var out = ""\n'
                'try\n'
                '    var v = null ?? 7\n'
                '    match v do\n'
                '        7 => out = "seven"\n'
                '        _ => out = "other"\n'
                '    end\n'
                '    throw "boom"\n'
                'catch err\n'
                '    out = out + ":" + err\n'
                'ensure\n'
                '    println(out + "!")\n'
                'end\n',
                'seven:boom!\n',
            ),
        ],
        [
            'println(undefined_var)\n',
            'var x = 1\nthrow "uncaught"\n',
        ],
    ),
    'stave81051': (
        'stave',
        'SIMD-first systems language (enum, match, fn, let/mut, for-range, tail masked SIMD, dispatch, as|, f-strings, io.print) / CPython WASI',
        'https://github.com/stave-lang/stave',
        [
            (
                'import std.io;\n'
                'enum Shape { Circle(f64), Rect { w: f64, h: f64 } }\n'
                'fn area(s: Shape) -> f64 {\n'
                '    return match s {\n'
                '        Shape.Circle(r) => 3.0 * r * r,\n'
                '        Shape.Rect.{ w, h } => w * h,\n'
                '    };\n'
                '}\n'
                'fn main() -> i32 {\n'
                '    let a = area(Shape.Rect.{ w: 2.0, h: 3.0 });\n'
                '    let big: i64 = 300;\n'
                '    let b: u8 = big as| u8;\n'
                '    io.print(f"area = {a}, b = {b}\\n");\n'
                '    return 0;\n'
                '}\n',
                'area = 6.0, b = 255\n',
            ),
            (
                'import std.io;\n'
                'fn sum_base(xs: &[f32]) -> f32 {\n'
                '    let mut acc = f32x4.splat(0.0);\n'
                '    for v: f32x4 in xs { acc = acc + v; } tail masked (v, m) { acc = acc + m.select(v, f32x4.splat(0.0)); }\n'
                '    return acc.reduce_add();\n'
                '}\n'
                'dispatch fn sum(xs: &[f32]) -> f32 { avx2 => sum_base, _ => sum_base, }\n'
                'fn main() -> i32 {\n'
                '    let xs = [1.0, 2.0, 3.0, 4.0, 5.0];\n'
                '    let s = sum(&xs);\n'
                '    io.print(f"{s}");\n'
                '    return 0;\n'
                '}\n',
                '15.0',
            ),
            (
                'import std.io;\n'
                'fn fib(n: i32) -> i32 {\n'
                '    if n <= 1 { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'fn main() -> i32 {\n'
                '    let mut total = 0;\n'
                '    for i in 0..=6 { total += fib(i); }\n'
                '    io.print(f"fib={total}\\n");\n'
                '    return 0;\n'
                '}\n',
                'fib=20\n',
            ),
        ],
        [
            'import std.io;\nfn helper() -> i32 { return 1; }\n',
            'import std.io;\nfn main() -> i32 { io.print(f"{missing}"); return 0; }\n',
        ],
    ),
    'hobbyscript81051': (
        'hobby-script',
        'Dynamically typed game scripting language (var, struct, fn/static fn, -> bodies, self, compound assignment, io:print) / CPython WASI',
        'https://github.com/hobby-engine/hobby-script',
        [
            (
                'struct Timer;\n'
                'var total_time = 0;\n'
                'var time_left = 0;\n'
                'static fn new(t) -> Timer{total_time=t, time_left=t};\n'
                'fn is_over() -> self.time_left <= 0;\n'
                'fn step(dt) {\n'
                '    self.time_left -= dt;\n'
                '}\n'
                'var timer = Timer:new(5);\n'
                'timer.step(2);\n'
                'io:print("left=", timer.time_left, " over=", timer.is_over(), "\\n");\n',
                'left=3 over=false\n',
            ),
            (
                'fn fact(n) {\n'
                '    if n <= 1 { return 1; }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'io:print(fact(6));\n',
                '720',
            ),
            (
                'var acc = 0;\n'
                'for x in [2, 4, 6, 8] {\n'
                '    if x == 6 { continue; }\n'
                '    acc += x;\n'
                '}\n'
                'io:print("sum=" + str(acc) + "\\n");\n',
                'sum=14\n',
            ),
        ],
        [
            'io:print(missing_sym);\n',
            'var x = 1 / 0;\n',
        ],
    ),
    'steav281051': (
        'steav2',
        'Statically-typed bytecode VM language with bongSlanhOun header, Khmer keywords, sampoan/tnak, operator overloads, arrays, optionals / CPython WASI',
        'https://github.com/heabeounMKTO/steav2',
        [
            (
                'bongSlanhOun "hi";\n'
                'sampoan Vec2 {\n'
                '    akthe x: LekThom;\n'
                '    akthe y: LekThom;\n'
                '}\n'
                'rupamun +(a: Vec2, b: Vec2) -> Vec2 {\n'
                '    morvenh Vec2(a.x + b.x, a.y + b.y);\n'
                '}\n'
                'akthe a = Vec2(2, 3);\n'
                'akthe b = a;\n'
                'b.x = 10;\n'
                'akthe c = a + b;\n'
                'jongyeytha c.x;\n',
                '12\n',
            ),
            (
                'bongSlanhOun 1;\n'
                'tnak Acc {\n'
                '    akthe v: LekKut;\n'
                '    rupamun init(v: LekKut) {\n'
                '        nis.v = v;\n'
                '    }\n'
                '    rupamun add(x: LekKut) -> LekKut {\n'
                '        nis.v += x;\n'
                '        morvenh nis.v;\n'
                '    }\n'
                '}\n'
                'akthe a = Acc(5);\n'
                'somhab (akthe i: LekKut = 1; i <= 4; i += 1) {\n'
                '    a.add(i);\n'
                '}\n'
                'jongyeytha a.v;\n',
                '15\n',
            ),
            (
                'bongSlanhOun ok;\n'
                'akthe s: Ahsor = "  Steav2!  ";\n'
                'akthe clean: Ahsor? = s.trim().lower();\n'
                'ber (clean != sone ng clean.starts_with("steav")) {\n'
                '    jongyeytha clean;\n'
                '} minjengte {\n'
                '    jongyeytha "fail";\n'
                '}\n',
                'steav2!\n',
            ),
        ],
        [
            'jongyeytha "missing bongSlanhOun";\n',
            'bongSlanhOun 0;\njongyeytha "abc" + 1;\n',
        ],
    ),
    'riklanguage81051': (
        'RikLanguage',
        'Python-backed dynamic DSL (${var}=expr, print, if/elif/else/while/end, # comments) / CPython WASI',
        'https://github.com/hrik2001/RikLanguage',
        [
            (
                '# arithmetic and dynamic reassignment\n'
                '${a} = 12\n'
                '${b} = ${a} * 3 + 6\n'
                'print ${b}\n'
                '${a} = "dynamic"\n'
                'print ${a}\n',
                '42\ndynamic\n',
            ),
            (
                '${x} = 7\n'
                'if ${x} == 1:\n'
                '    print "one"\n'
                'end\n'
                'elif ${x} > 5 and ${x} < 10:\n'
                '    print "mid"\n'
                'end\n'
                'else:\n'
                '    print "other"\n'
                'end\n',
                'mid\n',
            ),
            (
                '${i} = 1\n'
                '${acc} = 0\n'
                'while ${i} <= 5:\n'
                '    ${acc} = ${acc} + ${i}\n'
                '    ${i} = ${i} + 1\n'
                'end\n'
                'print ${acc}\n',
                '15\n',
            ),
        ],
        [
            'print ${missing_var}\n',
            'if 1 == 1:\nprint "unclosed"\n',
        ],
    ),
    'djinn81051': (
        'djinn',
        'Statically-typed C-like systems language (union, switch, struct, throws/try/?:, task/await, mut, for-range, Console.printf) / CPython WASI',
        'https://github.com/IDjinn/djinn',
        [
            (
                'import std::sys;\n'
                'union Shape { Circle(f64), Rect(f64, f64) }\n'
                'f64 area(Shape shape) {\n'
                '    return switch shape {\n'
                '        Circle r -> 3.0 * r * r,\n'
                '        Rect w h -> w * h\n'
                '    };\n'
                '}\n'
                'struct NegativeSize;\n'
                'f64 square_area(f64 side) throws(NegativeSize) {\n'
                '    if (side < 0.0) { throw NegativeSize(); }\n'
                '    return area(Shape::Rect(side, side));\n'
                '}\n'
                'task<i32> delayed_answer() { await Task.delay(10); return 42; }\n'
                'task<i32> main() {\n'
                '    f64 total = try square_area(3.0) ?: 0.0;\n'
                '    f64 bad = try square_area(-1.0) ?: 5.0;\n'
                '    mut i32 sum = 0;\n'
                '    for (i32 i in 0..10) { sum += i; }\n'
                '    i32 answer = await delayed_answer();\n'
                '    Console.printf($"area={total} bad={bad} sum={sum} answer={answer}\\n");\n'
                '    return 0;\n'
                '}\n',
                'area=9 bad=5 sum=45 answer=42\n',
            ),
            (
                'import std::sys;\n'
                'i32 gcd(i32 a, i32 b) {\n'
                '    if (b == 0) { return a; }\n'
                '    return gcd(b, a % b);\n'
                '}\n'
                'i32 main() {\n'
                '    Console.printf("gcd=%d", gcd(84, 30));\n'
                '    return 0;\n'
                '}\n',
                'gcd=6',
            ),
            (
                'import std::sys;\n'
                'i32 main() {\n'
                '    mut i32 k = 1;\n'
                '    mut i32 p = 1;\n'
                '    while (k <= 5) { p *= k; k += 1; }\n'
                '    Console.printf("%s:%d\\n", "fact5", p);\n'
                '    return 0;\n'
                '}\n',
                'fact5:120\n',
            ),
        ],
        [
            'import std::sys;\ni32 main() {\n    i32 x = 1;\n    x = 2;\n    return 0;\n}\n',
            'import std::sys;\nstruct E;\ni32 main() {\n    throw E();\n    return 0;\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81051a.py', k], tests, ref)
