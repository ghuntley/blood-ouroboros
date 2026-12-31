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
        '0100: 0 32 1000\n'
        '0101: 0 32 1001\n'
        '0102: 0 32 1002\n'
        '0103: 0 63 0000\n'
        'TEXT 1000 "' + _esc(a) + '"\n'
        'TEXT 1001 "' + D + '"\n'
        'TEXT 1002 "' + _esc(b) + '"\n'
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
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ', d), end=\'\')\n'
    )


labels = {
    'intercom61019': ['INTERCOM', 'Bendix G-15 INTERCOM 1000 7-digit floating-point VM / CPython WASI'],
}

wrap = {
    'intercom61019': emit,
}

tests = [
    (
        'DATA 1000 6\n'
        'DATA 1001 7\n'
        '0100: 0421000\n'
        '0101: 0451001\n'
        '0102: 0300000\n'
        '0103: 0630000\n',
        '42',
    ),
    (
        'DATA 1000 3\n'
        'DATA 1001 1\n'
        'DATA 1002 0\n'
        '0100: 0 42 1002 ; sum=0\n'
        '0101: 0 43 1000 ; sum += n\n'
        '0102: 0 49 1002\n'
        '0103: 0 42 1000\n'
        '0104: 0 44 1001 ; n -= 1\n'
        '0105: 0 49 1000\n'
        '0106: 0 21 0108 ; if n==0 goto 0108\n'
        '0107: 0 29 0100\n'
        '0108: 0 42 1002\n'
        '0109: 0 30 0000\n'
        '0110: 0 63 0000\n',
        '6',
    ),
    (
        'DATA 1000 65\n'
        '0100: 0 42 1000\n'
        '0101: 0 31 0000\n'
        '0102: 0 63 0000\n',
        'A',
    ),
    (
        emit('i\t"\n__INSERT_TABLE__\nj').replace(D, 'c8X'),
        'i\t"\nc8X\nj',
    ),
]

bad = [
    '0100: 0 99 0000\n0101: 0 63 0000\n',
    '0100: 0 42 1000\n',
    'DATA 1000 0\n0100: 0 46 1000\n0101: 0 63 0000\n',
]


def register(reg):
    reg('intercom61019', 'python', ['-B', '/tools/exp61019a.py', 'intercom61019'], tests, 'en.wikipedia.org/wiki/INTERCOM_(programming_system)')
