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
    lines = []
    buf = []
    def flush():
        if buf:
            txt = ''.join(buf).replace('"', '""')
            lines.append('PRINT "' + txt + '";')
            buf.clear()
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            lines.append('PRINT CHR$(%d);' % o)
    flush()
    return '\n'.join(lines)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = [_emit_chunk(left), 'PRINT "' + D + '";', _emit_chunk(right)]
    prog = '\n'.join(p for p in parts if p) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'dragonbasic64016': ['DragonBASIC', 'Uli/Massung DragonBASIC structured GBA BASIC (SUB, FUNCTION, LOCAL, DIM, SELECT CASE, PRINT) / QuickJS WASI'],
}

wrap = {'dragonbasic64016': emit}

tests = {
    'dragonbasic64016': [
        (
            'FUNCTION Fact(n)\n  LOCAL ans\n  IF n <= 1 THEN\n    Fact = 1\n  ELSE\n    Fact = n * Fact(n - 1)\n  END IF\nEND FUNCTION\nPRINT Fact(6)\n',
            '720\n',
        ),
        (
            'SUB Accum(n)\n  LOCAL i\n  LOCAL s = 0\n  FOR i = 1 TO n\n    s = s + i * i\n  NEXT i\n  PRINT s;\nEND SUB\nCALL Accum(5)\n',
            '55',
        ),
        (
            'DIM A(3)\nA(1) = 10\nA(2) = 20\nA(3) = 30\nSELECT CASE A(2)\n  CASE 10\n    PRINT "low"\n  CASE 20\n    PRINT "mid="; A(1) + A(3)\n  CASE ELSE\n    PRINT "other"\nEND SELECT\n',
            'mid=40\n',
        ),
    ],
}

bad = {
    'dragonbasic64016': 'PRINT UNDECLARED_SYMBOL\n',
}

def register(reg):
    reg(
        'dragonbasic64016',
        'qjs',
        ['--std', '--script', '/tools/exp64016j_dragonbasic64016.js'],
        tests['dragonbasic64016'],
        'pldb.io/concepts/dragonbasic.html',
    )
