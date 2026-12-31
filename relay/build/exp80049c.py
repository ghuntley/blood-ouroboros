import json

D = '__INSERT_TABLE__'
K = 'mme80049'


class Source(str):
    pass


_LUT = [f'{b} OUT\n' for b in range(128)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_mme(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@MME_SLOT@@'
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
        'MME!',
        'Memory-Map everything! v0.2 (a b copy, [a] deref, ADD, DEC, LABEL, GOTO, IN, OUT, [a] a halt) / QuickJS',
    ]
}

wrap = {K: emit_mme}

bad = {
    K: [
        '',
        '65\n',
        'missing GOTO(a,a)\n',
        '1 FOO(a)\n',
        '[[unclosed OUT\n',
    ]
}


def register(reg):
    tests = [
        (
            '65 c\n'
            '5 n\n'
            '1 one\n'
            '0 zero\n'
            'loop LABEL\n'
            'c OUT\n'
            'one ADD(c)\n'
            'one DEC(n)\n'
            'done GOTO(n,zero)\n'
            'loop GOTO(zero,zero)\n'
            'done LABEL\n'
            '[c] c\n',
            'ABCDE',
        ),
        (
            '10 p\n'
            '72 [p]\n'
            '1 ADD(p)\n'
            '105 [p]\n'
            '10 p\n'
            '[p] OUT\n'
            '1 ADD(p)\n'
            '[p] OUT\n'
            '33 OUT\n',
            'Hi!',
        ),
        (
            '0 sum\n'
            '1 i\n'
            '4 end\n'
            '1 one\n'
            'sumloop LABEL\n'
            'i ADD(sum)\n'
            'one ADD(i)\n'
            'stop GOTO(i,end)\n'
            'sumloop GOTO(one,one)\n'
            'stop LABEL\n'
            '48 ADD(sum)\n'
            'sum OUT\n'
            '[sum] sum\n'
            '120 OUT\n',
            '6',
        ),
    ]
    reg(
        K,
        'qjs',
        ['--std', '--script', '/tools/exp80049c_mme.js'],
        tests,
        'https://esolangs.org/wiki/MME%21',
    )
