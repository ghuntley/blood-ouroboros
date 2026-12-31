D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _split_line_table(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('newline-printing wrapper requires trailing LF')
    body = raw[:-1]
    left, right = body.split(D)
    return _escape_c_double(left) + D + _escape_c_double(right)


def emit_mogwai(raw):
    lit = _split_line_table(raw)
    prog = f'"{lit}" ?\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_khukuri(raw):
    lit = _split_line_table(raw)
    prog = f'bhan "{lit}"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_kinal(raw):
    lit = _split_line_table(raw)
    prog = (
        "Unit Relay;\n"
        "Get IO.Console;\n\n"
        "Static Function int Main()\n"
        "{\n"
        f'    IO.Console.PrintLine("{lit}");\n'
        "    Return 0;\n"
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_joao(raw):
    lit = _split_line_table(raw)
    prog = (
        "/main()\n"
        "{\n"
        f'    print("{lit}");\n'
        "    return 0;\n"
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'mogwai79037': ['MOGWAI', 'MOGWAI concatenative RPN & classic-call scripting language (to/with/do, foreach/transform, calc, records) / QuickJS WASI'],
    'khukuri79037': ['khukuri', 'Khukuri Nepali-slang imperative language (maanau, yedi/bhane/natra, jaba samma, pratyek/ma, kaam, bhan) / QuickJS WASI'],
    'kinal79037': ['Kinal', 'Kinal static-function & variadic language (Unit, Get IO.Console, Static Function, Foreach, Expand) / QuickJS WASI'],
    'joao79037': ['Joao', 'Joao directory- and object-oriented language (/dir, /New(), ./field, print, return) / QuickJS WASI'],
}

wrap = {
    'mogwai79037': emit_mogwai,
    'khukuri79037': emit_khukuri,
    'kinal79037': emit_kinal,
    'joao79037': emit_joao,
}

tests = {
    'mogwai79037': [
        (
            '"Hello from MOGWAI!" ?\n'
            '2 3 + ?\n'
            '42 -> \'$answer\'\n'
            '$answer ?\n'
            '"5 * $answer + 3" calc ?\n',
            'Hello from MOGWAI!\n5\n42\n213\n',
        ),
        (
            'to \'square\' with [n: .number] do {\n'
            '    n n *\n'
            '}\n'
            'square(5) ?\n'
            '(1 2 3 4 5) foreach \'n\' transform { n square } -> \'$res\'\n'
            '$res ?\n',
            '25\n(1 4 9 16 25)\n',
        ),
        (
            '[name: "MOGWAI" version: "8.14.0"] -> \'info\'\n'
            'info ?\n'
            '() sum ?\n'
            'if (10 5 >) then { "gt" ? } else { "le" ? }\n'
            '"A" char-> ?\n',
            '[name: "MOGWAI" version: "8.14.0"]\n0\ngt\n65\n',
        ),
    ],
    'khukuri79037': [
        (
            'maanau price = 500\n'
            'maanau discount = 150\n'
            'maanau final_price = price - discount\n'
            'yedi final_price < 400 bhane {\n'
            '    bhan "Sasto"\n'
            '} natra {\n'
            '    bhan "Mehango"\n'
            '}\n',
            'Sasto\n',
        ),
        (
            'kaam fibonacci(n) {\n'
            '    yedi n <= 1 bhane {\n'
            '        pathau n\n'
            '    }\n'
            '    pathau fibonacci(n - 1) + fibonacci(n - 2)\n'
            '}\n'
            'bhan fibonacci(10)\n',
            '55\n',
        ),
        (
            'maanau fruits = ["aam", "kera", "syau"]\n'
            'fruits[1] = "naranghi"\n'
            'bhan fruits[1]\n'
            'maanau person = {"naam": "Ram", "umar": 25}\n'
            'bhan person["naam"]\n'
            'maanau total = 0\n'
            'pratyek num ma [1, 2, 3, 4, 5] {\n'
            '    yedi num % 2 == 0 bhane { jane }\n'
            '    total = total + num\n'
            '}\n'
            'bhan total\n',
            'naranghi\nRam\n9\n',
        ),
    ],
    'kinal79037': [
        (
            'Unit Hello;\n'
            'Get IO.Console;\n\n'
            'Static Function int Main()\n'
            '{\n'
            '    IO.Console.PrintLine("Hello, Kinal!");\n'
            '    Return 0;\n'
            '}\n',
            'Hello, Kinal!\n',
        ),
        (
            'Unit Arrays;\n'
            'Get IO.Console;\n\n'
            'Static Function int Main()\n'
            '{\n'
            '    Var items = New int[3];\n'
            '    items[0] = 4;\n'
            '    items[1] = 5;\n'
            '    items[2] = 6;\n'
            '    Var sum = 0;\n'
            '    Foreach (Var item In items)\n'
            '    {\n'
            '        sum = sum + item;\n'
            '    }\n'
            '    IO.Console.PrintLine("items", Expand items);\n'
            '    IO.Console.PrintLine(sum);\n'
            '    Return 0;\n'
            '}\n',
            'items 4 5 6\n15\n',
        ),
        (
            'Unit Recursion;\n'
            'Get IO.Console;\n\n'
            '[Variadic]\n'
            'Static Function int SumAll(int first, int[] rest)\n'
            '{\n'
            '    Var total = first;\n'
            '    Foreach (Var x In rest) { total = total + x; }\n'
            '    Return total;\n'
            '}\n\n'
            'Static Function int Fib(int n)\n'
            '{\n'
            '    If (n <= 1) { Return n; }\n'
            '    Return Fib(n - 1) + Fib(n - 2);\n'
            '}\n\n'
            'Static Function int Main()\n'
            '{\n'
            '    IO.Console.PrintLine(SumAll(10, 20, 30));\n'
            '    IO.Console.PrintLine(Fib(7));\n'
            '    Return 0;\n'
            '}\n',
            '60\n13\n',
        ),
    ],
    'joao79037': [
        (
            '/main()\n'
            '{\n'
            '    Value a = /apple/New();\n'
            '    print(a.get_color(), "is the color of my apple!");\n'
            '    return 0;\n'
            '}\n'
            '/apple\n'
            '{\n'
            '    Value stinky = false;\n'
            '    String color = "red";\n'
            '}\n'
            '/apple/rotten\n'
            '{\n'
            '    Value stinky = true;\n'
            '    Value color = "green";\n'
            '}\n'
            '/apple/get_color()\n'
            '{\n'
            '    return ./color;\n'
            '}\n',
            'red is the color of my apple!\n',
        ),
        (
            '/main()\n'
            '{\n'
            '    Value b = /apple/rotten/New();\n'
            '    print(b.get_color(), b.stinky);\n'
            '    return 0;\n'
            '}\n'
            '/apple\n'
            '{\n'
            '    Value stinky = false;\n'
            '    String color = "red";\n'
            '}\n'
            '/apple/rotten\n'
            '{\n'
            '    Value stinky = true;\n'
            '    Value color = "green";\n'
            '}\n'
            '/apple/get_color()\n'
            '{\n'
            '    return ./color;\n'
            '}\n',
            'green true\n',
        ),
        (
            '/fact(Value n)\n'
            '{\n'
            '    if (n <= 1) { return 1; }\n'
            '    return n * /fact(n - 1);\n'
            '}\n'
            '/main()\n'
            '{\n'
            '    Value i = 1;\n'
            '    Value acc = 0;\n'
            '    while (i <= 4) {\n'
            '        acc = acc + i;\n'
            '        i = i + 1;\n'
            '    }\n'
            '    print(acc, /fact(5));\n'
            '    return 0;\n'
            '}\n',
            '10 120\n',
        ),
    ],
}

bad = {
    'mogwai79037': "to 'f' with [n: .number] do { n }\n\"not_a_number\" f ?\n",
    'khukuri79037': 'yedi 1 {\n    bhan "missing bhane"\n}\n',
    'kinal79037': 'Unit MissingImport;\nStatic Function int Main() {\n    IO.Console.PrintLine("fail");\n    Return 0;\n}\n',
    'joao79037': '/main() {\n    Value x = /missing_dir/New();\n    return 0;\n}\n',
}


def register(reg):
    reg(
        'mogwai79037',
        'qjs',
        ['--std', '--script', '/tools/exp79037a_mogwai79037.js'],
        tests['mogwai79037'],
        'https://github.com/Sydney680928/MOGWAI',
    )
    reg(
        'khukuri79037',
        'qjs',
        ['--std', '--script', '/tools/exp79037a_khukuri79037.js'],
        tests['khukuri79037'],
        'https://github.com/thechandanbhagat/khukuri',
    )
    reg(
        'kinal79037',
        'qjs',
        ['--std', '--script', '/tools/exp79037a_kinal79037.js'],
        tests['kinal79037'],
        'https://github.com/Kinal-Lang/Kinal',
    )
    reg(
        'joao79037',
        'qjs',
        ['--std', '--script', '/tools/exp79037a_joao79037.js'],
        tests['joao79037'],
        'https://github.com/Altoids1/Joao',
    )
