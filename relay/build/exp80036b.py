import json

D = '__INSERT_TABLE__'
K = 'insomnia2_80036'
NAME = 'Insomnia 2.0'
REF = 'https://esolangs.org/wiki/Insomnia_2.0'


class Source(str):
    pass


# Shortest Insomnia 2.0 printable-ASCII sequences from (group=0, bit_pos=0)
# that set group to byte b (0..127), emit it via '?' (63: output char + move to fresh zero group, bit_pos=0),
# without crossing bit 0..7 boundaries via 0/1.
_INSOMNIA2_LUT = [
    '?', 'FFFFFdo?', 'FdFdFFo?', 'FFFFFy?', 'FdFdFu?', 'FFFFFFu?', 'FdFdFdu?', 'FFFdo?',
    'FdFdy?', 'FFdFddoo?', 'FddddFoo?', 'FFdFdyo?', 'FdFddo?', 'FFFFFdy?', 'FdFdFFy?', 'FFFy?',
    'FFFGp?', 'FFFFddu?', 'FdFddFu?', 'FFFFdu?', 'FdFddy?', 'FFFFdFo?', 'FdFdddo?', 'FFFFu?',
    'FFFFyp?', 'FFFFdFy?', 'FdFdddy?', 'FFFFFo?', 'FFFFdop?', 'FFdFFFoo?', 'FdddFdoo?', 'Fdp?',
    'FFp?', 'FFddFdoo?', 'FddFFFoo?', 'FFddFyo?', 'FdFFFo?', 'FFFdddy?', 'FdFFdFy?', 'FFFdpy?',
    'FdFFu?', 'FFFdddo?', 'FdFFdFo?', 'FFFddy?', 'FdFFdu?', 'FFFddFu?', 'FdFFddu?', 'FFFpz?',
    'FdFy?', 'FFFdFFy?', 'FdFFFdy?', 'FFFddo?', 'FFFdFop?', 'FFdddFoo?', 'FddFddoo?', 'FFFdy?',
    'FdFdo?', 'FFFdFdu?', 'FdFFFFu?', 'FFFdFu?', 'FdFFFy?', 'FFFdFFo?', 'FdFFFdo?', 'Fz?',
    'Fk?', 'FFddddu?', 'FddFdFu?', 'FFdddu?', 'FddFdy?', 'FFdddFo?', 'FddFddo?', 'FFddu?',
    'FFFFoe?', 'FFdddFy?', 'FddFddy?', 'FFddFo?', 'FFdddop?', 'FFFdFFoo?', 'FdFFFdoo?', 'FFdu?',
    'FdFo?', 'FFddFdo?', 'FddFFFo?', 'FFddFy?', 'FddFFu?', 'FFddFFu?', 'FddFFdu?', 'FFdFo?',
    'FddFy?', 'FFFdddoo?', 'FdFFdFoo?', 'FFFddyo?', 'FddFdo?', 'FFddFdy?', 'FddFFFy?', 'FFu?',
    'Fdu?', 'FFdFFFy?', 'FdddFdy?', 'FFdFdo?', 'FFdFFop?', 'FFFFdFoo?', 'FdFdddoo?', 'FFdFy?',
    'FddFo?', 'FFdFFdu?', 'FdddFFu?', 'FFdFFu?', 'FdddFy?', 'FFdFFFo?', 'FdddFdo?', 'FFFo?',
    'Fddu?', 'FFFFFdoo?', 'FdFdFFoo?', 'FFFFFyo?', 'FdddFo?', 'FFdFddy?', 'FddddFy?', 'FFFFGo?',
    'Fdddu?', 'FFdFddo?', 'FddddFo?', 'FFdFdy?', 'Fddddu?', 'FFdFdFu?', 'Fdddddu?', 'H?',
]


def dyn(d, k=K):
    assert k == K
    assert isinstance(d, str) and d.isascii()
    lut = _INSOMNIA2_LUT
    return ''.join(lut[ord(c)] for c in d)


def emit_insomnia2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@INSOMNIA2_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_INSOMNIA2_LUT)
    return (
        f"const d = {json.dumps(D)};\n"
        f"const lut = {lut_json};\n"
        "const parts = [];\n"
        "for (let i = 0; i < d.length; i++) parts.push(lut[d.charCodeAt(i)]);\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join('')));\n"
    )


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_INSOMNIA2_LUT)
    return (
        f"d = {json.dumps(D)}\n"
        f"lut = {lut_json}\n"
        "enc = ''.join(lut[ord(c)] for c in d)\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


labels = {
    K: [NAME, 'ASCII-digit-decoded 8-bit group bit-manipulation esolang (0-9 commands with 7 flip-all-bits) / QuickJS'],
}

wrap = {K: emit_insomnia2}

bad = {
    K: [
        '',
        'X',
        'Z',
        b'\xff',
        'FWa',
    ]
}

tests = [
    # Exercises command 7 (flip all bits in group), 0 (flip+right), 5 (digit output), 3 (next group)
    ('FF5F5', '192127'),
    # Multi-iteration 8..9 while loop + 7 + 0 + 5
    ('FFFU2Z', '31311515773311'),
    # Full ASCII output via 0/1/2/7/? (6+3)
    (dyn('Insomnia 2.0!\n'), 'Insomnia 2.0!\n'),
    # Wrapper composition test
    (emit_insomnia2('a!\n__INSERT_TABLE__').replace(D, dyn('Z')), 'a!\nZ'),
]


def register(reg):
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80036a_insomnia2.js'], tests, REF)
