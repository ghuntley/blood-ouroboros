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


def _escape_c_str(s):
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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('neutron-language io::print() requires a trailing newline')
    body = raw[:-1]
    left, right = body.split(D)
    prog = 'import "io";\nio::print("' + _escape_c_str(left) + D + _escape_c_str(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'neutron79057': ['neutron-language', 'Neutron Programming Language (C/Python-inspired, import "io"/"types", while/if-else if/else, lists) / QuickJS WASI'],
}

wrap = {'neutron79057': emit}

tests = {
    'neutron79057': [
        (
            'import "io";\n'
            'import "types";\n'
            'n = types::to_int("6");\n'
            'i = 1;\n'
            'acc = 1;\n'
            'while (i <= n) {\n'
            '  acc = acc * i;\n'
            '  if (i == 3) {\n'
            '    io::print("mid");\n'
            '  } else if (i > 5) {\n'
            '    io::print("done");\n'
            '  }\n'
            '  i = i + 1;\n'
            '}\n'
            'io::print(acc);\n',
            'mid\ndone\n720\n',
        ),
        (
            'import "io";\n'
            'import "types";\n'
            'vals = [10, 20, 35, 40];\n'
            'idx = 0;\n'
            'total = 0;\n'
            'while (idx < len(vals)) {\n'
            '  v = vals[idx];\n'
            '  if (v % 20 == 0) {\n'
            '    total = total + v;\n'
            '  } else if (v < 15) {\n'
            '    total = total + types::to_int("5");\n'
            '  } else {\n'
            '    total = total + 1;\n'
            '  }\n'
            '  idx = idx + 1;\n'
            '}\n'
            'io::print("sum=" + types::to_str(total));\n',
            'sum=66\n',
        ),
        (
            'import "io";\n'
            'a = 48;\n'
            'b = 18;\n'
            'while (b != 0) {\n'
            '  t = a % b;\n'
            '  a = b;\n'
            '  b = t;\n'
            '}\n'
            'io::print(a);\n',
            '6\n',
        ),
    ],
}

bad = {
    'neutron79057': 'io::print("missing import");\n',
}


def register(reg):
    reg(
        'neutron79057',
        'qjs',
        ['--std', '--script', '/tools/exp79057a_neutron79057.js'],
        tests['neutron79057'],
        'https://github.com/the-neutron-foundation/neutron-language',
    )
