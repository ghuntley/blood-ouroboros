import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('""')
        elif c == '#': out.append('#(#)')
        elif c == '\n': out.append('#(lf)')
        elif c == '\r': out.append('#(cr)')
        elif c == '\t': out.append('#(tab)')
        elif ord(c) < 32 or ord(c) >= 127: out.append('#(%04x)' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'let\n'
        f'  pre = {_qstr(pre)},\n'
        f'  tbl = "{D}",\n'
        f'  post = {_qstr(post)}\n'
        f'in\n'
        f'  pre & tbl & post\n'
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


wrap = {'mformula69006': emit}
labels = {
    'mformula69006': [
        'M Formula language',
        'Microsoft Power Query M functional formula language (let..in, each, records, List/Text) / QuickJS',
    ]
}
tests = [
    (
        'let\n'
        '  nums = {1, 2, 3, 4, 5},\n'
        '  evens = List.Select(nums, each _ / 2 * 2 = _),\n'
        '  sq = List.Transform(evens, each _ * _),\n'
        '  total = List.Sum(sq)\n'
        'in\n'
        '  "SUMSQ=" & Number.ToText(total)\n',
        'SUMSQ=20',
    ),
    (
        'let\n'
        '  rows = { [k = "a", v = 10], [k = "b", v = 32] },\n'
        '  vals = List.Transform(rows, each [v]),\n'
        '  names = Text.Combine(List.Transform(rows, each [k]), ",")\n'
        'in\n'
        '  names & ":" & Text.From(List.Sum(vals))\n',
        'a,b:42',
    ),
    (
        'let\n'
        '  add = (x, y) => if x > y then x + y else y * 2\n'
        'in\n'
        '  Text.Upper("ok") & "=" & Text.From(add(3, 5))\n',
        'OK=10',
    ),
    (emit('mformula:' + D).replace(D, 'ok'), 'mformula:ok'),
]
bad = {
    'mformula69006': [
        'let x = 1 / 0 in x\n',
        'let r = [a = 1] in r[missing]\n',
        '"a" & 1\n',
    ]
}


def register(reg):
    reg(
        'mformula69006',
        'qjs',
        ['--std', '--script', '/tools/exp69006a_mformula.js'],
        tests,
        'docs.microsoft.com/en-us/powerquery-m',
    )
