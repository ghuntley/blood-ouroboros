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
            txt = ''.join(buf)
            segs = txt.split("'")
            expr = ' CHAR(39) '.join("'" + seg + "'" for seg in segs)
            cmds.append('PUT(' + expr + ')')
            buf.clear()
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            cmds.append('PUT(CHAR(%d))' % o)
    flush()
    return '\n'.join(cmds)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = [_emit_chunk(left), "PUT('" + D + "')", _emit_chunk(right)]
    prog = '* Snostorm Relay\n' + '\n'.join(p for p in parts if p) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'snostorm63001': ['Snostorm', 'Fred Swartz Snostorm structured SNOBOL4 (LOOP FOR/WHILE/UNTIL, IF/ELSEIF, DOCASE, PROCEDURE) / CPython WASI'],
}

wrap = {'snostorm63001': emit}

tests = {
    'snostorm63001': [
        (
            'S = 0\nLOOP FOR I = 1, 5\n  S = S + I * I\nENDLOOP\nOUTPUT = S\n',
            '55\n',
        ),
        (
            'PROCEDURE FACT(N)\n  IF LE(N, 1)\n    FACT = 1\n  ELSE\n    FACT = N * FACT(N - 1)\n  ENDIF\nENDPROCEDURE\nPUT(FACT(6))\n',
            '720',
        ),
        (
            'MSG = "hello world"\nMSG "world" = "snostorm"\nDOCASE SIZE(MSG)\n  CASE 10\n    PUT("ten")\n  CASE 14\n    PUT(MSG)\n  ELSECASE\n    PUT("other")\nENDCASE\n',
            'hello snostorm',
        ),
    ],
}

bad = {
    'snostorm63001': 'IF 1 = 1\n  PUT("unterminated")\n',
}

def register(reg):
    reg(
        'snostorm63001',
        'python',
        ['-B', '/tools/exp63001a.py', 'snostorm63001'],
        tests['snostorm63001'],
        'www.fredosaurus.com/notes-snostorm/snostorm-overview.html',
    )
