D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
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


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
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


def _escape_xvr_str(s):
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
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'include std;\n'
        'proc main() {\n'
        f'    std::print("{{}}", "{_escape_xvr_str(left)}{D}{_escape_xvr_str(right)}");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'xvr79013': [
        'xvr',
        'XVR LLVM-compiled procedural language (proc, var, include std, std::print/println, sizeof, arrays) / QuickJS WASI',
    ],
}

wrap = {'xvr79013': emit}

tests = {
    'xvr79013': [
        (
            'include std;\n'
            'proc main() {\n'
            '    std::println("Hello, World!");\n'
            '}\n',
            'Hello, World!\n',
        ),
        (
            'include std;\n'
            'proc add(a: int, b: int): int {\n'
            '    return a + b;\n'
            '}\n'
            'proc main() {\n'
            '    var s: int = add(20, 22);\n'
            '    var sz: int = sizeof(double);\n'
            '    std::print("sum={} bits={}", s, sz);\n'
            '}\n',
            'sum=42 bits=64',
        ),
        (
            'include std;\n'
            'proc main() {\n'
            '    var data: [int] = [1, 2, 3];\n'
            '    if (data[1] == 2) {\n'
            '        std::print(data);\n'
            '    } else {\n'
            '        std::print("fail");\n'
            '    }\n'
            '}\n',
            '1 2 3',
        ),
        (
            'include std;\n'
            'proc fact(n: int): int {\n'
            '    if (n <= 1) { return 1; }\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'proc main() {\n'
            '    std::println("5!={}", fact(5));\n'
            '}\n',
            '5!=120\n',
        ),
    ],
}

bad = {
    'xvr79013': (
        'include std;\n'
        'proc greet() {\n'
        '    var x: int = "not_an_int";\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'xvr79013',
        'qjs',
        ['--std', '--script', '/tools/exp79013a_xvr79013.js'],
        tests['xvr79013'],
        'github.com/xvrlang/xvr',
    )
