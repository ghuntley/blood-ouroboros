import json

D = '__INSERT_TABLE__'
K = 'somp80034'


class Source(str):
    pass


_LUT = [f'^{b}.' for b in range(128)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_somp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@SOMP_SLOT@@'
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
    K: ['Somp', 'Two-stack and label/subroutine esolang (^ push, . char output, + - ! @ / : A-Z ;) / QuickJS'],
}

wrap = {K: emit_somp}

bad = {
    K: [
        '.',
        'Z',
        '^65.?',
    ]
}


def register(reg):
    tests = [
        (
            '^104^101^108^108^111^32^119^111^114^108^100^10&............',
            'hello world\n',
        ),
        (
            '^5:|^48+.^1-+|!@/:$;',
            '54321',
        ),
        (
            '^12P^43.^30P^61.^12^30+P;P:%~^48+.^48+.;',
            '12+30=42',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80034a_somp.js'], tests, 'https://esolangs.org/wiki/Somp')
