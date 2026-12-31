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


def _escape_thubi_data(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif c == '\f':
            out.append('\\f')
        elif c == '\a':
            out.append('\\a')
        elif c == '\v':
            out.append('\\v')
        elif o == 27:
            out.append('\\e')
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


def emit_thubi(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = ':\\b\n=\n\n' + _escape_thubi_data(left) + D + _escape_thubi_data(right) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_stackception(raw):
    assert raw.count(D) == 1 and raw.isascii()
    prog = '(' + raw + ')S\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'thubi80061': [
        'Thubi',
        'Ihope127 Thue-inspired matrioshka string-rewriting esolang (:lhs/=rhs rules, C escapes, \\b/\\s, prefix-free custom symbols, left-end output) / QuickJS WASI',
    ],
    'stackception80061': [
        'Stackception',
        'Hammy nested-stack Underload extension ($, ?, ^/v, i/o layer navigation, (...)/:/!/~/*/a/S) / QuickJS WASI',
    ],
}

wrap = {
    'thubi80061': emit_thubi,
    'stackception80061': emit_stackception,
}

tests = {
    'thubi80061': [
        (
            ':\\bT\\s\n'
            '=T\\s\n'
            ':\\bF\\s\n'
            '=F\\s\n'
            ':FF\n'
            '=F\n'
            ':FT\n'
            '=T\n'
            ':TF\n'
            '=T\n'
            ':TT\n'
            '=F\n'
            '\n'
            'TFFTFTTFTFTTF\n',
            'T',
        ),
        (
            '\\Tag\n'
            ':a\n'
            '=\\Tag\n'
            ':\\Tag\n'
            '=A\\x21\n'
            '\\Tag\n'
            '\\Tag\n'
            ':b\n'
            '=\\Tag\n'
            ':\\Tag\n'
            '=B\\012\n'
            ':\\b\n'
            '=\n'
            '\n'
            'ab\n',
            'A!B\n',
        ),
        (
            ':\\b\n'
            '=\n'
            ':0+\n'
            '=1\n'
            ':1+\n'
            '=+0\n'
            ':+\n'
            '=1\n'
            '\n'
            '1011+\n',
            '1100',
        ),
    ],
    'stackception80061': [
        (
            '(1)$^(Hello, )~*S',
            'Hello, 1',
        ),
        (
            '(A)(B)$i~*aSo!(ok)S',
            '(BA)ok',
        ),
        (
            '(a)(b)$^(c)*Sv(end)S!',
            'bcend',
        ),
    ],
}

bad = {
    'thubi80061': '\\Foo\n\\Foobar\n:a\n=b\n\na\n',
    'stackception80061': '(unclosed',
}


def register(reg):
    reg(
        'thubi80061',
        'qjs',
        ['--std', '--script', '/tools/exp80061a_thubi80061.js'],
        tests['thubi80061'],
        'https://esolangs.org/wiki/Thubi',
    )
    reg(
        'stackception80061',
        'qjs',
        ['--std', '--script', '/tools/exp80061a_stackception80061.js'],
        tests['stackception80061'],
        'https://esolangs.org/wiki/Stackception',
    )
