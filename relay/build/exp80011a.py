import json

D = '__INSERT_TABLE__'
K = 'stueued80011'


class Source(str):
    pass


_LUT = [f'#{b}!' for b in range(128)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_stueued(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@STUEUED_SLOT@@'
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
    K: ['Stueued', '2D stack/queue-based esolang (><^v, #0-9~:, .,, +-*/%, X skip) / QuickJS'],
}

wrap = {K: emit_stueued}

bad = {
    K: [
        '',
        '!',
        '5',
        ',',
        '><',
    ]
}


def register(reg):
    fib = (
        '#1#0#8> :Xv~~~#10!\n'
        '      ^   >#1-.:?#32!.:.,.,,+..,.,,,v\n'
        '      ^                             <\n'
    )
    arith = '#10#3+#4-#2*#5/#3%? #32!#7#0/? #32!#7#0%? #32!#3#8-?'
    routed = (
        '>v\n'
        ' >#0X>v\n'
        ' v    <\n'
        ' >#83!#116!#117!#101!#117!#101!#100!#33!#10!\n'
    )
    tests = [
        (fib, '0 1 1 2 3 5 8 13 \n'),
        (arith, '0 -1 0 -5'),
        (routed, 'Stueued!\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80011a_stueued.js'], tests, 'https://esolangs.org/wiki/Stueued')
