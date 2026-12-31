D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _encode_j_parts(text):
    parts = []
    buf = []
    for ch in text:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append("''" if ch == "'" else ch)
        else:
            if buf:
                parts.append("'" + ''.join(buf) + "'")
                buf.clear()
            parts.append('(%d{a.)' % o)
    if buf:
        parts.append("'" + ''.join(buf) + "'")
    return parts


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = _encode_j_parts(left) + ["'" + D + "'"] + _encode_j_parts(right)
    prog = '(1!:2&4)' + ','.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'jx77051': [
        'Jx',
        'J806 + Jx1 tacit array extensions (strand [: ... ]:, verb copulas =../=::, trigger/trap [./]., evoke ~) / QuickJS WASI',
    ],
}

wrap = {'jx77051': emit}

tests = {
    'jx77051': [
        (
            "echo 'Hello, World!'\n",
            'Hello, World!\n',
        ),
        (
            "test=. verb define\n"
            "=::~ 'XX'\n"
            "echo XX\n"
            "=..~ 'XXX'\n"
            "echo XXX\n"
            ")\n"
            "test ''\n"
            "assert 'XX' -: \". 'XX'\n",
            'XX\nXXX\n',
        ),
        (
            "'λ λ0 λ1' =. 10 20 30\n"
            "echo λ + λ0 * λ1\n"
            "echo > 2 { [: +/ - 0 1 2 ]:\n"
            "echo ([: *: +:) 5\n",
            '610\n0 1 2\n100\n',
        ),
        (
            "f=. 3 : 'y + [. 42'\n"
            "echo (f ].) 5\n"
            "(1!:2&4) 'avg=',\": (+/ % #) 10 20 30 40\n",
            '42\navg=25',
        ),
    ],
}

bad = {
    'jx77051': (
        "test=. verb define\n"
        "=::~ 'XX'\n"
        ")\n"
        "test ''\n"
        "assert 'YY' -: \". 'XX'\n"
    ),
}


def register(reg):
    reg(
        'jx77051',
        'qjs',
        ['--std', '--script', '/tools/exp77051a_jx77051.js'],
        tests['jx77051'],
        'http://www.2bestsystems.com/foundation/j/jx1/',
    )
