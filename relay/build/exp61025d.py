D = '__INSERT_TABLE__'


class Source(str):
    pass


_STR_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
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
            ":- write('" + a.translate(_STR_TRANS) + "'),\n"
            "   write('" + D + "'),\n"
            "   write('" + b.translate(_STR_TRANS) + "').\n"
        )
    else:
        body = ":- write('" + raw.translate(_STR_TRANS) + "').\n"
    s = Source(body)
    s.raw = raw
    return s


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    mark = '__Z25M__'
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
    mark = '__Z25M__'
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
    'hclp61025': ['HCLP', 'Hierarchical Constraint Logic Programming (Borning et al.) / CPython WASI'],
}

wrap = {'hclp61025': emit}

bad = [
    ':- required X = 1, required X = 2.\n',
    ':- missing_pred(1).\n',
    ':- X is 1 / 0.\n',
]

_tests = [
    (
        'anchor_layout(X, Y) :-\n'
        '  required X + Y = 10,\n'
        '  strong X = 4,\n'
        '  weak Y = 99.\n'
        ":- anchor_layout(X, Y), write(X), write(','), write(Y).\n",
        '4,6',
    ),
    (
        'stay(A, B) :-\n'
        '  required 2 * A = B,\n'
        '  medium A = 5,\n'
        '  weak B = 3.\n'
        ':- stay(A, B), writeln(B).\n',
        '10\n',
    ),
    (
        'fact(0, 1).\n'
        'fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
        ':- fact(5, R), write(R).\n',
        '120',
    ),
]


def register(reg):
    reg(
        'hclp61025',
        'python',
        ['-B', '/tools/exp61025d.py', 'hclp61025'],
        _tests,
        'cs.washington.edu/research/constraints/hclp',
    )
