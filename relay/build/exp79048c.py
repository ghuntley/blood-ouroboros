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


def _escape_jaan(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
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
        raise ValueError('JaanLang bolo prints trailing LF; raw must end with LF')
    body = raw[:-1]
    left, right = body.split(D)
    prog = (
        "hi jaan\n"
        f'bolo "{_escape_jaan(left)}{D}{_escape_jaan(right)}"\n'
        "bye jaan\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'jaanlang79048': ['JaanLang-Web', 'JaanLang Banglish imperative language (hi/bye jaan, dhoro/holo, jodi/nahole/huh, bar/dhore, bolo) / QuickJS WASI'],
}

wrap = {'jaanlang79048': emit}

tests = {
    'jaanlang79048': [
        (
            "hi jaan\n"
            "    # compare CGs\n"
            "    dhoro tmrCG holo 3.2\n"
            "    dhoro amrCG holo 3.8\n"
            "    amrCG jodi tmrCG er beshi hoy tahole\n"
            '        bolo "I love you"\n'
            "    nahole jodi tmrCG er soman hoy tahole\n"
            '        bolo "I like you"\n'
            "    nahole\n"
            '        bolo "Breakup!!"\n'
            "    huh\n"
            "bye jaan\n",
            "I love you\n",
        ),
        (
            "hi jaan\n"
            "    dhoro x\n"
            "    dhoro y holo 5\n"
            "    x jodi 0 hoy and y jodi 10 er kom hoy tahole\n"
            '        bolo "ok"\n'
            "    huh\n"
            "    y jodi 5 na hoy tahole\n"
            '        bolo "bad"\n'
            "    nahole\n"
            '        bolo "exact"\n'
            "    huh\n"
            "bye jaan\n",
            "ok\nexact\n",
        ),
        (
            "hi jaan\n"
            "    3 bar i dhore\n"
            '        bolo "Sorry " + i\n'
            "    huh\n"
            "bye jaan\n",
            "Sorry 1\nSorry 2\nSorry 3\n",
        ),
    ],
}

bad = {
    'jaanlang79048': 'hi jaan\nbolo "unclosed"\n',
}


def register(reg):
    reg(
        'jaanlang79048',
        'qjs',
        ['--std', '--script', '/tools/exp79048c_jaanlang79048.js'],
        tests['jaanlang79048'],
        'https://github.com/BrainbirdLab/JaanLang-Web',
    )
