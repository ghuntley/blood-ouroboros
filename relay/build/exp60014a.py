D = '__INSERT_TABLE__'


class Source(str):
    pass


_SPECIAL = {
    '!': ' ^@',
    '#': '"^@',
    '$': '"^^@',
    '%': '"^^^@',
    '&': '"^^^^@',
    '(': "'^@",
    ')': "'^^@",
    '*': "'^^^@",
    '+': "'^^^^@",
    '?': '>^@',
    '@': '>^^@',
    '^': ']^@',
    '_': ']^^@',
}
_TRANS = str.maketrans({
    **{chr(i): chr(i) + '@' for i in range(128) if chr(i) not in _SPECIAL},
    **_SPECIAL,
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
        # Stack starts empty before D; D (hex+'X') pushes char codes,
        # 0!_+ pushes sentinel 0, 0!_+ pushes index 0, !&(@^!&) prints bottom-up.
        t = a.translate(_TRANS) + D + '0!_+0!_+!&(@^!&)' + b.translate(_TRANS)
    else:
        t = raw.translate(_TRANS)
    s = Source(t)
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
    'grawlix60014': ['!@$%^&*()+', "Grawlix stack esolang (Conor O'Brien) / C17 WASI"],
}

wrap = {'grawlix60014': emit}

bad = [
    '(A@',          # unmatched '('
    'A@)',          # unmatched ')'
    '0!_+^&',       # out-of-range stack index
]

_tests = [
    (' \n+#', '42'),                                # 32 + 10 = 42 printed as int
    ('AB$@@', 'AB'),                                # swap top two and print as chars
    ('XYZ0!_+0!_+!&(@^!&)', 'XYZ'),                 # stack indexing '&' + '(' ')' loop
    ('0!_+(A@)0!_+^#', '1'),                        # false loop skip + increment + int output
]


def register(reg):
    reg(
        'grawlix60014',
        'exp60014a',
        [],
        _tests,
        'esolangs.org/wiki/!@$%25%5E%26*()%2B',
    )
