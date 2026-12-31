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


def _escape_clawn_str(s):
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
        raise ValueError('Clawn print() requires trailing newline')
    left, right = raw.split(D)
    right_body = right[:-1]
    prog = 'print("' + _escape_clawn_str(left) + D + _escape_clawn_str(right_body) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'clawn77025': [
        'Clawn',
        'Polymorphic statically-typed language (blocks, if/repeat expressions, refer/access, structure, union/match, requirement) / QuickJS WASI',
    ],
}

wrap = {'clawn77025': emit}

tests = {
    'clawn77025': [
        (
            'x = 100\n'
            'message = if x == 100\n'
            '{\n'
            '    print("x is 100.")\n'
            '    => "OK."\n'
            '} else\n'
            '{\n'
            '    => "Something went wrong."\n'
            '}\n'
            'print(message)\n'
            'result = repeat count:count<3\n'
            '{\n'
            '    print("count: " + int_to_str(count))\n'
            '    => count\n'
            '}\n'
            'print(int_to_str(result))\n',
            'x is 100.\nOK.\ncount: 0\ncount: 1\ncount: 2\n2\n',
        ),
        (
            'function id(v)\n'
            '{\n'
            '    return v\n'
            '}\n'
            'id(0)\n'
            'print(id("abc"))\n'
            'fn = id\n'
            'print(float_to_str(fn(0.1)))\n'
            'val = "value"\n'
            'r = refer val\n'
            'print(access r)\n',
            'abc\n0.100000\nvalue\n',
        ),
        (
            'structure S\n'
            '{\n'
            '    width\n'
            '    height\n'
            '}\n'
            'requirement HasWidth\n'
            '{\n'
            '    has: width: RealNumber\n'
            '}\n'
            'function get_w(obj:HasWidth)\n'
            '{\n'
            '    return obj.width\n'
            '}\n'
            'inst = S{width: 10.0, height: 2.5}\n'
            'print(float_to_str(get_w(inst)))\n'
            'union U\n'
            '{\n'
            '    A\n'
            '    B\n'
            '}\n'
            'u = U#A(7)\n'
            'u = U#B("done")\n'
            'out = match u\n'
            '{\n'
            '    A => {\n'
            '        => int_to_str(u.A)\n'
            '    }\n'
            '    B => {\n'
            '        => u.B\n'
            '    }\n'
            '}\n'
            'print(out)\n',
            '10.000000\ndone\n',
        ),
        (
            'function fib(n)\n'
            '{\n'
            '    if n <= 1\n'
            '    {\n'
            '        return n\n'
            '    }\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'ans = {\n'
            '    => fib(7)\n'
            '    print("ready")\n'
            '}\n'
            'print("fib=" + int_to_str(ans))\n',
            'ready\nfib=13\n',
        ),
    ],
}

bad = {
    'clawn77025': (
        'requirement HasWidth\n'
        '{\n'
        '    has: width: RealNumber\n'
        '}\n'
        'function f(x:HasWidth)\n'
        '{\n'
        '    return x.width\n'
        '}\n'
        'f(0)\n'
    ),
}


def register(reg):
    reg(
        'clawn77025',
        'qjs',
        ['--std', '--script', '/tools/exp77025a_clawn77025.js'],
        tests['clawn77025'],
        'https://pldb.io/concepts/clawn.html',
    )
