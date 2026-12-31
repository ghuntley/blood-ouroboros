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
        'write("' + _esc(a) + '")\n'
        'write("' + D + '")\n'
        'write("' + _esc(b) + '")\n'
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
    'ricscript65008': ['RicScript', 'RicScript (Ricardicus/ric-script) free-form scripting language / QuickJS'],
}

wrap = {
    'ricscript65008': emit,
}

tests = [
    (
        '@ foobar(n) {\n'
        '  ? [ n > 10 ] { -> n + 5 } { -> n * 2 }\n'
        '}\n'
        'print(foobar(12))\n',
        '17\n',
    ),
    (
        'a = 1\n'
        's = 0\n'
        'while [ a <= 5 ] {\n'
        '  s += a\n'
        '  a += 1\n'
        '}\n'
        'write("sum=" + s)\n',
        'sum=15',
    ),
    (
        'xs = [10, 20, 30]\n'
        'print(xs[1] + len(xs))\n',
        '23\n',
    ),
    (
        emit('rc\t"\n__INSERT_TABLE__\nok').replace(D, 'RIC'),
        'rc\t"\nRIC\nok',
    ),
]

bad = [
    'print(no_such_var)\n',
    '? [ 1 < 2 ] { print("unclosed"\n',
    'x = 9 / 0\n',
]


def register(reg):
    reg('ricscript65008', 'qjs', ['--std', '--script', '/tools/exp65008a_ricscript.js'], tests, 'https://github.com/Ricardicus/ric-script')
