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
        f'define emit(t) =>>\n'
        f'  _print({_qstr(pre)});\n'
        f'  _print(t);\n'
        f'  _print({_qstr(post)})\n'
        f'enddefine;\n'
        f'emit("{D}");\n'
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


wrap = {'ginger61026': emit}
labels = {
    'ginger61026': [
        'Ginger',
        'Stephen Leach Ginger Common Syntax dynamic language / QuickJS',
    ]
}
tests = [
    ('val total := 0;\nfor p in [2, 3, 5, 7] do\n  total := total + p * 2;\nendfor;\ntotal.println;\n', '34\n'),
    ('define fib(n) =>>\n  if n <= 1 then return n; else return fib(n - 1) + fib(n - 2); endif\nenddefine;\n(fib(8) + 1).print;\n', '22'),
    ('val v := [10, 20, 30];\n(v[2] + v.length) =: res;\nres.print;\n', '23'),
    (emit('gng:' + D).replace(D, 'ok'), 'gng:ok'),
]
bad = {
    'ginger61026': [
        'define f(x) =>> x + 1;',
        'missing_var.println;',
        '1 / 0;',
    ]
}


def register(reg):
    reg(
        'ginger61026',
        'qjs',
        ['--std', '--script', '/tools/exp61026d_ginger.js'],
        tests,
        'github.com/Spicery/ginger',
    )
