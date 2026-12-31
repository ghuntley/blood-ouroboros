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

def _escape_smalgol_str(s):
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
        stmts.append('WRITE("' + _escape_smalgol_str(left[i:i+8192]) + '");')
    stmts.append('WRITE("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('WRITE("' + _escape_smalgol_str(right[i:i+8192]) + '");')
    prog = 'COMMENT SMALGOL-61 Relay;\nBEGIN\n' + '\n'.join(stmts) + '\nEND\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'smalgol60004': ['SMALGOL', 'SMALGOL-61 (Batchelor, Dempster, Knuth, Speroni 1961) Small ALGOL 60 / QuickJS WASI'],
}

wrap = {'smalgol60004': emit}

tests = {
    'smalgol60004': [
        (
            'COMMENT Sum of squares;\nBEGIN\n  INTEGER i, s;\n  s := 0;\n  FOR i := 1 STEP 1 UNTIL 5 DO s := s + i * i;\n  WRITE(s);\nEND\n',
            '55',
        ),
        (
            'BEGIN\n  INTEGER PROCEDURE fib(n);\n  VALUE n; INTEGER n;\n  IF n < 2 THEN fib := n ELSE fib := fib(n - 1) + fib(n - 2);\n  WRITE(fib(9));\nEND\n',
            '34',
        ),
        (
            'BEGIN\n  INTEGER ARRAY a[1:4];\n  INTEGER k;\n  FOR k := 1 STEP 1 UNTIL 4 DO a[k] := k * 3;\n  IF a[2] = 6 AND a[4] = 12 THEN WRITE("OK") ELSE WRITE("NO");\nEND\n',
            'OK',
        ),
        (
            'BEGIN\n  INTEGER x;\n  x := 10;\n  BEGIN\n    INTEGER x;\n    x := 42;\n    WRITE(x, ",");\n  END;\n  WRITE(x);\nEND\n',
            '42,10',
        ),
    ],
}

bad = {
    'smalgol60004': 'BEGIN\n  INTEGER x;\n  x := undeclared_var + 1;\nEND\n',
}

def register(reg):
    reg(
        'smalgol60004',
        'qjs',
        ['--std', '--script', '/tools/exp60004e_smalgol60004.js'],
        tests['smalgol60004'],
        'pldb.io/concepts/smalgol.html',
    )
