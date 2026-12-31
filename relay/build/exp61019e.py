# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _emit_args(s, args):
    i = 0
    n = len(s)
    while i < n:
        o = ord(s[i])
        if o < 32 or o >= 127:
            args.append('@chr(%d)' % o)
            i += 1
        else:
            j = i
            while j < n and 32 <= ord(s[j]) < 127:
                j += 1
            args.append('"' + s[i:j].replace('"', '""') + '"')
            i = j


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    _emit_args(a, args)
    args.append('"' + D + '"')
    _emit_args(b, args)
    code = '@put(' + ', '.join(args) + ')\n'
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
    'framework61019': ['Framework office suite', 'Ashton-Tate Framework FRED @-function language / QuickJS'],
}

wrap = {
    'framework61019': emit,
}

tests = [
    (
        '; Sum 1..5 using @while and @local\n'
        '@local(i, s),\n'
        '@set(i, 1), @set(s, 0),\n'
        '@while(i <= 5, @set(s, s + i), @set(i, i + 1)),\n'
        '@print(s)\n',
        '15\n',
    ),
    (
        '@local(a),\n'
        'a := 6 * 7,\n'
        '@if(a = 42, @put("OK:" & a), @put("ERR"))\n',
        'OK:42',
    ),
    (
        '@put(@mid("abcdef", 2, 3), @chr(65))\n',
        'bcdA',
    ),
    (
        emit('a"b\t\n__INSERT_TABLE__\nc').replace(D, 'e1X'),
        'a"b\t\ne1X\nc',
    ),
]

bad = [
    '@unknown(1)\n',
    '@put(undefined_var)\n',
    '@put(1 / 0)\n',
]


def register(reg):
    reg('framework61019', 'qjs', ['--std', '--script', '/tools/exp61019a_framework.js'], tests, 'en.wikipedia.org/wiki/Framework_(office_suite)')
