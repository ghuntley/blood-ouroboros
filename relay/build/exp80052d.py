import json

D = '__INSERT_TABLE__'
K = 'qwop80052'


class Source(str):
    pass


_LUT = ['P' + chr(i) for i in range(128)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_qwop(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@QWOP_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        "const parts = [];\n"
        "for (let i = 0; i < d.length; i++) parts.push('P' + d[i]);\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join('')));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "enc = ''.join('P' + c for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['QWOP', 'Four-command language (Q quine, Wx conditional skip, O loop back, Px literal print) / QuickJS'],
}

wrap = {K: emit_qwop}

bad = {
    K: [
        'P',
        'W',
        'OO',
    ]
}


def register(reg):
    tests = [
        (
            'PHPePlPlPoP PWPoPrPlPdP!',
            'Hello World!',
        ),
        (
            'xyzQ',
            'xyzQ',
        ),
        (
            'PXP1W1OP2',
            'X12',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80052d_qwop.js'], tests, 'https://esolangs.org/wiki/QWOP')
