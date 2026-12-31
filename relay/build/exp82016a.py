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


def _c_escape(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
        .replace('\n', '\\n')
    )


def _c_escape_line(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_folio(raw):
    if not raw.endswith('\n'):
        raise ValueError('folio say requires trailing newline')
    out = ''.join('say "' + _c_escape_line(ln) + '"\n' for ln in raw[:-1].split('\n'))
    return _make_source(raw, out, 'folio82016')


def emit_scarp(raw):
    if not raw.endswith('\n'):
        raise ValueError('scarp print requires trailing newline')
    out = ''.join('print("' + _c_escape_line(ln) + '");\n' for ln in raw[:-1].split('\n'))
    return _make_source(raw, out, 'scarp82016')


def emit_ionic(raw):
    return _make_source(raw, 'print("' + _c_escape(raw) + '");\n', 'ionic82016')


def emit_duoryn(raw):
    if not raw.endswith('\n'):
        raise ValueError('duoryn print requires trailing newline')
    out = ''.join('print("' + _c_escape_line(ln) + '")\n' for ln in raw[:-1].split('\n'))
    return _make_source(raw, out, 'duoryn82016')


def emit_pex(raw):
    return _make_source(raw, '"' + _c_escape(raw) + '"\n', 'pex82016')


def emit_crb(raw):
    return _make_source(raw, 'print("' + _c_escape(raw) + '");\n', 'crb82016')


def emit_foxely(raw):
    return _make_source(raw, 'print "%", "' + _c_escape(raw) + '";\n', 'foxely82016')


def emit_ddgpw(raw):
    if not raw.endswith('\n'):
        raise ValueError('DDGPW imprimir requires trailing newline')
    out = ''.join('imprimir("' + _c_escape_line(ln) + '");\n' for ln in raw[:-1].split('\n'))
    return _make_source(raw, out, 'ddgpw82016')


def emit_eggeggegg(raw):
    enc = (
        raw.replace('\\', '\\\\')
        .replace('\n', '\\n')
        .replace('\t', '\\t')
        .replace('\r', '\\r')
    )
    return _make_source(raw, 'out "' + enc + '\n', 'eggeggegg82016')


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
    'folio82016': emit_folio,
    'scarp82016': emit_scarp,
    'ionic82016': emit_ionic,
    'duoryn82016': emit_duoryn,
    'pex82016': emit_pex,
    'crb82016': emit_crb,
    'foxely82016': emit_foxely,
    'ddgpw82016': emit_ddgpw,
    'eggeggegg82016': emit_eggeggegg,
}


