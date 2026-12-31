D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({
    '\\': '\\\\',
    '{': '\\{',
    '}': '\\}',
    '@': '\\@',
    '$': '\\$',
    ';': '\\;',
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
    t = Source('\\A=@out{' + raw.translate(_ESC) + '}@end\n')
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
    'gema64028': ['Gema', 'General-purpose pattern-matching macro processor: domains, wildcards (*, \\d, \\i), \\A/\\Z anchors, @out/@set/@var/@add / CPython WASI'],
}

wrap = {'gema64028': emit}

bad = [
    'badrulewithoutequals',
    '\\A=@out{unclosed',
    '\\A=@missingfn{abc}',
]

_TESTS = [
    (
        'greet:hello \\i=Hi $1!\n'
        '\\A=@out{@greet{hello Gema, hello World}\\n}@end\n',
        'Hi Gema!, Hi World!\n',
    ),
    (
        'sum:\\d=@set{acc;@add{${acc};$0}}\n'
        '\\A=@set{acc;0}@sum{10 20 12}@out{sum=@var{acc}\\n}@end\n',
        'sum=42\n',
    ),
    (
        'norm:foo=BAR\n'
        'norm:\\i=@upcase{$1}\n'
        '\\A=@out{@norm{foo baz}}@end\n',
        'BAR BAZ',
    ),
    (
        '\\A=@out{len=@length{abcdef},sub=@substr{abcdef;2;3}}@end\n',
        'len=6,sub=cde',
    ),
]


def register(reg):
    reg(
        'gema64028',
        'python',
        ['-B', '/tools/exp64028c.py', 'gema64028'],
        _TESTS,
        'gema.sourceforge.net/',
    )
