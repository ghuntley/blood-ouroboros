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
            txt = ''.join(buf).replace("'", "''")
            cmds.append("PUTA(6,'" + txt + "',0);")
            buf.clear()
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush()
            cmds.append('ENDREC(6);')
        elif 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            cmds.append('PUTC(6,%d);' % o)
    flush()
    return ''.join(cmds)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    body = _emit_chunk(left) + "PUTA(6,'" + D + "',0);" + _emit_chunk(right)
    prog = 'START\nPROGRAM RELAY;\nBEGIN\n' + body + '\nEND\nTERM.\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'jovial60004': ['JOVIAL', 'JOVIAL J73 (MIL-STD-1589C) START/ITEM/TABLE/PROC/FOR/J73IO / CPython WASI'],
}

wrap = {'jovial60004': emit}

tests = {
    'jovial60004': [
        (
            "START\nPROGRAM HELLO;\nBEGIN\n  PUTA(6, 'Hello, world!', 13);\n  ENDREC(6);\nEND\nTERM.\n",
            "Hello, world!\n",
        ),
        (
            "START\nPROGRAM FACT;\nITEM N S 16 = 5;\nITEM R S 16;\nPROC FAC(K) U;\nBEGIN\n  ITEM K U;\n  IF K LR 1; FAC = 1;\n  ELSE FAC = K * FAC(K - 1);\nEND\nBEGIN\n  R = FAC(N);\n  PUTI(6, R);\n  ENDREC(6);\nEND\nTERM.\n",
            "120\n",
        ),
        (
            "START\nPROGRAM TBL;\nTABLE T (1:4) S 16;\nITEM I S 16;\nITEM SUM S 16 = 0;\nBEGIN\n  FOR I : 1 BY 1 WHILE I LR 4;\n    T(I) = I * I;\n  FOR I : 1 BY 1 WHILE I LR 4;\n    SUM = SUM + T(I);\n  PUTI(6, SUM);\nEND\nTERM.\n",
            "30",
        ),
        (
            "START\nPROGRAM OUTP;\nITEM A S 16 = 6;\nITEM B S 16 = 7;\nPROC MUL2(X, Y : Z);\nBEGIN\n  ITEM X S 16;\n  ITEM Y S 16;\n  ITEM Z S 16;\n  Z = X * Y;\nEND\nBEGIN\n  MUL2(A, B, A);\n  PUTI(6, A);\nEND\nTERM.\n",
            "42",
        ),
    ],
}

bad = {
    'jovial60004': "START\nPROGRAM BROKEN;\nBEGIN\n  PUTI(6, UNDECLARED);\nEND\nTERM.\n",
}

def register(reg):
    reg(
        'jovial60004',
        'python',
        ['-B', '/tools/exp60004a.py', 'jovial60004'],
        tests['jovial60004'],
        'en.wikipedia.org/wiki/JOVIAL',
    )
