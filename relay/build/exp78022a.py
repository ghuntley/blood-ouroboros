"""Builder module for Wave 780 Lane 22 (exp78022): LongFish (><=>)."""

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


def _encode_segment(text):
    out = []
    buf = []
    for c in text:
        if c == '\n':
            if buf:
                out.append('"' + ''.join(buf) + '"')
                buf.clear()
            out.append('a')
        elif c == '"':
            if buf:
                out.append('"' + ''.join(buf) + '"')
                buf.clear()
            out.append("'\"'")
        else:
            buf.append(c)
    if buf:
        out.append('"' + ''.join(buf) + '"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    row0 = '1v'
    row1 = 'v>' + _encode_segment(left) + '"' + D + '"' + _encode_segment(right) + 'r~'
    row2 = '>lf)?!v' + ('o' * 16) + 'v'
    row3 = '      >l?!;ov'
    row4 = '^           <          <'
    prog = '\n'.join([row0, row1, row2, row3, row4])
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'longfish78022': [
        'LongFish',
        '><=> 2D stack/register Fish superset (u, k, j, q, h, y, z) / QuickJS WASI',
    ],
}

wrap = {'longfish78022': emit}

tests = {
    'longfish78022': [
        ('7&0[hqy&n]j&n;', '87'),
        ('k+nz+n;', '13'),
        ('01u\n  >"KO"roo;', 'KO'),
        ('88*1+o;', 'A'),
    ],
}

bad = {
    'longfish78022': 'j;',
}


def register(reg):
    reg(
        'longfish78022',
        'qjs',
        ['--std', '--script', '/tools/exp78022a_longfish78022.js'],
        tests['longfish78022'],
        'esolangs.org/wiki/LongFish',
    )
