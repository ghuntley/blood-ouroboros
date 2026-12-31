import json

D = '__INSERT_TABLE__'
K = 'rsi80002'


class Source(str):
    pass


def _build_lut():
    lut = []
    for b in range(128):
        if 32 <= b <= 126:
            lut.append(f'I$#{chr(b)}.')
        elif b < 32:
            decs = ''.join(('I' if i % 10 == 0 else '') + 'x' for i in range(32 - b))
            lut.append('I$# ' + decs + 'I.')
        else:
            lut.append('I$#~I+.')
    return lut


_LUT = _build_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_rsi0(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = '>+r' + dyn(left) + D + dyn(right) + ' '
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@RSI_SLOT@@'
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
        "RaiseAfloppaFan's Stupid Idea 0",
        '2D/3D grid + 2763-cell tape + A/B/C registers + self-modifying $/P + mirrors + sanity mechanic / QuickJS',
    ],
}

wrap = {K: emit_rsi0}

bad = {
    K: [
        'The pointer got lost.',
        '@',
        '',
    ]
}


def register(reg):
    tests = [
        (
            '>+++v\n'
            'vIx<<\n'
            '>I`^v\n'
            '    >+rI$#O.I$#K. ',
            'OK',
        ),
        (
            '>+r$#vIPX.\n'
            '         >Aw+rI$#M.I$#O.I$#D. ',
            'MOD',
        ),
        (
            '>+r$#A.I$#B.\\\n'
            '       .C#$I/',
            'ABC',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80002c_rsi80002.js'], tests, "https://esolangs.org/wiki/RaiseAfloppaFan%27s_Stupid_Idea_0")
