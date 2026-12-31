D = '__INSERT_TABLE__'
K = 'ocpl80052'


class Source(str):
    pass


def _escape_ocpl_str(s):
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
        else:
            assert 32 <= o < 127, f'unsupported char {o}'
            out.append(c)
    return ''.join(out)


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
    tag = '~OCPL0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~OCPL%d~' % i
    return tag


def emit_ocpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = '!(\"' + _escape_ocpl_str(left) + D + _escape_ocpl_str(right) + '\")\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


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
        + "'));\n"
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


labels = {
    K: ['One Command Programming Language(OCPL)', 'Single-command !(...) language with 7 arities (print, var/list, func def/call, if/else/finally, while, append) / QuickJS'],
}

wrap = {K: emit_ocpl}

bad = {
    K: [
        '!()\n',
        '!("unclosed\n',
        '!(unknown_var)\n',
    ]
}


def register(reg):
    tests = [
        (
            '!("Hello, World!")\n',
            'Hello, World!',
        ),
        (
            '!("x", 3)\n'
            '!("x>0", !("x is " + x + ";"), null, !("done"))\n'
            '!("y", 1)\n'
            '!("y<4", !("[" + y + "]") !("y", "y + 1"), null, null, null)\n',
            'x is 3;done[1][2][3]',
        ),
        (
            '!("List", [10, 20])\n'
            '!("List", 30, null, null, null, null)\n'
            '!("DoubleSum", n, !(n * 2 + List[2]))\n'
            '!("DoubleSum", 6, null, null, null, null, null)\n',
            '42',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80052c_ocpl.js'], tests, 'https://esolangs.org/wiki/One_Command_Programming_Language%28OCPL%29')
