import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'comfy61012': [
        'COMFY',
        'COMFY (Henry Baker, 1997) win/lose continuation Lisp control primitives (seq, alt, if, not, while, loop) / QuickJS',
    ]
}

REF = 'pldb.io/concepts/comfy.html'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('(emit "' + s[i:j] + '")')
            i = j
        else:
            out.append('(putc ' + str(ord(c)) + ')')
            i += 1
    return ' '.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['(seq']
    if left:
        parts.append(_encode_chunk(left))
    parts.append('(emit "' + D + '")')
    if right:
        parts.append(_encode_chunk(right))
    parts.append(')')
    t = Source(' '.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'comfy61012': emit}


def py_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({marker!r}, d), end='')\n"


def js_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(marker)}).join(d));\n"
    )


TESTS = [
    ('(alt (seq (set x 10) (lt? x 5) (emit "no")) (seq (emit "yes")))', 'yes'),
    ('(seq (set i 1) (set sum 0) (while (lt? i 6) (seq (add sum i) (add i 1))) (putnum sum))', '15'),
    ('(if (not (eq? 3 4)) (emit "OK") (emit "BAD"))', 'OK'),
    ('(seq (set n 4) (set acc 1) (loop (if (lt? n 2) lose (seq (mul acc n) (sub n 1)))) (putnum acc))', '24'),
]

bad = {
    'comfy61012': [
        '(seq (emit "unterminated))',
        '(seq (unknownOp 1 2))',
        '(seq (putnum (/ 1 0)))',
        '(seq (emit "ok"',
    ]
}


def register(reg):
    reg('comfy61012', 'qjs', ['--std', '--script', '/tools/exp61012a_comfy61012.js'], TESTS, REF)
