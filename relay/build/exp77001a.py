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


def _fb_print_exprs(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o == 127:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append('chr$(%d)' % o)
        else:
            buf.append(c)
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = _fb_print_exprs(left) + ['"' + D + '"'] + _fb_print_exprs(right)
    lines = ['// FutureBASIC relay']
    for i in range(0, len(parts), 16):
        chunk = parts[i:i + 16]
        lines.append('print ' + '; '.join(chunk) + ';')
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'futurebasic77001': ['FutureBASIC', 'Macintosh BASIC compiler language (local fn, long if/xelse, dim as, select/case, Pascal strings, print) / QuickJS WASI'],
}

wrap = {'futurebasic77001': emit}

tests = {
    'futurebasic77001': [
        (
            '// Recursive local fn and long if/xelse\n'
            'local mode\n'
            'local fn fact( n as long ) = long\n'
            '  long if n <= 1\n'
            '    return 1\n'
            '  xelse\n'
            '    return n * fn fact( n - 1 )\n'
            '  end if\n'
            'end fn\n\n'
            'window 1\n'
            'print fn fact( 6 )\n'
            'do\n'
            '  HandleEvents\n'
            'until ( gFBQuit )\n',
            '720\n',
        ),
        (
            '/* SELECT CASE, FOR..NEXT, and C-style operators */\n'
            'dim i as long\n'
            'dim acc as long\n'
            'acc = 0\n'
            'for i = 1 to 5\n'
            '  select i\n'
            '    case 1, 2\n'
            '      acc += i\n'
            '    case 3\n'
            '      acc += 10\n'
            '    case else\n'
            '      acc++\n'
            '  end select\n'
            'next i\n'
            'print "acc="; acc\n',
            'acc=15\n',
        ),
        (
            'REM Pascal string length & byte indexing + WHILE..WEND\n'
            'dim s$, k, out$\n'
            's$ = "Hi!"\n'
            'k = 1\n'
            'out$ = ""\n'
            'while k <= s$[0]\n'
            '  out$ += chr$(s$[k])\n'
            '  k++\n'
            'wend\n'
            'print len(out$); ":"; out$\n',
            '3:Hi!\n',
        ),
        (
            'local fn add2( a as long, b as long ) = long\n'
            '  dim s as long\n'
            '  s = a + b\n'
            'end fn = s\n'
            'dim a$\n'
            'a$ = "40"\n'
            'print fn add2( val(a$), 2 )\n',
            '42\n',
        ),
    ],
}

bad = {
    'futurebasic77001': (
        'long if 1 > 0\n'
        '  print "missing end if"\n'
    ),
}


def register(reg):
    reg(
        'futurebasic77001',
        'qjs',
        ['--std', '--script', '/tools/exp77001a_futurebasic77001.js'],
        tests['futurebasic77001'],
        'en.wikipedia.org/wiki/FutureBASIC',
    )
