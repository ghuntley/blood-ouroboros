D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _line(s):
    if not s.endswith('\n'):
        raise ValueError('newline-printing wrapper requires trailing LF')
    return s[:-1]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_behl(raw):
    body = _line(raw)
    left, right = body.split(D)
    text = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, text, 'behl81024')


def emit_adam(raw):
    body = _line(raw)
    left, right = body.split(D)
    text = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, text, 'adam81024')


def emit_larprog(raw):
    body = _line(raw)
    left, right = body.split(D)
    text = (
        'task main() -> i64 {\n'
        '    show "' + _esc_dq(left) + D + _esc_dq(right) + '";\n'
        '    give 0;\n'
        '}\n'
    )
    return _make_source(raw, text, 'larprog81024')


def emit_sglang(raw):
    body = _line(raw)
    left, right = body.split(D)
    text = (
        'void main() {\n'
        '    print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, text, 'sglang81024')


def emit_ever(raw):
    left, right = raw.split(D)
    text = 'def:write "' + _esc_dq(left) + D + _esc_dq(right) + '"\n'
    return _make_source(raw, text, 'ever81024')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker + '#'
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


wrap = {
    'behl81024': emit_behl,
    'adam81024': emit_adam,
    'larprog81024': emit_larprog,
    'sglang81024': emit_sglang,
    'ever81024': emit_ever,
}

SPECS = {
    'behl81024': (
        'behl',
        'Lua-inspired C-like scripting language with let/const, closures, 0-indexed tables, and pairs() / CPython WASI',
        'https://github.com/behl-lang/behl',
        'python',
        ['-B', '/tools/exp81024a.py', 'behl81024'],
        [
            (
                'function fibonacci(n) {\n'
                '    if (n <= 1) {\n'
                '        return n\n'
                '    }\n'
                '    return fibonacci(n - 1) + fibonacci(n - 2)\n'
                '}\n'
                'const TARGET = 10\n'
                'let result = fibonacci(TARGET)\n'
                'print(result)\n',
                '55\n',
            ),
            (
                'let arr = {10, 20, 30}\n'
                'let person = {["name"] = "Behl", ["ver"] = 2}\n'
                'print(arr[0] + arr[2])\n'
                'print(typeof(arr) + ":" + typeof(true) + ":" + typeof(nil))\n'
                'for (k, v in pairs(person)) {\n'
                '    print(k + "=" + tostring(v))\n'
                '}\n',
                '40\ntable:boolean:nil\nname=Behl\nver=2\n',
            ),
            (
                'function make_adder(base) {\n'
                '    return function(x) { return base + x }\n'
                '}\n'
                'let add5 = make_adder(5)\n'
                'let acc = 0\n'
                'for (let i = 0; i < 4; i++) {\n'
                '    if (i == 2) {\n'
                '        acc += add5(i ** 2)\n'
                '    } elseif (i == 3 && true) {\n'
                '        acc += add5(1)\n'
                '    } else {\n'
                '        acc += 1\n'
                '    }\n'
                '}\n'
                'print(acc)\n',
                '17\n',
            ),
            (
                emit_behl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'const X = 5\nX = 6\n',
            'print(missing_ident)\n',
            'let x = 1 / 0\n',
        ],
    ),
    'adam81024': (
        'Adam',
        'Nateve language transpiler (~comments~, def, vectors, $ |...| $ matrices, multilingual using templates) / CPython WASI',
        'https://github.com/NateveLang/Adam',
        'python',
        ['-B', '/tools/exp81024a.py', 'adam81024'],
        [
            (
                '~ Is prime check in Nateve ~\n'
                'def is_prime(n) {\n'
                '    if n <= 1 {\n'
                '        return False\n'
                '    }\n'
                '    for i in range(2, n) {\n'
                '        if n % i == 0 {\n'
                '            return False\n'
                '        }\n'
                '    }\n'
                '    return True\n'
                '}\n'
                'primes = []\n'
                'for k in range(2, 14) {\n'
                '    if is_prime(k) {\n'
                '        print(k)\n'
                '    }\n'
                '}\n',
                '2\n3\n5\n7\n11\n13\n',
            ),
            (
                'v1 = [1, 2, 3, 4]\n'
                'v2 = [0, 1, 0, 2]\n'
                'print(v1.dot(v2))\n'
                'print(v1.add(v2))\n'
                'a = $\n| 1 5 |\n| 0 2 |\n$\n'
                'b = $\n| 0 1 |\n| 1 0 |\n$\n'
                'a.dot(b).display()\n'
                'a.plus(b).display()\n',
                '10\n[ 1 3 3 6 ]\n| 5 1 |\n| 2 0 |\n| 1 6 |\n| 1 2 |\n',
            ),
            (
                'using "spanish"\n'
                'amo = verdadero\n'
                'si amo == verdadero {\n'
                '    imprime("Si")\n'
                '} delocontrario {\n'
                '    imprime("No")\n'
                '}\n'
                'using "french"\n'
                'definir triple(x) {\n'
                '    retourner x * 3\n'
                '}\n'
                'x, y = 4, 5\n'
                'imprimer(triple(x), y)\n',
                'Si\n12 5\n',
            ),
            (
                emit_adam('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '~ unclosed comment\nprint("x")\n',
            'using "klingon"\n',
            'print(undefined_var)\n',
        ],
    ),
    'larprog81024': (
        'LarProg',
        'Statically typed ownership-checked systems language (task/bind/vary/<-, slices/edit, record/choice/match, Result/?) / CPython WASI',
        'https://github.com/Myrmix456/LarProg',
        'python',
        ['-B', '/tools/exp81024a.py', 'larprog81024'],
        [
            (
                'use std.collections as seq;\n'
                'task main() -> i64 {\n'
                '    vary data = [12, 20, 10];\n'
                '    bind count = seq::reverse[i64](edit(data));\n'
                '    show "LarProg";\n'
                '    show data[0];\n'
                '    show seq::sum(data[:count]);\n'
                '    give 0;\n'
                '}\n',
                'LarProg\n10\n42\n',
            ),
            (
                'record Point { x: i64; y: i64; }\n'
                'choice Event { Closed; Click(Point); }\n'
                'task handle(event: Event) -> i64 {\n'
                '    match event {\n'
                '        Closed { give 0; }\n'
                '        Click(p) { give p.x + p.y; }\n'
                '    }\n'
                '}\n'
                'task main() -> i64 {\n'
                '    show handle(Event.Click(Point(12, 30)));\n'
                '    show handle(Event.Closed);\n'
                '    give 0;\n'
                '}\n',
                '42\n0\n',
            ),
            (
                'task divide(n: i64, d: i64) -> Result[i64, text] {\n'
                '    when d == 0 { give Err("division by zero"); }\n'
                '    give Ok(n / d);\n'
                '}\n'
                'task valid(d: i64) -> Result[bool, text] {\n'
                '    bind scratch = heap(4);\n'
                '    bind answer = divide(84, d)?;\n'
                '    give Ok(answer == 42);\n'
                '}\n'
                'task main() -> i64 {\n'
                '    match valid(2) {\n'
                '        Ok(v) { show v; }\n'
                '        Err(r) { show r; }\n'
                '    }\n'
                '    match valid(0) {\n'
                '        Ok(v) { show v; }\n'
                '        Err(r) { show r; }\n'
                '    }\n'
                '    give 0;\n'
                '}\n',
                '1\ndivision by zero\n',
            ),
            (
                emit_larprog('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'task main() -> i64 { when 42 { give 0; } give 1; }\n',
            'task main() -> i64 {\n    bind b = heap(1);\n    when 1 == 1 {\n        free(b);\n    }\n    give b[0];\n}\n',
            'task main() -> i64 {\n    bind x = 10;\n    x <- 20;\n    give 0;\n}\n',
        ],
    ),
    'sglang81024': (
        'sg-lang',
        'Memory-safe systems language with read/ref borrow checking, int[] arrays, range/element for loops, and print() / CPython WASI',
        'https://github.com/sg-language/sg-lang',
        'python',
        ['-B', '/tools/exp81024a.py', 'sglang81024'],
        [
            (
                'int largest(read int[] values) {\n'
                '    var best = values[0]\n'
                '    for value in values {\n'
                '        if value > best {\n'
                '            best = value\n'
                '        }\n'
                '    }\n'
                '    return best\n'
                '}\n'
                'void scale(ref int[] values, int by) {\n'
                '    for i in 0..values.length() {\n'
                '        values[i] *= by\n'
                '    }\n'
                '}\n'
                'void main() {\n'
                '    var samples = int[4] { 3, 9, 4, 1 }\n'
                '    print(largest(samples))\n'
                '    scale(ref samples, 2)\n'
                '    print(samples)\n'
                '}\n',
                '9\n[6, 18, 8, 2]\n',
            ),
            (
                'int fact(int n) {\n'
                '    if n <= 1 {\n'
                '        return 1\n'
                '    }\n'
                '    return n * fact(n - 1)\n'
                '}\n'
                'void main() {\n'
                '    print(fact(6))\n'
                '}\n',
                '720\n',
            ),
            (
                'void add_offset(ref int[] xs, int delta) {\n'
                '    for i in 0..xs.length() {\n'
                '        xs[i] += delta\n'
                '    }\n'
                '}\n'
                'void main() {\n'
                '    var arr = int[3] { 10, 20, 30 }\n'
                '    add_offset(ref arr, 5)\n'
                '    var sum = 0\n'
                '    for x in arr {\n'
                '        sum += x\n'
                '    }\n'
                '    print(sum)\n'
                '}\n',
                '75\n',
            ),
            (
                emit_sglang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'void bad_write(read int[] values) {\n    values[0] = 99\n}\nvoid main() {\n    var xs = int[2] { 1, 2 }\n    bad_write(xs)\n}\n',
            'void mut_arr(ref int[] values) {\n    values[0] = 9\n}\nvoid main() {\n    var xs = int[2] { 1, 2 }\n    mut_arr(xs)\n}\n',
            'void helper() { print("no main") }\n',
        ],
    ),
    'ever81024': (
        'ever',
        'Ever scripting language (def:write, gen <type> @var, if/end conditionals, def:time, delegate tick) / CPython WASI',
        'https://github.com/evrlang/ever',
        'python',
        ['-B', '/tools/exp81024a.py', 'ever81024'],
        [
            (
                'def:write ("Hello" + " " + "Ever\\n")\n',
                'Hello Ever\n',
            ),
            (
                'gen string @name = "ever"\n'
                'if (@name == "ever")\n'
                '    def:write (@BOLD + @GREEN + "OK" + @RESET + "\\n")\n'
                'else\n'
                '    def:write "NO\\n"\n'
                'end\n',
                '[BOLD][GREEN]OK[RESET]\n',
            ),
            (
                'gen int @a = 6\n'
                'gen int @b = 7\n'
                '@a = (@a * @b)\n'
                'def:time 3500\n'
                'delegate tick\n'
                '    if (@a == 42)\n'
                '        def:write (@RED + "42" + @RESET + "\\n")\n'
                '    end\n'
                'end\n',
                '[RED]42[RESET]\n',
            ),
            (
                emit_ever('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'if (@missing == "x")\n    def:write "y"\nend\n',
            'if ("a" == "a")\n    def:write "unclosed"\n',
            'unknown:cmd "bad"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
