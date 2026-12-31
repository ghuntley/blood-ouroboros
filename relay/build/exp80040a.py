import json

D = '__INSERT_TABLE__'
K = 'lehbar80040'
REF = 'https://esolangs.org/wiki/Lehbar'


class Source(str):
    pass


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return d.replace('/', '//')


def emit_lehbar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(f'-({dyn(left)}/')
    parts.append(f'-({D}/')
    if right:
        parts.append(f'-({dyn(right)}/')
    body = '\n'.join(parts) + '\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@LEHBAR_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        "const enc = d.split('/').join('//');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "enc = d.replace('/', '//')\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: [
        'Lehbar',
        ':/| string, variable, arithmetic, loop and char-output esolang / CPython WASI',
    ],
}

wrap = {K: emit_lehbar}

bad = {
    K: [
        '-(unterminated',
        '|.>\n-(never closed/\n',
        '??? =|x|\n+/|x|_1/\n',
        '@invalid_cmd\n',
    ]
}


def register(reg):
    tests = [
        (
            '-(Hello world!/\n',
            'Hello world!',
        ),
        (
            '-(Ha/3\n'
            '-( a//b/\n'
            ':65/|\n'
            '|-/-',
            'HaHaHa a/bA',
        ),
        (
            '65 =|c|\n'
            '68 =|end|\n'
            '|-|c|/-\n'
            '+/|c|_1/ =|c|\n'
            '-/|end|_|c|/ =|diff|\n'
            '|.>\n'
            '-3>\n'
            '>.|\n'
            '-6<\n',
            'ABC',
        ),
        (
            '0 =|z|\n'
            '??? =|u|\n'
            '|z|\n'
            '|.>\n'
            '-(zero/\n'
            ':1/|\n'
            '>.|\n'
            '+/60_5/ =|ch|\n'
            '|-|ch|/-\n'
            '-/|ch|_32/ =|bang|\n'
            '|-|bang|/-\n',
            'zeroA!',
        ),
    ]
    reg(K, 'python', ['-B', '/tools/exp80040a.py', K], tests, REF)
