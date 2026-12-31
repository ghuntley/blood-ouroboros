import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_chunk(s):
    # Split into safe "..." runs (printable ASCII excluding '"') and CHR(n) expressions
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o == 127:
            if cur:
                parts.append('"' + ''.join(cur) + '"')
                cur = []
            parts.append(f'CHR({o})')
        else:
            cur.append(ch)
    if cur:
        parts.append('"' + ''.join(cur) + '"')
    if not parts:
        return ''
    return '?? ' + ' + '.join(parts)


def _chunks(s, step=4096):
    return [_encode_chunk(s[i:i + step]) for i in range(0, len(s), step) if s[i:i + step]]


def emit_vulcan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = _chunks(left) + [f'?? "{D}"'] + _chunks(right)
    code = '\n'.join(lines) + '\n'
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"const d='{D}';std.out.puts("
        + json.dumps(t.replace(D, m))
        + f".split({json.dumps(m)}).join(d));"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"d='{D}';print("
        + json.dumps(t.replace(D, m))
        + f".replace({json.dumps(m)},d),end='')"
    )


labels = {
    'vulcan60023': [
        'VULCAN',
        'Ratliff xBase variables, STORE, loops, string functions and ? output / C17 WASI',
    ]
}

wrap = {'vulcan60023': emit_vulcan}

bad = {'vulcan60023': 'STORE 1 TO X\nIF X = 1\n  ?? "oops"'}

TESTS = [
    ('STORE 6 TO A\nSTORE 7 TO B\n?? A * B', '42'),
    (
        'STORE 1 TO I\nSTORE 0 TO S\n'
        'DO WHILE I <= 5\n'
        '  IF I = 3\n    S = S + 10\n  ELSE\n    S = S + I\n  ENDIF\n'
        '  I = I + 1\nENDDO\n?? S',
        '22',
    ),
    ('STORE "hello" TO W\n?? UPPER(SUBSTR(W, 2, 3)) + STR(LEN(W))', 'ELL5'),
    ('STORE 4 TO X\nIF X > 2 .AND. .NOT. (X = 5)\n  ? "YES"\nENDIF', 'YES\n'),
]


def register(reg):
    reg(
        'vulcan60023',
        'exp60023f',
        [],
        TESTS,
        'pldb.io/concepts/vulcan.html',
    )
