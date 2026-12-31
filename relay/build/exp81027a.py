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
        elif o < 32 or o >= 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_fidan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fidan wrapper requires trailing LF')
    body = raw[:-1]
    parts = body.split('"')
    expr = ' + "\\"" + '.join(f'r"{p}"' for p in parts)
    return _make_source(raw, f'print({expr})\n', 'fidan81027')


def emit_margarine(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Margarine wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'margarine81027')


def emit_beemo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Beemo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main:\n\tprint "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'beemo81027')


def emit_jesse(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Jesse wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say my name "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'jesse81027')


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
    'fidan81027': emit_fidan,
    'margarine81027': emit_margarine,
    'beemo81027': emit_beemo,
    'jesse81027': emit_jesse,
}

# --- Fidan controls ---
_FIDAN_HOIST_CHECK = (
    '#/ nested #/ comment /# test /#\n'
    'var f = fib(7)\n'
    'var total = 0\n'
    'for i in 1..6 { total += i }\n'
    'var msg = check f {\n'
    '    13 => "ok"\n'
    '    _ => "bad"\n'
    '}\n'
    'print("{msg}:{f}:{total}")\n'
    'action fib with (certain n oftype integer) returns integer {\n'
    '    if n <= 1 { return n }\n'
    '    return fib(n - 1) + fib(n - 2)\n'
    '}\n'
)

_FIDAN_OBJ_TRY = (
    'object Animal {\n'
    '    var sound oftype string\n'
    '    new with (certain sound oftype string) { this.sound = sound }\n'
    '    action speak returns string { return "I say: {this.sound}" }\n'
    '}\n'
    'object Dog extends Animal {\n'
    '    var name oftype string\n'
    '    new with (certain name oftype string) {\n'
    '        this.name = name\n'
    '        parent(sound set "Woof")\n'
    '    }\n'
    '}\n'
    'action shout extends Dog { return "{this.name.upper()}!" }\n'
    'var rex = Dog("Rex")\n'
    'var fallback = nothing ?? "safe"\n'
    'attempt {\n'
    '    throw("oops")\n'
    '} catch err {\n'
    '    print("{rex.speak()}|{rex.shout()}|{err}|{fallback}")\n'
    '}\n'
)

_FIDAN_COMP_SLICE = (
    'var nums = [x * x for x in 1..6 if x % 2 == 1]\n'
    'var text = "somestring"\n'
    'assert_eq(text[1:7:2], "oet")\n'
    'var lbl = "hi" if nums[2] greaterthan 20 else "lo"\n'
    'print("{nums}:{text[::-1]}:{lbl}")\n'
)

# --- Margarine controls ---
_MARG_STRUCT_LOOP = (
    'struct Acc { sum: int, count: int }\n'
    'fn main() {\n'
    '    let mut acc = Acc { sum: 0, count: 0 };\n'
    '    for i in 1..6 {\n'
    '        acc.sum += i * i;\n'
    '        acc.count += 1;\n'
    '    }\n'
    '    println(acc.sum);\n'
    '    println(acc.count);\n'
    '}\n'
)

_MARG_REC = (
    'pub extern "C" fn fact(n: int): int {\n'
    '    if n <= 1 {\n'
    '        return 1;\n'
    '    } else {\n'
    '        return n * fact(n - 1);\n'
    '    }\n'
    '}\n'
    'fn main() {\n'
    '    println(fact(6));\n'
    '}\n'
)

_MARG_ENUM_MATCH = (
    'enum Op { Add(int), Mul(int) }\n'
    'fn apply(op: Op, base: int): int {\n'
    '    match op {\n'
    '        Op::Add(x) => base + x,\n'
    '        Op::Mul(x) => base * x,\n'
    '        _ => 0\n'
    '    }\n'
    '}\n'
    'fn main() {\n'
    '    let a = apply(Op::Add(7), 10);\n'
    '    let b = apply(Op::Mul(3), a);\n'
    '    println(b);\n'
    '}\n'
)

# --- Beemo controls ---
_BEEMO_BSEARCH = (
    'binary_search(array, num):\n'
    '\t0 -> lo\n'
    '\t8 -> hi\n'
    '\twhile lo <= hi:\n'
    '\t\tlo + (hi - lo) / 2 -> mid\n'
    '\t\tif array[mid] == num:\n'
    '\t\t\treturn mid\n'
    '\t\tif array[mid] > num:\n'
    '\t\t\tmid - 1 -> hi\n'
    '\t\tif array[mid] < num:\n'
    '\t\t\tmid + 1 -> lo\n'
    '\treturn -1\n'
    '\n'
    'main:\n'
    '\t{1, 2, 3, 4, 5, 6, 7, 8, 9} -> array\n'
    '\tprint binary_search(array, 8)\n'
)

