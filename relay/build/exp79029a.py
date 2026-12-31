"""Builder module for Wave 790 Lane 29 (exp79029a): StAb."""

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


def _escape_stab_str(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_stab_str(left) + D + _escape_stab_str(right) + '");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'stab79029': [
        'StAb',
        'Static-typed imperative language (fn main, int, arrays, while/loop/for-in-to, if/else, print/println) / QuickJS WASI',
    ],
}

wrap = {'stab79029': emit}

tests = {
    'stab79029': [
        (
            'fn main() {\n'
            '    println("Hello, World")\n'
            '}\n',
            'Hello, World\n',
        ),
        (
            'fn factorial(int n) -> int {\n'
            '    if n <= 1 {\n'
            '        return 1;\n'
            '    } else {\n'
            '        return n * factorial(n - 1);\n'
            '    }\n'
            '}\n'
            'fn main() {\n'
            '    int r = factorial(6);\n'
            '    println("{}", r);\n'
            '}\n',
            '720\n',
        ),
        (
            'fn main() {\n'
            '    int sum = 0;\n'
            '    for i in 1 to 5 {\n'
            '        sum = sum + i;\n'
            '    }\n'
            '    int x = 3;\n'
            '    while x {\n'
            '        sum = sum + x;\n'
            '        x = x - 1;\n'
            '    }\n'
            '    int k = 0;\n'
            '    loop {\n'
            '        k = k + 1;\n'
            '        if k == 4 {\n'
            '            break;\n'
            '        }\n'
            '    }\n'
            '    print("{}:{}", sum, k);\n'
            '}\n',
            '21:4',
        ),
        (
            '// Array and conditional test\n'
            'fn main() {\n'
            '    int a[4] = {2, 5, 8, 11};\n'
            '    int acc = 0;\n'
            '    for idx in 0 to 3 {\n'
            '        if a[idx] % 2 == 0 {\n'
            '            acc = acc + a[idx];\n'
            '        } else {\n'
            '            acc = acc - 1;\n'
            '        }\n'
            '    }\n'
            '    println("acc={}", acc);\n'
            '}\n',
            'acc=8\n',
        ),
    ],
}

bad = {
    'stab79029': 'fn main() {\n    int x = 1\n',
}


def register(reg):
    reg(
        'stab79029',
        'qjs',
        ['--std', '--script', '/tools/exp79029a_stab79029.js'],
        tests['stab79029'],
        'github.com/Abhilekhgautam/StAb',
    )
