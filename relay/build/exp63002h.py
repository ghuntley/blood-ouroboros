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
    code = '.nf\n.raw ' + _esc(a) + D + _esc(b) + '\n'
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
    'triroff63002': ['triroff', 'triroff multi-directional (LTR/RTL/TTB) troff document processor / Python'],
}

wrap = {
    'triroff63002': emit,
}

tests = [
    (
        '.nr v 5\n'
        '.nr v +3\n'
        '.ds greeting Hello\n'
        '.nf\n'
        '\\*[greeting] #\\n[v]\n',
        'Hello #8\n',
    ),
    (
        '.dir rtl\n'
        '.nf\n'
        'abc\n'
        '.dir ttb\n'
        'XY\n',
        'cba\nX\nY\n',
    ),
    (
        '.de hdr\n'
        '==\\*[title]==\n'
        '..\n'
        '.ds title DOC\n'
        '.nf\n'
        '.hdr\n',
        '==DOC==\n',
    ),
    (
        emit('tr\t"\n__INSERT_TABLE__\nok').replace(D, 'TRO'),
        'tr\t"\nTRO\nok',
    ),
]

bad = [
    '.unknownreq arg\n',
    '.de unclosed\nhello\n',
    '.dir sideways\n',
]


def register(reg):
    reg('triroff63002', 'python', ['-B', '/tools/exp63002a.py', 'triroff63002'], tests, 'https://pldb.io/concepts/triroff.html')
