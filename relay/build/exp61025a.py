D = '__INSERT_TABLE__'


class Source(str):
    pass


def _comsol_stmts(s):
    lines = s.split('\n')
    out = []
    for idx, ln in enumerate(lines):
        segs = ln.split('\r')
        for si, seg in enumerate(segs):
            if seg:
                out.append("fprintf('%s', '" + seg.replace("'", "''") + "');\n")
            if si < len(segs) - 1:
                out.append("fprintf('%s', char(13));\n")
        if idx < len(lines) - 1:
            out.append("fprintf('\\n');\n")
    return ''.join(out)


def emit(raw):
    assert raw.isascii()
    if D in raw:
        assert raw.count(D) == 1
        a, b = raw.split(D)
        body = (
            _comsol_stmts(a)
            + "fprintf('%s', '" + D + "');\n"
            + _comsol_stmts(b)
        )
    else:
        body = _comsol_stmts(raw)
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
    'comsol61025': ['COMSOL Script', 'MATLAB-compatible matrix scripting language / QuickJS'],
}

wrap = {'comsol61025': emit}

bad = [
    'disp(missing_var);\n',
    'A = [1 2]; B = [1 2 3]; C = A * B;\n',
    'if 1\n  x = 1;\n',
]

_tests = [
    (
        'A = [1 2; 3 4];\n'
        'B = [5; 6];\n'
        'C = A * B;\n'
        "fprintf('vec=[%d,%d]\\n', C(1), C(2));\n",
        'vec=[17,39]\n',
    ),
    (
        'function r = sqsum(v)\n'
        '  r = sum(v .^ 2);\n'
        'end\n'
        'disp(sqsum(1:4));\n',
        '30\n',
    ),
    (
        's = 0;\n'
        'for k = 2:2:8\n'
        '  s = s + k;\n'
        'end\n'
        "fprintf('%d', s);\n",
        '20',
    ),
]


def register(reg):
    reg(
        'comsol61025',
        'qjs',
        ['--std', '--script', '/tools/exp61025a_comsol61025.js'],
        _tests,
        'en.wikipedia.org/wiki/COMSOL_Script',
    )
