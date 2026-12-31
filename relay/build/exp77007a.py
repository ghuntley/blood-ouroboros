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


def _seg_items(text):
    items = []
    buf = []
    for ch in text:
        o = ord(ch)
        if 32 <= o <= 126 and ch != '"':
            buf.append(ch)
        else:
            if buf:
                items.append('"' + ''.join(buf) + '"')
                buf.clear()
            items.append(f'CHR$({o})')
    if buf:
        items.append('"' + ''.join(buf) + '"')
    return items


def emit_msxbasic(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    li = _seg_items(left)
    ri = _seg_items(right)
    mid = D
    if li and li[-1].startswith('"'):
        mid = li.pop()[:-1] + mid
    else:
        mid = '"' + mid
    if ri and ri[0].startswith('"'):
        mid = mid + ri.pop(0)[1:]
    else:
        mid = mid + '"'
    items = li + [mid] + ri
    prog = '10 PRINT ' + ';'.join(items) + ';\n20 END\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'msxbasic77007': [
        'MSX BASIC',
        'Microsoft MSX BASIC (MBASIC 4.5 / GW-BASIC line-numbered dialect: PRINT, FOR/NEXT, GOSUB, DIM, DATA/READ, DEF FN, CHR$/MID$) / QuickJS WASI',
    ],
}

wrap = {'msxbasic77007': emit_msxbasic}

tests = {
    'msxbasic77007': [
        (
            '10 REM Fibonacci via FOR/NEXT and SWAP\n'
            '20 A = 0 : B = 1\n'
            '30 FOR I = 1 TO 6\n'
            '40 PRINT MID$(STR$(A), 2); " ";\n'
            '50 C = A + B : SWAP A, B : B = C\n'
            '60 NEXT I\n'
            '70 END\n',
            '0 1 1 2 3 5 ',
        ),
        (
            '10 DEF FNSQ(X) = X * X\n'
            '20 DIM N$(3)\n'
            '30 FOR K = 1 TO 3 : READ N$(K) : NEXT K\n'
            '40 FOR K = 1 TO 3\n'
            '50 IF K > 1 THEN PRINT ",";\n'
            '60 PRINT N$(K); "="; MID$(STR$(FNSQ(K + 1)), 2);\n'
            '70 NEXT K\n'
            '80 PRINT ""\n'
            '90 DATA "two","three","four"\n'
            '100 END\n',
            'two=4,three=9,four=16\n',
        ),
        (
            '10 S$ = "MSX-BASIC"\n'
            '20 GOSUB 100\n'
            '30 PRINT LEFT$(S$, 3); "-"; HEX$(255); "-"; RIGHT$(S$, 5)\n'
            '40 END\n'
            '100 IF INSTR(S$, "BASIC") > 0 THEN PRINT "OK:"; : RETURN\n'
            '110 PRINT "NO:"; : RETURN\n',
            'OK:MSX-FF-BASIC\n',
        ),
    ],
}

bad = {
    'msxbasic77007': 'PRINT "missing line number"\n',
}


def register(reg):
    reg(
        'msxbasic77007',
        'qjs',
        ['--std', '--script', '/tools/exp77007a_msxbasic77007.js'],
        tests['msxbasic77007'],
        'https://en.wikipedia.org/wiki/MSX_BASIC',
    )
