import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'ema61012': [
        'EMA',
        'Extended Mercury Autocode (Brooker / Ferranti Atlas & Orion) index registers, conditional/computed jumps and PRINT formats / QuickJS',
    ]
}

REF = 'en.wikipedia.org/wiki/Mercury_Autocode'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('newline')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('text "' + s[i:j] + '"')
            i = j
        else:
            out.append('ch ' + str(ord(c)))
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append('text "' + D + '"')
    if right:
        parts.append(_encode_chunk(right))
    parts.append('end')
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'ema61012': emit}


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
    ('i = 1\ns = 0\n1) s = s + i\ni = i + 1\njump 1, 5 >= i\nprint s, 4000\nend', '15'),
    ('n) = 2)\njump (n)\n1) text "A"\njump 9\n2) text "B"\njump 9\n9) end', 'B'),
    ('a = 3.5\nb = 2.0\njump 5, a > b\ntext "NO"\njump 9\n5) print a * b, 4021\n9) end', '7.0'),
    ('v1 = 10\nv2 = 29\ni = 2\nprint vi, 4000\nend', '29'),
]

bad = {
    'ema61012': [
        'jump 999\nend',
        'print missingVar, 4000\nend',
        'a = 1 / 0\nend',
        'text "unterminated\nend',
    ]
}


def register(reg):
    reg('ema61012', 'qjs', ['--std', '--script', '/tools/exp61012d_ema61012.js'], TESTS, REF)
