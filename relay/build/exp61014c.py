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
            # Split around '"' safely using CHR(34)
            segs = txt.split('"')
            expr = ' + CHR(34) + '.join('"' + seg + '"' for seg in segs)
            cmds.append('?? ' + expr)
            buf.clear()
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush()
            cmds.append('?')
        elif 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            cmds.append('?? CHR(%d)' % o)
    flush()
    return '\n'.join(cmds)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = [_emit_chunk(left), '?? "' + D + '"', _emit_chunk(right)]
    prog = '* dBXL Relay\n' + '\n'.join(p for p in parts if p) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'dbxl61014': ['dBXL', 'WordTech dBXL xBase (STORE, ?/??, CREATE TABLE/APPEND/REPLACE/LOCATE, DO WHILE) / CPython WASI'],
}

wrap = {'dbxl61014': emit}

tests = {
    'dbxl61014': [
        (
            'CREATE TABLE CUST (LNAME, FNAME)\nAPPEND BLANK\nREPLACE LNAME WITH "Smith", FNAME WITH "Jane"\nAPPEND BLANK\nREPLACE LNAME WITH "Doe", FNAME WITH "John"\nLOCATE FOR LNAME = "Smith"\nIF FOUND()\n  REPLACE FNAME WITH "Ada"\nENDIF\n?? FNAME\n',
            'Ada',
        ),
        (
            'STORE 0 TO s\nFOR i = 1 TO 6\n  STORE s + i TO s\nENDFOR\n? s\n',
            '21\n',
        ),
        (
            '?? Fact(5)\nFUNCTION Fact\nPARAMETERS n\nIF n <= 1\n  RETURN 1\nENDIF\nRETURN n * Fact(n - 1)\n',
            '120',
        ),
        (
            'STORE 1 TO k\nDO WHILE k < 4\n  ?? k\n  STORE k + 1 TO k\nENDDO\n',
            '123',
        ),
    ],
}

bad = {
    'dbxl61014': '?? UNKNOWN_VAR\n',
}

def register(reg):
    reg(
        'dbxl61014',
        'python',
        ['-B', '/tools/exp61014c.py', 'dbxl61014'],
        tests['dbxl61014'],
        'hopl.info/showlanguage.prx?exp=1332',
    )
