import json

D = '__INSERT_TABLE__'
K = 'symcharic80046'
REF = 'https://esolangs.org/wiki/Symch%2Ar%21c'


class Source(str):
    pass


# Digit mapping: 1..9 -> !@#$%^&*(, 0 -> )
_DIGITS = ')!@#$%^&*('


def _enc_num(n):
    if n == 0:
        return ')'
    out = []
    while n > 0:
        out.append(_DIGITS[n % 10])
        n //= 10
    out.reverse()
    return ''.join(out)


_LUT = [f'+{_enc_num(b)};>!;' for b in range(128)]


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_symcharic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right) + '>_!;='
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@SYM_SLOT@@'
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
        'Symch*r!c',
        'Symbol-only cell esolang (!@#$%^&*() base-10 literals, > + , {} ? = [] /) / QuickJS',
    ],
}

wrap = {K: emit_symcharic}

bad = {
    K: [
        '',
        '+!@',
        '+;>!;=',
        '+!;{>!;',
        '>_!;=',
        'abc',
    ]
}


def register(reg):
    tests = [
        # 1. Official Hello World from esolangs.org/wiki/Symch*r!c
        (
            '+&@;>!;+!)!;>!;+!)*;>!;+!)*;>!;+!!!;>!;//+#@;//>!;+*&;>!;+!!!;>!;+!!$;>!;+!)*;>!;+!));=',
            'Hello World',
        ),
        # 2. Loop multiplication (6 * 8 = 48 = '0') using {} loop and negative pointer offset
        (
            '+%;{>!;+*;>_!;+_!;}+^^;>!;+!;=',
            'A1',
        ),
        # 3. Reset command ',' with comments [...] and '/' separators
        (
            '+^%;>!;+^%;,[reset cells]>_!;/+&@;>!;+!)%;=',
            'Hi',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80046a_symcharic.js'], tests, REF)
