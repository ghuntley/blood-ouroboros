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
        elif ch == '$':
            out.append('\\$')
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
        'class Main {\n'
        '  static Void main() {\n'
        '    Env.cur.out.print("' + _esc(a) + '" + "' + D + '" + "' + _esc(b) + '")\n'
        '  }\n'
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
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ', d), end=\'\')\n'
    )


labels = {
    'fan61019': ['Fan', 'Fantom (formerly Fan) class-based OO language subset / QuickJS'],
}

wrap = {
    'fan61019': emit,
}

tests = [
    (
        'class Hello {\n'
        '  static Int fact(Int n) {\n'
        '    if (n <= 1) return 1\n'
        '    return n * fact(n - 1)\n'
        '  }\n'
        '  static Void main() {\n'
        '    Int x := fact(5)\n'
        '    echo("5!=$x")\n'
        '  }\n'
        '}\n',
        '5!=120\n',
    ),
    (
        'class Loop {\n'
        '  static Void main() {\n'
        '    Int s := 0\n'
        '    for (Int i := 1; i <= 4; i++) { s += i * i }\n'
        '    Env.cur.out.print("sum=${s}")\n'
        '  }\n'
        '}\n',
        'sum=30',
    ),
    (
        'class StrOps {\n'
        '  static Void main() {\n'
        '    Str w := "fan-lang".replace("-", ":")\n'
        '    echo(w, w.size)\n'
        '  }\n'
        '}\n',
        'fan:lang 8\n',
    ),
    (
        emit('a$b\t"\n__INSERT_TABLE__\nc').replace(D, 'f0X'),
        'a$b\t"\nf0X\nc',
    ),
]

bad = [
    'class NoMain { static Void foo() {} }\n',
    'class Main { static Void main() { Int x := 1 / 0 } }\n',
    'class Main { static Void main() { echo("unclosed) } }\n',
]


def register(reg):
    reg('fan61019', 'qjs', ['--std', '--script', '/tools/exp61019a_fan.js'], tests, 'rosettacode.org/wiki/Category:Fan')
