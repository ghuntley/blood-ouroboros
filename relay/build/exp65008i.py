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
    code = '(display "' + _esc(a) + '" "' + D + '" "' + _esc(b) + '")\n'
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
    'fx8765008': ['FX-87', 'MIT FX-87 (Gifford & Jouvelot 1987) type-and-effect functional language / Python'],
}

wrap = {
    'fx8765008': emit,
}

tests = [
    (
        '(define (sq x) #! pure (* x x))\n'
        '(display (pure (sq 8)))\n'
        '(newline)\n',
        '64\n',
    ),
    (
        '(let ((r (ref 10)))\n'
        '  (:= r (+ (^ r) 5))\n'
        '  (display (^ r)))\n',
        '15',
    ),
    (
        '(define (fact n) #! pure (if (< n 2) 1 (* n (fact (- n 1)))))\n'
        '(display (string-append "f5=" (pure (fact 5))))\n',
        'f5=120',
    ),
    (
        emit('fx\t"\n__INSERT_TABLE__\nok').replace(D, 'FX8'),
        'fx\t"\nFX8\nok',
    ),
]

bad = [
    '(define (bad-pure r) #! pure (:= r 9))\n',
    '(the pure (display "io not allowed"))\n',
    '(display unbound_fx)\n',
]


def register(reg):
    reg('fx8765008', 'python', ['-B', '/tools/exp65008a.py', 'fx8765008'], tests, 'https://pldb.io/concepts/fx-87.html')
