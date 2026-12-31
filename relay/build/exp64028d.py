D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    '\0': '\\0',
})

_JS_TRANS = str.maketrans({
    '\\': '\\\\',
    "'": "\\'",
    '"': '\\x22',
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    **{chr(i): '\\x%02x' % i for i in range(32) if i not in (9, 10, 13)},
    chr(127): '\\x7f',
})

_PY_TRANS = dict(_JS_TRANS)


def emit(raw):
    t = Source('> "' + raw.translate(_ESC) + '"\n>> Output 1\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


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
    'whispers264028': ['Whispers v2', 'Line-referenced mathematical esolang: > literals, >> line expressions, Each/Filter/Fold, Output / QuickJS'],
}

wrap = {'whispers264028': emit}

bad = [
    'line without prefix',
    '> 5\n>> 1+99\n>> Output 2\n',
    '> 10\n> 20\n',
]

_TESTS = [
    (
        '> 1\n'
        '> 5\n'
        '>> 1..2\n'
        '>> L*L\n'
        '>> Each 4 3\n'
        '>> Sum 5\n'
        '>> Output 6\n',
        '55',
    ),
    (
        '> "Hello, "\n'
        '> "Whispers "\n'
        '> 2\n'
        '>> Str 3\n'
        '>> 1+2\n'
        '>> 5+4\n'
        '>> Output 6\n',
        'Hello, Whispers 2',
    ),
    (
        '> [3, 6, 9, 12, 15]\n'
        '> 2\n'
        '>> L%2\n'
        '>> Filter 3 1\n'
        '>> Prod 4\n'
        '>> Output 5\n',
        '405',
    ),
    (
        '> 2\n'
        '> 10\n'
        '>> 1**2\n'
        '>> Output 3\n',
        '1024',
    ),
]


def register(reg):
    reg(
        'whispers264028',
        'qjs',
        ['--std', '--script', '/tools/exp64028d_whispers264028.js'],
        _TESTS,
        'github.com/cairdcoinheringaahing/Whispers',
    )
