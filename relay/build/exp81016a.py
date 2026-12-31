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


def _esc_dq(s, escape_dollar=False):
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )
    if escape_dollar:
        s = s.replace('$', '\\$')
    if any(ord(c) < 32 or ord(c) >= 127 for c in s):
        s = ''.join(f'\\x{ord(c):02x}' if ord(c) < 32 or ord(c) >= 127 else c for c in s)
    return s


def _split_line_raw(raw, name):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError(f'{name} wrapper requires trailing LF')
    return raw[:-1].split(D)


def emit_geblang(raw):
    left, right = _split_line_raw(raw, 'geblang')
    body = f'import io;\nio.println("{_esc_dq(left, True)}{D}{_esc_dq(right, True)}");\n'
    return _make_source(raw, body, 'geblang81016')


def emit_dard(raw):
    left, right = _split_line_raw(raw, 'dard')
    body = f'programme\n  ecrire("{_esc_dq(left)}{D}{_esc_dq(right)}");\nfin\n'
    return _make_source(raw, body, 'dard81016')


def emit_filang(raw):
    left, right = _split_line_raw(raw, 'filang')
    body = f'print "{_esc_dq(left)}{D}{_esc_dq(right)}";\n'
    return _make_source(raw, body, 'filang81016')


def emit_ares(raw):
    left, right = _split_line_raw(raw, 'Ares')
    body = f'fn main() {{\n  print("{_esc_dq(left)}{D}{_esc_dq(right)}");\n}}\n'
    return _make_source(raw, body, 'ares81016')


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
    'geblang81016': emit_geblang,
    'dard81016': emit_dard,
    'filang81016': emit_filang,
    'ares81016': emit_ares,
}


# ---- Control Programs ----

_GEB_FIB = (
    "# Geblang memoized Fibonacci + // integer division + interpolation\n"
    "import io;\n\n"
    "@memoize\n"
    "func fibMemo(int n): int {\n"
    "    if (n < 2) { return n; }\n"
    "    return fibMemo(n - 1) + fibMemo(n - 2);\n"
    "}\n\n"
    "func divmod(int a, int b): list<int> {\n"
    "    return a // b, a % b;\n"
    "}\n\n"
    "let q, r = divmod(17, 5);\n"
    "io.println(\"fib=${fibMemo(10)}, q=${q}, r=${r}\");\n"
    "io.println('raw\\\\slash');\n"
)

_GEB_ENUM = (
    "import io;\n\n"
    "enum Shape {\n"
    "    Rect(int, int),\n"
    "    Tri(int, int),\n"
    "}\n\n"
    "func area(Shape s): int {\n"
    "    return match (s) {\n"
    "        case Shape.Rect(int w, int h) => w * h;\n"
    "        case Shape.Tri(int b, int h) => (b * h) // 2;\n"
    "    };\n"
    "}\n\n"
    "list<Shape> shapes = [Shape.Rect(3, 4), Shape.Tri(6, 5)];\n"
    "for (Shape s in shapes) {\n"
    "    io.println(area(s));\n"
    "}\n"
)

_GEB_CLASS = (
    "import io;\n\n"
    "class Greeter {\n"
    "    string name;\n"
    "    func Greeter(string name) {\n"
    "        this.name = name;\n"
    "    }\n"
    "    func greet(): string {\n"
    "        return \"Hello, \" + this.name;\n"
    "    }\n"
    "}\n\n"
    "Greeter g = Greeter(\"Ada\");\n"
    "io.println(g.greet());\n"
    "list<int> nums = [1, 2, 3, 4, 5];\n"
    "int sum = nums.filter(func(int x): bool { return x % 2 == 0; })\n"
    "    .map(func(int x): int { return x * 4; })\n"
    "    .reduce(func(int a, int b): int { return a + b; }, 0);\n"
    "io.println(sum);\n"
)

_DARD_FUNC = (
    "# Dard functions, si/sinon, and power ^\n"
    "programme\n"
    "  fonction ajouter(a, b)\n"
    "  {\n"
    "    entier resultat;\n"
    "    resultat = a + b;\n"
    "    retour resultat;\n"
    "  }\n"
    "  fin_fonction\n"
    "  entier x;\n"
    "  x = ajouter(2 ^ 5, 3);\n"
    "  si (x > 30)\n"
    "  {\n"
    "    ecrire(x);\n"
    "  }\n"
    "  sinon\n"
    "  {\n"
    "    ecrire(0);\n"
    "  }\n"
    "  finsi\n"
    "fin\n"
)

_DARD_ARR = (
    "programme\n"
    "  tableau arr[5];\n"
    "  entier i;\n"
    "  entier sum;\n"
    "  sum = 0;\n"
    "  pour (i = 0; i < 5; i = i + 1)\n"
    "  {\n"
    "    arr[i] = i * 2;\n"
    "    sum = sum + arr[i];\n"
    "  }\n"
    "  finpour\n"
    "  ecrire(sum);\n"
    "fin\n"
)

_DARD_WHILE = (
    "programme\n"
    "  entier x;\n"
    "  booleen ok;\n"
    "  x = 3;\n"
    "  ok = (x > 0) et non faux;\n"
    "  ecrire(ok);\n"
    "  tant (x > 0)\n"
    "  faire\n"
    "  {\n"
    "    ecrire(x);\n"
    "    x = x - 1;\n"
    "  }\n"
    "  fintant\n"
    "fin\n"
)

