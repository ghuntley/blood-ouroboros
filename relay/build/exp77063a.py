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


def _ubasic_items(text):
    items = []
    buf = []
    for c in text:
        o = ord(c)
        if c == '"' or o < 32 or o >= 127:
            if buf:
                items.append(('str', ''.join(buf)))
                buf.clear()
            items.append(('chr', f'CHR$({o})'))
        else:
            buf.append(c)
    if buf:
        items.append(('str', ''.join(buf)))
    return items


def emit_ubasic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_items = _ubasic_items(left)
    r_items = _ubasic_items(right)
    merged = []
    if l_items and l_items[-1][0] == 'str':
        merged.extend(l_items[:-1])
        mid = l_items[-1][1] + D
    else:
        merged.extend(l_items)
        mid = D
    if r_items and r_items[0][0] == 'str':
        mid += r_items[0][1]
        r_rest = r_items[1:]
    else:
        r_rest = r_items
    merged.append(('str', mid))
    merged.extend(r_rest)

    exprs = [f'"{val}"' if kind == 'str' else val for kind, val in merged]
    prog = '10 PRINT ' + ';'.join(exprs) + ';\n'
    res = Source(prog)
    res.raw = raw
    return res


def _escape_snap(s):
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


def emit_snap(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_snap(left) + D + _escape_snap(right) + "');\n"
    res = Source(prog)
    res.raw = raw
    return res


def _hex_items(text):
    items = []
    buf = []
    for c in text:
        o = ord(c)
        if o < 32 or o >= 127:
            if buf:
                items.append(('str', ''.join(buf)))
                buf.clear()
            items.append(('ctrl', o))
        elif c in ('\\', '"', "'", ';'):
            buf.append('\\' + c)
        else:
            buf.append(c)
    if buf:
        items.append(('str', ''.join(buf)))
    return items


def emit_hex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_items = _hex_items(left)
    r_items = _hex_items(right)
    merged = []
    if l_items and l_items[-1][0] == 'str':
        merged.extend(l_items[:-1])
        mid = l_items[-1][1] + D
    else:
        merged.extend(l_items)
        mid = D
    if r_items and r_items[0][0] == 'str':
        mid += r_items[0][1]
        r_rest = r_items[1:]
    else:
        r_rest = r_items
    merged.append(('str', mid))
    merged.extend(r_rest)

    ctrl_codes = sorted({val for kind, val in merged if kind == 'ctrl'})
    cmds = ['GBL;']
    for code in ctrl_codes:
        cmds.append(f'Bug("c{code}","{code}");Chr("c{code}");')
    for kind, val in merged:
        if kind == 'ctrl':
            cmds.append(f'Scuttle("c{val}");Write;Return;')
        else:
            cmds.append(f'Bug("d","{val}");Scuttle("d");Write;Return;')
    prog = ''.join(cmds) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'ubasic77063': ['uBASIC', 'EtchedPixels ECMA-55 integer BASIC dialect (PRINT ;/,, FOR/NEXT STEP, GOSUB, DIM, CHR$/LEFT$/MID$) / QuickJS WASI'],
    'snap77063': ['Snap', 'SnapScript optionally typed imperative/OOP language (let/const, func overloading, closures, unless/until, classes) / QuickJS WASI'],
    'hex77063': ['HEX', 'Barrucadu HEX v2.2 Discworld esolang (GBL, Bug, Scuttle, Write, Return, Fork, SetTrack/Track, Breed, Chr/Asc, Quine) / QuickJS WASI'],
}

wrap = {
    'ubasic77063': emit_ubasic,
    'snap77063': emit_snap,
    'hex77063': emit_hex,
}

