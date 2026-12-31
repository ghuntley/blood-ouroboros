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

def _escape_jam_str(s):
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
    stmts = []
    for i in range(0, len(left), 8192):
        stmts.append('"' + _escape_jam_str(left[i:i+8192]) + '" .print')
    stmts.append('"' + D + '" .print')
    for i in range(0, len(right), 8192):
        stmts.append('"' + _escape_jam_str(right[i:i+8192]) + '" .print')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'jam61014': ['JaM', 'Warnock & Newell Xerox PARC JaM stack language (.def, .add, .dup, {}, .ifelse, .for) / CPython WASI'],
}

wrap = {'jam61014': emit}

tests = {
    'jam61014': [
        (
            '/Square { .dup .mul } .def\n5 Square 17 .add .print\n',
            '42',
        ),
        (
            '/Fact { .dup 1 .le { .pop 1 } { .dup 1 .sub Fact .mul } .ifelse } .def\n6 Fact =\n',
            '720\n',
        ),
        (
            '0 1 1 5 { .add } .for .print\n',
            '15',
        ),
        (
            '(JaM\\(PARC\\)) .print\n',
            'JaM(PARC)',
        ),
    ],
}

bad = {
    'jam61014': '1 .add\n',
}

def register(reg):
    reg(
        'jam61014',
        'python',
        ['-B', '/tools/exp61014h.py', 'jam61014'],
        tests['jam61014'],
        'en.wikipedia.org/wiki/John_Warnock#Career',
    )
