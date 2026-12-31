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


def _escape_eol_str(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '"' + _escape_eol_str(left) + D + _escape_eol_str(right) + '".print();\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'epsilon77040': ['epsilon', 'Eclipse Epsilon Object Language (EOL) imperative/OCL model-management language (operations, @cached, $pre/$post, collections) / QuickJS WASI'],
}

wrap = {'epsilon77040': emit}

tests = {
    'epsilon77040': [
        (
            '"1".test();\n'
            '1.test();\n\n'
            'operation String test() {\n'
            '    (self + " is a string").println();\n'
            '}\n\n'
            'operation Integer test() {\n'
            '    (self + " is an integer").println();\n'
            '}\n\n'
            '"ignored".println();\n',
            '1 is a string\n1 is an integer\n',
        ),
        (
            '10.fibonacci().println();\n'
            '2.add(3).println();\n\n'
            '@cached\n'
            'operation Integer fibonacci() : Integer {\n'
            '    if (self = 1 or self = 0) {\n'
            '        return 1;\n'
            '    } else {\n'
            '        return (self - 1).fibonacci() + (self - 2).fibonacci();\n'
            '    }\n'
            '}\n\n'
            '$pre i > 0\n'
            '$post _result > self\n'
            'operation Integer add(i : Integer) : Integer {\n'
            '    return self + i;\n'
            '}\n',
            '89\n5\n',
        ),
        (
            'var nums = 1.to(6).select(n | n.mod(2) = 0);\n'
            'var total = 0;\n'
            'for (x in nums) {\n'
            '    total = total + x * x;\n'
            '}\n'
            '(nums.concat(",") + ":" + total + ":" + 42.toHex()).println();\n',
            '2,4,6:56:2a\n',
        ),
    ],
}

bad = {
    'epsilon77040': (
        '1.add(-1);\n\n'
        '$pre i > 0\n'
        'operation Integer add(i : Integer) : Integer {\n'
        '    return self + i;\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'epsilon77040',
        'qjs',
        ['--std', '--script', '/tools/exp77040b_epsilon77040.js'],
        tests['epsilon77040'],
        'https://www.eclipse.org/epsilon/doc/eol/',
    )