SPECS = {
    'folio82016': (
        'folio',
        'Plain-English imperative/functional language with lists, 1-based indexing, for-each loops, and 15-digit arithmetic / CPython WASI',
        'github.com/samyyy2423/folio',
        [
            (
                'set fruits to list of "apple", "pear"\n'
                'add "mango" to fruits\n'
                'for each fruit in fruits\n'
                '    say "I like " fruit\n'
                'end\n',
                'I like apple\nI like pear\nI like mango\n',
            ),
            (
                'to area with width and height\n'
                '    return width * height\n'
                'end\n'
                'say "3 by 4 is " area(3, 4)\n'
                'say 0.1 + 0.2 is 0.3\n',
                '3 by 4 is 12\nyes\n',
            ),
            (
                'set total to 0\n'
                'for each i from 1 to 5\n'
                '    if i is greater than 2\n'
                '        set total to total + i\n'
                '    end\n'
                'end\n'
                'say total\n',
                '12\n',
            ),
            (
                emit_folio('a"b\\c#\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c#\nd\nZ\n',
            ),
        ],
        [
            'set xs to list of "a", "b"\nsay item 5 of xs\n',
            'say 1 + "oops"\n',
        ],
    ),
    'scarp82016': (
        'scarp',
        'Statically typed numerical language with bind, pure funcra, integer/string/bool types, and print() / CPython WASI',
        'github.com/scarp-lang/scarp',
        [
            (
                'pure funcra subtotal(price: integer, quantity: integer) -> integer {\n'
                '    return price * quantity;\n'
                '}\n'
                'bind total = subtotal(14, 3);\n'
                'print(total);\n',
                '42\n',
            ),
            (
                'funcra fact(n: integer) -> integer {\n'
                '    if (n <= 1) { return 1; }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'print(fact(6));\n',
                '720\n',
            ),
            (
                'bind ok: bool = (3 + 4 == 7);\n'
                'if (ok) { print("Hello from Scarp!"); }\n',
                'Hello from Scarp!\n',
            ),
            (
                emit_scarp('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'bind x: integer = 5;\nx = 6;\n',
            'pure funcra bad(n: integer) -> integer {\n    print(n);\n    return n;\n}\nbad(1);\n',
        ],
    ),
    'ionic82016': (
        'Ionic-Compiler',
        'Hardware-aware statically typed language with let/mut, @cpu/@gpu boundaries, arrays, and format/println / CPython WASI',
        'github.com/Psipheron/Ionic-Compiler',
        [
            (
                'fn fibonacci(int64 n) -> int64 {\n'
                '    if (n <= 1) { return n; }\n'
                '    mut a = 0; mut b = 1; mut i = 2;\n'
                '    while (i <= n) { let c = a + b; a = b; b = c; i = i + 1; }\n'
                '    return b;\n'
                '}\n'
                'println(format("fib(10) = {}", int64_to_str(fibonacci(10))));\n',
                'fib(10) = 55\n',
            ),
            (
                'mut data = [0]; arr_reset(data);\n'
                'data.push(10); data.push(20); data.push(30);\n'
                'data[1] += 79;\n'
                'println(format("len={} v={}", int64_to_str(data.len), int64_to_str(data[1])));\n',
                'len=3 v=99\n',
            ),
            (
                'fn gcd(int64 a, int64 b) -> int64 {\n'
                '    mut aa = a; mut bb = b;\n'
                '    while (bb != 0) { let t = bb; bb = aa - (aa / bb) * bb; aa = t; }\n'
                '    return aa;\n'
                '}\n'
                'println(int64_to_str(gcd(84, 30)));\n',
                '6\n',
            ),
            (
                emit_ionic('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'let x = 1; x = 2;\n',
            'gpu { print("hi"); }\n',
        ],
    ),
    'duoryn82016': (
        'duoryn',
        'Memory-safe language with records, Result Ok/Err matching, ? propagation, lists, and JSON helpers / CPython WASI',
        'github.com/duoryn/duoryn',
        [
            (
                'record Item { name: Text, cents: Int, count: Int = 1 }\n'
                'record Order { items: List<Item> }\n'
                'fn total(order: Order) -> Int { return order.items.sum(item => item.cents * item.count) }\n'
                'fn readOrder(body: Text) -> Result<Order> { return fromJson<Order>(body) }\n'
                'match readOrder("""{"items": [{"name": "tea", "cents": 250, "count": 2}]}""") {\n'
                '    Ok(order) { print(total(order)) }\n'
                '    Err(reason) { print(reason) }\n'
                '}\n',
                '500\n',
            ),
            (
                'record Item { name: Text, cents: Int, count: Int = 1 }\n'
                'record Order { items: List<Item> }\n'
                'fn readOrder(body: Text) -> Result<Order> { return fromJson<Order>(body) }\n'
                'match readOrder("""{"items": [{"name": "tea"}]}""") {\n'
                '    Ok(order) { print(order.items.len) }\n'
                '    Err(reason) { print(reason) }\n'
                '}\n',
                '1\n',
            ),
            (
                'let b = bytes(4, 66)\n'
                'print(b.len)\n'
                'print(b[0])\n',
                '4\n66\n',
            ),
            (
                emit_duoryn('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'assert(1 == 2)\n',
            'record R { x: Int }\nlet r = R {}\n',
        ],
    ),
    'pex82016': (
        'pex',
        'Lisp-like Pipe Expression Language with | pipelines, $ / $$ placeholders, let/fn, and regex replace / CPython WASI',
        'github.com/just-be-dev/pex',
        [
            (
                'let FREEZING 32;\n'
                'let RATIO 1.8;\n'
                'fn c_to_f (c) + (* c RATIO) FREEZING;\n'
                '100 | c_to_f\n',
                '212',
            ),
            (
                'fn normalize (email) lower email | trim;\n'
                'fn remove_plus (email) replace email /\\+.*@/ "@";\n'
                'fn process_email (email) normalize email | remove_plus;\n'
                'process_email "  User+spam@Example.COM  "\n',
                'user@example.com',
            ),
            (
                '"world" | join "hello-" $ "!" | upper\n',
                'HELLO-WORLD!',
            ),
            (
                emit_pex('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'unknown_fn 10\n',
            '(+ 1\n',
        ],
    ),
    'crb82016': (
        'CRB-language',
        'Functional closure language with CRB lambdas, sequential/named let, mutable closures, and with-return / CPython WASI',
        'github.com/corocoto/CRB-language',
        [
            (
                'cons = CRB(x, y) CRB(a, i, v)\n'
                '    if a == "get"\n'
                '        then if i == 0 then x else y\n'
                '        else if i == 0 then x = v else y = v;\n'
                'car = CRB(cell) cell("get", 0);\n'
                'cdr = CRB(cell) cell("get", 1);\n'
                'set-car! = CRB(cell, val) cell("set", 0, val);\n'
                'p = cons(1, 2);\n'
                'set-car!(p, 10);\n'
                'println(car(p) + cdr(p));\n',
                '12\n',
            ),
            (
                'let (x = 2, y = 3, z = x + y) println(x + y + z);\n'
                'print(let loop (n = 10) if n > 0 then n + loop(n - 1) else 0);\n',
                '10\n55',
            ),
            (
                'foo = with-return(CRB(return){\n'
                '    println("foo");\n'
                '    return("DONE");\n'
                '    println("bar");\n'
                '});\n'
                'println(foo());\n',
                'foo\nDONE\n',
            ),
            (
                emit_crb('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'println(missing_var);\n',
            'x = CRB(a { a };\n',
        ],
    ),
    'foxely82016': (
        'Foxely',
        'Class-based OOP scripting language with :: class, := bindings, operator overloading, and % format print / CPython WASI',
        'github.com/Foxely/Foxely',
        [
            (
                'Vector :: class {\n'
                '    init(a, b, c) {\n'
                '        this.x = a;\n'
                '        this.y = b;\n'
                '        this.z = c;\n'
                '    }\n'
                '    operator + (v) {\n'
                '        return Vector(this.x + v.x, this.y + v.y, this.z + v.z);\n'
                '    }\n'
                '    string() {\n'
                '        return "[" + str(this.x) + ", " + str(this.y) + ", " + str(this.z) + "]";\n'
                '    }\n'
                '}\n'
                'v1 := Vector(1, 2, 3);\n'
                'v2 := Vector(4, 5, 6);\n'
                'v3 := v1 + v2;\n'
                'print "% + % = %\\n", v1.string(), v2.string(), v3.string();\n',
                '[1, 2, 3] + [4, 5, 6] = [5, 7, 9]\n',
            ),
            (
                'fib(n) {\n'
                '    if (n <= 1) { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'print "fib(8)=%\\n", fib(8);\n',
                'fib(8)=21\n',
            ),
            (
                'acc := 0;\n'
                'i := 1;\n'
                'while (i <= 5) {\n'
                '    acc = acc + i;\n'
                '    i = i + 1;\n'
                '}\n'
                'print "%\\n", acc;\n',
                '15\n',
            ),
            (
                emit_foxely('a"b\\c%d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c%d\nZ',
            ),
        ],
        [
            'undeclared = 5;\n',
            'print "%, %", 1;\n',
        ],
    ),
    'ddgpw82016': (
        'DDGPW',
        'Portuguese imperative language with types, vectors, se/enquanto/para/repetir/escolha, functions, and imprimir() / CPython WASI',
        'github.com/DCapulot/DDGPW',
        [
            (
                'constante inteiro MAX = 100;\n'
                'inteiro notas[] = {9, 7, 8, 10, 6};\n'
                'imprimir("Max =", MAX);\n'
                'imprimir("Nota =", notas[2]);\n',
                'Max = 100\nNota = 8\n',
            ),
            (
                'inteiro soma = 0;\n'
                'para i de 1 ate 6 passo 1 {\n'
                '    se (i % 2 == 0) { soma += i; }\n'
                '}\n'
                'imprimir(soma, tipo_de(soma), inverter_texto("abc"));\n',
                '12 inteiro cba\n',
            ),
            (
                'funcao fat(inteiro n) {\n'
                '    se (n <= 1) { retornar 1; }\n'
                '    retornar n * fat(n - 1);\n'
                '}\n'
                'imprimir(fat(5));\n',
                '120\n',
            ),
            (
                emit_ddgpw('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'constante inteiro K = 10;\nK = 20;\n',
            'imprimir(nao_existe);\n',
        ],
    ),
    'eggeggegg82016': (
        'EGGEGGEGG',
        'Egg-tape and turtle-jump esolang with incremental egg laying, $c/$n/$z queries, arithmetic, conc, and out / CPython WASI',
        'github.com/yeahbilly/EGGEGGEGG',
        [
            (
                '` compute 6 * 7 + 3 and print\n'
                'set $0 6\n'
                'mult $0 7 $0\n'
                'add $0 3 $0\n'
                'out $0\n'
                'out "\\n\n',
                '45\n',
            ),
            (
                'set $0 5\n'
                'set $0 4\n'
                'set $0 3\n'
                'set $0 2\n'
                'set $0 1\n'
                '` 5th command laid egg $1; build string via conc\n'
                'conc "eggs=\\s $c $1\n'
                'out $1\n',
                'eggs= 2',
            ),
            (
                'set $0 1\n'
                'is $0 1\n'
                'out "yes\\s\n'
                'isnot $0 1\n'
                'out "no\n'
                'out "done\n'
                'free\n'
                'out "NEVER\n',
                'yes done',
            ),
            (
                emit_eggeggegg('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'set $5 10\n',
            'boguscmd 123\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82016a.py', k], tests, ref)
