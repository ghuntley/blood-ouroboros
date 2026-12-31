D = '__INSERT_TABLE__'


class Source(str):
    pass


_STR_TRANS = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": '\\x27',
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            'subr Main() {\n'
            '  Write("' + a.translate(_STR_TRANS) + '");\n'
            '  Write("' + D + '");\n'
            '  Write("' + b.translate(_STR_TRANS) + '");\n'
            '}\n'
        )
    else:
        body = 'subr Main() {\n  Write("' + raw.translate(_STR_TRANS) + '");\n}\n'
    s = Source(body)
    s.raw = raw
    return s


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
    'trilogy63000': ['Trilogy', 'Paul Voda constraint logic language (pred/proc/subr) / QuickJS'],
}

wrap = {'trilogy63000': emit}

bad = [
    # pred cannot use mutable assignment ':='
    'pred Bad(x: nat) { x := 1; }\nsubr Main() { Bad(1); }\n',
    # proc cannot call subr (I/O)
    'subr Io() { Write("x"); }\nproc P() { Io(); }\nsubr Main() { P(); }\n',
    # nat domain violation (negative)
    'subr Main() { var n: nat := 0 - 1; Write(n); }\n',
]

_tests = [
    (
        'pred PairSum(n: nat, out a: nat, out b: nat) {\n'
        '  a in 2..n;\n'
        '  b in 2..n;\n'
        '  a * b = n;\n'
        '  a < b;\n'
        '}\n'
        'subr Main() {\n'
        '  var x: nat := 0;\n'
        '  var y: nat := 0;\n'
        '  PairSum(15, x, y);\n'
        '  Write(x, ",", y);\n'
        '}\n',
        '3,5',
    ),
    (
        'proc SumUp(n: nat, out r: nat) {\n'
        '  var i: nat := 1;\n'
        '  r := 0;\n'
        '  while i <= n {\n'
        '    r := r + i;\n'
        '    i := i + 1;\n'
        '  }\n'
        '}\n'
        'subr Main() {\n'
        '  var total: nat := 0;\n'
        '  SumUp(6, total);\n'
        '  Writeln(total);\n'
        '}\n',
        '21\n',
    ),
    (
        'pred Even(n: nat) { n mod 2 = 0; }\n'
        'subr Main() {\n'
        '  if Even(8) then Write("even") else Write("odd");\n'
        '}\n',
        'even',
    ),
]


def register(reg):
    reg(
        'trilogy63000',
        'qjs',
        ['--std', '--script', '/tools/exp63000a_trilogy63000.js'],
        _tests,
        'foldoc.org/Trilogy',
    )
