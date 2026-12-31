D = '__INSERT_TABLE__'


class Source(str):
    pass


def _spk_expr(s):
    parts = []
    cur = []
    for ch in s:
        if ch == '\n':
            if cur:
                parts.append("'" + ''.join(cur) + "'")
                cur = []
            parts.append('BYTE(10)')
        elif ch == '\r':
            if cur:
                parts.append("'" + ''.join(cur) + "'")
                cur = []
            parts.append('BYTE(13)')
        elif ch == "'":
            cur.append("''")
        else:
            cur.append(ch)
    if cur:
        parts.append("'" + ''.join(cur) + "'")
    return ' || '.join(parts) if parts else "''"


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            'MAIN: PROCEDURE OPTIONS(MAIN);\n'
            '  PUT LIST (' + _spk_expr(a) + ');\n'
            "  PUT LIST ('" + D + "');\n"
            '  PUT LIST (' + _spk_expr(b) + ');\n'
            'END MAIN;\n'
        )
    else:
        body = (
            'MAIN: PROCEDURE OPTIONS(MAIN);\n'
            '  PUT LIST (' + _spk_expr(raw) + ');\n'
            'END MAIN;\n'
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
    'spk60014': ['SP/k', 'Structured PL/I educational subset (Holt & Hume) / C17 WASI'],
}

wrap = {'spk60014': emit}

bad = [
    'MAIN: PROCEDURE;\n  X = 1;\nEND MAIN;\n',               # undeclared variable
    'MAIN: PROCEDURE;\n  PUT LIST (1 / 0);\nEND MAIN;\n',    # division by zero
    'MAIN: PROCEDURE;\n  DECLARE A FIXED;\n  A = 1\nEND MAIN;\n',  # missing semicolon
]

_tests = [
    (
        'SUMPROG: PROCEDURE OPTIONS(MAIN);\n'
        '  DECLARE I FIXED, TOTAL FIXED INITIAL(0);\n'
        '  DO I = 1 TO 6;\n'
        '    TOTAL = TOTAL + I;\n'
        '  END;\n'
        '  PUT SKIP LIST (TOTAL);\n'
        'END SUMPROG;\n',
        '21\n',
    ),
    (
        'FACTPROG: PROCEDURE OPTIONS(MAIN);\n'
        '  FACT: PROCEDURE (N) RETURNS (FIXED);\n'
        '    IF N <= 1 THEN RETURN (1); ELSE RETURN (N * FACT(N - 1));\n'
        '  END FACT;\n'
        '  PUT LIST (FACT(5));\n'
        'END FACTPROG;\n',
        '120',
    ),
    (
        'ARRPROG: PROCEDURE OPTIONS(MAIN);\n'
        '  DECLARE A(3) FIXED, S CHARACTER(10);\n'
        '  A(1) = 10; A(2) = 32; A(3) = A(1) + A(2);\n'
        "  S = 'ans=';\n"
        '  PUT LIST (S || A(3));\n'
        'END ARRPROG;\n',
        'ans=42',
    ),
]


def register(reg):
    reg(
        'spk60014',
        'exp60014b',
        [],
        _tests,
        'en.wikipedia.org/wiki/SP/k',
    )
