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


def _esc_c(s, esc_brace=False):
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )
    if esc_brace:
        s = s.replace('{', '\\{')
    return s


def emit_qala(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('qala-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c(left, esc_brace=True) + D + _esc_c(right, esc_brace=True)
    text = f'fn main() is io {{\n  println("{body}")\n}}\n'
    return _make_source(raw, text, 'qala82041')


def emit_pace(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_c(left) + D + _esc_c(right)
    text = f'function main\n  output "{body}"\n'
    return _make_source(raw, text, 'pace82041')


def emit_etu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('EasyToUse wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = []
    for line in lines:
        if D in line:
            l, r = line.split(D)
            parts.append('say "' + _esc_c(l) + D + _esc_c(r) + '"\n')
        else:
            parts.append('say "' + _esc_c(line) + '"\n')
    return _make_source(raw, ''.join(parts), 'etu82041')


def emit_misnomer(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('misnomer wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c(left) + D + _esc_c(right)
    text = f'main() returns int {{\n  print("{body}");\n  return 0;\n}}\n'
    return _make_source(raw, text, 'misnomer82041')


def emit_firn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_c(left) + D + _esc_c(right)
    text = f'Cn.Out("{body}");\n'
    return _make_source(raw, text, 'firn82041')


def emit_kaizen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kaizen-project wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_c(left) + D + _esc_c(right)
    text = f'output("{body}");\n'
    return _make_source(raw, text, 'kaizen82041')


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
    'qala82041': emit_qala,
    'pace82041': emit_pace,
    'etu82041': emit_etu,
    'misnomer82041': emit_misnomer,
    'firn82041': emit_firn,
    'kaizen82041': emit_kaizen,
}

# ----------------------------------------------------------------------------
# Positive & Negative Control Suites
# ----------------------------------------------------------------------------

_QALA_FIB = (
    'fn fibonacci(n: i64) -> i64 is pure {\n'
    '    if n <= 1 { return n }\n'
    '    return fibonacci(n - 1) + fibonacci(n - 2)\n'
    '}\n'
    'fn main() is io {\n'
    '    for i in 0..6 {\n'
    '        println("fib({i}) = {fibonacci(i)}")\n'
    '    }\n'
    '}\n'
)

_QALA_PIPE_DEFER = (
    'fn inc(x: i64) -> i64 is pure { return x + 1 }\n'
    'fn dbl(x: i64) -> i64 is pure { return x * 2 }\n'
    'fn emit_tag(s: str) is io { println(s) }\n'
    'fn main() is io {\n'
    '    defer emit_tag("done")\n'
    '    let v = 10 |> inc |> dbl\n'
    '    println("v={v}")\n'
    '}\n'
)

_QALA_FACT = (
    'fn fact(n: i64) -> i64 is pure {\n'
    '    if n <= 1 { return 1 }\n'
    '    return n * fact(n - 1)\n'
    '}\n'
    'fn main() is io {\n'
    '    println("{fact(6)}")\n'
    '}\n'
)

_PACE_ARRAY_INTRO = (
    '\\note Pace arrays and _size/_quantity introspection \\note\n'
    'function main\n'
    '  initialize integer a_2 [[1, 2], [3, 4]]\n'
    '  reassign a_1_2 99\n'
    '  initialize string s "Firn"\n'
    '  output a_1_2\n'
    '  output ":"\n'
    '  output a_quantity\n'
    '  output ":"\n'
    '  output s_size\n'
    '  output "\\n"\n'
)

_PACE_REPEAT_OBTAIN = (
    'function main\n'
    '  alias output say\n'
    '  initialize integer sum 0\n'
    '  repeat\n'
    '    initialize integer i obtain 1 : 1\n'
    '    if i > 5\n'
    '      exit 2\n'
    '    reassign sum (sum + i)\n'
    '    next (i + 1)\n'
    '  say sum\n'
    '  say "\\n"\n'
)

_PACE_REC = (
    'function fib n\n'
    '  if n <= 1\n'
    '    return n\n'
    '  return (invoke fib (n - 1)) + (invoke fib (n - 2))\n'
    'function main\n'
    '  output invoke fib 7\n'
    '  output "\\n"\n'
)

_ETU_LOOP_FUNC = (
    'ignore ETU factorial & loop test\n'
    'func soma(!a: int, !b: int): int {\n'
    '    give a + b\n'
    '}\n'
    '!i: int = 0\n'
    '!acc: int = 0\n'
    'while i < 5 {\n'
    '    acc = soma(acc, i)\n'
    '    i = i + 1\n'
    '}\n'
    'say acc\n'
)

_ETU_LIST_CASE = (
    '@nums = [\n'
    '    10 _\n'
    '    20 _\n'
    '    30\n'
    ']\n'
    'nums[1] = 42\n'
    '!ok: bool = good\n'
    'case nums[1] >= 40 {\n'
    '    say nums[1]\n'
    '} else {\n'
    '    say bad\n'
    '}\n'
    'say ok\n'
)

_ETU_REC = (
    'func fact(!n: int): int {\n'
    '    case n <= 1 {\n'
    '        give 1\n'
    '    } else {\n'
    '        give n * fact(n - 1)\n'
    '    }\n'
    '}\n'
    'say fact(6)\n'
)

_MISNOMER_CAST_LOOP = (
    'foo(a: int) returns int {\n'
    '    a = a + 1;\n'
    '    return a;\n'
    '}\n'
    'main() returns int {\n'
    '    var x: int = to_int("40");\n'
    '    var y: int = foo(x);\n'
    '    var s: string = to_string(y);\n'
    '    print("val=", s);\n'
    '    return 0;\n'
    '}\n'
)

_MISNOMER_IF_WHILE = (
    'main() returns int {\n'
    '    var a: int = 0;\n'
    '    var sum: int = 0;\n'
    '    while (a != 5) {\n'
    '        a = a + 1;\n'
    '        if (a == 3) {\n'
    '            sum = sum + 10;\n'
    '        } else if (a == 5) {\n'
    '            sum = sum + 20;\n'
    '        } else {\n'
    '            sum = sum + a;\n'
    '        }\n'
    '    }\n'
    '    print("sum=", sum);\n'
    '    return 0;\n'
    '}\n'
)

_MISNOMER_REC = (
    'fib(n: int) returns int {\n'
    '    if (n <= 1) {\n'
    '        return n;\n'
    '    }\n'
    '    return fib(n - 1) + fib(n - 2);\n'
    '}\n'
    'main() returns int {\n'
    '    print(fib(8));\n'
    '    return 0;\n'
    '}\n'
)

_FIRN_FACT = (
    '/* Firn recursion & Cn.Out.Nl */\n'
    'int factorial(int n) {\n'
    '    if (n <= 1) {\n'
    '        return 1;\n'
    '    }\n'
    '    return n * factorial(n - 1);\n'
    '}\n'
    'Cn.Out.Nl("5! = " + factorial(5));\n'
)

_FIRN_METHODS = (
    'int n = 4;\n'
    'n.power(2);\n'
    'n.sqr();\n'
    'str word = "Firn";\n'
    'array letters = word.toChars();\n'
    'letters[0] = "f";\n'
    'str res = letters.toStr();\n'
    'Cn.Out.Nl(res + ":" + n + ":" + word.len());\n'
)

_FIRN_LOOP = (
    'const int LIM = 5;\n'
    'int total = 0;\n'
    'for (int i = 0; i < LIM; i++) {\n'
    '    total += i;\n'
    '}\n'
    'Cn.Out.Nl(total);\n'
)

_KAIZEN_FACT = (
    'gear factorial(gear n) ying\n'
    '    if (n <= 1) ying\n'
    '        return 1;\n'
    '    yang\n'
    '    return n * factorial(n - 1);\n'
    'yang\n'
    'chainsaw<gear> numbers = [1, 2, 3, 4];\n'
    'for (gear i = 0; i < length(numbers); i++) ying\n'
    '    output(numbers[i] + "! = " + factorial(numbers[i]));\n'
    'yang\n'
)

_KAIZEN_WHILE = (
    'gear s = 0;\n'
    'gear k = 1;\n'
    'while (k <= 5) ying\n'
    '    s += k * k;\n'
    '    k++;\n'
    'yang\n'
    'output(s);\n'
)

_KAIZEN_DOWHILE = (
    'gear c = 0;\n'
    'do ying\n'
    '    c++;\n'
    'yang while (c < 3);\n'
    'output("done:" + c);\n'
)

SPECS = {
    'qala82041': (
        'qala-lang',
        'Statically typed language with pure/io effect checking, pipelines, and defer / CPython WASI',
        'https://github.com/Abdalla-Eldoumani/qala-lang',
        ['-B', '/tools/exp82041a.py', 'qala82041'],
        [
            (_QALA_FIB, 'fib(0) = 0\nfib(1) = 1\nfib(2) = 1\nfib(3) = 2\nfib(4) = 3\nfib(5) = 5\n'),
            (_QALA_PIPE_DEFER, 'v=22\ndone\n'),
            (_QALA_FACT, '720\n'),
            (emit_qala('a"b\\c{d}\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{d}\nZ\n'),
        ],
        [
            'fn bad_pure() is pure { println("oops") }\nfn main() is io { bad_pure() }\n',
            'fn leaf() is io { println("hi") }\nfn mid() { leaf() }\nfn top() is pure { mid() }\nfn main() is io { top() }\n',
            'fn main() is io { let x = 5\n x = 6 }\n',
            'fn main() is io { let x = 1 / 0\n println("{x}") }\n',
        ],
    ),
    'pace82041': (
        'pace-lang',
        'Indentation-sensitive language v0.5.0 with 1-based arrays, limits, and repeat/obtain / CPython WASI',
        'https://github.com/KingBookPride/pace-lang',
        ['-B', '/tools/exp82041a.py', 'pace82041'],
        [
            (_PACE_ARRAY_INTRO, '99:2:128\n'),
            (_PACE_REPEAT_OBTAIN, '15\n'),
            (_PACE_REC, '13\n'),
            (emit_pace('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'function main\n\toutput "tab"\n',
            'function main\n  initialize integer a\n  output a\n',
            'function main\n  initialize integer a 1 limit 32\n',
            'function main\n  initialize integer a_2 []\n  reassign a_size 1\n',
        ],
    ),
    'etu82041': (
        'EasyToUse',
        'Typed imperative language (ETU) with !var/@list sigils, func/give, case, and say / CPython WASI',
        'https://github.com/LYKatagi/EasyToUse',
        ['-B', '/tools/exp82041a.py', 'etu82041'],
        [
            (_ETU_LOOP_FUNC, '10\n'),
            (_ETU_LIST_CASE, '42\ngood\n'),
            (_ETU_REC, '720\n'),
            (emit_etu('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            '!x: int = "wrong"\nsay x\n',
            'say 1 / 0\n',
            '!x: int = 1\ncase x {\n',
        ],
    ),
    'misnomer82041': (
        'misnomer',
        'Statically typed imperative language with main(), pass-by-value calls, and print/cast / CPython WASI',
        'https://github.com/pawelmuller/misnomer',
        ['-B', '/tools/exp82041a.py', 'misnomer82041', '--max_string_length', '67108864'],
        [
            (_MISNOMER_CAST_LOOP, 'val=41\n'),
            (_MISNOMER_IF_WHILE, 'sum=37\n'),
            (_MISNOMER_REC, '21\n'),
            (emit_misnomer('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'main() returns int { var x: int = "bad"; return 0; }\n',
            'foo() returns int { return 1; }\n',
            'main() returns int { var x: int = 10 / 0; return 0; }\n',
        ],
    ),
    'firn82041': (
        'Firn',
        'Statically typed imperative language with Cn.Out, const, arrays, and block scoping / CPython WASI',
        'https://github.com/bramucode/Firn',
        ['-B', '/tools/exp82041a.py', 'firn82041'],
        [
            (_FIRN_FACT, '5! = 120\n'),
            (_FIRN_METHODS, 'firn:4:4\n'),
            (_FIRN_LOOP, '10\n'),
            (emit_firn('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'const int X = 5;\nX = 6;\n',
            'for (int i = 0; i < 2; i++) { int y = i; }\nCn.Out.Nl(y);\n',
            'int x = "nope";\n',
        ],
    ),
    'kaizen82041': (
        'kaizen-project',
        'Typed imperative language (KaizenLang) with ying/yang blocks, gear/chainsaw, and output / CPython WASI',
        'https://github.com/esteban-jgs/kaizen-project',
        ['-B', '/tools/exp82041a.py', 'kaizen82041'],
        [
            (_KAIZEN_FACT, '1! = 1\n2! = 2\n3! = 6\n4! = 24\n'),
            (_KAIZEN_WHILE, '55\n'),
            (_KAIZEN_DOWHILE, 'done:3\n'),
            (emit_kaizen('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'gear x = "str";\n',
            'gear f(gear n) ying return n; yang\noutput(f(1, 2));\n',
            'gear x = 1;\nif (x == 1) ying output(x);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, args, tests, _) in SPECS.items():
        reg(k, 'python', args, tests, ref)
