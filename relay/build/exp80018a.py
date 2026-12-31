import json

D = '__INSERT_TABLE__'
K = 'tau80018'
NAME = 'Tau (Dmiz)'
REF = 'https://esolangs.org/wiki/Tau_%28Dmiz%29'


class Source(str):
    pass


def _tau_esc(s: str) -> str:
    return s.replace('\\', '\\\\').replace('[', '\\[').replace(']', '\\]')


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    return '[' + _tau_esc(d) + '])'


def emit_tau(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('[' + _tau_esc(left) + '])')
    parts.append(D)
    if right:
        parts.append('[' + _tau_esc(right) + '])')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
    return res


def _slot(t: str) -> str:
    m = '@@TAU_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "const enc = '[' + d.replace(/\\\\/g, '\\\\\\\\').replace(/\\[/g, '\\\\[').replace(/\\]/g, '\\\\]') + '])';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "enc = '[' + d.replace('\\\\', '\\\\\\\\').replace('[', '\\\\[').replace(']', '\\\\]') + '])'\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


labels = {
    K: [
        NAME,
        'Text and stack-based esolang ([...] literals, ) print, +/*/%/-/#/$ unary/string ops, :/;/</>/\\/{ control) / QuickJS',
    ]
}

wrap = {K: emit_tau}

bad = {
    K: [
        '[unclosed',
        ')',
        '´5´/',
        '@',
    ]
}


def register(reg):
    tests = [
        (
            '[.^))].^))',
            '[.^))].^))',
        ),
        (
            '´5#´2#/)'
            '´3#´2#*)'
            '´5#´2#-)'
            '´3#´2#+$)',
            '3******35',
        ),
        (
            '[!dlroW ,olleH]=)'
            '[\\[no\\])][A][B]:\\'
            '[\\[ yes\\])][A][A]:\\'
            '´3#.´;[,\\[*\\]-#\\[o\\]).´;]{,',
            'Hello, World! yesooo',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80018a_tau.js'], tests, REF)
