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

def _escape_trio_str(s):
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
        stmts.append('PRINT("' + _escape_trio_str(left[i:i+8192]) + '");')
    stmts.append('PRINT("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('PRINT("' + _escape_trio_str(right[i:i+8192]) + '");')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'trio63001': ['TRIO', 'Ghezzi/Mandrioli/Morzenti TRIO metric temporal logic (Dist, Futr, Past, Alw, Som, Since, Until) / QuickJS WASI'],
}

wrap = {'trio63001': emit}

tests = {
    'trio63001': [
        (
            'TIMELINE 0 .. 10;\nPRED req(1, 5);\nPRED ack(3, 7);\nEVAL Alw(req -> Futr(ack, 2)) AT 0;\n',
            'true',
        ),
        (
            'TIMELINE 0 .. 6;\nPRED alarm(4);\nEVAL Past(alarm, 3) AT 4;\n',
            'false',
        ),
        (
            'TIMELINE 0 .. 6;\nPRED busy(1, 2, 3);\nPRED start(0);\nEVAL Since(busy, start) AT 4;\n',
            'true',
        ),
    ],
}

bad = {
    'trio63001': 'TIMELINE 0 .. 5;\nEVAL Alw(undeclared_pred) AT 0;\n',
}

def register(reg):
    reg(
        'trio63001',
        'qjs',
        ['--std', '--script', '/tools/exp63001d_trio63001.js'],
        tests['trio63001'],
        'pldb.io/concepts/trio.html',
    )
