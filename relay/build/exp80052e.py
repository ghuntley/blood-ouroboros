import json

D = '__INSERT_TABLE__'
K = 'brainfusck80052'


class Source(str):
    pass


def _build_lut():
    # Put 9 most frequent table digits ('0'..'8') in cells 1..9 (2 bytes each: '1.'..'9.')
    # Put remaining printable ASCII + \n\r\t in cells 10..99 (3 bytes each)
    # Put rare control chars in cells 100..128 (4 bytes each)
    priority = (
        [ord(c) for c in '012345678']
        + [ord(c) for c in '9abcdefX!#$%&()*+,-./:;<=>?@[]^_{|}~']
        + [b for b in range(32, 127) if chr(b) not in '0123456789abcdefX!#$%&()*+,-./:;<=>?@[]^_{|}~']
        + [10, 9, 13]
        + [b for b in range(128) if b not in range(32, 127) and b not in (10, 9, 13)]
    )
    assert len(priority) == 128 and len(set(priority)) == 128
    header_parts = []
    lut = [None] * 128
    for idx, b in enumerate(priority, 1):
        if b > 0:
            header_parts.append(f'{idx}+*{b}!')
        lut[b] = f'{idx}.'
    return ''.join(header_parts), lut


_HEADER, _LUT = _build_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_brainfusck(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _HEADER + dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@BFUSCK_SLOT@@'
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
        f"const lut = {lut_json};\n"
        "const parts = [];\n"
        "for (let i = 0; i < d.length; i++) parts.push(lut[d.charCodeAt(i)]);\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join('')));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"lut = {lut_json}\n"
        "enc = ''.join(lut[ord(c)] for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['Brainfusck', 'Brainfuck extension with 1-indexed cell jumps (N), {a|b:code} conditionals, and (m)*n!/q*n! repeats / QuickJS'],
}

wrap = {K: emit_brainfusck}

bad = {
    K: [
        '[+++\n',
        '0+\n',
        '(+*3\n',
    ]
}


def register(reg):
    tests = [
        (
            '1+*72!.2+*105!.3+*33!.',
            'Hi!',
        ),
        (
            '1+*64!(+.)*4!',
            'ABCD',
        ),
        (
            '1+*4!2+*48!{1|4:2+}(2.>1[-2+1])*2!{1|0:3+*90!.}',
            '15Z',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80052e_bfusck.js'], tests, 'https://esolangs.org/wiki/Brainfusck')
