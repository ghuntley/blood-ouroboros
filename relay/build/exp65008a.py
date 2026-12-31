# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        'Make slave moan "' + _esc(a) + '"\n'
        'Make slave moan "' + D + '"\n'
        'Make slave moan "' + _esc(b) + '"\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'fetlang65008': ['fetlang', 'Fetlang (Property404) imperative/esoteric language / QuickJS'],
}

wrap = {
    'fetlang65008': emit,
}

tests = [
    (
        '(Hello world in Fetlang)\n'
        'Make slave scream "Hello, Fetlang!"\n',
        'Hello, Fetlang!\n',
    ),
    (
        'Make Amy 6\n'
        'Have Amy worship 7\n'
        'Make slave scream Amy\n',
        '42\n',
    ),
    (
        'Make Carrie 10\n'
        'If Carrie exceeds 5\n'
        '  Have Carrie spank 2\n'
        '  Make slave moan Carrie\n'
        'Otherwise\n'
        '  Make slave moan 0\n'
        'End\n',
        '8',
    ),
    (
        emit('f0\t"\n__INSERT_TABLE__\nok').replace(D, 'FET'),
        'f0\t"\nFET\nok',
    ),
]

bad = [
    'Make slave scream UndefinedVar\n',
    'Make slave scream "unterminated\n',
    'BogusVerb slave "hi"\n',
]


def register(reg):
    reg('fetlang65008', 'qjs', ['--std', '--script', '/tools/exp65008a_fetlang.js'], tests, 'https://github.com/Property404/fetlang')
