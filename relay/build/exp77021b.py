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


def _escape_sdl_str(s):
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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_sdl_str(left) + D + _escape_sdl_str(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'sdlbasic77021': ['sdlBasic', 'wxBasic-based structured BASIC dialect (Function/End Function, If/For/While, print, string builtins) / QuickJS WASI'],
}

wrap = {'sdlbasic77021': emit}

tests = {
    'sdlbasic77021': [
        (
            'Function swap( a, b )\n'
            '    tmp = a\n'
            '    a = b\n'
            '    b = tmp\n'
            'End Function\n'
            'v1=10\n'
            'v2=20\n'
            'print v1, v2\n'
            'swap( v1, v2 )\n'
            'print v1, v2\n',
            '10 20\n10 20\n',
        ),
        (
            'Function fib(n)\n'
            '    If n <= 1 Then\n'
            '        Return n\n'
            '    Else\n'
            '        Return fib(n - 1) + fib(n - 2)\n'
            '    End If\n'
            'End Function\n'
            'print fib(7); ":"; fib(8)\n',
            '13:21\n',
        ),
        (
            'Dim arr[4]\n'
            's = "sdlBasic"\n'
            'For k = 1 To 3\n'
            '    arr[k] = k * k\n'
            '    print mid$(s, k, 1); arr[k];\n'
            'Next k\n'
            'print chr$(33)\n',
            's1d4l9!\n',
        ),
    ],
}

bad = {
    'sdlbasic77021': 'print "unterminated string\n',
}


def register(reg):
    reg(
        'sdlbasic77021',
        'qjs',
        ['--std', '--script', '/tools/exp77021b_sdlbasic77021.js'],
        tests['sdlbasic77021'],
        'https://en.wikipedia.org/wiki/SdlBasic',
    )
