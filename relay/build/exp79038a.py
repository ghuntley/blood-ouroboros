D = '__INSERT_TABLE__'


class Source(str):
    pass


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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_sflk_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'pr "' + _escape_sflk_str(left) + D + _escape_sflk_str(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'sflk79038': ['sflk', 'SFLK imperative/block-oriented scripting language (pr/nl/do/dh/wi/lp/if, exact BigInt rationals) / QuickJS WASI'],
}

wrap = {'sflk79038': emit}

tests = {
    'sflk79038': [
        (
            '#### Exact rationals, unary minus dot terminator, and list indexing ####\n'
            'pr 333 / 111111111111111111111111111 nl\n'
            'pr -1+1.+1 nl\n'
            'xs! < "a",, "b", "c"\n'
            'pr xs ix 2 + (xs ix 0) nl\n',
            '1/333667000333667000333667\n-1\nca\n',
        ),
        (
            '#! Code block composition, loop with separator, and tree contexts\n'
            'double! < {v < v *2}\n'
            'quad! < double >double\n'
            'pr 4 >quad nl\n'
            'n! < 3\n'
            'lp wh n bd dh {pr n n < n-1} sp pr ", "\n'
            'nl\n',
            '16\n3, 2, 1\n',
        ),
        (
            '# Signal interception with wi/cy/em/rs and string count / #\n'
            'do {\n'
            '  pr "hi"\n'
            '} wi {\n'
            '  cy v\n'
            '  if name - "print"\n'
            '  el pr "[" + value + "]"\n'
            '  th em v rs v\n'
            '}\n'
            'pr ("banana" / "na") nl\n',
            '[hi]2\n',
        ),
    ],
}

bad = {
    'sflk79038': 'x! < {pr}\n',
}


def register(reg):
    reg(
        'sflk79038',
        'qjs',
        ['--std', '--script', '/tools/exp79038a_sflk79038.js'],
        tests['sflk79038'],
        'https://github.com/sflk-lang/sflk',
    )
