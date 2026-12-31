import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw, k):
    assert raw.isascii() and raw.count(D) == 1
    out = Source(code)
    out.raw = raw
    out.k = k
    assert out.isascii() and out.count(D) == 1
    return out


# ---------------------------------------------------------------------------
# ISCOM (https://esolangs.org/wiki/ISCOM)
# ---------------------------------------------------------------------------

def _iscom_emit_chunk(s):
    parts = []
    run = []

    def flush():
        if run:
            parts.append('"' + ''.join(run) + '"')
            run.clear()

    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != '"':
            run.append(ch)
        else:
            flush()
            parts.append(f'@={o}')
    flush()
    return parts


def emit_iscom(raw):
    left, right = raw.split(D)
    parts = _iscom_emit_chunk(left) + ['"' + D + '"'] + _iscom_emit_chunk(right)
    code = ' '.join(parts) + '\n'
    return _make_source(code, raw, 'iscom80006')


# ---------------------------------------------------------------------------
# Forþ (https://esolangs.org/wiki/For%C3%BE)
# ---------------------------------------------------------------------------

def _forthp_direct_emit(b):
    if b <= 15:
        return f'{b:X}.'
    for x in range(2, 16):
        if b % x == 0 and (b // x) <= 15:
            y = b // x
            return f'{x:X}{y:X}*.'
    q, r = divmod(b, 15)
    assert q <= 15 and r <= 15
    if r == 0:
        return f'F{q:X}*.'
    return f'F{q:X}*{r:X}+.'


_FORTHP_HOT_CHARS = '0123456789abcdef'
_FORTHP_HOT_MAP = {ord(ch): f'{idx:X};' for idx, ch in enumerate(_FORTHP_HOT_CHARS)}
_FORTHP_LUT = [
    _FORTHP_HOT_MAP.get(b, _forthp_direct_emit(b)) for b in range(128)
]
_FORTHP_HEADER = (
    ''.join(
        f'{idx:X}{{{_forthp_direct_emit(ord(ch))}}}'
        for idx, ch in enumerate(_FORTHP_HOT_CHARS)
    )
    + '+' * (len(_FORTHP_HOT_CHARS) - 1)
)


def _forthp_encode(s):
    lut = _FORTHP_LUT
    return ''.join(lut[ord(ch)] for ch in s)


def emit_forthp(raw):
    left, right = raw.split(D)
    code = _FORTHP_HEADER + _forthp_encode(left) + D + _forthp_encode(right)
    return _make_source(code, raw, 'forthp80006')


# ---------------------------------------------------------------------------
# Dynamic table encoder & host wrappers
# ---------------------------------------------------------------------------

def dyn(d, k='iscom80006'):
    assert isinstance(d, str) and d.isascii()
    if k == 'iscom80006':
        if '"' not in d:
            return d
        return d.replace('"', '" @=34 "')
    if k == 'forthp80006':
        lut = _FORTHP_LUT
        return ''.join(lut[ord(c)] for c in d)
    raise KeyError(f'Unknown key: {k}')


def _unused_tag(s):
    i = 0
    while f'@@T{i}@@' in s:
        i += 1
    return f'@@T{i}@@'


def _detect_k(t):
    k = getattr(t, 'k', None)
    if k in ('iscom80006', 'forthp80006'):
        return k
    if t.startswith(_FORTHP_HEADER):
        return 'forthp80006'
    return 'iscom80006'


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    k = _detect_k(t)
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    if k == 'forthp80006':
        return (
            f"const d = '{D}';\n"
            f"const lut = {json.dumps(_FORTHP_LUT)};\n"
            "const parts = new Array(d.length);\n"
            "for (let i = 0; i < d.length; i++) parts[i] = lut[d.charCodeAt(i)];\n"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(parts.join('')));\n"
        )
    return (
        f"const d = '{D}';\n"
        "const enc = d.indexOf('\"') === -1 ? d : d.split('\"').join('\" @=34 \"');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(enc));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    k = _detect_k(t)
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    if k == 'forthp80006':
        return (
            f"d = '{D}'\n"
            f"lut = {json.dumps(_FORTHP_LUT)}\n"
            "enc = ''.join(lut[ord(c)] for c in d)\n"
            f"print({json.dumps(body)}.replace({json.dumps(tag)}, enc), end='')\n"
        )
    return (
        f"d = '{D}'\n"
        "enc = d if '\"' not in d else d.replace('\"', '\" @=34 \"')\n"
        f"print({json.dumps(body)}.replace({json.dumps(tag)}, enc), end='')\n"
    )


labels = {
    'iscom80006': [
        'ISCOM',
        'Cell-based imperative language with chained ops, conditionals, labels, and I/O ports / QuickJS',
    ],
    'forthp80006': [
        'Forþ',
        'Stack-based hex-literal language with functions, loops, and stack rotation / QuickJS',
    ],
}

wrap = {
    'iscom80006': emit_iscom,
    'forthp80006': emit_forthp,
}

tests = {
    'iscom80006': [
        (
            "(Constant and string output)\n"
            ";;A=65 ;;B=66\n"
            "\"ISCOM:\" @=A @=B @='! @=10",
            "ISCOM:AB!\n",
        ),
        (
            "0=1 1=0 ;;L 1=+[0] 0=+1 ?[0]<6 #=L $=1 @=[1] $=0 @=':",
            "15:",
        ),
        (
            "0=5 [0]=7 [0]=*3+1 $=1 @=[5] $=0 @='| 2=_4 2=+10 $=1 @=[2]",
            "22|6",
        ),
    ],
    'forthp80006': [
        (
            "8:*2+. F5v-7B*+. 345c+*2/5*4-.",
            "BCL",
        ),
        (
            "1{9B*2+.} 3[:F3*3++ . 1-] 1(1;) 0(1;)",
            "321e",
        ),
        (
            "7B*2+ 5F* 3B* 0 o[.]",
            "OK!",
        ),
    ],
}

bad = {
    'iscom80006': [
        "0=10/0",
        "@=MISSING_CONST",
        "\"unterminated",
        "(unclosed comment",
    ],
    'forthp80006': [
        "10/",
        ".",
        "[12",
        "1Z",
    ],
}

refs = {
    'iscom80006': 'https://esolangs.org/wiki/ISCOM',
    'forthp80006': 'https://esolangs.org/wiki/For%C3%BE',
}

args_map = {
    'iscom80006': ['--std', '--script', '/tools/exp80006a_iscom80006.js'],
    'forthp80006': ['--std', '--script', '/tools/exp80006a_forthp80006.js'],
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(s)) >= 2 for s in zip(*ts)), k
        reg(k, 'qjs', args_map[k], ts, refs[k])
