"""Builder module for Wave 800 Lane 03 (exp80003): PMPL and Béfunge."""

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


def _escape_pmpl_str(s):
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
        elif o == 7:
            out.append('\\a')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_pmpl(raw):
    assert raw.count(D) == 1 and raw.isascii()
    assert raw.endswith('\n'), 'PMPL p prints a trailing newline'
    left, right = raw[:-1].split(D)
    prog = "p '" + _escape_pmpl_str(left) + D + _escape_pmpl_str(right) + "'\n"
    res = Source(prog)
    res.raw = raw
    return res


def _bef_push(b):
    if b <= 9:
        return str(b)
    if b <= 81:
        q, r = divmod(b, 9)
        return f'{q}9*' + (f'{r}+' if r else '')
    rem = b - 81
    return '99*' + (_bef_push(rem) + '+' if rem else '')


def _bef_emit_bytes(s):
    return ''.join(_bef_push(ord(c)) + ',' for c in s)


def emit_befunge(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    left_code = _bef_emit_bytes(left)
    right_code = _bef_emit_bytes(right)
    b_col = len(left_code) + 1
    row0 = left_code + '0v'
    row1 = ' ' * b_col + '>:3g:1-v'
    row2 = ' ' * b_col + '^+1,   _$$' + right_code + '@'
    row3 = D + '\x01'
    prog = f'{row0}\n{row1}\n{row2}\n{row3}\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'pmpl80003': [
        'PMPL',
        'Polish Math Programming Language (Polish prefix ops +-*/%=<@, accumulator a, register s, conditional jump j, print p) / QuickJS WASI',
    ],
    'befunge80003': [
        'Béfunge',
        'Befunge 2D stack-based grid language extended with q (print program source code) / QuickJS WASI',
    ],
}

wrap = {
    'pmpl80003': emit_pmpl,
    'befunge80003': emit_befunge,
}

tests = {
    'pmpl80003': [
        (
            '+ s 1\n'
            '@ a\n'
            '% s 15\n'
            '= a 0\n'
            'j a 14\n'
            '% s 3\n'
            '= a 0\n'
            'j a 16\n'
            '% s 5\n'
            '= a 0\n'
            'j a 18\n'
            'p s\n'
            'j 1 19\n'
            "p 'FizzBuzz'\n"
            'j 1 19\n'
            "p 'Fizz'\n"
            'j 1 19\n'
            "p 'Buzz'\n"
            '< s 15\n'
            'j a 1\n',
            '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
        ),
        (
            '# Nested Polish notation evaluation\n'
            'p + * 3 4 - 10 2\n'
            '/ 100 7\n'
            'p a\n'
            '@ + a 6\n'
            'p * s 3\n',
            '20\n14\n60\n',
        ),
        (
            '@ 7\n'
            'p s\n'
            '= s 1\n'
            'j a 12\n'
            '% s 2\n'
            'j a 9\n'
            '/ s 2\n'
            'j 1 10\n'
            '+ * 3 s 1\n'
            '@ a\n'
            'j 1 2\n',
            '7\n22\n11\n34\n17\n52\n26\n13\n40\n20\n10\n5\n16\n8\n4\n2\n1\n',
        ),
    ],
    'befunge80003': [
        (
            'q@',
            'q@',
        ),
        (
            '602p1>     02g:v\n'
            '     ^p20-1g20*_$.@\n',
            '720 ',
        ),
        (
            '0"!dlroW ,olleH">:#,_55*93*`#v_57*,@\n'
            '                             >58*,@\n',
            'Hello, World!#',
        ),
    ],
}

bad = {
    'pmpl80003': '+ a\n',
    'befunge80003': '10/@',
}


def register(reg):
    reg(
        'pmpl80003',
        'qjs',
        ['--std', '--script', '/tools/exp80003a_pmpl80003.js'],
        tests['pmpl80003'],
        'https://esolangs.org/wiki/PMPL',
    )
    reg(
        'befunge80003',
        'qjs',
        ['--std', '--script', '/tools/exp80003a_befunge80003.js'],
        tests['befunge80003'],
        'https://esolangs.org/wiki/B%C3%A9funge',
    )
