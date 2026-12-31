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

def _escape_ecsp_str(s):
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
        stmts.append('  WRITE("' + _escape_ecsp_str(left[i:i+8192]) + '");')
    stmts.append('  WRITE("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('  WRITE("' + _escape_ecsp_str(right[i:i+8192]) + '");')
    prog = 'SEQ {\n' + '\n'.join(stmts) + '\n}\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'eclectic61014': ['Eclectic CSP', 'Miller & Sufrin Eclectic CSP (PROC, CHAN, PAR, ALT, !/? synchronous channels) / CPython WASI'],
}

wrap = {'eclectic61014': emit}

tests = {
    'eclectic61014': [
        (
            'CHAN c;\nPROC producer(out) {\n  out ! 6 * 7;\n}\nPROC consumer(inp) {\n  VAR x := 0;\n  inp ? x;\n  WRITE(x);\n}\nPAR {\n  producer(c);\n  ||\n  consumer(c);\n}\n',
            '42',
        ),
        (
            'CHAN a, b;\nPAR {\n  a ! "left";\n  b ! "right";\n  ||\n  VAR i := 0;\n  VAR x := "";\n  VAR y := "";\n  WHILE i < 2 DO\n    ALT {\n      a ? x -> WRITE(x, ":");\n      |\n      b ? y -> WRITE(y);\n    }\n    i := i + 1;\n  OD\n}\n',
            'left:right',
        ),
        (
            'CHAN pipe;\nPAR {\n  VAR k := 1;\n  WHILE k <= 4 DO\n    pipe ! k * k;\n    k := k + 1;\n  OD\n  ||\n  VAR s := 0;\n  VAR n := 0;\n  VAR v := 0;\n  WHILE n < 4 DO\n    pipe ? v;\n    s := s + v;\n    n := n + 1;\n  OD\n  WRITE(s);\n}\n',
            '30',
        ),
    ],
}

bad = {
    'eclectic61014': 'CHAN c;\nPAR {\n  VAR x := 0;\n  c ? x;\n}\n',
}

def register(reg):
    reg(
        'eclectic61014',
        'python',
        ['-B', '/tools/exp61014e.py', 'eclectic61014'],
        tests['eclectic61014'],
        'pldb.io/concepts/eclectic-csp.html',
    )
