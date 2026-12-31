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
        'main = {\n'
        '  write "' + _esc(a) + '";\n'
        '  write "' + D + '";\n'
        '  write "' + _esc(b) + '";\n'
        '}\n'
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
    'sill65008': ['sill', 'SILL session-typed functional/concurrent linear-logic language / Python'],
}

wrap = {
    'sill65008': emit,
}

tests = [
    (
        'proc sender : c = { send c 42; close c }\n'
        'main = {\n'
        '  c <- sender;\n'
        '  x <- recv c;\n'
        '  wait c;\n'
        '  print x;\n'
        '}\n',
        '42\n',
    ),
    (
        'proc greeter : c = { c.Hello; send c "sill"; close c }\n'
        'main = {\n'
        '  c <- greeter;\n'
        '  case c of\n'
        '  | Hello -> { msg <- recv c; wait c; write msg; }\n'
        '  | Bye -> { wait c; write "bye"; }\n'
        '}\n',
        'sill',
    ),
    (
        'fun sq n = n * n\n'
        'main = write (sq 7)\n',
        '49',
    ),
    (
        emit('sl\t"\n__INSERT_TABLE__\nok').replace(D, 'SIL'),
        'sl\t"\nSIL\nok',
    ),
]

bad = [
    'proc sender : c = { send c 42; close c }\n',
    'proc badp : c = { close c }\nmain = { c <- badp; x <- recv c; wait c }\n',
    'main = write undefined_id\n',
]


def register(reg):
    reg('sill65008', 'python', ['-B', '/tools/exp65008a.py', 'sill65008'], tests, 'https://github.com/ISANobody/sill')
