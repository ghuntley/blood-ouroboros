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
            'WRITE("' + a.translate(_STR_TRANS) + '")\n'
            'WRITE("' + D + '")\n'
            'WRITE("' + b.translate(_STR_TRANS) + '")\n'
        )
    else:
        body = 'WRITE("' + raw.translate(_STR_TRANS) + '")\n'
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
    'ppl60014': ['Polymorphic Programming Language', 'Harvard extensible polymorphic language (Standish) / CPython WASI'],
}

wrap = {'ppl60014': emit}

bad = [
    'PRINT UNKNOWN_VAR\n',            # unbound variable
    'PRINT [1, 2] + [1, 2, 3]\n',     # polymorphic vector length mismatch
    'PRINT 1 / 0\n',                  # division by zero
]

_tests = [
    (
        'DATA PAIR = [FIRST, SECOND]\n'
        '$ADD2(X, Y); RETURN(X + Y) $\n'
        'A <- [1, 2, 3]\n'
        'B <- [4, 5, 6]\n'
        'PRINT ADD2(A, B)\n'
        'P <- PAIR(10, 20)\n'
        'PRINT P.FIRST + P.SECOND\n',
        '[5, 7, 9]\n30\n',
    ),
    (
        'S <- "PPL"\n'
        'WRITE(S + "!" * 2)\n',
        'PPL!!',
    ),
    (
        'SUM <- 0\n'
        'FOR I <- 1 TO 5 DO\n'
        '  SUM <- SUM + I * 2\n'
        'END\n'
        'PRINT SUM\n',
        '30\n',
    ),
]


def register(reg):
    reg(
        'ppl60014',
        'python',
        ['-B', '/tools/exp60014f.py', 'ppl60014'],
        _tests,
        'en.wikipedia.org/wiki/Polymorphic_Programming_Language',
    )
