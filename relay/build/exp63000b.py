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
            'printf("%s", "' + a.translate(_STR_TRANS) + '");\n'
            'printf("%s", "' + D + '");\n'
            'printf("%s", "' + b.translate(_STR_TRANS) + '");\n'
        )
    else:
        body = 'printf("%s", "' + raw.translate(_STR_TRANS) + '");\n'
    s = Source(body)
    s.raw = raw
    return s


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
    'ulp63000': ['ULP', 'EAGLE / Fusion 360 User Language Program / QuickJS'],
}

wrap = {'ulp63000': emit}

bad = [
    'printf("%d", missing_var);\n',
    'int x = 1 / 0;\n',
    'int a[] = {1, 2}; printf("%d", a[5]);\n',
]

_tests = [
    (
        '#usage "BOM summary"\n'
        'int vals[] = {10, 12, 20};\n'
        'int sum = 0;\n'
        'for (int i = 0; i < 3; i++) sum += vals[i];\n'
        'output("-") { printf("sum=%d\\n", sum); }\n',
        'sum=42\n',
    ),
    (
        'string buf;\n'
        'sprintf(buf, "%s:%d", strupr("ic"), strlen("abcd"));\n'
        'printf("%s", buf);\n',
        'IC:4',
    ),
    (
        'int fact(int n) { return n <= 1 ? 1 : n * fact(n - 1); }\n'
        'printf("%d", fact(5));\n',
        '120',
    ),
]


def register(reg):
    reg(
        'ulp63000',
        'qjs',
        ['--std', '--script', '/tools/exp63000b_ulp63000.js'],
        _tests,
        'web.mit.edu/eagle/doc/ulp.htm',
    )