_BEEMO_GCD = (
    'gcd(a, b):\n'
    '\tif b == 0:\n'
    '\t\treturn a\n'
    '\treturn gcd(b, a % b)\n'
    '\n'
    'main:\n'
    '\tprint gcd(84, 30)\n'
)

_BEEMO_LOOP_MUT = (
    'main:\n'
    '\t{2, 4, 6, 8, 10} -> xs\n'
    '\t0 -> i\n'
    '\t0 -> s\n'
    '\twhile i < len(xs):\n'
    '\t\ts + xs[i] -> s\n'
    '\t\ti + 1 -> i\n'
    '\tprint s\n'
)

# --- Jesse controls ---
_JESSE_FACT = (
    'cook fact_meth = 1gm;\n'
    'cook n_meth = 5gm;\n'
    'the one who knocks (n_meth) {\n'
    '    fact_meth = fact_meth * n_meth;\n'
    '    n_meth = n_meth - 1gm;\n'
    '}\n'
    'say my name fact_meth;\n'
)

_JESSE_FIBO = (
    'better call fibo(n) {\n'
    '    jesse if (n == 0gm or n == 1gm) return 1gm;\n'
    '    return fibo(n - 1gm) + fibo(n - 2gm);\n'
    '}\n'
    'say my name fibo(6gm);\n'
)

_JESSE_TERNARY = (
    'cook my_meth = 7gm;\n'
    'cook blank;\n'
    'say my name dea or cartel;\n'
    'say my name blank;\n'
    'say my name (my_meth > 5gm) ? "More" : "Less";\n'
)

SPECS = {
    'fidan81027': (
        'fidan',
        'Fidan AI-native language with actions, objects, check matching, raw strings, and print / CPython WASI',
        'https://github.com/fidan-lang/fidan',
        [
            (_FIDAN_HOIST_CHECK, 'ok:13:15\n'),
            (_FIDAN_OBJ_TRY, 'I say: Woof|REX!|oops|safe\n'),
            (_FIDAN_COMP_SLICE, '[1, 9, 25]:gnirtsemos:hi\n'),
            (
                emit_fidan('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'FIDAN'),
                'a"b\\c\nd\nFIDAN\n',
            ),
        ],
        [
            '#/ unclosed comment\nprint("x")\n',
            'print(10 / 0)\n',
            'action f with (certain x oftype integer) { print(x) }\nf(nothing)\n',
            'assert_eq(2 + 2, 5)\n',
        ],
    ),
    'margarine81027': (
        'margarine',
        'Statically typed Rust-inspired language with fn main, structs, enums, match, and println / CPython WASI',
        'https://github.com/todaymare/margarine',
        [
            (_MARG_STRUCT_LOOP, '55\n5\n'),
            (_MARG_REC, '720\n'),
            (_MARG_ENUM_MATCH, '51\n'),
            (
                emit_margarine('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'MARG'),
                'a"b\\c\nd\nMARG\n',
            ),
        ],
        [
            'fn helper() { println("no main"); }\n',
            'fn main() { let x = 1 }\n',
            'fn main() { println(5 / 0); }\n',
            'fn main() { println(missing_var); }\n',
        ],
    ),
    'beemo81027': (
        'beemo',
        'Indentation-scoped Python-inspired language with -> assignment, arrays, and print / CPython WASI',
        'https://github.com/jlkiri/beemo',
        [
            (_BEEMO_BSEARCH, '7\n'),
            (_BEEMO_GCD, '6\n'),
            (_BEEMO_LOOP_MUT, '30\n'),
            (
                emit_beemo('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'BEEMO'),
                'a"b\\c\nd\nBEEMO\n',
            ),
        ],
        [
            'helper():\n\tprint 1\n',
            'main:\n\t1 -> x\n  print x\n',
            'main:\n\tprint undefined_var\n',
            'main:\n\t{1, 2} -> a\n\tprint a[5]\n',
        ],
    ),
    'jesse81027': (
        'jesse',
        'Breaking Bad themed esolang with gm-suffixed numbers, cook/better call/say my name / CPython WASI',
        'https://github.com/AkshayWarrier/jesse',
        [
            (_JESSE_FACT, '120\n'),
            (_JESSE_FIBO, '13\n'),
            (_JESSE_TERNARY, 'cartel\ni am the danger\nMore\n'),
            (
                emit_jesse('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'JESSE'),
                'a"b\\c\nd\nJESSE\n',
            ),
        ],
        [
            'say my name "missing semicolon"\n',
            'cook x = 5;\n',
            'say my name 10gm / 0gm;\n',
            'say my name nonexistent_var;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81027a.py', k], tests, ref)
