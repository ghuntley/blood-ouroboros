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


def emit_achronyme(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Achronyme print() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print("{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'achronyme84022')


def emit_fluxa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fluxa print() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print("{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'fluxa84022')


def emit_staga(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Staga . appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'"{_esc_c_double(left)}{D}{_esc_c_double(right)}" .\n'
    return _make_source(raw, prog, 'staga84022')


def emit_bagetscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BagetScript afficher() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'afficher("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
    return _make_source(raw, prog, 'bagetscript84022')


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
    'achronyme84022': emit_achronyme,
    'fluxa84022': emit_fluxa,
    'staga84022': emit_staga,
    'bagetscript84022': emit_bagetscript,
}

SPECS = {
    'achronyme84022': (
        'achronyme',
        'Dual-execution ZK & general-purpose language (let/mut, fn closures, ranges, Field 0p, methods) / CPython WASI',
        'https://github.com/achronyme/achronyme',
        [
            (
                'let make_counter = fn(init) {\n'
                '    mut n = init\n'
                '    return fn() { n = n + 1; return n }\n'
                '}\n'
                'let c = make_counter(10)\n'
                'mut total = 0\n'
                'for i in 0..4 {\n'
                '    total = total + c()\n'
                '}\n'
                'print(total)\n',
                '50\n',
            ),
            (
                'let fib = fn fib(n) {\n'
                '    if n < 2 { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'let xs = [1, 2, 3, 4, 5, 6]\n'
                'let evens = xs.filter(fn(x) { x % 2 == 0 }).map(fn(x) { x * 3 })\n'
                'print("fib=" + "ok", fib(7), join(evens, "-"))\n',
                'fib=ok 13 6-12-18\n',
            ),
            (
                'let a = 0p42\n'
                'let b = 0px10\n'
                'let c = 0pb1010\n'
                'let inv = 0p1 / a\n'
                'assert((a * inv) == Field::ONE)\n'
                'let m = {name: "Alice"}\n'
                'm.set("tag", "hello".to_upper())\n'
                'assert(m.contains_key("tag"))\n'
                'print(typeof(a), b + c, (-42).abs(), 2.pow(6), m.get("tag"))\n',
                'Field 0p26 42 64 HELLO\n',
            ),
            (
                emit_achronyme('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'let x = 1\nx = 2\n',
            'assert(false)\n',
            'print(missing_var)\n',
            'print(10 / 0)\n',
        ],
    ),
    'fluxa84022': (
        'fluxa-lang',
        'C99-embedded statically-typed language (prst, Block/typeof OOP, danger/err, fn/if/while) / CPython WASI',
        'https://github.com/RodBarenco/fluxa-lang',
        [
            (
                'Block Sensor {\n'
                '    prst float reading = 0.0\n'
                '    float last_raw = 0.0\n'
                '    fn set(float v) nil { reading = v; last_raw = v }\n'
                '    fn get() float { return reading }\n'
                '}\n'
                'Block s typeof Sensor\n'
                's.set(22.5)\n'
                'print(s.get())\n',
                '22.5\n',
            ),
            (
                'fn fact(int n) int {\n'
                '    if n <= 1 { return 1 }\n'
                '    return n * fact(n - 1)\n'
                '}\n'
                'prst int counter = 0\n'
                'int i = 1\n'
                'while i <= 4 {\n'
                '    counter = counter + i\n'
                '    i = i + 1\n'
                '}\n'
                'print(fact(5) + counter)\n',
                '130\n',
            ),
            (
                'arr xs = [10, 20, 30]\n'
                'int out = 0\n'
                'danger {\n'
                '    out = xs[99]\n'
                '}\n'
                'if err != nil { print("caught:" + "oob") }\n',
                'caught:oob\n',
            ),
            (
                emit_fluxa('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'arr xs = [1, 2]\nprint(xs[5])\n',
            'undeclared = 42\n',
            'Block x typeof Missing\n',
            'Block Bad { fn run() nil { danger { int a = 1 } } }\n',
        ],
    ),
    'staga84022': (
        'staga',
        'Statically-checked stack-based language (if/done, while/do/end, mems/meml, macro/jmp, fn/ret/call) / CPython WASI',
        'https://github.com/PigeonCoding/staga',
        [
            (
                'fn fib 1 1\n'
                '  dup 2 < if\n'
                '    1 ret\n'
                '  done\n'
                '  dup 1 - call fib\n'
                '  2 swap 2 - call fib\n'
                '  +\n'
                '  ret\n'
                'fend\n'
                '10 call fib .\n',
                '89\n',
            ),
            (
                '0x10 2 mems\n'
                '0 5\n'
                'while dup 0 > do\n'
                '  2 swap 2 meml + 2 swap\n'
                '  1 -\n'
                'end\n'
                'pop .\n',
                '80\n',
            ),
            (
                'macro tag_gt10\n'
                '  dup 10 > if "gt10" else "le10" done\n'
                'fend\n'
                'macro greet\n'
                '  "staga" ":" + "ok" +\n'
                'fend\n'
                'jmp greet .\n'
                '5 7 + jmp tag_gt10 . pop\n',
                'staga:ok\ngt10\n',
            ),
            (
                emit_staga('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            '1 + .\n',
            '99 meml .\n',
            '1 2.5 + .\n',
            'macro m "x" . fend\ncall m\n',
        ],
    ),
    'bagetscript84022': (
        'BagetScript',
        'French-syntax imperative language (nombre/texte/liste/dictionnaire, fonction/si/sinon/tant que/pour, afficher) / CPython WASI',
        'https://github.com/Tony-Billot/BagetScript',
        [
            (
                'dictionnaire prix = {"baguette": 1, "croissant": 2, "pain": 3};\n'
                'liste commande = ["baguette", "croissant", "pain"];\n'
                'fonction total(liste articles) {\n'
                '    nombre somme = 0;\n'
                '    pour (article dans articles) {\n'
                '        somme = somme + prix.obtenir(article);\n'
                '    }\n'
                '    retourner somme;\n'
                '}\n'
                'afficher("n=" + commande.taille() + ",total=" + total(commande));\n',
                'n=3,total=6\n',
            ),
            (
                'fonction fibonacci(nombre n) {\n'
                '    si (n < 2) {\n'
                '        retourner n;\n'
                '    }\n'
                '    retourner fibonacci(n - 1) + fibonacci(n - 2);\n'
                '}\n'
                'nombre fournees = 3;\n'
                'nombre acc = 0;\n'
                'tant que (fournees > 0) {\n'
                '    acc = acc + fibonacci(fournees + 3);\n'
                '    fournees = fournees - 1;\n'
                '}\n'
                'afficher(acc);\n',
                '16\n',
            ),
            (
                'nombre s = 0;\n'
                'pour (i allant de 1 a 5) {\n'
                '    si (i % 2 == 0) {\n'
                '        s = s + i * 10;\n'
                '    } sinon {\n'
                '        s = s + i;\n'
                '    }\n'
                '}\n'
                'afficher(s);\n',
                '64\n',
            ),
            (
                emit_bagetscript('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'nombre x = ;\n',
            'afficher(inconnue);\n',
            'dictionnaire d = {"a": 1};\nafficher(d.obtenir("z"));\n',
            'afficher(10 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84022a.py', k], tests, ref)
