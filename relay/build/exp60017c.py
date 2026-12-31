import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"':
            out.append('\\"')
        elif c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127:
            out.append('\\x%02x' % ord(c))
        else:
            out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(f'write({_qstr(pre)}, "{D}", {_qstr(post)});\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return (
        f"const d='{D}';\n"
        f"std.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return (
        f"d='{D}'\n"
        f"print({repr(s)}.replace({repr(mark)},d),end='')\n"
    )


wrap = {'jacal60017': emit}
labels = {
    'jacal60017': [
        'JACAL',
        'GNU / Aubrey Jaffer symbolic algebra infix system / QuickJS',
    ]
}
tests = [
    ('factor(120);', 'e0: 2^3*3*5\n'),
    ('f(x) : (x + 1)^3; diff(f(x), x);', 'e0: 3*x^2 + 6*x + 3\n'),
    ('det([[x, 2], [3, x + 1]]) | x = 5;', 'e0: 24\n'),
    (emit('sym:' + D).replace(D, 'ok'), 'sym:ok'),
]
bad = {
    'jacal60017': [
        '1 / (x - x);',
        'factor(1 + x;',
        'unknownfn(42);',
    ]
}


def register(reg):
    reg(
        'jacal60017',
        'qjs',
        ['--std', '--script', '/tools/exp60017c_jacal.js'],
        tests,
        'groups.csail.mit.edu/mac/users/jaffer/JACAL.html',
    )
