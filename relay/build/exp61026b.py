import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'Def emit AS concat o [#{_qstr(pre)}, id, #{_qstr(post)}];\n'
        f'write(emit : "{D}");\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'ifp61026': emit}
labels = {
    'ifp61026': [
        'IFP',
        'Arch Robison Illinois Functional Programming combinator language / Python',
    ]
}
tests = [
    ('Def ave div o [\\/+, length];\nave : <10, 20, 30, 40>;', '25\n'),
    ('Def IP /+ o aa * o trans;\nIP : <<1, 2, 3>, <4, 5, 6>>;', '32\n'),
    ('Def fact (eq o [id, #0] -> #1 ; * o [id, fact o - o [id, #1]]);\nfact : 5;', '120\n'),
    (emit('ifp:' + D).replace(D, 'fp'), 'ifp:fp'),
]
bad = {
    'ifp61026': [
        'div : <1, 0>;',
        'missing_fn : 5;',
        'Def bad [1, 2',
    ]
}


def register(reg):
    reg(
        'ifp61026',
        'python',
        ['-B', '/tools/exp61026b.py', 'ifp61026'],
        tests,
        'foldoc.org/IFP',
    )