tests = {
    'ubasic77063': [
        (
            '10 PRINT "Hello, World!"\n',
            'Hello, World!\n',
        ),
        (
            '10 S = 0\n'
            '20 FOR I = 1 TO 9 STEP 2\n'
            '30 IF I mod 3 <> 0 THEN S = S + I\n'
            '40 NEXT I\n'
            '50 PRINT S; ","; ABS(-7)\n',
            '13,7\n',
        ),
        (
            '10 DIM A(3)\n'
            '20 A(0) = 65 : A(1) = 66 : A(2) = 67\n'
            '30 A$ = ""\n'
            '40 FOR K = 0 TO 2 : A$ = A$ + CHR$(A(K)) : NEXT K\n'
            '50 GOSUB 100\n'
            '60 STOP\n'
            '100 PRINT MID$(A$, 2, 2); LEN(A$)\n'
            '110 RETURN\n',
            'BC3\n',
        ),
    ],
    'snap77063': [
        (
            'let a = 2;\n'
            'let b = 3;\n'
            'unless(a > b) {\n'
            '   println("sum=${a + b}");\n'
            '}\n',
            'sum=5\n',
        ),
        (
            'func max(a, b) { return a > b ? a : b; }\n'
            'func max(a, b, c) { return a < b ? max(a, c) : max(b, c); }\n'
            'const sq = (x) -> x * x;\n'
            'let acc = 0;\n'
            'for(i in 1 to 4) { acc += i; }\n'
            'println("${max(11, 3, 67)} ${sq(5)} ${acc}");\n',
            '67 25 10\n',
        ),
        (
            'class Box {\n'
            '   let v;\n'
            '   new(v) { this.v = v; }\n'
            '   show() { return this.v * 2; }\n'
            '}\n'
            'let x = null;\n'
            'let out = "";\n'
            'try {\n'
            '   let b = new Box(21);\n'
            '   out = "${x ?? b.show()}";\n'
            '   throw "boom";\n'
            '} catch(e) {\n'
            '   print("${out}:${e}");\n'
            '}\n',
            '42:boom',
        ),
    ],
    'hex77063': [
        (
            'GBL;\n'
            'Bug("1", "Hello, World!");\n'
            'Scuttle("1");\n'
            'Write;\n',
            'Hello, World!',
        ),
        (
            'GBL;\n'
            'Bug("n", "5");\n'
            'Bug("one", "1");\n'
            'Bug("zero", "0");\n'
            'Bug("acc", "0");\n'
            'Bug("lbl", "sum="); \n'
            ':Loop\n'
            'Breed("acc" + "n");\n'
            'Breed("n" - "one");\n'
            'Fork("n" == "zero");\n'
            '   Breed("lbl" + "acc");\n'
            '   Scuttle("lbl");\n'
            '   Write;\n'
            '   End;\n'
            'EndFork;\n'
            'Goto Loop;\n',
            'sum=15',
        ),
        (
            'GBL;\n'
            'Bug("mode", "fast");\n'
            'SetTrack("mode");\n'
            'Track("slow");\n'
            '   Bug("bad", "NO");\n'
            '   Scuttle("bad");\n'
            '   Write;\n'
            '   Return;\n'
            'EndTrack;\n'
            'Track("fast");\n'
            '   Bug("ch", "65");\n'
            '   Chr("ch");\n'
            '   Bug("ok", "OK:");\n'
            '   Scuttle("ok");\n'
            '   Scuttle("ch");\n'
            '   Write;\n'
            '   Return;\n'
            'EndTrack;\n',
            'OK:A',
        ),
    ],
}

bad = {
    'ubasic77063': '10 PRINT "unterminated\n',
    'snap77063': 'let x = 1; assert x == 2;\n',
    'hex77063': 'Bug("1", "missing GBL");\n',
}


def register(reg):
    reg(
        'ubasic77063',
        'qjs',
        ['--std', '--script', '/tools/exp77063a_ubasic77063.js'],
        tests['ubasic77063'],
        'https://github.com/EtchedPixels/ubasic',
    )
    reg(
        'snap77063',
        'qjs',
        ['--std', '--script', '/tools/exp77063a_snap77063.js'],
        tests['snap77063'],
        'https://github.com/snapscript/snap',
    )
    reg(
        'hex77063',
        'qjs',
        ['--std', '--script', '/tools/exp77063a_hex77063.js'],
        tests['hex77063'],
        'https://esolangs.org/wiki/HEX',
    )
