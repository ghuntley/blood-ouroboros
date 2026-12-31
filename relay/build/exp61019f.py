# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _emit_args(s, args):
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        o = ord(ch)
        if ch == '\n':
            args.append('cr!*')
            i += 1
        elif ch == '\t':
            args.append('tab!*')
            i += 1
        elif o < 32 or o >= 127:
            args.append('char(%d)' % o)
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
    code = (
        "gentranlang!* := 'fortran90;\n"
        'gentran literal(' + ', '.join(args) + ');\n'
        'end;\n'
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
    'gentran61019': ['GENTRAN 90', 'REDUCE symbolic Fortran 90 code generator / CPython WASI'],
}

wrap = {
    'gentran61019': emit,
}

tests = [
    (
        "gentranlang!* := 'fortran90;\n"
        'gentran x := a * y^2 + b * x;\n'
        'end;\n',
        'x = a * y ** 2 + b * x\n',
    ),
    (
        "gentranlang!* := 'fortran90;\n"
        'n := 10;\n'
        'gentranblock(\n'
        '  s := 0,\n'
        '  for i := 1:n do s := s + i\n'
        ');\n'
        'end;\n',
        's = 0\nDO i = 1, 10\n  s = s + i\nEND DO\n',
    ),
    (
        "gentranlang!* := 'fortran90;\n"
        'gentran if x > 0 then y := 1 else y := 0;\n'
        'end;\n',
        'IF (x > 0) THEN\n  y = 1\nELSE\n  y = 0\nEND IF\n',
    ),
    (
        emit('f"g\t\n__INSERT_TABLE__\nh').replace(D, 'b2X'),
        'f"g\t\nb2X\nh',
    ),
]

bad = [
    'gentran bad_stmt;\n',
    'gentran literal("unclosed);\n',
    'unknown_op := 1;\n',
]


def register(reg):
    reg('gentran61019', 'python', ['-B', '/tools/exp61019a.py', 'gentran61019'], tests, 'reduce-algebra.com/manual/manualch21.html')
