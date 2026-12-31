"""Builder module for Wave 770 Lane 45 (exp77045): HALT."""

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


def _escape_halt_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '1 TYPE "' + _escape_halt_dq(left) + D + _escape_halt_dq(right) + '"; HALT;\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'halt77045': [
        'HALT',
        'Line-numbered string-processing esolang (TYPE, STORE, KEEP, IF/ELSE, GET, GOTO, multi-pass ---) / QuickJS WASI',
    ],
}

wrap = {'halt77045': emit}

tests = {
    'halt77045': [
        (
            '1 TYPE "Hello, World!"; HALT;\n',
            'Hello, World!',
        ),
        (
            '# Multi-pass string reversal using KEEP 0\n'
            '1 TYPE "desserts"; HALT;\n'
            '---\n'
            '1 KEEP 0; INCREMENT;\n',
            'stressed',
        ),
        (
            '1 TYPE "ab!cd"; HALT;\n'
            '---\n'
            '1 IF "!" 4 ELSE 2;\n'
            '2 STORE 0; INCREMENT;\n'
            '3 GOTO 1;\n'
            '4 CONTINUE 1; STORE 0; HALT;\n',
            'abc',
        ),
        (
            "# Single-quoted strings and GET output-stack check\n"
            "1 TYPE 'XY'; GET 1 3 ELSE 2;\n"
            "2 TYPE 'BAD'; HALT;\n"
            "3 TYPE 'Z'; HALT;\n",
            'XYZ',
        ),
    ],
}

bad = {
    'halt77045': '1 TYPE "unterminated string without closing quote\n',
}


def register(reg):
    reg(
        'halt77045',
        'qjs',
        ['--std', '--script', '/tools/exp77045a_halt77045.js'],
        tests['halt77045'],
        'https://esolangs.org/wiki/HALT',
    )
