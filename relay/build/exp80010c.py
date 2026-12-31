import json

D = '__INSERT_TABLE__'
K = 'mindcrap80010'


class Source(str):
    pass


_LUT = [
    (chr(b) + '.') if ((65 <= b <= 90) or (97 <= b <= 122)) else f'{b}.'
    for b in range(128)
]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_mindcrap(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = dyn(left) + D + dyn(right)
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@MC_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'const lut = {lut_json};\n'
        'const parts = new Array(d.length);\n'
        'for (let i = 0; i < d.length; i++) parts[i] = lut[d.charCodeAt(i)];\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        "d = '__INSERT_TABLE__'\n"
        f'lut = {lut_json}\n'
        "enc = ''.join(lut[ord(c)] for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['Mindcrap', 'Brainfuck extension with multi-digit integer literals, ASCII letter literals, ~comments~, @ PC goto and # cell jump / QuickJS'],
}

wrap = {K: emit_mindcrap}

bad = {
    K: [
        '65.[',
        '~unclosed comment',
        '<',
        '999@',
    ]
}


def register(reg):
    tests = [
        (
            '~greet~H.e.l.l.o.33.',
            'Hello!',
        ),
        (
            '6[>+++++++++<-]>+.3#65.',
            '7A',
        ),
        (
            '13@Z.Z.Z.Z.Z.O.K.',
            'OK',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80010c_mindcrap.js'], tests, 'https://esolangs.org/wiki/Mindcrap')
