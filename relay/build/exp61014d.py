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

def _escape_dgl_str(s):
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
        stmts.append('  WRITE("' + _escape_dgl_str(left[i:i+8192]) + '");')
    stmts.append('  WRITE("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('  WRITE("' + _escape_dgl_str(right[i:i+8192]) + '");')
    prog = 'COMMENT DG/L Relay;\nBEGIN\n' + '\n'.join(stmts) + '\nEND.\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'dgl61014': ['DG/L', 'Data General DG/L (ALGOL/5: CLUSTER, COMPLEX, LITERAL, WHILE..DO..UNTIL) / QuickJS WASI'],
}

wrap = {'dgl61014': emit}

tests = {
    'dgl61014': [
        (
            'CLUSTER MATH;\n  LITERAL BASE(6);\n  INTEGER PROCEDURE MULBASE(X); INTEGER X; MULBASE := X * BASE;\nEND;\nBEGIN\n  WRITE(MULBASE(7));\nEND.\n',
            '42',
        ),
        (
            'BEGIN\n  COMPLEX A, B, C;\n  A := COMPLEX(3, 4);\n  B := COMPLEX(1, 2);\n  C := A * B;\n  WRITE(CREAL(C), ",", CIMAG(C));\nEND.\n',
            '-5,10',
        ),
        (
            'BEGIN\n  INTEGER N;\n  N := 0;\n  WHILE N < 10 DO\n  BEGIN\n    N := N + 1;\n    WRITE(N);\n  END\n  UNTIL N = 3;\nEND.\n',
            '123',
        ),
    ],
}

bad = {
    'dgl61014': 'BEGIN\n  WRITE(MISSING_IDENT);\nEND.\n',
}

def register(reg):
    reg(
        'dgl61014',
        'qjs',
        ['--std', '--script', '/tools/exp61014d_dgl61014.js'],
        tests['dgl61014'],
        'en.wikipedia.org/wiki/DG/L',
    )
