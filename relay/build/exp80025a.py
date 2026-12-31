"""Build module for Queue Expansion Wave 800 Lane 25 (part25.csv)."""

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


def _escape_c_double(s):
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
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'));\n"


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_beepbooplang(raw):
    if not isinstance(raw, str) or not raw.isascii() or raw.count(D) != 1:
        raise ValueError('raw must be ASCII containing __INSERT_TABLE__ exactly once')
    left, right = raw.split(D)
    prog = (
        'BeepBeepBeep\n'
        'BeepBeepBeep\n'
        'BeepBoop "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    )
    assert prog.count(D) == 1 and prog.isascii()
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'beepbooplang80025': [
        'BeepBoopLang',
        'BeepBoop C++-syntax imperative language (BeepBeepBeep functions, Boop vars/arrays, BoopBop funcs, Beep/BopBeep/Bop, BoopBoop/BopBop, Bap/Bip/Bup, BeepBoop) / QuickJS WASI',
    ],
}

refs = {
    'beepbooplang80025': 'https://esolangs.org/wiki/BeepBoopLang',
}

wrap = {
    'beepbooplang80025': emit_beepbooplang,
}

tests = {
    'beepbooplang80025': [
        (
            'BeepBeepBeep\n'
            'BoopBop fib(Boop n) {\n'
            '    Beep (n <= 1) {\n'
            '        BeepBeep n;\n'
            '    }\n'
            '    BeepBeep fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'BeepBeepBeep\n'
            'Boop res = fib(7);\n'
            'BeepBoop "fib7=";\n'
            'BeepBoop res;\n'
            'BeepBoop "\\n";\n',
            'fib7=13\n',
        ),
        (
            'BeepBeepBeep\n'
            'BeepBeepBeep\n'
            '// Array manipulation with Bap, Bip, Bup and indexing\n'
            'Boop arr = {10, 20, 30, 40};\n'
            'arr Bap(50);\n'
            'arr Bup(1);\n'
            'arr[0] = 99;\n'
            'BeepBoop arr Bip;\n'
            'BeepBoop ":";\n'
            'BopBop (Boop i = 0; i < arr Bip; i++) {\n'
            '    BeepBoop arr[i];\n'
            '    Beep (i + 1 < arr Bip) {\n'
            '        BeepBoop ",";\n'
            '    }\n'
            '}\n',
            '4:99,30,40,50',
        ),
        (
            'BeepBeepBeep\n'
            'BoopBop classify(Boop v) {\n'
            '    Beep (v == 1) {\n'
            '        BeepBeep "one";\n'
            '    } BopBeep (v % 2 == 0) {\n'
            '        BeepBeep "even";\n'
            '    } Bop {\n'
            '        BeepBeep "odd";\n'
            '    }\n'
            '}\n'
            'BeepBeepBeep\n'
            'Boop k = 1;\n'
            'BoopBoop (k <= 5) {\n'
            '    Beep (k == 4) {\n'
            '        BopBoop;\n'
            '    }\n'
            '    BeepBoop classify(k);\n'
            '    BeepBoop " ";\n'
            '    k += 1;\n'
            '}\n',
            'one even odd ',
        ),
    ],
}

bad = {
    'beepbooplang80025': [
        'Boop x = 1;\nBeepBoop x;\n',
        'BeepBeepBeep\nBeepBeepBeep\nBoop uninit;\nBeepBoop 1;\n',
        'BeepBeepBeep\nBeepBeepBeep\nBeepBoop unknownVar;\n',
    ],
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp80025a_{k}.js'], tests[k], refs[k])
