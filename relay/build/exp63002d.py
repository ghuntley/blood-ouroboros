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
    code = 'write("' + _esc(a) + '", "' + D + '", "' + _esc(b) + '")\n'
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
    'scratchpad63002': ['Scratchpad', 'IBM Scratchpad symbolic computer algebra language / Python'],
}

wrap = {
    'scratchpad63002': emit,
}

tests = [
    (
        'p = (x + 2)^2\n'
        'writeln(expand(p))\n'
        'writeln(diff(p, x))\n',
        'x^2 + 4*x + 4\n2*x + 4\n',
    ),
    (
        's = sum(k^2, k, 1, 4)\n'
        'writeln(s)\n',
        '30\n',
    ),
    (
        'f = 3*x^3 - 5*x + 7\n'
        'df = d(f, x)\n'
        'writeln(df)\n',
        '9*x^2 - 5\n',
    ),
    (
        emit('sp\t"\n__INSERT_TABLE__\nok').replace(D, 'PAD'),
        'sp\t"\nPAD\nok',
    ),
]

bad = [
    'writeln(1 / 0)\n',
    'writeln("unterminated)\n',
    'x = +\n',
]


def register(reg):
    reg('scratchpad63002', 'python', ['-B', '/tools/exp63002a.py', 'scratchpad63002'], tests, 'https://hopl.info/showlanguage.prx?exp=558')
