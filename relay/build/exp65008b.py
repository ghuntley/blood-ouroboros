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
    code = '{{extern "manool.org.18/std/0.6/all"} in Out.Write["' + _esc(a) + '" "' + D + '" "' + _esc(b) + '"]}\n'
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
    'manool65008': ['manool', 'MANOOL homoiconic multiparadigm language (manool.org) / QuickJS'],
}

wrap = {
    'manool65008': emit,
}

tests = [
    (
        '{{extern "manool.org.18/std/0.6/all"} in\n'
        '  : let rec { Fact = {proc {N} as : if N == 0 then 1 else N * Fact[N - 1]} }\n'
        '    in Out.WriteLine["5!=" Fact[5]]\n'
        '}\n',
        '5!=120\n',
    ),
    (
        '-- Lisp-like notation\n'
        '{{extern "manool.org.18/std/0.6/all"} in {WriteLine Out "lisp-style"}}\n',
        'lisp-style\n',
    ),
    (
        '{{extern "manool.org.18/std/0.6/all"} in\n'
        '  { var X 0; var I 1; while I <= 4 do { set X X + I; set I I + 1 }; Out.Write[X] }\n'
        '}\n',
        '10',
    ),
    (
        emit('mn\t"\n__INSERT_TABLE__\nok').replace(D, 'MAN'),
        'mn\t"\nMAN\nok',
    ),
]

bad = [
    '{{extern "unknown.org/nope"} in Out.Write["x"]}\n',
    '{{extern "manool.org.18/std/0.6/all"} in Out.Write[MissingVar]}\n',
    '{{extern "manool.org.18/std/0.6/all"} in {1 / 0}}\n',
]


def register(reg):
    reg('manool65008', 'qjs', ['--std', '--script', '/tools/exp65008a_manool.js'], tests, 'https://manool.org/')
