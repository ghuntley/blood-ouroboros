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


def _esc_caboose(s):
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


def emit_caboose(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'print("{_esc_caboose(left)}" + "{D}" + "{_esc_caboose(right)}");\n'
    res = Source(prog)
    res.raw = raw
    return res


def _basic_exprs(s):
    items = []
    buf = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o == 127:
            if buf:
                items.append('"' + ''.join(buf) + '"')
                buf = []
            items.append(f'CHR$({o})')
        else:
            buf.append(c)
    if buf:
        items.append('"' + ''.join(buf) + '"')
    return items


def emit_ansibasic(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    items = _basic_exprs(left) + [f'"{D}"'] + _basic_exprs(right)
    lines = []
    for i in range(0, len(items), 32):
        lines.append('PRINT ' + '; '.join(items[i:i + 32]) + ';')
    lines.append('END')
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


def _vessel_cmds(s):
    cmds = []
    buf = []
    for c in s:
        o = ord(c)
        if o < 32 or o == 127:
            if buf:
                cmds.append('PSLT ' + ''.join(buf))
                buf = []
            cmds.append(f'PCHR {o}')
        else:
            buf.append(c)
    if buf:
        cmds.append('PSLT ' + ''.join(buf))
    return cmds


def emit_vessel(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = ['BEGIN'] + _vessel_cmds(left) + [f'PSLT {D}'] + _vessel_cmds(right) + ['HALT']
    prog = '\n'.join(cmds) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'caboose77009': ['Caboose', 'Dynamically typed C-style bytecode VM language (var, fun, print, closures, control flow) / QuickJS WASI'],
    'ansibasic77009': ['ANSI BASIC', 'ANSI X3.113-1987 Full BASIC (PRINT, LET, DIM, MAT matrix ops, FOR/NEXT, IF/END IF, SUB/FUNCTION, CHR$) / QuickJS WASI'],
    'vessel77009': ['Vessel', 'Imperative deque and 2D hex-grid esolang (PSLT, PCHR, PVAL, PUSH, QUE, DEQ, MOVX/Y, ADD..POW, LBL/G/CBZ/RET) / QuickJS WASI'],
}

wrap = {
    'caboose77009': emit_caboose,
    'ansibasic77009': emit_ansibasic,
    'vessel77009': emit_vessel,
}

tests = {
    'caboose77009': [
        (
            'print("Hello, World!");',
            'Hello, World!',
        ),
        (
            'fun fact(n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'var s = 0;\n'
            'for (var i = 1; i <= 5; i = i + 1) {\n'
            '    s = s + fact(i);\n'
            '}\n'
            'print "sum=" + s;\n',
            'sum=153',
        ),
        (
            'fun makeAdder(x) {\n'
            '    fun add(y) { return x + y; }\n'
            '    return add;\n'
            '}\n'
            'var add10 = makeAdder(10);\n'
            'fun greet(who) {\n'
            '    print "hi " + who + ":" + add10(7);\n'
            '}\n'
            'greet("caboose");\n',
            'hi caboose:17',
        ),
    ],
    'ansibasic77009': [
        (
            'OPTION BASE 1\n'
            'DIM A(2, 2), B(2, 2), C(2, 2)\n'
            'MAT READ A, B\n'
            'DATA 1, 2, 3, 4\n'
            'DATA 5, 6, 7, 8\n'
            'MAT C = A * B\n'
            'PRINT C(1,1); ","; C(1,2); "/"; C(2,1); ","; C(2,2)\n'
            'END\n',
            '19,22/43,50\n',
        ),
        (
            'FUNCTION FIZZ$(N)\n'
            '  IF MOD(N, 15) = 0 THEN\n'
            '    LET FIZZ$ = "FB"\n'
            '  ELSEIF MOD(N, 3) = 0 THEN\n'
            '    LET FIZZ$ = "F"\n'
            '  ELSEIF MOD(N, 5) = 0 THEN\n'
            '    LET FIZZ$ = "B"\n'
            '  ELSE\n'
            '    LET FIZZ$ = STR$(N)\n'
            '  END IF\n'
            'END FUNCTION\n'
            'FOR I = 1 TO 6\n'
            '  PRINT FIZZ$(I);\n'
            '  IF I < 6 THEN PRINT "-";\n'
            'NEXT I\n'
            'PRINT\n'
            'END\n',
            '1-2-F-4-B-F\n',
        ),
        (
            'SUB ROT1(S$, OUT$)\n'
            '  LET OUT$ = ""\n'
            '  LET K = 1\n'
            '  DO WHILE K <= LEN(S$)\n'
            '    LET C = ORD(MID$(S$, K, 1))\n'
            '    LET OUT$ = OUT$ & CHR$(C + 1)\n'
            '    LET K = K + 1\n'
            '  LOOP\n'
            'END SUB\n'
            'CALL ROT1("HAL", R$)\n'
            'PRINT R$\n'
            'END\n',
            'IBM\n',
        ),
    ],
    'vessel77009': [
        (
            'BEGIN\n'
            'PUSH 65\n'
            'QUE 33\n'
            'ADD T 7\n'
            'PCHR T\n'
            'RCW\n'
            'PVAL T\n'
            'PCHR 10\n'
            'HALT\n',
            'H33\n',
        ),
        (
            'GRID 4 4\n'
            'STR C 9\n'
            'PVAL C\n'
            'MOVX 1\n'
            'POW C 2 5\n'
            'PVAL C\n'
            'MOVY 1\n'
            'DIV C 15 4\n'
            'PVAL C\n'
            'HALT\n',
            '903',
        ),
        (
            'BEGIN\n'
            'PUSH 3\n'
            'L LOOP\n'
            'G SAY\n'
            'SUB T 1\n'
            'CBNZ LOOP T\n'
            'PSLT !\n'
            'HALT\n'
            'L SAY\n'
            'PSLT *\n'
            'RET\n',
            '***!',
        ),
    ],
}

bad = {
    'caboose77009': 'var x = 10\nprint x\n',
    'ansibasic77009': 'DIM A(2, 2)\nLET A(3, 1) = 5\nEND\n',
    'vessel77009': 'BEGIN\nTHROW invalid state\n',
}


def register(reg):
    reg(
        'caboose77009',
        'qjs',
        ['--std', '--script', '/tools/exp77009a_caboose77009.js'],
        tests['caboose77009'],
        'github.com/CabooseLang/Caboose',
    )
    reg(
        'ansibasic77009',
        'qjs',
        ['--std', '--script', '/tools/exp77009a_ansibasic77009.js'],
        tests['ansibasic77009'],
        'rosettacode.org/wiki/Category:ANSI_BASIC',
    )
    reg(
        'vessel77009',
        'qjs',
        ['--std', '--script', '/tools/exp77009a_vessel77009.js'],
        tests['vessel77009'],
        'esolangs.org/wiki/Vessel',
    )
