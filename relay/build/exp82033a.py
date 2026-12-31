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


def _escape_c_str(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
        .replace('\0', '\\0')
    )


def emit_jawaskrip(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jawaskrip wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    text = ''.join(f'serat "{_escape_c_str(ln)}"\n' for ln in lines)
    return _make_source(raw, text, 'jawaskrip82033')


def emit_rosella(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rosella wrapper requires trailing LF')
    text = f'print("{_escape_c_str(raw[:-1])}");\n'
    return _make_source(raw, text, 'rosella82033')


def emit_navi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    text = f'(say "{_escape_c_str(raw)}")\n'
    return _make_source(raw, text, 'navi82033')


def emit_uzpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    text = (
        'butun asosiy() {\n'
        f'    yozish << "{_escape_c_str(raw)}";\n'
        '    qaytarish 0;\n'
        '}\n'
    )
    return _make_source(raw, text, 'uzpp82033')


def emit_ritchie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ritchie wrapper requires trailing LF')
    text = f'print("{_escape_c_str(raw[:-1])}")\n'
    return _make_source(raw, text, 'ritchie82033')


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
    'jawaskrip82033': emit_jawaskrip,
    'rosella82033': emit_rosella,
    'navi82033': emit_navi,
    'uzpp82033': emit_uzpp,
    'ritchie82033': emit_ritchie,
}


# ----------------------------------------------------------------------------
# Controls
# ----------------------------------------------------------------------------

_JW_ARITH = (
    "@a = 6\n"
    "@b = 7\n"
    "@prod = @a * @b\n"
    "menawi @prod langkung 40 mila\n"
    "    serat @prod - 5\n"
    "sampun\n"
)

_JW_LOOP = (
    "@acc = 1\n"
    "@k = 1\n"
    "kangge 0 ngantos 5\n"
    "    @acc = @acc * @k\n"
    "    @k = @k + 1\n"
    "sampun\n"
    "serat @acc\n"
)

_JW_COND = (
    '@nama = "Jawa"\n'
    "menawi 3 kirang 5 mila\n"
    '    serat @nama + "Skrip"\n'
    "bibarmenawi\n"
)

_RS_FN = (
    "fn int add(int a, int b) {\n"
    "    return a + b;\n"
    "}\n"
    "let int total = 0;\n"
    "for int i in range(1, 6) {\n"
    "    total = add(total, i);\n"
    "}\n"
    'print("sum=", total);\n'
)

_RS_REC = (
    "fn int fib(int n) {\n"
    "    if n <= 1 {\n"
    "        return n;\n"
    "    }\n"
    "    return fib(n - 1) + fib(n - 2);\n"
    "}\n"
    "print(fib(9));\n"
)

_RS_WHILE = (
    "let int x = 1;\n"
    "let int n = 4;\n"
    "while n > 0 {\n"
    "    x = x * 3;\n"
    "    n = n - 1;\n"
    "}\n"
    'let str msg = concat("pow=", x);\n'
    "print(msg);\n"
)

_NV_FACT = (
    "~ recursive factorial in Navi\n"
    "(set (fact n)\n"
    "  (if (= n 0) then 1 otherwise (* n (fact (- n 1)))))\n"
    "(sayline (fact 6))\n"
)

_NV_LIST = (
    "(set xs to (list 10 20 30))\n"
    "(say (head xs) \":\" (len (tail xs)))\n"
)

_NV_COND = (
    "(set x to (+ 14 23))\n"
    "(if (> x 30) then\n"
    "  (do (say \"ok=\") (sayline x)) otherwise\n"
    "  (sayline \"fail\"))\n"
)

_UZ_CLOSURE = (
    'ulash "uzpp_runtime.hpp"\n'
    "butun asosiy() {\n"
    "    butun asos = 10;\n"
    "    o'zgaruvchan qoshuvchi = [asos](butun x) -> butun {\n"
    "        qaytarish x + asos;\n"
    "    };\n"
    "    yozish << qoshuvchi(5) << qator_oxiri;\n"
    "    qaytarish 0;\n"
    "}\n"
)

_UZ_MOSLASH = (
    "butun asosiy() {\n"
    "    butun x = 2;\n"
    "    moslash (x) {\n"
    '        holat 0:    yozish << "nol" << qator_oxiri;\n'
    '        holat 1, 2: yozish << "bir_yoki_ikki" << qator_oxiri;\n'
    '        boshqa:     yozish << "boshqa" << qator_oxiri;\n'
    "    }\n"
    "    qaytarish 0;\n"
    "}\n"
)

_UZ_NATIJA = (
    "uzpp::Natija<haqiqiy> xavfsiz_bo'lish(haqiqiy a, haqiqiy b) {\n"
    "    agar (b == 0.0)\n"
    '        qaytarish uzpp::Natija<haqiqiy>::xato("nolga");\n'
    "    qaytarish uzpp::Natija<haqiqiy>::muvaffaqiyat(a / b);\n"
    "}\n"
    "butun asosiy() {\n"
    "    o'zgaruvchan r = xavfsiz_bo'lish(10.0, 0.0);\n"
    "    agar (!r.yaroqliMi())\n"
    '        yozish << "Xato:" << r.xatoMazmun() << qator_oxiri;\n'
    "    qaytarish 0;\n"
    "}\n"
)

_RC_ENTITY = (
    "$User {\n"
    "    unique String name\n"
    "}\n"
    "$User.name() -> String {\n"
    "    return self.name\n"
    "}\n"
    "@Greeter { }\n"
    "@Greeter.sayHello(String toWhom) -> String {\n"
    "    $User u = $User[name: toWhom]\n"
    "        else create $User{} then {\n"
    '            return f"Hello new {u.name()}"\n'
    "        }\n"
    '    return f"Hello reg {u.name()}"\n'
    "}\n"
    'print(@Greeter.sayHello("Ada"))\n'
    'print(@Greeter.sayHello("Ada"))\n'
)

_RC_CALC = (
    "@Math { }\n"
    "@Math.sumSq(Int n) -> Int {\n"
    "    Int acc = 0\n"
    "    Int i = 1\n"
    "    while i <= n {\n"
    "        acc = acc + i * i\n"
    "        i = i + 1\n"
    "    }\n"
    "    return acc\n"
    "}\n"
    'print(f"sq={@Math.sumSq(5)}")\n'
)

_RC_BRANCH = (
    "Int x = 42\n"
    "if x > 40 && x != 0 {\n"
    '    print(f"ok:{x - 5}")\n'
    "} else {\n"
    '    print("bad")\n'
    "}\n"
)


SPECS = {
    'jawaskrip82033': (
        'jawaskrip',
        'Javanese-keyword imperative esolang with @vars, menawi conditionals, kangge loops, and serat stdout / CPython WASI',
        'https://github.com/khumam/jawaskrip',
        [
            (_JW_ARITH, '37\n'),
            (_JW_LOOP, '120\n'),
            (_JW_COND, 'JawaSkrip\n'),
            (emit_jawaskrip('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '@x = 1 / 0\n',
            'menawi 1 == 1 mila\nserat 1\n',
            'serat @missing_var\n',
            'unknowncmd 123\n',
        ],
    ),
    'rosella82033': (
        'rosella',
        'Cross-platform C-style shell scripting language with typed fn, range loops, concat, and print / CPython WASI',
        'https://github.com/eande171/rosella',
        [
            (_RS_FN, 'sum=15\n'),
            (_RS_REC, '34\n'),
            (_RS_WHILE, 'pow=81\n'),
            (emit_rosella('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print(1 / 0);\n',
            'let int x = 5\n',
            'print(undefined_var);\n',
            'fn int f() { return 1;\n',
        ],
    ),
    'navi82033': (
        'Navi',
        'Readable Lisp-inspired S-expression language with set bindings, if..then..otherwise, do, and say/sayline / CPython WASI',
        'https://github.com/ImNotJahan/Navi',
        [
            (_NV_FACT, '720\n'),
            (_NV_LIST, '10:2'),
            (_NV_COND, 'ok=37\n'),
            (emit_navi('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            '(say (/ 1 0))\n',
            '(if (= 1 1) 2)\n',
            '(sayline missing_sym)\n',
            '(say "unclosed\n',
        ],
    ),
    'uzpp82033': (
        'uzpp',
        'Uzbek-keyword ASCII programming language targeting C++23 semantics with closures, moslash, Natija, and yozish / CPython WASI',
        'https://github.com/timetolivechk-spec/uzpp',
        [
            (_UZ_CLOSURE, '15\n'),
            (_UZ_MOSLASH, 'bir_yoki_ikki\n'),
            (_UZ_NATIJA, 'Xato:nolga\n'),
            (emit_uzpp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            'butun boshqa_fn() { qaytarish 0; }\n',
            'butun asosiy() { yozish << (1 / 0); qaytarish 0; }\n',
            'butun asosiy() { yozish << "ok"\n qaytarish 0; }\n',
            'butun asosiy() { qaytarish 1; }\n',
        ],
    ),
    'ritchie82033': (
        'ritchie',
        'Distributed application language with $Entity lookup/create, @Service endpoints, f-strings, and print / CPython WASI',
        'https://github.com/codemartial/ritchie',
        [
            (_RC_ENTITY, 'Hello new Ada\nHello reg Ada\n'),
            (_RC_CALC, 'sq=55\n'),
            (_RC_BRANCH, 'ok:37\n'),
            (emit_ritchie('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print(1 / 0)\n',
            '@Missing.call()\n',
            'print(f"unclosed {1 + 2")\n',
            '$Ghost { String x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82033a.py', k], tests, ref)
