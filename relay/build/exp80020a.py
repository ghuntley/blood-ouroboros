import json

D = '__INSERT_TABLE__'
K = 'text280020'


class Source(str):
    pass


def emit_text2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    for tok in ('\\n', '__CaT__', '__//', '__\\\\'):
        assert tok not in raw, f'Text 2 cannot embed unescaped command token {tok!r}'
    res = Source(raw + '__//')
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@TEXT2_SLOT@@'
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
    K: ['Text 2', 'Text with embedded commands (__CaT__, __// halt, \\n newline, __\\\\ restart) / QuickJS'],
}

wrap = {K: emit_text2}

bad = {
    K: [
        '',
        'slime__\\\\',
        b'\x00',
        b'\xff\xfe',
    ]
}


def register(reg):
    tests = [
        ('Hello, World!\\n', 'Hello, World!\n'),
        ('alpha__//ignored_tail', 'alpha'),
        ('line1\\nline2__CaT__!__//stop', 'line1\nline2!'),
        ('0123456789\\n9876543210__//xyz', '0123456789\n9876543210'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80020a_text2.js'], tests, 'https://esolangs.org/wiki/Text_2')
