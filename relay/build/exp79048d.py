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


def _emit_chunk(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o == 127:
            if buf:
                parts.append('"' + ''.join(buf) + '"+[-.>+]-+')
                buf = []
            parts.append(f'{o}(+).[-]')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + ''.join(buf) + '"+[-.>+]-+')
    return ''.join(parts)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = _emit_chunk(left) + f'"{D}"+[-.>+]-+' + _emit_chunk(right) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'purebrainz79048': ['PureBrainz', 'Brainfuck extension with anchors (#/@), pointer-arg functions (:), counted/index loops ($/%), conditionals (?/!), and string literals / QuickJS WASI'],
}

wrap = {'purebrainz79048': emit}

tests = {
    'purebrainz79048': [
        (
            '#print(*s){ *s +[-.>+]- }\n'
            '#msg "Hello World !"\n'
            ':print(*msg)\n',
            'Hello World !',
        ),
        (
            '0(+)>1(+)>5(#c<#b<#a @c $a(+) $b(+) >)\n'
            '@4 48(+).\n'
            '@5 48(+).\n'
            '@6 48(+).\n',
            '358',
        ),
        (
            '3(%(+)>)\n'
            '@0 !{ 65(+). }\n'
            '@1 ?{ 65(+). }\n'
            '@2 $(-) 67(+).\n',
            'ABC',
        ),
    ],
}

bad = {
    'purebrainz79048': '@missing +\n',
}


def register(reg):
    reg(
        'purebrainz79048',
        'qjs',
        ['--std', '--script', '/tools/exp79048d_purebrainz79048.js'],
        tests['purebrainz79048'],
        'https://esolangs.org/wiki/PureBrainz',
    )
