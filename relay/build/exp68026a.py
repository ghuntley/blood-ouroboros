import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _push_num(n):
    if 0 <= n <= 9:
        return str(n)
    q, r = divmod(n, 9)
    s = f'{_push_num(q)}9*'
    if r:
        s += f'{r}+'
    return s


def _emit_chunk(s):
    out = []
    buf = []
    for c in s:
        o = ord(c)
        if c in ('"', '\n', '\r', '\t') or o < 32 or o >= 127:
            if buf:
                out.append('"' + ''.join(buf) + '"~?0=#|,?0=#@]')
                buf = []
            out.append(_push_num(o) + ',')
        else:
            buf.append(c)
    if buf:
        out.append('"' + ''.join(buf) + '"~?0=#|,?0=#@]')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        _emit_chunk(pre)
        + f'"{D}"~?0=#|,?0=#@]'
        + _emit_chunk(post)
        + '_'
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


wrap = {'magistack68026': emit}
labels = {
    'magistack68026': [
        'MagiStack',
        'Katrina Scialdone 1D stack language v1.2 (string mode ", reverse ~, skip #/@/[/]/|) / QuickJS',
    ]
}
tests = [
    ('"Hello, world!"~|,?0=#@_', 'Hello, world!'),
    ('67*.67*2+._', '4244'),
    ('5|:.1-::0=#@|$_', '54321'),
    (emit('magistack:' + D).replace(D, 'ok'), 'magistack:ok'),
]
bad = {
    'magistack68026': [
        '"unterminated',
        '10/_',
        ',_',
    ]
}


def register(reg):
    reg(
        'magistack68026',
        'qjs',
        ['--std', '--script', '/tools/exp68026a_magistack.js'],
        tests,
        'esolangs.org/wiki/MagiStack',
    )
