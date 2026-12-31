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
            args.append('BYTE(%d)' % o)
            i += 1
        else:
            j = i
            while j < n and 32 <= ord(s[j]) < 127:
                j += 1
            args.append("'" + s[i:j].replace("'", "''") + "'")
            i = j


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    _emit_args(a, args)
    args.append("'" + D + "'")
    _emit_args(b, args)
    fmt = ', '.join(['A'] * len(args))
    code = (
        '10 PUT EDIT(' + ', '.join(args) + ')(' + fmt + ');\n'
        '20 STOP;\n'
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
    'cps61019': ['CPS', 'IBM 360 Conversational Programming System line-numbered PL/I / CPython WASI'],
}

wrap = {
    'cps61019': emit,
}

tests = [
    (
        '10 DECLARE I, S FIXED;\n'
        '20 S = 0;\n'
        '30 DO I = 1 TO 5;\n'
        '40 S = S + I * 2;\n'
        '50 END;\n'
        '60 PUT LIST(S);\n'
        '70 STOP;\n',
        '30\n',
    ),
    (
        '10 X = 2;\n'
        '20 Y = X ** 5;\n'
        '30 IF Y = 32 THEN PUT EDIT(\'OK\', Y)(A, A);\n'
        '40 STOP;\n',
        'OK32',
    ),
    (
        '10 N = 3;\n'
        '20 DO WHILE (N > 0);\n'
        '30 PUT EDIT(N)(A);\n'
        '40 N = N - 1;\n'
        '50 END;\n'
        '60 STOP;\n',
        '321',
    ),
    (
        emit("x'y\t\n__INSERT_TABLE__\nz").replace(D, 'a9X'),
        "x'y\t\na9X\nz",
    ),
]

bad = [
    'BAD LINE;\n',
    '10 DO I = 1 TO 3;\n20 STOP;\n',
    '10 X = 1 / 0;\n',
]


def register(reg):
    reg('cps61019', 'python', ['-B', '/tools/exp61019a.py', 'cps61019'], tests, 'en.wikipedia.org/wiki/Conversational_Programming_System')
