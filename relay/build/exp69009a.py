# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = 'SELECT "' + _esc(a) + '" ++ "' + D + '" ++ "' + _esc(b) + '";\n'
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'edgeql69009': ['EdgeQL', 'EdgeDB / Gel composable object-relational graph query language / QuickJS'],
}

wrap = {
    'edgeql69009': emit,
}

tests = [
    (
        'TYPE Movie {\n'
        '  property title -> str;\n'
        '  property year -> int64;\n'
        '}\n'
        'INSERT Movie { title := "Dune", year := 2021 };\n'
        'INSERT Movie { title := "Blade Runner", year := 1982 };\n'
        'SELECT Movie { title, year } FILTER .year > 2000 ORDER BY .year DESC;\n',
        '[{"title":"Dune","year":2021}]\n',
    ),
    (
        'WITH nums := {1, 2, 3, 4}\n'
        'SELECT (FOR x IN nums UNION (x * x));\n',
        '[1,4,9,16]\n',
    ),
    (
        'WITH base := {10, 20, 30}\n'
        'SELECT (total := sum(base), n := count(base));\n',
        '[{"total":60,"n":3}]\n',
    ),
    (
        emit('eq\t"\n__INSERT_TABLE__\nok').replace(D, 'EQL'),
        'eq\t"\nEQL\nok',
    ),
]

bad = [
    'SELECT MissingType.foo;\n',
    'SELECT 1 / 0;\n',
    'INSERT Movie { title := "unclosed\n',
]


def register(reg):
    reg('edgeql69009', 'qjs', ['--std', '--script', '/tools/exp69009a_edgeql.js'], tests, 'https://www.edgedb.com/docs/edgeql')
