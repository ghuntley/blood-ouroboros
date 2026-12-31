import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'arctic60002': [
        'Arctic',
        'Arctic (Dannenberg 1984) functional real-time behaviors, ramp/step signals, @ shift, ~ stretch and | parallel sum / C17 WASI',
    ]
}

REF = 'pldb.io/concepts/arctic.html'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl;')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('out("' + s[i:j] + '");')
            i = j
        else:
            out.append('outc(' + str(ord(c)) + ');')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append('out("' + D + '");')
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'arctic60002': emit}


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
    ('let r = ramp(0, 10, 4) @ 2;\nsample(r, 4);', '5'),
    ('let a = step(10, 2) ~ 2;\nlet b = step(5, 2) @ 1;\nsample(a | b, 2);', '15'),
    ('proto env(h, d) = ramp(0, h, d) * 2;\nlet s = [step(3, 2); env(10, 4)];\neval(s, 0, 1, 6);', '3 3 0 5 10 15'),
    ('let x = ramp(2, 10, 4) + step(1, 4);\nsample(x, 2);', '7'),
]

bad = {
    'arctic60002': [
        'out("unterminated);',
        'sample(missing, 1);',
        'let x = step(1, 2) ~ 0;',
        'sample(step(1, 2) / 0, 1);',
    ]
}


def register(reg):
    reg('arctic60002', 'exp60002e', [], TESTS, REF)
