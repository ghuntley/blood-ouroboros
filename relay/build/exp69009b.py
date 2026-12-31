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
    code = '"' + _esc(a) + '" "' + D + '" + "' + _esc(b) + '" + print!\n'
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
    'min69009': ['Min', 'Min concatenative stack-based functional programming language / QuickJS'],
}

wrap = {
    'min69009': emit,
}

tests = [
    (
        '; Quotation map and symbol definition\n'
        '(dup *) :sq\n'
        '(1 2 3 4) (sq) map puts\n',
        '(1 4 9 16)\n',
    ),
    (
        '1 :acc\n'
        '1 :i\n'
        '(i 5 <=) (acc i * @acc i 1 + @i) while\n'
        'acc puts\n',
        '120\n',
    ),
    (
        '10 3 (2 *) dip + print!\n',
        '23',
    ),
    (
        emit('mn\t"\n__INSERT_TABLE__\nok').replace(D, 'MIN'),
        'mn\t"\nMIN\nok',
    ),
]

bad = [
    'unknown_min_word\n',
    '+ puts\n',
    '("unclosed\n',
]


def register(reg):
    reg('min69009', 'qjs', ['--std', '--script', '/tools/exp69009a_min.js'], tests, 'https://rosettacode.org/wiki/Category:Min')
