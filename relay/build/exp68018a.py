import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

def _encode_ciol_chunk(s):
    if ';' not in s:
        return 'r' + s + ';' if s else ''
    parts = []
    segs = s.split(';')
    for idx, seg in enumerate(segs):
        if seg:
            parts.append('r' + seg + ';')
        if idx + 1 < len(segs):
            parts.append('R;')
    return ''.join(parts)

def _emit_ciol(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ once'
    left, right = raw.split(D)
    res = Source(_encode_ciol_chunk(left) + 'r' + D + ';' + _encode_ciol_chunk(right) + '*')
    res.raw = raw
    res.k = 'ciol68018'
    return res

wrap = {
    'ciol68018': _emit_ciol,
}

def _pick_tag(s):
    idx = 0
    while True:
        tag = f'@@TBL{idx}@@'
        if tag not in s:
            return tag
        idx += 1

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(d));"
    )

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    return (
        f"d={D!r}\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},d),end='')\n"
    )

labels = {
    'ciol68018': ['CIOL', 'Cell tape, R1-R3 arithmetic registers, relative jumps and inline r/R esolang / QuickJS WASI'],
}

_SPECS = {
    'ciol68018': (
        'qjs',
        ['--std', '--script', '/tools/exp68018a_ciol68018.js'],
        'esolangs.org/wiki/CIOL',
        [
            # 1. Register arithmetic (R1-R3 via / and \, m/s/d/a, i clear, o output, * halt)
            (
                '++++++p+P/++++++p+P/mp+P\\os\\p--P+++++++++/i+++++++p+P/mp+P\\op--P/i+++p+P/dp+P\\oa\\o*',
                'Hi#l',
            ),
            # 2. One-way [...] do-while loop, nested loop, inline r...;/R<ch>, forward jump j, * halt
            (
                '[R0]+++[R1p++[R2-]P-]r;R;++++jrNO;rOK;*rDEAD;',
                '0122122122;OK',
            ),
            # 3. Forward j + backward J jumps returning to rBACK;* and halting cleanly
            (
                'p++++++++++++++P+++++++jrBACK;*rFWD;pJ',
                'FWDBACK',
            ),
            # 4. Inline punctuation / multiline r...; + R; emission
            (
                'rhello, CIOL;R;r\nline2!;*',
                'hello, CIOL;\nline2!',
            ),
        ],
    ),
}

bad = {
    'ciol68018': 'd*',
}

def register(reg):
    for k, (vm, args, ref, tests) in _SPECS.items():
        reg(k, vm, args, tests, ref)

