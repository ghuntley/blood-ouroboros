D = '__INSERT_TABLE__'


class Source(str):
    pass


def _vectran_writes(s):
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
        out.append('      WRITE (*, ' + fmt + ') ' + expr + '\n')
    return ''.join(out)


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            _vectran_writes(a)
            + "      WRITE (*, '(A,$)') '" + D + "'\n"
            + _vectran_writes(b)
            + '      END\n'
        )
    else:
        body = _vectran_writes(raw) + '      END\n'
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
    'vectran63022': ['VECTRAN', 'IBM Paul & Wilson vector/matrix Fortran extension / QuickJS'],
}

wrap = {'vectran63022': emit}

bad = [
    '      VECTOR A(2), B(3)\n      A = A + B\n      END\n',   # vector length mismatch
    '      PRINT *, UNDECLARED\n      END\n',                  # undeclared variable
    '      VECTOR V(2)\n      PRINT *, V(5)\n      END\n',     # out-of-bounds vector index
]

_tests = [
    (
        '      VECTOR X(3), Y(3)\n'
        '      X = [1, 2, 3]\n'
        '      Y = [4, 5, 6]\n'
        '      PRINT *, DOT(X, Y)\n'
        '      END\n',
        '32\n',
    ),
    (
        '      VECTOR V(4)\n'
        '      V = [1, -2, 3, -4]\n'
        '      WHERE (V .LT. 0)\n'
        '        V = 0\n'
        '      OTHERWISE\n'
        '        V = V * 2\n'
        '      ENDWHERE\n'
        "      WRITE (*, '(A,$)') SUM(V)\n"
        '      END\n',
        '8',
    ),
    (
        '      MATRIX M(2, 2)\n'
        '      M = RESHAPE([1, 2, 3, 4], [2, 2])\n'
        '      IDENTIFY ROW1(*) = M(1, *)\n'
        '      PRINT *, SUM(ROW1)\n'
        '      END\n',
        '4\n',
    ),
]


def register(reg):
    reg(
        'vectran63022',
        'qjs',
        ['--std', '--script', '/tools/exp63022c_vectran63022.js'],
        _tests,
        'en.wikipedia.org/wiki/VECTRAN',
    )
