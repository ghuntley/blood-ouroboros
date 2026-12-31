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
    code = 'begin\n  write("' + _esc(a) + '", "' + D + '", "' + _esc(b) + '");\nend\n'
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
    'gpl61019': ['GPL', 'Jan Garwick 1968 General Purpose Language ALGOL-style subset / QuickJS'],
}

wrap = {
    'gpl61019': emit,
}

tests = [
    (
        'begin\n'
        '  comment Garwick GPL for-loop sum;\n'
        '  integer i, s;\n'
        '  s := 0;\n'
        '  for i := 1 step 1 until 6 do s := s + i;\n'
        '  write(s);\n'
        'end\n',
        '21',
    ),
    (
        'begin\n'
        '  procedure fact(n);\n'
        '    if n <= 1 then return 1 else return n * fact(n - 1);\n'
        '  write(fact(5));\n'
        'end\n',
        '120',
    ),
    (
        'begin\n'
        '  integer a, b;\n'
        '  a := 17; b := 5;\n'
        '  if a mod b /= 0 then write("rem=", a mod b) else write("even");\n'
        'end\n',
        'rem=2',
    ),
    (
        emit('g\t"\n__INSERT_TABLE__\np').replace(D, 'e3X'),
        'g\t"\ne3X\np',
    ),
]

bad = [
    'begin\n  write(undeclared);\nend\n',
    'begin\n  write(1 / 0);\nend\n',
    'begin\n  write("unclosed);\n',
]


def register(reg):
    reg('gpl61019', 'qjs', ['--std', '--script', '/tools/exp61019a_gpl.js'], tests, 'dl.acm.org/doi/10.1145/363347.363385')
