import json

D = '__INSERT_TABLE__'
K = 'pull80059'


class Source(str):
    pass


def _encode_seg(s):
    out = []
    buf = []
    for ch in s:
        if ch == '"':
            if buf:
                out.append(',"' + ''.join(buf) + '"')
                buf.clear()
            out.append(',\'"\'')
        elif ch == '\\':
            if buf:
                out.append(',"' + ''.join(buf) + '"')
                buf.clear()
            out.append(",'\\\\'")
        else:
            buf.append(ch)
    if buf:
        out.append(',"' + ''.join(buf) + '"')
    return ''.join(out)


def emit_pull(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = 'ix' + _encode_seg(left) + ',"' + D + '"' + _encode_seg(right) + 'r'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    assert '"' not in d and '\\' not in d
    return d


def _slot(t):
    m = '@@PULL_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({body!r}.replace({slot!r}, d), end='')\n"
    )


labels = {
    K: [
        'Pull',
        'Timeline/stack imperative golf language (ix/b_/B_/M_/m_ timelines, prefix logic, ? if, @ while, /X\\X funcs, , out) / QuickJS',
    ],
}

wrap = {K: emit_pull}

bad = {
    K: [
        '=x1,xr',
        'ix,"unterminated',
        'ixMx,xr',
    ]
}


def register(reg):
    tests = [
        (
            'ix=x1=z0by=x2=z5Mxmy,x,zr',
            '25',
        ),
        (
            'ix=x1=s0@<x6{=s+sx+x1},sr',
            '15',
        ),
        (
            'ix/Ax{?=0%x2{,"E"}?=1%x2{,"O"}}\\A4\\A5r',
            'EO',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80059a_pull.js'], tests, 'https://esolangs.org/wiki/Pull')
