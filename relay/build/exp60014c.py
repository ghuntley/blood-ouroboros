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
            'write("' + a.translate(_STR_TRANS) + '")\n'
            'write("' + D + '")\n'
            'write("' + b.translate(_STR_TRANS) + '")\n'
        )
    else:
        body = 'write("' + raw.translate(_STR_TRANS) + '")\n'
    s = Source(body)
    s.raw = raw
    return s


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z14M__'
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
    mark = '__Z14M__'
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
    'npl60014': ['NPL', 'Burstall-Darlington pattern-matching functional language / QuickJS'],
}

wrap = {'npl60014': emit}

bad = [
    'f(0) <= 1\n? f(1)\n',                # non-exhaustive pattern match
    '? unknown_fn(3)\n',                  # undefined function
    'f(x) <= "unterminated\n',            # syntax error
]

_tests = [
    (
        'fib(0) <= 1\n'
        'fib(1) <= 1\n'
        'fib(n+2) <= fib(n+1) + fib(n)\n'
        '? fib(7)\n',
        '21\n',
    ),
    (
        'append(nil, y) <= y\n'
        'append(x::xs, y) <= x :: append(xs, y)\n'
        'setofeven(X) <= <: x : x in X & even(x) :>\n'
        '? setofeven(append([1, 2, 3], [4, 5, 6]))\n',
        '[2, 4, 6]\n',
    ),
    (
        'sqsum(x, y) <= a + b where a = x * x, b = y * y\n'
        '? sqsum(3, 4)\n',
        '25\n',
    ),
]


def register(reg):
    reg(
        'npl60014',
        'qjs',
        ['--std', '--script', '/tools/exp60014c_npl60014.js'],
        _tests,
        'pldb.io/concepts/npl-lang.html',
    )
