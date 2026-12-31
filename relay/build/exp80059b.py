import json

D = '__INSERT_TABLE__'
K = 'spielen80059'


class Source(str):
    pass


def _encode_seg(s):
    out = []
    buf = []
    for ch in s:
        if ch == '"':
            if buf:
                out.append('<"' + ''.join(buf) + '"')
                buf.clear()
            out.append("<'\"'")
        elif ch == '\\':
            if buf:
                out.append('<"' + ''.join(buf) + '"')
                buf.clear()
            out.append("<'\\\\'")
        else:
            buf.append(ch)
    if buf:
        out.append('<"' + ''.join(buf) + '"')
    return ''.join(out)


def emit_spielen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _encode_seg(left) + '<"' + D + '"' + _encode_seg(right) + '.0'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    assert '"' not in d and '\\' not in d
    return d


def _slot(t):
    m = '@@SPIELEN_SLOT@@'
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
        'Spielen',
        'APL-inspired ASCII symbolic golfing language (# \' = " types, : ; < > ops, ! while-if, + else, . halt) / QuickJS',
    ],
}

wrap = {K: emit_spielen}

bad = {
    K: [
        '<"unterminated.0',
        '<missingvar.0',
        'x#0!x<5(<x',
    ]
}


def register(reg):
    tests = [
        (
            '<"Hello world!".0',
            'Hello world!',
        ),
        (
            'x#1 s#0 !x<6(s#s+x x:) <s.0',
            '15',
        ),
        (
            'n#1 !n<6(n%2,0(<"E")+(<"O") n:).0',
            'OEOEO',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80059b_spielen.js'], tests, 'https://esolangs.org/wiki/Spielen')
