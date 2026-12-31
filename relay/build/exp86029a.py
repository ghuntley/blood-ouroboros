D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert res.count(D) == 1
    return res


def emit_blandfruit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_parts = left.split('.')
    right_parts = right.split('.')
    out = []
    for part in left_parts[:-1]:
        if part:
            out.append('"' + part + '.')
        out.append(':')
    out.append('"' + left_parts[-1] + D + right_parts[0] + '.')
    for part in right_parts[1:]:
        out.append(':')
        if part:
            out.append('"' + part + '.')
    out.append('>')
    prog = ''.join(out)
    return _make_source(raw, prog, 'blandfruit86029')


wrap = {
    'blandfruit86029': emit_blandfruit,
}


_CTRL_1 = '"Hello.va.*", .va.*^a."Blandfruit.:>'

_CTRL_2 = '"3.vn.*"0.vz.*^z.xn.28.8.*^n.>*#n.-n.`n.@-26.*"done.>'

_CTRL_3 = '"5.vk.*#k.+k.+k.`k."7.xk.8.25.*^k.":match.>@16.*^k.":miss.>*'

_CTRL_4 = '_#####.v#####.*" COMMENT GOES HERE .*^#####._#####."a.:"b.:"c.:>'


SPECS = {
    'blandfruit86029': (
        'blandfruit',
        'Blandfruit v0.0.2 string/integer esoteric language (working space, >/<, v/^/_ vars, */"/:/#/`/+/-/@/x, .-args) / CPython WASI',
        'https://github.com/zippynk/blandfruit',
        [
            (_CTRL_1, 'Hello, Blandfruit.'),
            (_CTRL_2, '321done'),
            (_CTRL_3, '7:match'),
            (_CTRL_4, 'a.b.c.'),
        ],
        [
            '"unterminated',
            '@notanint.',
            '"abc.vx.#x.',
            '"abc.vx.+x.',
            '@999.',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86029a.py', k], tests, ref)
