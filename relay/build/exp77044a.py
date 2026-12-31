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


def _escape_soul_str(s):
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
    parts = []
    if left:
        parts.append('"' + _escape_soul_str(left) + '" print')
    parts.append('"' + D + '" print')
    if right:
        parts.append('"' + _escape_soul_str(right) + '" print')
    prog = '\n'.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'soul77044': ['Soul', 'Marco Devillers Soul concatenative one-stack language (fetch, put, delete, top-constant swap, prefix ops, :word defs) / QuickJS WASI'],
}

wrap = {'soul77044': emit}

tests = {
    'soul77044': [
        (
            '"hello" print "world" print\n',
            'helloworld',
        ),
        (
            '# calculate the answer to everything\n'
            ':f  * 6\n'
            '+ 3 4 f print\n',
            '42',
        ),
        (
            '# the faculty function\n'
            ':get2   delete 1\n'
            ':get1   fetch 5 + 3 delete get2\n'
            ':get0   fetch 4 + 4 fetch get2\n'
            ':get    fetch 2 get0 get1\n'
            ':fac3   get 2 fac *\n'
            ':fac2   fetch 3 - 1 fac3\n'
            ':fac1   delete 1 1\n'
            ':fac0   get 4 = 0 fac1 fac2\n'
            ':fac    fetch 1 fac0\n'
            'fac 6 print\n',
            '720',
        ),
        (
            ':prefix "sum=" +\n'
            ':yes ":"\n'
            ':no "?"\n'
            ':put99 put 1 99\n'
            'put99 + 1 to_text prefix print = 10 10 yes no print\n',
            'sum=100:',
        ),
    ],
}

bad = {
    'soul77044': ':bad fetch 99\nbad print\n',
}


def register(reg):
    reg(
        'soul77044',
        'qjs',
        ['--std', '--script', '/tools/exp77044a_soul77044.js'],
        tests['soul77044'],
        'esolangs.org/wiki/Soul',
    )
