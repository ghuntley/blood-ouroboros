"""Wave 800 Lane 13 (a13): SSBPL and Mindfunc."""
import json

D = '__INSERT_TABLE__'

SSBPL_K = 'ssbpl80013'
MINDFUNC_K = 'mindfunc80013'


class Source(str):
    pass


# --- SSBPL encoding (3.0x per byte, 128-ASCII lookup) ---
def _build_ssbpl_lut():
    lut = []
    for o in range(128):
        if 33 <= o <= 126 and o != 39:
            lut.append("'" + chr(o) + '.')
        else:
            lut.append(f'{o}.')
    return tuple(lut)


_SSBPL_LUT = _build_ssbpl_lut()


# --- Mindfunc encoding (7.0x per byte via base-6 3-arg consumer) ---
_MF_HEADER = (
    '(0)(1+)(2++)(3+++)(4++++)(5+++++)'
    '(g5+)(hgg)(ihg)(jhh)(kjg)'
    '(lkg)(mll)(nml)'
    '((abc)pabc.[-])'
)


def _build_mf_lut():
    c36 = ('0', 'l', 'm', 'n')
    c6 = ('0', 'g', 'h', 'i', 'j', 'k')
    c1 = ('0', '1', '2', '3', '4', '5')
    lut = []
    for o in range(128):
        q36, rem = divmod(o, 36)
        q6, r1 = divmod(rem, 6)
        lut.append(f'p;{c36[q36]};{c6[q6]};{c1[r1]}')
    return tuple(lut)


_MF_LUT = _build_mf_lut()


def dyn(d, k=SSBPL_K):
    assert isinstance(d, str) and d.isascii()
    if k == SSBPL_K:
        lut = _SSBPL_LUT
    elif k == MINDFUNC_K:
        lut = _MF_LUT
    else:
        raise ValueError(f'Unknown key for dyn: {k!r}')
    return ''.join(lut[ord(c)] for c in d)


def emit_ssbpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = dyn(left, SSBPL_K) + D + dyn(right, SSBPL_K)
    res = Source(text)
    res.raw = raw
    res.k = SSBPL_K
    return res


def emit_mindfunc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = _MF_HEADER + dyn(left, MINDFUNC_K) + D + dyn(right, MINDFUNC_K)
    res = Source(text)
    res.raw = raw
    res.k = MINDFUNC_K
    return res


def _slot(t):
    m = '@@EXP80013_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def _lut_for_source(t):
    k = getattr(t, 'k', None)
    if k == MINDFUNC_K or (k is None and str(t).startswith(_MF_HEADER)):
        return _MF_LUT
    return _SSBPL_LUT


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(list(_lut_for_source(t)))
    return (
        f"const d = '{D}';\n"
        f'const lut = {lut_json};\n'
        'const chunks = [];\n'
        "let buf = '';\n"
        'for (let i = 0; i < d.length; i++) {\n'
        '  buf += lut[d.charCodeAt(i)];\n'
        '  if ((i & 1023) === 1023) { chunks.push(buf); buf = ""; }\n'
        '}\n'
        'if (buf) chunks.push(buf);\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(chunks.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(list(_lut_for_source(t)))
    return (
        f"d = '{D}'\n"
        f'lut = {lut_json}\n'
        "enc = ''.join(lut[ord(c)] for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    SSBPL_K: [
        'SSBPL',
        'Simple Stack Based Programming Language: 16-bit stack, lambdas [x] ! ? #, variables a..z, heap @ \\, return-save ; / QuickJS',
    ],
    MINDFUNC_K: [
        'Mindfunc',
        'Functional Brainfuck extension: named consumers ((args)name body), lambdas {(args)body}, composition, tape & loops / QuickJS',
    ],
}

wrap = {
    SSBPL_K: emit_ssbpl,
    MINDFUNC_K: emit_mindfunc,
}

bad = {
    SSBPL_K: [
        '[1 2 +',
        '1 0 /',
        '1 +',
        'X',
    ],
    MINDFUNC_K: [
        '((f)2 ff',
        '2;+',
        '((a)a +',
        '(;+)',
    ],
}


def register(reg):
    ssbpl_tests = [
        (
            "0a`1b`1 [10<;:] [a\"b\"+ b\"a` $b` $'0+. ;:] #",
            '12358=',
        ),
        (
            "'H.'e.'l$..'o.',.' .'w.'o.'r.'l.'d.'!.",
            'Hello, world!',
        ),
        (
            "65 66 67 3\\ a` a\"@ . . . 5 5 = ['!.] ?",
            'CBA!',
        ),
    ]
    reg(
        SSBPL_K,
        'qjs',
        ['--std', '--script', '/tools/exp80013a_ssbpl.js'],
        ssbpl_tests,
        'https://esolangs.org/wiki/SSBPL',
    )

    mindfunc_tests = [
        (
            '((f)2 ff)\n'
            '((lr)m r [-] l [-r+l])\n'
            '(p #>#>#> <<<)\n'
            '>\n'
            '{(f)fff};(2;+)-\n'
            'p\n'
            '<.>\n'
            'm;{<<};{>>}\n'
            'p\n',
            '500\x00005',
        ),
        (
            '((f)4 ffff)\n'
            '4;(4;+)\n'
            '[->++++<]\n'
            '> + .\n',
            'A',
        ),
        (
            '(l <<)\n'
            '((fg)a > f > g)\n'
            '++++++++++\n'
            '[- a;{++++++++};{+++++++++++} l]\n'
            '> - . > + .\n',
            'Oo',
        ),
    ]
    reg(
        MINDFUNC_K,
        'qjs',
        ['--std', '--script', '/tools/exp80013a_mindfunc.js'],
        mindfunc_tests,
        'https://esolangs.org/wiki/Mindfunc',
    )
