import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'fac60002': [
        'FAC',
        'FAC (Functional APL, Tu & Perlis 1986) right-to-left array evaluation, dfns, lazy infinite streams and iter / C17 WASI',
    ]
}

REF = 'pldb.io/concepts/fac.html'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl')
            i += 1
        elif 32 <= ord(c) <= 126 and c != "'":
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != "'":
                j += 1
            out.append("out '" + s[i:j] + "'")
            i = j
        else:
            out.append('outc ' + str(ord(c)))
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append("out '" + D + "'")
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'fac60002': emit}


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
    ('out 2 * 3 + 4', '14'),
    ('out +/ 4 take 2 drop iota 0', '18'),
    ('f <- { w * 2 }\nout 5 take f iter 1', '1 2 4 8 16'),
    ('sq <- { w * w }\nout +/ sq 1 2 3 4', '30'),
]

bad = {
    'fac60002': [
        "out 'unterminated",
        'out 1 / 0',
        'out 1 2 + 1 2 3',
        'out iota 0',
    ]
}


def register(reg):
    reg('fac60002', 'exp60002d', [], TESTS, REF)
