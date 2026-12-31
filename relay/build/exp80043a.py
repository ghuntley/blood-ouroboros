import json

D = '__INSERT_TABLE__'
K = 'brainfucker80043'


class Source(str):
    pass


def _build_lut():
    # 49 available 1-letter function names in Brainfucker v1.2 (all ASCII letters except built-ins O, I, v)
    fns = [
        c
        for c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        if c not in ('O', 'I', 'v')
    ]
    assert len(fns) == 49
    # Cover all 45 chars of MIX_UNIT (including 16 of SYN_UNIT) + space, \n, \t, \r
    priority_chars = '0123456789abcdefX!#$%&()*+,-./:;<=>?@[]^_{|}~ \n\t\r'
    assert len(priority_chars) == 49 and len(set(priority_chars)) == 49

    lut = [f'[-]{b}(+)O' if b > 0 else '[-]O' for b in range(128)]
    header_lines = []
    for fn, ch in zip(fns, priority_chars):
        b = ord(ch)
        body = f'[-]{b}(+)O' if b > 0 else '[-]O'
        header_lines.append(f'{fn}{body}\n')
        lut[b] = fn

    return ''.join(header_lines), lut


_HEADER, _LUT = _build_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_bfv11(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Start executable main line with '>' so it is never mistaken for a <letter><commands>\n definition
    body = _HEADER + '>' + dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@BFV11_SLOT@@'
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
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) parts.push(lut[d.charCodeAt(i)]);\n'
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
    K: [
        'Brainfucker v1.1',
        'Multidimensional Brainfuck derivative (* / . , O I ^ v < > + - [] + v1.2 funcs + v1.3 repeats) / QuickJS',
    ],
}

wrap = {K: emit_bfv11}

bad = {
    K: [
        '[+++',
        '3(+)\n4(+\n',
        '--/',
        'z',
        '123+',
    ]
}


def register(reg):
    tests = [
        (
            '+++*++*++. [-]32(+)O [-]++*. [-]++++/. [-]10(+)O',
            '123 42\n',
        ),
        (
            'p>+<\n'
            '3(p)>.^>5(+)v.<.^<.v>.',
            '35003',
        ),
        (
            '4(2(+++))[->+++<]>.O',
            '72H',
        ),
    ]
    reg(
        K,
        'qjs',
        ['--std', '--script', '/tools/exp80043a_bfv11.js'],
        tests,
        'https://esolangs.org/wiki/Brainfucker_v1.1',
    )
