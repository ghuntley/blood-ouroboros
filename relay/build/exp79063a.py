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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_psil_str(s):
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
    assert raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = '(put "' + _escape_psil_str(left) + D + _escape_psil_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'psil79063': [
        'psil',
        'Psil Lisp-like language ({|args| body} procs, #symbols, lists, define, if, put, fail) / QuickJS WASI',
    ],
}

wrap = {'psil79063': emit}

tests = {
    'psil79063': [
        (
            '(put "Hello, World!")\n'
            '(put) ; extra new line\n'
            '; approximation for x near 0\n'
            '(define sin {|x| x})\n'
            '(put "What\'s the sin of 0?")\n'
            '(define num (sin 0))\n'
            '(if (== num 0)\n'
            '    (put "Yay, sin(0) is 0!")\n'
            '    (fail "How can sin(0) not be 0???"))\n',
            "Hello, World!\n\nWhat's the sin of 0?\nYay, sin(0) is 0!\n",
        ),
        (
            '(define fact {|n|\n'
            '    (if (== n 0)\n'
            '        1\n'
            '        (* n (fact (- n 1))))})\n'
            '(define add2 {|a b| (+ a b)})\n'
            '(put (fact 5) " " (add2 3 -55) " " (list #north #south))\n',
            '120 -52 (#north #south)\n',
        ),
        (
            '(define apply1 {|f x| (f x)})\n'
            '(define dir #east)\n'
            '(define voidres (define tmp 7))\n'
            '(if (and (== dir #east) (== voidres #void))\n'
            '    (put (apply1 {|v| (* v v)} tmp))\n'
            '    (fail "unexpected"))\n',
            '49\n',
        ),
    ],
}

bad = {
    'psil79063': (
        '(define num 1)\n'
        '(if (== num 0)\n'
        '    (put "ok")\n'
        '    (fail "How can num not be 0???"))\n'
    ),
}


def register(reg):
    reg(
        'psil79063',
        'qjs',
        ['--std', '--script', '/tools/exp79063a_psil79063.js'],
        tests['psil79063'],
        'https://github.com/eric-unc/psil',
    )
