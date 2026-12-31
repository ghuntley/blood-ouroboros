D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    '\0': '\\0',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = dict(_JS_TRANS)


def emit(raw):
    t = Source('Main(String* args) {\n  Print("' + raw.translate(_ESC) + '");\n}\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "const d='"
        + D
        + "';std.out.puts('"
        + a.translate(_JS_TRANS)
        + mark
        + b.translate(_JS_TRANS)
        + "'.split('"
        + mark
        + "').join(d));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z30M__'
    while mark in t:
        mark += 'M'
    a, b = t.split(D)
    return (
        "d='"
        + D
        + "';print('"
        + a.translate(_PY_TRANS)
        + mark
        + b.translate(_PY_TRANS)
        + "'.replace('"
        + mark
        + "',d),end='')\n"
    )


labels = {
    'cell64028': ['Cell', 'Pure functional/relational language: pure functions vs procedures, Main(String* args), Print, records, tagged values, & / QuickJS'],
}

wrap = {'cell64028': emit}

bad = [
    'String impure(String s) { Print(s); return s; }\nMain(String* args) { }\n',
    'Int f(Int x) = x + 1;\n',
    'Main(String* args) { Print("unclosed); }\n',
]

_TESTS = [
    (
        'Int fact(Int n) {\n'
        '  if (n <= 1) return 1;\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        'Main(String* args) {\n'
        '  Print("fact=" & _str_(fact(6)) & "\\n");\n'
        '}\n',
        'fact=720\n',
    ),
    (
        'type Pair = (x: Int, y: Int);\n'
        'Int dot(Pair p) = p.x * 10 + p.y;\n'
        'Main(String* args) {\n'
        '  rec = (x: 4, y: 2);\n'
        '  Print(:ok(dot(rec)));\n'
        '}\n',
        ':ok(42)',
    ),
    (
        'Main(String* args) {\n'
        '  acc = 0;\n'
        '  for (i = 1..5) { acc = acc + i; }\n'
        '  Print("sum=" & _str_(acc) & ";" & ("ab" * 3));\n'
        '}\n',
        'sum=15;ababab',
    ),
    (
        'LogSum(Int* xs) {\n'
        '  s = 0;\n'
        '  for (v <- xs) { s = s + v; }\n'
        '  Print(s);\n'
        '}\n'
        'Main(String* args) {\n'
        '  LogSum([10, 20, 30]);\n'
        '}\n',
        '60',
    ),
]


def register(reg):
    reg(
        'cell64028',
        'qjs',
        ['--std', '--script', '/tools/exp64028f_cell64028.js'],
        _TESTS,
        'github.com/cell-lang/compiler',
    )
