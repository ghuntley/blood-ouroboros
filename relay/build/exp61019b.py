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
    code = 'out("' + _esc(a) + '", "' + D + '", "' + _esc(b) + '")@screen . nil\n'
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
    'klaim61019': ['Klaim', 'Kernel Language for Agents Interaction and Mobility tuple spaces / CPython WASI'],
}

wrap = {
    'klaim61019': emit,
}

tests = [
    (
        'newloc(server) . (\n'
        '  out("msg", 42)@server . nil |\n'
        '  in("msg", !v)@server . out("got=", v)@screen . nil\n'
        ')\n',
        'got=42',
    ),
    (
        'proc Worker(k, n) =\n'
        '  if n > 0 then out(k, n * n)@self . Worker(k, n - 1)\n'
        '  else out("done")@screen . nil\n'
        'eval(Worker("sq", 3))@self . read("sq", 9)@self . out("9:")@screen . nil\n',
        'done9:',
    ),
    (
        'out("A", 1)@self . in("A", !x)@self . out(x + 10)@screen . nil\n',
        '11',
    ),
    (
        emit('k\t"\n__INSERT_TABLE__\nm').replace(D, 'a1X'),
        'k\t"\na1X\nm',
    ),
]

bad = [
    'in("never")@self . nil\n',
    'out(!bad)@screen . nil\n',
    'out(1 / 0)@screen . nil\n',
]


def register(reg):
    reg('klaim61019', 'python', ['-B', '/tools/exp61019a.py', 'klaim61019'], tests, 'en.wikipedia.org/wiki/KLAIM')
