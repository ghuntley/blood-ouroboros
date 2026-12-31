D = '__INSERT_TABLE__'


class Source(str):
    pass


def _force_writes(s):
    out = []
    lines = s.split('\n')
    for idx, ln in enumerate(lines):
        has_nl = idx < len(lines) - 1
        parts = []
        cur = []
        for ch in ln:
            o = ord(ch)
            if ch == "'":
                cur.append("''")
            elif o < 32 or o == 127:
                if cur:
                    parts.append("'" + ''.join(cur) + "'")
                    cur = []
                parts.append('CHAR(' + str(o) + ')')
            else:
                cur.append(ch)
        if cur:
            parts.append("'" + ''.join(cur) + "'")
        expr = ' // '.join(parts) if parts else "''"
        fmt = "'(A)'" if has_nl else "'(A,$)'"
        out.append('  WRITE (*, ' + fmt + ') ' + expr + '\n')
    return ''.join(out)


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            'Force Main of 1 procs\n'
            '  Scase\n'
            + _force_writes(a)
            + "    WRITE (*, '(A,$)') '" + D + "'\n"
            + _force_writes(b)
            + '  End scase\n'
            'End force\n'
        )
    else:
        body = (
            'Force Main of 1 procs\n'
            '  Scase\n'
            + _force_writes(raw)
            + '  End scase\n'
            'End force\n'
        )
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
    'force63022': ['The Force', 'Harry Jordan SPMD parallel Fortran macro language / QuickJS'],
}

wrap = {'force63022': emit}

bad = [
    'PRINT *, 1\n',                                            # missing Force header
    'Force M of 2 procs\n  Consume never_prod\nEnd force\n',  # deadlock on Consume
    'Force M of 1 procs\n  X = 1 / 0\nEnd force\n',            # division by zero
]

_tests = [
    (
        'Force ParSum of 4 procs\n'
        '  Shared Integer A(4)\n'
        '  Presched do I = 1, 4\n'
        '    A(I) = I * 10\n'
        '  End presched do\n'
        '  Barrier\n'
        '  End barrier\n'
        '  Scase\n'
        '    PRINT *, A(1) + A(2) + A(3) + A(4)\n'
        '  End scase\n'
        'End force\n',
        '100\n',
    ),
    (
        'Force ProdCons of 2 procs\n'
        '  Shared Integer TOKEN\n'
        '  Pcase (ME .EQ. 1)\n'
        '    Produce TOKEN = 42\n'
        '  End pcase\n'
        '  Pcase (ME .EQ. 0)\n'
        '    Consume TOKEN\n'
        "    WRITE (*, '(A,$)') TOKEN\n"
        '  End pcase\n'
        'End force\n',
        '42',
    ),
    (
        'Force Branch of 2 procs\n'
        '  Shared Integer R\n'
        '  Private Integer X\n'
        '  X = ME + 1\n'
        '  If (X .EQ. 2) Then\n'
        '    R = X * 7\n'
        '  Endif\n'
        '  Barrier\n'
        '  End barrier\n'
        '  Scase\n'
        "    WRITE (*, '(A)') R\n"
        '  End scase\n'
        'End force\n',
        '14\n',
    ),
]


def register(reg):
    reg(
        'force63022',
        'qjs',
        ['--std', '--script', '/tools/exp63022b_force63022.js'],
        _tests,
        'foldoc.org/The+Force',
    )
