D = '__INSERT_TABLE__'


class Source(str):
    pass


_HEADER = (
    '@$;~\n'
    'EMIT @\n'
    '@1~\n'
    '$\n'
    'NL!\n'
    '\n'
    '$\n'
    'CR!\n'
    '@#(13)~\n'
    '$\n'
    'TILDE!\n'
    '@#(126)~\n'
    '$\n'
    ';\n'
)


def _simcmp_lines(s):
    lines = s.split('\n')
    out = []
    for idx, ln in enumerate(lines):
        segs = ln.split('\r')
        for si, seg in enumerate(segs):
            if seg.endswith('~'):
                head = seg[:-1]
                if head:
                    out.append('EMIT ' + head + '\n')
                out.append('TILDE!\n')
            elif seg:
                out.append('EMIT ' + seg + '\n')
            if si < len(segs) - 1:
                out.append('CR!\n')
        if idx < len(lines) - 1:
            out.append('NL!\n')
    return ''.join(out)


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            _HEADER
            + _simcmp_lines(a)
            + 'EMIT ' + D + '\n'
            + _simcmp_lines(b)
        )
    else:
        body = _HEADER + _simcmp_lines(raw)
    s = Source(body)
    s.raw = raw
    return s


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
    'simcmp63022': ['SIMCMP', 'Orgass & Waite bootstrapping template macro processor / QuickJS'],
}

wrap = {'simcmp63022': emit}

bad = [
    '@@;~\n',                              # flag line without end-of-defs marker
    '@$;~\nUNCLOSED @\n@1\n',              # unterminated macro definition
    '@$;~\nDIV @ @\n@/( @1 , @2 )\n$\n;\nDIV 5 0\n',  # division by zero in macro arithmetic
]

_tests = [
    (
        '@$;~\n'
        'SET @ = @ + @\n'
        'LOAD @1\n'
        'ADD @2\n'
        'ADD @3\n'
        'STORE @1\n'
        '$\n'
        ';\n'
        'SET X = Y + Z\n',
        'LOAD X\nADD Y\nADD Z\nSTORE X\n',
    ),
    (
        '@$;~\n'
        'INC @\n'
        '@+(@1,1)~\n'
        '$\n'
        ';\n'
        'INC 41\n',
        '42',
    ),
    (
        '@$;~\n'
        'WRAP @ @\n'
        '[@1:@2]\n'
        '$\n'
        'DOUBLE @\n'
        'WRAP @1 @1\n'
        '$\n'
        ';\n'
        'DOUBLE hi\n',
        '[hi:hi]\n',
    ),
]


def register(reg):
    reg(
        'simcmp63022',
        'qjs',
        ['--std', '--script', '/tools/exp63022a_simcmp63022.js'],
        _tests,
        'en.wikipedia.org/wiki/STAGE2_(macro_processor)',
    )
