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
    t = Source(f'* Schoonschip relay\nT {_qstr(pre)}, "{D}", {_qstr(post)};\n*END\n')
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


wrap = {'schoonschip60017': emit}
labels = {
    'schoonschip60017': [
        'Schoonschip',
        'Veltman 1963 symbolic physics algebra system / QuickJS',
    ]
}
tests = [
    ('S x, y;\nZ R = (x + y)^2 - (x - y)^2;\nP R;\n*END\n', 'R = 4*x*y\n'),
    ('S m;\nV p;\nZ E = (p.p + m^2)*(p.p - m^2);\nID p.p = m^2 + 1;\nP E;\n*END\n', 'E = 2*m^2 + 1\n'),
    ('I mu, nu;\nZ T = TRACE(g(mu), g(nu)) * d_(mu, nu);\nID d_(mu, nu)^2 = 4;\nP T;\n*END\n', 'T = 16\n'),
    (emit('cas:' + D).replace(D, 'cern'), 'cas:cern'),
]
bad = {
    'schoonschip60017': [
        'S x;\nZ R = x;\nID x + 1 = 2;\n*END\n',
        'Z R = (x + 1;\n*END\n',
        'P MISSING;\n*END\n',
    ]
}


def register(reg):
    reg(
        'schoonschip60017',
        'qjs',
        ['--std', '--script', '/tools/exp60017d_schoonschip.js'],
        tests,
        'en.wikipedia.org/wiki/Schoonschip',
    )
