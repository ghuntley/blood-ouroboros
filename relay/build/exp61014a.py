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

def _emit_chunk(s):
    cmds = []
    buf = []
    def flush():
        if buf:
            txt = ''.join(buf).replace('"', '""')
            cmds.append('PRINT "' + txt + '";')
            buf.clear()
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush()
            cmds.append('PRINT')
        elif 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            cmds.append('PRINT CHR(%d);' % o)
    flush()
    return '\n'.join(cmds)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = [_emit_chunk(left), 'PRINT "' + D + '";', _emit_chunk(right)]
    prog = 'SUB Main()\n' + '\n'.join(p for p in parts if p) + '\nEND SUB\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'corelscript61014': ['CorelScript', 'CorelSCRIPT (DIM AS, SUB, FUNCTION, FOR/NEXT, IF/ELSEIF, PRINT) / CPython WASI'],
}

wrap = {'corelscript61014': emit}

tests = {
    'corelscript61014': [
        (
            'SUB Main()\n  DIM x AS INTEGER, y AS INTEGER\n  x = 6\n  y = 7\n  PRINT Calculate(x, y);\nEND SUB\nFUNCTION Calculate(a AS INTEGER, b AS INTEGER) AS INTEGER\n  Calculate = a * b\nEND FUNCTION\n',
            '42',
        ),
        (
            'SUB Main()\n  DIM i AS INTEGER, s AS INTEGER\n  s = 0\n  FOR i = 1 TO 5\n    s = s + i * i\n  NEXT i\n  PRINT s\nEND SUB\n',
            '55\n',
        ),
        (
            'SUB Main()\n  DIM msg AS STRING\n  msg = "Corel"\n  IF LEN(msg) = 5 THEN\n    PRINT msg & "Script";\n  ELSE\n    PRINT "other";\n  END IF\nEND SUB\n',
            'CorelScript',
        ),
        (
            'SUB Main()\n  DIM a(4) AS INTEGER, k AS INTEGER\n  FOR k = 1 TO 4\n    a(k) = k * 3\n  NEXT k\n  PRINT a(3);\nEND SUB\n',
            '9',
        ),
    ],
}

bad = {
    'corelscript61014': 'SUB Main()\n  PRINT UNDECLARED\nEND SUB\n',
}

def register(reg):
    reg(
        'corelscript61014',
        'python',
        ['-B', '/tools/exp61014a.py', 'corelscript61014'],
        tests['corelscript61014'],
        'pldb.io/concepts/corelscript.html',
    )
