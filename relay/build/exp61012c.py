import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'ebg61012': [
        'ebg',
        'ebg (Tony Clark, arXiv:1804.07271) lazy higher-order functional language with infinite streams / QuickJS',
    ]
}

REF = 'arxiv.org/abs/1804.07271'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl 0;')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('out "' + s[i:j] + '";')
            i = j
        else:
            out.append('putc ' + str(ord(c)) + ';')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['package Relay;']
    if left:
        parts.append(_encode_chunk(left))
    parts.append('out "' + D + '";')
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'ebg61012': emit}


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
    (
        'package Sieve;\n'
        'integersFrom = \\n . cons n (integersFrom (n + 1));\n'
        'sieve = \\list . let x = head list xs = tail list in cons x (sieve (filter (\\n . not ((n mod x) == 0)) xs));\n'
        'primes = sieve (integersFrom 2);\n'
        'main = outlist (take 5 primes);',
        '2 3 5 7 11',
    ),
    ('package Math;\nmain = let x = 3 y = 4 in outnum (x * x + y * y);', '25'),
    (
        'package Stream;\n'
        'nats = \\n . cons n (nats (n + 1));\n'
        'main = outlist (take 4 (map (\\x . x * 10) (filter (\\x . (x mod 2) == 0) (nats 1))));',
        '20 40 60 80',
    ),
    ('package Cond;\nmain = if 2 < 5 then out "YES" else out "NO";', 'YES'),
]

bad = {
    'ebg61012': [
        'out "unterminated;',
        'outnum (1 / 0);',
        'outnum undefinedSym;',
        'head [];',
    ]
}


def register(reg):
    reg('ebg61012', 'qjs', ['--std', '--script', '/tools/exp61012c_ebg61012.js'], TESTS, REF)
