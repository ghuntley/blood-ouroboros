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
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    i = 0
    while marker in left or marker in right:
        i += 1
        marker = f'@#{i}@'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


def emit_cidoka(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cidoka-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cidoka82005')


def emit_mulberry(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main(): () {\n'
        '    io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mulberry82005')


def emit_quasi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('quasi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'quasi82005')


wrap = {
    'cidoka82005': emit_cidoka,
    'mulberry82005': emit_mulberry,
    'quasi82005': emit_quasi,
}


SPECS = {
    'cidoka82005': (
        'cidoka-lang',
        'Cidoka Monkey-derived language (float64, for/while/break/continue, +=/-=/*=//=/%=, &&/||, array/hash mutation, print/tail) / CPython WASI',
        'https://github.com/jairo-litman/cidoka-lang',
        [
            (
                'let sum = 0;\n'
                'for (let i = 0; i < 8; i = i + 1) {\n'
                '    if (i == 3) { continue; }\n'
                '    if (i == 6) { break; }\n'
                '    sum += i;\n'
                '}\n'
                'let j = 0;\n'
                'while (j < 3 && true) {\n'
                '    sum += 10;\n'
                '    j += 1;\n'
                '}\n'
                'print(sum);\n'
                'print(7 % 4);\n',
                '42\n3\n',
            ),
            (
                'let fibonacci = fn(x) {\n'
                '    if (x == 0) { return 0; } else {\n'
                '        if (x == 1) { return 1; } else {\n'
                '            return fibonacci(x - 1) + fibonacci(x - 2);\n'
                '        }\n'
                '    }\n'
                '};\n'
                'let newClosure = fn(a, b) {\n'
                '    let one = fn() { a; };\n'
                '    let two = fn() { b; };\n'
                '    return fn() { one() + two(); };\n'
                '};\n'
                'let closure = newClosure(9, 90);\n'
                'print(fibonacci(10));\n'
                'print(closure());\n'
                'print(1.0 / 2.0);\n',
                '55\n99\n0.5\n',
            ),
            (
                'let arr = [1, 2, 3, 4];\n'
                'arr[2] = 5;\n'
                'let arr2 = push(tail(arr), 9);\n'
                'let animals = {"Rodrigo": "parrot", "William": "giraffe"};\n'
                'animals["Rod" + "rigo"] = "macaw";\n'
                'let label = if (5) { "truthy" } else { "falsy" };\n'
                'print(animals["Rodrigo"]);\n'
                'print(first(arr2));\n'
                'print(last(arr2));\n'
                'print(len(arr2));\n'
                'print(label);\n',
                'macaw\n2\n9\n4\ntruthy\n',
            ),
            (
                emit_cidoka('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'let hello = "world";\nlet hello = "foo";\nprint(hello);\n',
            '{\n    let x = 1;\n    print(x);\n}\n',
            'x = 5;\nprint(x);\n',
        ],
    ),
    'mulberry82005': (
        'mulberry',
        'Mulberry statically-typed language (struct, Array/List/Tensor/Result(?), var/const/mut, trait/impl, match/yield, string.format, io.print) / CPython WASI',
        'https://github.com/BenxiangGe/mulberry',
        [
            (
                'struct Point {\n'
                '    x: UInt64,\n'
                '    y: UInt64\n'
                '}\n'
                'fn main(): UInt64 {\n'
                '    var p = Point { 10, 20 };\n'
                '    var xs = [1, 2, 3];\n'
                '    var values = list.from([10, 20, 30]);\n'
                '    const matrix = tensor.from([[1.0, 2.0], [3.0, 4.0]]);\n'
                '    xs[1] = 40;\n'
                '    values.push(40);\n'
                '    io.println(matrix.numel());\n'
                '    io.println(p.x + xs[1] + values.size());\n'
                '    return p.x + xs[1] + values.size();\n'
                '}\n',
                '4\n54\n',
            ),
            (
                'struct Box {\n'
                '    label: String,\n'
                '    count: UInt64\n'
                '}\n'
                'trait Show {\n'
                '    fn show(self): String;\n'
                '}\n'
                'impl Show for Box {\n'
                '    fn show(self): String {\n'
                '        return string.format("name={}, count={} {{ok}}", self.label, self.count);\n'
                '    }\n'
                '}\n'
                'fn render<T: Show>(item: T): () {\n'
                '    io.println(item.show());\n'
                '}\n'
                'fn main(): () {\n'
                '    const b = Box { "mulberry", 7 };\n'
                '    const raw = "{not_interpolated}";\n'
                '    render(b);\n'
                '    io.println(raw);\n'
                '}\n',
                'name=mulberry, count=7 {ok}\n{not_interpolated}\n',
            ),
            (
                'fn checked_div(a: Int64, b: Int64): Result<Int64, String> {\n'
                '    if b == 0 {\n'
                '        return Err("div_zero");\n'
                '    }\n'
                '    return Ok(a / b);\n'
                '}\n'
                'fn step(a: Int64, b: Int64): Result<Int64, String> {\n'
                '    const q = checked_div(a, b)?;\n'
                '    return Ok(q + 1);\n'
                '}\n'
                'fn main(): () {\n'
                '    var acc = 0;\n'
                '    for i in 0 .. 6 {\n'
                '        if i == 2 { continue; }\n'
                '        if i == 5 { break; }\n'
                '        acc += i;\n'
                '    }\n'
                '    const r1 = match step(20, 4) {\n'
                '        Ok(v) => { yield v + acc; },\n'
                '        Err(e) => -1,\n'
                '    };\n'
                '    const r2 = match step(10, 0) {\n'
                '        Ok(v) => "ok",\n'
                '        Err(e) => e,\n'
                '    };\n'
                '    io.println(r1);\n'
                '    io.println(r2);\n'
                '}\n',
                '14\ndiv_zero\n',
            ),
            (
                emit_mulberry('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn main(): () {\n    const x = 1;\n    x = 2;\n}\n',
            'fn bump(x: UInt64): () {\n    x = 9;\n}\nfn main(): () {\n    bump(1);\n}\n',
            'fn main(): () {\n    const r = Ok(5);\n    match r {\n        Ok(v) => io.println(v),\n    };\n}\n',
        ],
    ),
    'quasi82005': (
        'quasi',
        'Quasi bracket-block dynamic language (# comments, let shadowing, fn closures, if/else-if/else, while, for, print) / CPython WASI',
        'https://github.com/matteopolak/quasi',
        [
            (
                '# Check parity with bracket blocks\n'
                'fn is_even(a) [\n'
                '    return a % 2 == 0;\n'
                ']\n'
                'let x = 2;\n'
                'if x == 1 [\n'
                '    print "x is 1";\n'
                '] else if is_even(x) [\n'
                '    print is_even(10);\n'
                '    print is_even(15);\n'
                '] else\n'
                '    print "other";\n',
                'true\nfalse\n',
            ),
            (
                'let total = 0;\n'
                'for let i = 0; i < 10; i = i + 1 [\n'
                '    if i == 3 [\n'
                '        continue;\n'
                '    ]\n'
                '    if i == 6 [\n'
                '        break;\n'
                '    ]\n'
                '    total = total + i;\n'
                ']\n'
                'let w = 0;\n'
                'while w < 3 [\n'
                '    total = total + 10;\n'
                '    w = w + 1;\n'
                ']\n'
                'print total;\n',
                '42\n',
            ),
            (
                'let x = 1;\n'
                'let x = 2;\n'
                'fn make_adder(base) [\n'
                '    fn add(n) [\n'
                '        return base + n;\n'
                '    ]\n'
                '    return add;\n'
                ']\n'
                'let plus10 = make_adder(10);\n'
                'print x;\n'
                'print plus10(x);\n',
                '2\n12\n',
            ),
            (
                emit_quasi('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'x = 1;\nprint x;\n',
            'let x = 1\nprint x;\n',
            'print 10 % 0;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82005a.py', k], tests, ref)
