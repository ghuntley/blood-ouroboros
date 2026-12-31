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


def _escape_glms_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\a': out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit_glms(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('GLMS print() appends a trailing LF; raw must end with \\n')
    body = raw[:-1]
    left, right = body.split(D)
    prog = 'print("' + _escape_glms_dq(left) + D + _escape_glms_dq(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'glms77033': [
        'GLMS',
        'Sebastian Karlsson Generalized Linear Model Script (vec2/vec3/vec4, dot/cross/lerp/clamp, struct, arrow map, template strings) / QuickJS WASI',
    ],
}

wrap = {'glms77033': emit_glms}

tests = {
    'glms77033': [
        (
            '// Vectors, lerp, and clamp from spec\n'
            'vec3 a = vec3(1, 0, 0);\n'
            'vec3 b = vec3(0, 1, 0);\n'
            'vec3 c = cross(a, b);\n'
            'print(c);\n'
            'number z = lerp(25.012, 98.241, 0.1);\n'
            'print(z);\n'
            'number v = clamp(2312.0, 0.0, 1.0);\n'
            'print(v);\n',
            'vec3(0.000000, 0.000000, 1.000000)\n32.334900\n1.000000\n',
        ),
        (
            '// Structs, arrow map, and template strings\n'
            'typedef struct {\n'
            '  number age;\n'
            '  string name;\n'
            '} Person;\n'
            'Person p = Person(33, "John Doe");\n'
            'string greeting = `hello ${p.name}`;\n'
            'array arr = [1, 2, 3];\n'
            'array mapped = arr.map((number v) => v * 2);\n'
            'print(p.age);\n'
            'print(greeting);\n'
            'print(mapped);\n',
            '33.000000\nhello John Doe\n[2.000000, 4.000000, 6.000000]\n',
        ),
        (
            '// Control flow and dot product\n'
            'number sum = 0;\n'
            'for (number i = 1; i <= 4; i += 1) {\n'
            '  sum += i;\n'
            '}\n'
            'print(dot(vec3(2, 3, 4), vec3(1, 0, sum)));\n',
            '42.000000\n',
        ),
    ],
}

bad = {
    'glms77033': 'number x = 1 + unknown_var;\nprint(x);\n',
}


def register(reg):
    reg(
        'glms77033',
        'qjs',
        ['--std', '--script', '/tools/exp77033b_glms77033.js'],
        tests['glms77033'],
        'https://github.com/sebbekarlsson/glms',
    )
