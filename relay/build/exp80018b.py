import json

D = '__INSERT_TABLE__'
K = 'swhoopie80018'
NAME = 'SWhoopieenddns'
REF = 'https://esolangs.org/wiki/SWhoopieenddns'


class Source(str):
    pass


def _build_lut():
    lut = [None] * 128
    reserved = set('elnrs')
    for o in range(128):
        ch = chr(o)
        if ch in reserved:
            lut[o] = 'e' + ch
        elif ('A' <= ch <= 'Z') or ('a' <= ch <= 'z') or ch == ' ':
            lut[o] = ch
        else:
            lut[o] = 'n' + ''.join(chr(97 + int(d)) for d in str(o)) + 'n'
    return lut


_LUT = _build_lut()
_TRANS = {o: _LUT[o] for o in range(128)}


def _encode_str(s: str) -> str:
    return s.translate(_TRANS)


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    return _encode_str(d)


def emit_swhoopie(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'printl s{_encode_str(left)}{D}{_encode_str(right)}s r\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t: str) -> str:
    m = '@@SWHOOPIE_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    lut_json = json.dumps(_LUT)
    return (
        f"const d = {json.dumps(D)};\n"
        f"const lut = {lut_json};\n"
        "const parts = new Array(d.length);\n"
        "for (let i = 0; i < d.length; i++) parts[i] = lut[d.charCodeAt(i)];\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join('')));\n"
    )


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    trans_json = json.dumps({o: _LUT[o] for o in range(128)})
    return (
        f"d = {json.dumps(D)}\n"
        f"trans = {{int(k): v for k, v in {trans_json}.items()}}\n"
        "enc = d.translate(trans)\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


labels = {
    K: [
        NAME,
        'Letter-digit (n[a-j]+n) and e-escaped/interpolated string (s...s, l...r) esolang with print/ascii / QuickJS',
    ]
}

wrap = {K: emit_swhoopie}

bad = {
    K: [
        'printl sunclosed r',
        'unknownl sHis r',
        'printl sBad!s r',
        'printl sBad nxzn s r',
    ]
}


def register(reg):
    tests = [
        (
            'printl sSupnddns r',
            'Sup!',
        ),
        (
            'printl sHeeelelol asciilneenr r woereldl asciilnddnr rs r',
            'Hello, world!',
        ),
        (
            'printl sIteem nfdnnfenl asciilnfdnr rnbanOKnddns r',
            'Item 565\nOK!',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80018b_swhoopie.js'], tests, REF)
