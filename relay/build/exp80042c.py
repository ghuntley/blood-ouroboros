import json

D = '__INSERT_TABLE__'
K = 'splinterretnilps80042'


class Source(str):
    pass


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return ''.join('\\' + c for c in d)


def emit_splinter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = dyn(left) + D + dyn(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@SPLINTER_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'const parts = [];\n'
        'for (let i = 0; i < d.length; i++) parts.push("\\\\" + d[i]);\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(parts.join("")));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "enc = ''.join('\\\\' + c for c in d)\n"
        f"print({body!r}.replace({slot!r}, enc), end='')\n"
    )


labels = {
    K: ['Splinter a retnilpS', 'FIFO/LIFO Splinter variant with 26 splinters A-Z (.A LIFO, ,A FIFO, A{...}, \\x print) / QuickJS'],
}

wrap = {K: emit_splinter}

bad = {
    K: [
        'A{\\x',
        '.1',
        '?',
    ]
}


def register(reg):
    tests = [
        (
            'A{\\H\\i}B{\\!\\\n}.A.B',
            'Hi!\n',
        ),
        (
            'A{\\1}B{\\2}C{\\3},A.B,C\\0',
            '2013',
        ),
        (
            'P{\\a}Q{.P.P\\b}R{,P.Q}.R\\\n',
            'aab\na',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80042c_splinter.js'], tests, 'https://esolangs.org/wiki/Splinter_a_retnilpS')
