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
            'MODULE Main;\n'
            'SYMBOL Main, Seq, Write;\n'
            'RULE\n'
            '  Main => *Seq(*Write("' + a.translate(_STR_TRANS) + '"), '
            '*Seq(*Write("' + D + '"), *Write("' + b.translate(_STR_TRANS) + '")));\n'
            'ENDMODULE\n'
        )
    else:
        body = (
            'MODULE Main;\n'
            'SYMBOL Main, Write;\n'
            'RULE\n'
            '  Main => *Write("' + raw.translate(_STR_TRANS) + '");\n'
            'ENDMODULE\n'
        )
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
    'dactl61025': ['DACTL', 'Declarative Alvey Compiler Target Language (term graph rewriting) / QuickJS'],
}

wrap = {'dactl61025': emit}

bad = [
    'RULE\n  Main => *Missing(1);\n',
    'RULE\n  Main => *Div(1, 0);\n',
    'RULE\n  Main => *Write("unterminated);\n',
]

_tests = [
    (
        'MODULE Fact;\n'
        'SYMBOL Main, Fact;\n'
        'RULE\n'
        '  Fact(0) => 1;\n'
        '  Fact(n:Int) => *Mul(n, *Fact(*Sub(n, 1)));\n'
        '  Main => *Print(*Fact(5));\n'
        'ENDMODULE\n',
        '120\n',
    ),
    (
        'MODULE Share;\n'
        'SYMBOL Main, Same, Pair;\n'
        'RULE\n'
        '  Same(Pair(x, x)) => "shared";\n'
        '  Same(Pair(x, y)) => "distinct";\n'
        '  Main => *Write(*Same(Pair(z, z))) where z = 7;\n'
        'ENDMODULE\n',
        'shared',
    ),
    (
        'MODULE ListSum;\n'
        'SYMBOL Main, Sum, Cons, Nil;\n'
        'RULE\n'
        '  Sum(Nil) => 0;\n'
        '  Sum(Cons(h, t)) => *Add(h, *Sum(t));\n'
        '  Main => *Write(*Sum(Cons(10, Cons(20, Cons(12, Nil)))));\n'
        'ENDMODULE\n',
        '42',
    ),
]


def register(reg):
    reg(
        'dactl61025',
        'qjs',
        ['--std', '--script', '/tools/exp61025b_dactl61025.js'],
        _tests,
        'link.springer.com/chapter/10.1007/3-540-19101-1_22',
    )
