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
    code = '#"' + _esc(a) + '" #"' + D + '" #"' + _esc(b) + '" JOIN JOIN SCRA ;\n'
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
    'zyme63002': ['Zyme', 'Zyme concatenative stack/motif macro language / QuickJS'],
}

wrap = {
    'zyme63002': emit,
}

tests = [
    (
        '-- arithmetic and stack shuffle\n'
        '6 7 MULL 3 ADDD SCRA ;\n',
        '45',
    ),
    (
        'let wrap x => #"[" x #"]" JOIN JOIN ;\n'
        'wrap #"zyme" SCRA ;\n',
        '[zyme]',
    ),
    (
        'WAIT %"tick" 40 WAIT %"tock" 2 LOAD %"tick" LOAD %"tock" ADDD SCRA ;\n',
        '42',
    ),
    (
        emit('z0\t"\n__INSERT_TABLE__\nend').replace(D, 'ZYM'),
        'z0\t"\nZYM\nend',
    ),
]

bad = [
    '#"unterminated string SCRA ;\n',
    'UNKNOWN_OPCODE ;\n',
    'ADDD ;\n',
]


def register(reg):
    reg('zyme63002', 'qjs', ['--std', '--script', '/tools/exp63002a_zyme.js'], tests, 'https://zyme.dev/')
