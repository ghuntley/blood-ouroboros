import json

D = '__INSERT_TABLE__'
K = 'underloadish80035'
_ANCHOR = 40
_HEADER = '5:+:+:+'  # pushes 40 onto the stack
_FOOTER = '!'        # pops anchor 40


class Source(str):
    pass


def _build_lut():
    scratch = {d: str(d) for d in range(10)}
    changed = True
    while changed:
        changed = False
        for x in list(scratch.keys()):
            cx = scratch[x]
            if 2 * x < 256:
                c2 = cx + ':+'
                if 2 * x not in scratch or len(c2) < len(scratch[2 * x]):
                    scratch[2 * x] = c2
                    changed = True
            if 3 * x < 256:
                c3 = cx + '::++'
                if 3 * x not in scratch or len(c3) < len(scratch[3 * x]):
                    scratch[3 * x] = c3
                    changed = True
            for d in range(1, 10):
                if x + d < 256:
                    cd = cx + str(d) + '+'
                    if x + d not in scratch or len(cd) < len(scratch[x + d]):
                        scratch[x + d] = cd
                        changed = True
            for y in list(scratch.keys()):
                if x + y < 256:
                    cxy = cx + scratch[y] + '+'
                    if x + y not in scratch or len(cxy) < len(scratch[x + y]):
                        scratch[x + y] = cxy
                        changed = True

    with_anchor = dict(scratch)
    with_anchor[_ANCHOR] = ':'
    changed = True
    while changed:
        changed = False
        for x in list(with_anchor.keys()):
            cx = with_anchor[x]
            if 2 * x < 256:
                c2 = cx + ':+'
                if 2 * x not in with_anchor or len(c2) < len(with_anchor[2 * x]):
                    with_anchor[2 * x] = c2
                    changed = True
            if 3 * x < 256:
                c3 = cx + '::++'
                if 3 * x not in with_anchor or len(c3) < len(with_anchor[3 * x]):
                    with_anchor[3 * x] = c3
                    changed = True
            for d in range(1, 10):
                if x + d < 256:
                    cd = cx + str(d) + '+'
                    if x + d not in with_anchor or len(cd) < len(with_anchor[x + d]):
                        with_anchor[x + d] = cd
                        changed = True
            for y, cy in scratch.items():
                if x + y < 256:
                    cxy = cx + cy + '+'
                    if x + y not in with_anchor or len(cxy) < len(with_anchor[x + y]):
                        with_anchor[x + y] = cxy
                        changed = True

    return [with_anchor[b] + 'S' for b in range(128)]


_LUT = _build_lut()


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    lut = _LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_underloadish(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _HEADER + dyn(left) + D + dyn(right) + _FOOTER
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@ULD_SLOT@@'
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
        'Underloadish',
        'Stack-based Underload derivative (0-9 push, + add, : dup, ~ swap, ! drop, S Unicode char output; no ()/a) / QuickJS',
    ],
}

wrap = {K: emit_underloadish}

bad = {
    K: [
        '(abc)S',
        '9a',
        '+',
        'S',
        '?',
    ]
}


def register(reg):
    tests = [
        # 1. Arithmetic, doubling via :+, and ASCII char output
        ('9:+:+:+S9:+:+:+9:+9+6++S8:+:+1+S5:+S', 'Hi!\n'),
        # 2. Stack ops (: dup, ~ swap, ! drop, + add)
        ('5:+9+:+:+:3+~9!~SS', 'OL'),
        # 3. Unicode code point output via S (U+03A9 = 937 = 'Ω')
        ('7:+:+:+:+:+:+:+9+9+9+9+5+S', '\u03a9'),
    ]
    reg(
        K,
        'qjs',
        ['--std', '--script', '/tools/exp80035a_underloadish.js'],
        tests,
        'https://esolangs.org/wiki/Underloadish',
    )
