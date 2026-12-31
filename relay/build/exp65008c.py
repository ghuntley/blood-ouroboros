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
        'fun main(argv: [string]) {\n'
        '  write "' + _esc(a) + '"\n'
        '  write "' + D + '"\n'
        '  write "' + _esc(b) + '"\n'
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
    'nuua65008': ['Nuua', 'Nuua (nuua-io/Nuua) typed class & function scripting language / QuickJS'],
}

wrap = {
    'nuua65008': emit,
}

tests = [
    (
        'class Triangle {\n'
        '  b: float\n'
        '  h: float\n'
        '  fun area(): float -> (self.b * self.h) / 2.0\n'
        '}\n'
        'fun main(argv: [string]) {\n'
        '  t := Triangle!{b: 10.0, h: 5.0}\n'
        '  print "area=" + t.area() as string\n'
        '}\n',
        'area=25\n',
    ),
    (
        'fun fib(n: int): int {\n'
        '  if n < 2 => return n\n'
        '  return fib(n - 2) + fib(n - 1)\n'
        '}\n'
        'fun main(argv: [string]) {\n'
        '  print fib(10)\n'
        '}\n',
        '55\n',
    ),
    (
        'fun dbl(x: int): int -> x * 2\n'
        'fun main(argv: [string]) {\n'
        '  arr := [3, 4]\n'
        '  write dbl(arr[0] + arr[1])\n'
        '}\n',
        '14',
    ),
    (
        emit('nu\t"\n__INSERT_TABLE__\nok').replace(D, 'NUA'),
        'nu\t"\nNUA\nok',
    ),
]

bad = [
    'fun main(argv: [string]) { print missing_var }\n',
    'fun main(argv: [string]) { x := 1 / 0 }\n',
    'class Broken { badField }\n',
]


def register(reg):
    reg('nuua65008', 'qjs', ['--std', '--script', '/tools/exp65008a_nuua.js'], tests, 'https://github.com/nuua-io/Nuua')
