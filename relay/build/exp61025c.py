D = '__INSERT_TABLE__'


class Source(str):
    pass


def _fawlty_expr(s):
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == "'":
            cur.append("''")
        elif o < 32 or o == 127:
            if cur:
                parts.append("'" + ''.join(cur) + "'")
                cur = []
            parts.append('string(byte(' + str(o) + '))')
        else:
            cur.append(ch)
    if cur:
        parts.append("'" + ''.join(cur) + "'")
    return ' + '.join(parts) if parts else "''"


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            "printf, -1, format='(A,$)', " + _fawlty_expr(a) + '\n'
            + "printf, -1, format='(A,$)', '" + D + "'\n"
            + "printf, -1, format='(A,$)', " + _fawlty_expr(b) + '\n'
        )
    else:
        body = "printf, -1, format='(A,$)', " + _fawlty_expr(raw) + '\n'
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
    'fawlty61025': ['Fawlty', 'IDL 8.0 compatible vectorized array language / QuickJS'],
}

wrap = {'fawlty61025': emit}

bad = [
    'print, missing_var\n',
    'x = 1 / 0\n',
    'a = intarr(2)\nprint, a[5]\n',
]

_tests = [
    (
        'a = indgen(4) * 2 + 1\n'
        'print, total(a)\n',
        '16\n',
    ),
    (
        'function sq, n\n'
        '  return, n * n\n'
        'end\n'
        "printf, -1, format='(A,$)', string(sq(7))\n",
        '49',
    ),
    (
        's = 0 & for i = 1, 5 do s = s + i\n'
        'print, s\n',
        '15\n',
    ),
]


def register(reg):
    reg(
        'fawlty61025',
        'qjs',
        ['--std', '--script', '/tools/exp61025c_fawlty61025.js'],
        _tests,
        'pldb.io/concepts/fawlty.html',
    )
