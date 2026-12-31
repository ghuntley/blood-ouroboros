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


def _escape_note_str(s):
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
    prog = '.print/"' + _escape_note_str(left) + D + _escape_note_str(right) + '"\\\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'note77038': ['NOTE', 'User:ResU 2021 one-based array and backslash-delimited command esolang (.print, .replace, .if, .while, .define, .length, .str, .do) / QuickJS WASI'],
}

wrap = {'note77038': emit}

tests = {
    'note77038': [
        (
            '.print/"Hello, world!"\\\n',
            'Hello, world!',
        ),
        (
            'a=1\n'
            'b=1\n'
            'i=1\n'
            '.while i<=5:\n'
            '.print/a" "\\\n'
            'c=a+b\n'
            'a=b\n'
            'b=c\n'
            'i=i+1\n'
            '}\n',
            '1 1 2 3 5 ',
        ),
        (
            'primes=2,\n'
            'a=3\n'
            '.while a<=10:\n'
            'c=1\n'
            'f=0\n'
            '.while c<=.length/primes\\:\n'
            '.if a%primes/c\\=0:\n'
            'f=1\n'
            '}\n'
            'c=c+1\n'
            '}\n'
            '.if f=0:\n'
            '.replace/primes,.length/primes\\+1,a\\\n'
            '}\n'
            'a=a+1\n'
            '}\n'
            '.print/.length/primes\\":"primes/1\\","primes/4\\\\\n',
            '4:2,7',
        ),
        (
            'msg = Alpha, Beta |one-based word array\n'
            '.define/show,w,idx\\\n'
            '.print/w/idx\\"-"\\\n'
            '}\n'
            '.show/msg/1\\,2\\\n'
            '.do/k=1\\\n'
            '.do/k=k+2\\\n'
            '.print/msg/2\\/k\\":".str/k\\\\\n',
            'l-t:3',
        ),
    ],
}

bad = {
    'note77038': '.if 1=1:\n.print/"unclosed"\\\n',
}


def register(reg):
    reg(
        'note77038',
        'qjs',
        ['--std', '--script', '/tools/exp77038a_note77038.js'],
        tests['note77038'],
        'esolangs.org/wiki/NOTE',
    )
