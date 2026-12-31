D = '__INSERT_TABLE__'


class Source(str):
    pass


def _lrl_writes(s):
    out = []
    # Split on \n so every statement stays single-line in Fortran/LRLTRAN
    lines = s.split('\n')
    for idx, ln in enumerate(lines):
        has_nl = idx < len(lines) - 1
        # Handle \r and other control chars via CHAR(o)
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
            _lrl_writes(a)
            + "      WRITE (*, '(A,$)') '" + D + "'\n"
            + _lrl_writes(b)
            + '      END\n'
        )
    else:
        body = _lrl_writes(raw) + '      END\n'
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
    'lrltran60014': ['LRLTRAN', 'LLNL Fortran with CLICHE macros & POINTER/LOC / QuickJS'],
}

wrap = {'lrltran60014': emit}

bad = [
    '      USE MISSING\n      END\n',                                  # undefined CLICHE
    '      GOTO 999\n      END\n',                                     # undefined label
    '      POINTER (P, A(1))\n      WRITE (*, *) A(1)\n      END\n',   # unbound pointer
]

_tests = [
    (
        'CLICHE PARAMS\n'
        'PARAMETER (N = 4)\n'
        'ENDCLICHE\n'
        '      USE PARAMS\n'
        '      INTEGER BUF(4), I\n'
        '      POINTER (PTR, WIN(1))\n'
        '      DO 10 I = 1, N\n'
        '        BUF(I) = I * 10\n'
        '   10 CONTINUE\n'
        '      PTR = LOC(BUF(2))\n'
        '      WRITE (*, 100) WIN(1), WIN(2)\n'
        "  100 FORMAT ('vals:', I3, ',', I3)\n"
        '      END\n',
        'vals: 20, 30\n',
    ),
    (
        '      INTEGER X\n'
        '      X = 6 * 7\n'
        "      WRITE (*, '(I2,$)') X\n"
        '      END\n',
        '42',
    ),
    (
        '      INTEGER FUNCTION SQ(K)\n'
        '      SQ = K * K\n'
        '      RETURN\n'
        '      END\n'
        '      PRINT *, SQ(9)\n'
        '      END\n',
        '81\n',
    ),
]


def register(reg):
    reg(
        'lrltran60014',
        'qjs',
        ['--std', '--script', '/tools/exp60014e_lrltran60014.js'],
        _tests,
        'en.wikipedia.org/wiki/LRLTRAN',
    )
