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
    code = 'printf "%s%s%s" "' + _esc(a) + '" "' + D + '" "' + _esc(b) + '"\n'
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
    'idio65008': ['Idio', 'Idio (idio-lang/idio) shell-style Lisp-1 builtins-only interpreter / Python'],
}

wrap = {
    'idio65008': emit,
}

tests = [
    (
        'a := 10\n'
        'printf "a=%d\\n" a\n',
        'a=10\n',
    ),
    (
        '(define (fact n)\n'
        '  (if (< n 2) 1 (* n (fact (- n 1)))))\n'
        '(printf "5!=%d" (fact 5))\n',
        '5!=120',
    ),
    (
        '(define xs (list 2 4 6))\n'
        '(printf "len=%d" (length xs))\n',
        'len=3',
    ),
    (
        emit('id\t"\n__INSERT_TABLE__\nok').replace(D, 'IDI'),
        'id\t"\nIDI\nok',
    ),
]

bad = [
    '(printf "%d" unbound_sym)\n',
    '(define x (/ 1 0))\n',
    '(unclosed_paren\n',
]


def register(reg):
    reg('idio65008', 'python', ['-B', '/tools/exp65008a.py', 'idio65008'], tests, 'https://idio-lang.org/')
