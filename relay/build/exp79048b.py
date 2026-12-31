D = '__INSERT_TABLE__'


class Source(str):
    pass


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_bro(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 7: out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('brocode bol bro prints trailing LF; raw must end with LF')
    body = raw[:-1]
    left, right = body.split(D)
    prog = (
        "start bro\n"
        f"bol bro '{_escape_bro(left)}{D}{_escape_bro(right)}';\n"
        "stop bro\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'brocode79048': ['brocode', 'Banglish toy language (start/stop bro, bol bro, ->, jodi/jodi na/na hole bro, jotokhon bro) / QuickJS WASI'],
}

wrap = {'brocode79048': emit}

tests = {
    'brocode79048': [
        (
            "ignored header\n"
            "start bro\n"
            " bol bro 'Hello World';\n"
            "stop bro\n"
            "ignored footer\n",
            "Hello World\n",
        ),
        (
            "start bro\n"
            "a -> 12;\n"
            "b -> 10;\n"
            "jodi bro a < b {\n"
            "  bol bro 'less';\n"
            "}\n"
            "jodi na bro a == b {\n"
            "  bol bro 'equal';\n"
            "}\n"
            "na hole bro {\n"
            "  bol bro 'greater';\n"
            "}\n"
            "stop bro\n",
            "greater\n",
        ),
        (
            "start bro\n"
            "a -> 1;\n"
            "s -> 0;\n"
            "jotokhon bro a <= 5 {\n"
            "  s -> s + a;\n"
            "  a -> a + 1;\n"
            "}\n"
            "bol bro 'sum=' + s;\n"
            "stop bro\n",
            "sum=15\n",
        ),
    ],
}

bad = {
    'brocode79048': "start bro\nbol bro missing_var;\nstop bro\n",
}


def register(reg):
    reg(
        'brocode79048',
        'qjs',
        ['--std', '--script', '/tools/exp79048b_brocode79048.js'],
        tests['brocode79048'],
        'https://github.com/C0mRD/brocode',
    )
