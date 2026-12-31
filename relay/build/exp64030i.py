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
        f'{_qstr(pre)} ++ "{D}" ++ {_qstr(post)}\n'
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


wrap = {'curv64030': emit}
labels = {
    'curv64030': [
        'curv',
        'Curv pure functional expression language (let..in, where, ++, lambdas, lists) / Python WASM',
    ]
}
tests = [
    (
        'let\n'
        '  fact n = if n <= 1 then 1 else n * fact (n - 1);\n'
        'in\n'
        '  "5!=" ++ string (fact 5)\n',
        '5!=120',
    ),
    (
        'sum (for (x in 1..4) x * x)\n',
        '30',
    ),
    (
        '(char [67, 85, 82, 86]) ++ ":" ++ string (count xs) where (\n'
        '  xs = [10, 20, 30];\n'
        ')\n',
        'CURV:3',
    ),
    (emit('curv:' + D).replace(D, 'ok'), 'curv:ok'),
]
bad = {
    'curv64030': [
        'unknown_ident + 1\n',
        '1 / 0\n',
        '"a" ++ 1\n',
    ]
}


def register(reg):
    reg(
        'curv64030',
        'python',
        ['-B', '/tools/exp64030i.py', 'curv64030'],
        tests,
        'github.com/curv3d/curv',
    )
