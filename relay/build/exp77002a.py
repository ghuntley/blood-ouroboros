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

def _emit_cb_text(text):
    lines = []
    run = []
    for c in text:
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            run.append(c)
            if len(run) >= 8192:
                lines.append('PRINT "' + ''.join(run) + '";')
                run.clear()
        else:
            if run:
                lines.append('PRINT "' + ''.join(run) + '";')
                run.clear()
            lines.append(f'PRINT CHR$({o});')
    if run:
        lines.append('PRINT "' + ''.join(run) + '";')
    return lines

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    body = ['OPENCONSOLE'] + _emit_cb_text(left) + ['PRINT "' + D + '";'] + _emit_cb_text(right) + ['CLOSECONSOLE', 'END']
    prog = '\n'.join(body) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'creativebasic77002': ['Creative Basic', 'IonicWind Creative Basic / IBasic dialect (OPENCONSOLE, DEF var:TYPE, DECLARE/SUB, SELECT/CASE, FOR/WHILE/DO, PRINT) / QuickJS WASI'],
}

wrap = {'creativebasic77002': emit}

tests = {
    'creativebasic77002': [
        (
            "DECLARE Multiply(N1:INT, N2:INT)\n"
            "DEF A, B:INT\n"
            "A = 6: B = 7\n"
            "OPENCONSOLE\n"
            "PRINT Multiply(A, B)\n"
            "CLOSECONSOLE\n"
            "END\n\n"
            "SUB Multiply(N1:INT, N2:INT)\n"
            "    DEF Product:INT\n"
            "    Product = N1 * N2\n"
            "    RETURN Product\n"
            "END SUB\n",
            "42\n",
        ),
        (
            "OPENCONSOLE\n"
            "DEF X, Y:INT\n"
            "FOR X = 1 TO 4\n"
            "    SELECT X\n"
            "    CASE 1\n"
            "        PRINT \"one:\";\n"
            "    CASE 2, 3\n"
            "        PRINT \"mid:\";\n"
            "    DEFAULT\n"
            "        PRINT \"hi:\";\n"
            "    ENDSELECT\n"
            "    FOR Y = 1 TO X\n"
            "        PRINT \"*\";\n"
            "    NEXT Y\n"
            "    PRINT\n"
            "NEXT X\n"
            "CLOSECONSOLE\n"
            "END\n",
            "one:*\nmid:**\nmid:***\nhi:****\n",
        ),
        (
            "OPENCONSOLE\n"
            "DEF S, OUT:STRING\n"
            "DEF I:INT\n"
            "S = \"Creative\"\n"
            "OUT = \"\"\n"
            "I = 1\n"
            "DO WHILE I <= LEN(S)\n"
            "    IF I MOD 2 = 1 THEN\n"
            "        OUT = OUT + MID$(S, I, 1)\n"
            "    ELSE\n"
            "        OUT = OUT + \".\"\n"
            "    ENDIF\n"
            "    I = I + 1\n"
            "LOOP\n"
            "PRINT LEFT$(OUT, 4); \"|\"; RIGHT$(OUT, 4)\n"
            "CLOSECONSOLE\n"
            "END\n",
            "C.e.|t.v.\n",
        ),
        (
            "DECLARE Fact(N:INT)\n"
            "OPENCONSOLE\n"
            "DEF ARR[3]:INT\n"
            "DEF K:INT\n"
            "K = 0\n"
            "WHILE K < 3\n"
            "    ARR[K] = Fact(K + 3)\n"
            "    K = K + 1\n"
            "ENDWHILE\n"
            "PRINT ARR[0]; \",\"; ARR[1]; \",\"; ARR[2]\n"
            "CLOSECONSOLE\n"
            "END\n\n"
            "SUB Fact(N:INT)\n"
            "    IF N <= 1 THEN\n"
            "        RETURN 1\n"
            "    ENDIF\n"
            "    RETURN N * Fact(N - 1)\n"
            "END SUB\n",
            "6,24,120\n",
        ),
    ],
}

bad = {
    'creativebasic77002': (
        "OPENCONSOLE\n"
        "IF 1 = 1 THEN\n"
        "    PRINT \"missing endif\"\n"
        "END\n"
    ),
}

def register(reg):
    reg(
        'creativebasic77002',
        'qjs',
        ['--std', '--script', '/tools/exp77002a_creativebasic77002.js'],
        tests['creativebasic77002'],
        'https://rosettacode.org/wiki/Category:Creative_Basic',
    )
