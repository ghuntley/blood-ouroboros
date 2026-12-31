"""Module contract for exp810 lane 20: Chap, weir, KernRift."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    assert text.count(D) == 1, 'wrapped source must contain __INSERT_TABLE__ exactly once'
    assert text.isascii(), 'wrapped source must be pure ASCII'
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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


def emit_chap(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Chap wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    text = '"' + _esc_dq(left) + D + _esc_dq(right) + '"\n'
    return _make_source(raw, text, 'chap81020')


def emit_weir(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = (
        'fn main() with Stdout {\n'
        '    Stdout.write("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, text, 'weir81020')


def emit_kernrift(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = (
        'import "std/io.kr"\n'
        'fn main() {\n'
        '    print_str("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
        '    exit(0)\n'
        '}\n'
    )
    return _make_source(raw, text, 'kernrift81020')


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
    'chap81020': emit_chap,
    'weir81020': emit_weir,
    'kernrift81020': emit_kernrift,
}

# --- Positive Controls ---

_CHAP_SUM = (
    "0 -> $i\n"
    "0 -> $sum\n"
    "@loop\n"
    "    $i -> increase\n"
    "    $sum, $i -> add -> $sum\n"
    "@loop, $i, 10 -> jump if not equal\n"
    "$sum\n"
)

_CHAP_LIST = (
    "[10 20 30] -> $arr; $arr, 40 -> insert; $arr -> pop -> $last; $arr, 2 -> get -> $second\n"
    "($last, $second -> minus), \"-\", ([1 2] -> type_of) -> cat\n"
)

_CHAP_TREE = (
    "// Chap triangle\n"
    "0 -> $c\n"
    "@l\n"
    "    $c -> increase\n"
    "    (\".\", (4, $c -> minus) -> repeat), (\"*\", ($c, 2 -> multiply) -> repeat) -> cat\n"
    "@l, $c, 3 -> jump_if_not_equal\n"
)

_WEIR_EFFECTS = (
    "effect Log {\n"
    "    fn log(m: Str);\n"
    "}\n"
    "enum ConfigError: copy {\n"
    "    Missing,\n"
    "}\n"
    "fn port(setting: Option<Int>) -> Int with Log, Throw<ConfigError> {\n"
    "    let Some(p) = setting else {\n"
    "        log(\"no port\");\n"
    "        throw(Missing)\n"
    "    };\n"
    "    p\n"
    "}\n"
    "handler Trace for Log {\n"
    "    fn log(m: Str) {\n"
    "        event(m)\n"
    "    }\n"
    "}\n"
    "handler Default(port: Int) for Throw<ConfigError> -> Int {\n"
    "    fn throw(_e: ConfigError) {\n"
    "        self.port\n"
    "    }\n"
    "}\n"
    "fn resolve() -> Int {\n"
    "    with Trace;\n"
    "    with Default(8080);\n"
    "    port(None)\n"
    "}\n"
    "fn main() with Stdout {\n"
    "    let p = resolve();\n"
    "    Stdout.write(int_to_str(p) + \"\\n\")\n"
    "}\n"
)

_WEIR_REC = (
    "fn fact(n: Int) -> Int {\n"
    "    if n <= 1 { 1 } else { n * fact(n - 1) }\n"
    "}\n"
    "fn main() with Stdout {\n"
    "    let f = fact(6);\n"
    "    let w = 10 +% 5;\n"
    "    Stdout.write(int_to_str(f + w) + \"\\n\")\n"
    "}\n"
)

_WEIR_STRUCT = (
    "effect Emit {\n"
    "    fn emit_msg(s: Str);\n"
    "}\n"
    "struct Pair {\n"
    "    a: Int,\n"
    "    b: Int,\n"
    "}\n"
    "handler Collect for Emit {\n"
    "    fn emit_msg(s: Str) {\n"
    "        event(s)\n"
    "    }\n"
    "}\n"
    "fn sum_res(r: Result<Int, Int>) -> Int with Emit {\n"
    "    emit_msg(\"ok\");\n"
    "    match r {\n"
    "        Ok(v) => v + 1,\n"
    "        Err(e) => e,\n"
    "    }\n"
    "}\n"
    "fn main() with Stdout {\n"
    "    let p = Pair { a: 19, b: 23 };\n"
    "    let x = with Collect { sum_res(Ok(p.a + p.b)) };\n"
    "    Stdout.write(int_to_str(x) + \"\\n\")\n"
    "}\n"
)

_KR_POINT = (
    "import \"std/string.kr\"\n"
    "import \"std/io.kr\"\n"
    "struct Point {\n"
    "    u64 x\n"
    "    u64 y\n"
    "}\n"
    "fn Point.sum(Point self) -> u64 {\n"
    "    return self.x + self.y\n"
    "}\n"
    "fn fib(u64 n) -> u64 {\n"
    "    if n <= 1 { return n }\n"
    "    return fib(n - 1) + fib(n - 2)\n"
    "}\n"
    "fn main() {\n"
    "    Point p\n"
    "    p.x = fib(10)\n"
    "    p.y = 42\n"
    "    u64 s = int_to_str(p.sum())\n"
    "    print_str(\"sum = \")\n"
    "    println_str(s)\n"
    "    exit(0)\n"
    "}\n"
)

_KR_FLOAT = (
    "import \"std/math_float.kr\"\n"
    "fn divmod(u64 a, u64 b) -> u64 {\n"
    "    return (a / b, a % b)\n"
    "}\n"
    "fn main() {\n"
    "    f64 x = int_to_f64(2)\n"
    "    println_str(fmt_f64(sqrt(x), 6))\n"
    "    (u64 q, u64 r) = divmod(17, 5)\n"
    "    println(q)\n"
    "    println(r)\n"
    "    exit(0)\n"
    "}\n"
)

_KR_BITS = (
    "fn main() {\n"
    "    u64 v = 0\n"
    "    u64 i = 1\n"
    "    while i <= 5 {\n"
    "        v = v + i\n"
    "        i += 1\n"
    "    }\n"
    "    u64 packed = bit_insert(0xFF00, 0, 8, v)\n"
    "    u64 lo = bit_range(packed, 0, 8)\n"
    "    u64 neg = 0 - 3\n"
    "    if signed_lt(neg, 0) {\n"
    "        println(lo + 100)\n"
    "    }\n"
    "    exit(0)\n"
    "}\n"
)

SPECS = {
    'chap81020': (
        'Chap',
        'Left-to-right dataflow language with -> pipelines, @tags and builtin functions / CPython WASI',
        'https://github.com/ali77gh/Chap',
        [
            (_CHAP_SUM, '55\n'),
            (_CHAP_LIST, '20-list\n'),
            (_CHAP_TREE, '...**\n..****\n.******\n'),
            (emit_chap('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '"1", "2" -> add\n',
            '@missing -> jump\n',
            '10, 0 -> divide\n',
            '"unclosed\n',
        ],
    ),
    'weir81020': (
        'weir',
        'Capability-bounded systems language with lexical effect handlers and linear types / CPython WASI',
        'https://github.com/weir-lang/weir',
        [
            (_WEIR_EFFECTS, '8080\n'),
            (_WEIR_REC, '735\n'),
            (_WEIR_STRUCT, '43\n'),
            (emit_weir('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn main() { Stdout.write("denied") }\n',
            'effect E { fn ping(); }\nfn main() { ping() }\n',
            'fn main() with Stdout, Panic { Panic.panic("boom") }\n',
            'fn main() with Stdout { Stdout.write("unclosed }\n',
        ],
    ),
    'kernrift81020': (
        'KernRift',
        'Kernel-first systems language with structs, methods, multi-return and bitfield builtins / CPython WASI',
        'https://github.com/Heniokhos-Systems/KernRift',
        [
            (_KR_POINT, 'sum = 97\n'),
            (_KR_FLOAT, '1.414213\n3\n2\n'),
            (_KR_BITS, '115\n'),
            (emit_kernrift('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn helper() { println(1) }\n',
            'fn main() { println(10 / 0) }\n',
            'fn main() { unknown_fn(1) }\n',
            'fn main() { exit(1) }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81020a.py', k], tests, ref)
