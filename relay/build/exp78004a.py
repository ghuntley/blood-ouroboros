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


def _escape_tabp_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('display\n  "' + _escape_tabp_str(left) + '"\n')
    parts.append('display\n  "' + D + '"\n')
    if right:
        parts.append('display\n  "' + _escape_tabp_str(right) + '"\n')
    prog = ''.join(parts)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'tabp78004': [
        'TabP',
        'Indentation-based Lisp/Scheme (tabs or spaces replacing parentheses) with quasiquote, closures, and display / QuickJS WASI',
    ],
}

wrap = {'tabp78004': emit}

tests = {
    'tabp78004': [
        (
            'if\n'
            '  >\n'
            '    1\n'
            '    2\n'
            '  "weird"\n'
            '  "sane"\n',
            '"sane"\n',
        ),
        (
            '  define\n'
            '    average\n'
            '      x\n'
            '      y\n'
            '    /\n'
            '      +\n'
            '        x\n'
            '        y\n'
            '      2\n'
            '  define \n'
            '    improve\n'
            '      guess\n'
            '      x\n'
            '    average\n'
            '      guess\n'
            '      /\n'
            '        x\n'
            '        guess\n'
            '  define\n'
            '    sqrt-iter\n'
            '      guess\n'
            '      x\n'
            '    if\n'
            '      <\n'
            '        abs\n'
            '          -\n'
            '            square\n'
            '              guess\n'
            '            x\n'
            '        0.001\n'
            '      guess\n'
            '      sqrt-iter\n'
            '        improve\n'
            '          guess\n'
            '          x\n'
            '        x\n'
            '  define\n'
            '    sqrt\n'
            '      x\n'
            '    sqrt-iter\n'
            '      1\n'
            '      x\n'
            '  sqrt\n'
            '    2\n',
            '1.4142156862745097\n',
        ),
        (
            'display\n'
            '\tmap\n'
            '\t\tlambda\n'
            '\t\t\tx\n'
            '\t\t\t*\n'
            '\t\t\t\tx\n'
            '\t\t\t\tx\n'
            '\t\t`\n'
            '\t\t\t1\n'
            '\t\t\t,\n'
            '\t\t\t\t+\n'
            '\t\t\t\t\t1\n'
            '\t\t\t\t\t1\n'
            '\t\t\t3\n'
            '\t\t\t4\n',
            '(1 4 9 16)',
        ),
        (
            'define\n'
            '  fact\n'
            '    n\n'
            '  if\n'
            '    <=\n'
            '      n\n'
            '      1\n'
            '    1\n'
            '    *\n'
            '      n\n'
            '      fact\n'
            '        -\n'
            '          n\n'
            '          1\n'
            'display\n'
            '  string-append\n'
            '    "6!="\n'
            '    number->string\n'
            '      fact\n'
            '        6\n'
            '    "\\n"\n',
            '6!=720\n',
        ),
    ],
}

bad = {
    'tabp78004': '(if (> 1 2) "weird" "sane")\n',
}


def register(reg):
    reg(
        'tabp78004',
        'qjs',
        ['--std', '--script', '/tools/exp78004a_tabp78004.js'],
        tests['tabp78004'],
        'esolangs.org/wiki/TabP',
    )
