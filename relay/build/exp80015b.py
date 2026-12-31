import json

D = '__INSERT_TABLE__'
K = 'tabrain80015'

_CMD_CHARS = set('+-><[]{}(|),./;$*"#@0123456789')


class Source(str):
    pass


def _build_lut():
    lut = []
    for o in range(128):
        ch = chr(o)
        if 32 <= o <= 126 and ch not in _CMD_CHARS:
            lut.append(ch + '.')
        else:
            lut.append('"' + ch + '.')
    return lut


_LUT = _build_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_tabrain(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@TABRAIN_SLOT@@'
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
    K: ['TAbrain', 'Extended Brainfuck derivative with {n{...|...} if-else, * # @ ; $ / and " char-quoting / QuickJS'],
}

wrap = {K: emit_tabrain}

bad = {
    K: [
        '[+.',
        '{abc{+}',
        'a."',
        '<',
    ]
}


def register(reg):
    tests = [
        (
            'h.e.l..o.w.o.r.l.d.',
            'helloworld',
        ),
        (
            ';+++++[>+++++<-]>+++/',
            '28',
        ),
        (
            ';#10{20{"A.|"B.}>#67."!.$"X.',
            'BC!',
        ),
        (
            '#65{65{"Y.|"N.}".+.>++++>+++<*/',
            'Y/12',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80015b_tabrain.js'], tests, 'https://esolangs.org/wiki/TAbrain')