_FI_MATH = (
    "# filang arithmetic, **, and typeof\n"
    ": base = 2;\n"
    ": exp = 10;\n"
    "print \"2 ** 10 = \" + (base ** exp);\n"
    "print typeof base;\n"
    "print typeof (base / 4);\n"
)

_FI_BITWISE = (
    ": mask = 255;\n"
    "print (mask & 15);\n"
    "print (1 << 4);\n"
    "print (5 ^ 3);\n"
    "print (~0);\n"
)

_FI_SCOPE = (
    ": x = 7;\n"
    "{\n"
    "    : x = 20;\n"
    "    ? (x > 10) {\n"
    "        print x;\n"
    "    } : {\n"
    "        print 0;\n"
    "    }\n"
    "    print (x > 10 ? 100 : 200);\n"
    "}\n"
    "print x;\n"
)

_ARES_FIB = (
    "// Ares recursive Fibonacci with implicit return & loop\n"
    "fn fib(term: Int) -> Int {\n"
    "    if term == 0 { 0 }\n"
    "    else if term == 1 { 1 }\n"
    "    else { fib(term - 1) + fib(term - 2) }\n"
    "}\n"
    "fn main() {\n"
    "    let count = 0;\n"
    "    loop {\n"
    "        if count == 7 {\n"
    "            return;\n"
    "        }\n"
    "        print(fib(count));\n"
    "        count = count + 1;\n"
    "    }\n"
    "}\n"
)

_ARES_TYPES = (
    "fn main() {\n"
    "    let f: Float = 2.5;\n"
    "    let g: Float = f * 3.0;\n"
    "    let ok: Boolean = (g > 7.0) && !false;\n"
    "    let score: Int = if ok { 100 } else { 0 };\n"
    "    print(g);\n"
    "    print(ok);\n"
    "    print(score);\n"
    "}\n"
)

_ARES_BLOCK = (
    "fn label(tag: String, val: Int) -> String {\n"
    "    if val > 40 { tag } else { \"low\" }\n"
    "}\n"
    "fn main() {\n"
    "    let n = 0;\n"
    "    loop {\n"
    "        n = n + 14;\n"
    "        if n >= 42 { break; }\n"
    "    }\n"
    "    print(label(\"Ares\", n));\n"
    "    print(n);\n"
    "}\n"
)


SPECS = {
    'geblang81016': (
        'geblang',
        'Statically typed Go-hosted scripting language with generics, enums/match, and // int-div / CPython WASI',
        'https://github.com/dwgebler/geblang',
        [
            (_GEB_FIB, 'fib=55, q=3, r=2\nraw\\\\slash\n'),
            (_GEB_ENUM, '12\n15\n'),
            (_GEB_CLASS, 'Hello, Ada\n24\n'),
            (
                emit_geblang('a"b$c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b$c\\d\nZ\n',
            ),
        ],
        [
            'io.println("no import");\n',
            'import io;\nint x = "not an int";\nio.println(x);\n',
            'import io;\nio.println(10 // 0);\n',
            'import io;\nio.println("missing semicolon")\n',
        ],
    ),
    'dard81016': (
        'dard',
        'French educational imperative language (programme..fin, si/tant/pour, tableau, ^) / CPython WASI',
        'https://github.com/haikelfazzani/dard',
        [
            (_DARD_FUNC, '35\n'),
            (_DARD_ARR, '20\n'),
            (_DARD_WHILE, 'vrai\n3\n2\n1\n'),
            (
                emit_dard('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'ecrire(1);\n',
            'programme\n  x = 5;\nfin\n',
            'programme\n  tableau a[2];\n  ecrire(a[5]);\nfin\n',
            'programme\n  ecrire(10 / 0);\nfin\n',
        ],
    ),
    'filang81016': (
        'filang',
        'Pratt-parsed bytecode VM with 64-bit ints, floats, bitwise ops, typeof, and ? (){}:{} / CPython WASI',
        'https://github.com/MicheleFiladelfia/filang',
        [
            (_FI_MATH, "2 ** 10 = 1024\n<builtin 'integer'>\n<builtin 'float'>\n"),
            (_FI_BITWISE, '15\n16\n6\n-1\n'),
            (_FI_SCOPE, '20\n100\n7\n'),
            (
                emit_filang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print unknown_var;\n',
            'print ("abc" & 1);\n',
            'print (10 / 0);\n',
            ': x = 1\n',
        ],
    ),
    'ares81016': (
        'Ares',
        'Rust/TypeScript-inspired statically typed language with fn main, implicit returns, and loop / CPython WASI',
        'https://github.com/VimHax/Ares',
        [
            (_ARES_FIB, '0\n1\n1\n2\n3\n5\n8\n'),
            (_ARES_TYPES, '7.5\ntrue\n100\n'),
            (_ARES_BLOCK, 'Ares\n42\n'),
            (
                emit_ares('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn helper() -> Int { 1 }\n',
            'fn main() { let x: Int = "bad"; print(x); }\n',
            'fn main() { print(1 + "two"); }\n',
            'fn main() { print(10 / 0); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81016a.py', k], tests, ref)
