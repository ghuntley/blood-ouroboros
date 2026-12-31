"""Builder module for Wave 770 Lane 59: dBase (dbase77059)."""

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


def _emit_dbase_part(s):
    cmds = []
    buf = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o == 127:
            if buf:
                cmds.append('?? "' + ''.join(buf) + '"')
                buf = []
            cmds.append(f'?? CHR({o})')
        else:
            buf.append(c)
    if buf:
        cmds.append('?? "' + ''.join(buf) + '"')
    return cmds


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = _emit_dbase_part(left) + [f'?? "{D}"'] + _emit_dbase_part(right)
    prog = '\n'.join(cmds) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'dbase77059': [
        'dBase',
        'dBase III/IV xBase procedural and table-manipulation language (USE, REPLACE, LIST, DO WHILE, FOR, PROCEDURE/FUNCTION) / CPython WASI',
    ],
}

wrap = {'dbase77059': emit}

tests = {
    'dbase77059': [
        # 1. Table creation, REPLACE ALL ... WITH ... FOR ..., LIST ALL (Wikipedia spec example)
        (
            'CREATE empl FIELDS fname, lname, salary, supervisors\n'
            'APPEND BLANK\n'
            'REPLACE fname WITH "Ada", lname WITH "Lovelace", salary WITH 100, supervisors WITH 2\n'
            'APPEND BLANK\n'
            'REPLACE fname WITH "Bob", lname WITH "Smith", salary WITH 100, supervisors WITH 0\n'
            'USE empl\n'
            'REPLACE ALL salary WITH salary * 1.1 FOR supervisors > 0\n'
            'LIST ALL fname, lname, salary TO PRINT\n',
            'Ada Lovelace 110\nBob Smith 100\n',
        ),
        # 2. PROCEDURE/FUNCTION + PARAMETERS + FOR ... TO ... NEXT + IIF
        (
            'STORE 0 TO total\n'
            'FOR i = 1 TO 5\n'
            '  total = total + IIF(MOD(i, 2) = 1, i, i * 2)\n'
            'NEXT\n'
            '?? LTRIM(STR(total)), "-", LTRIM(STR(Square(6)))\n'
            '?? CHR(10)\n'
            'FUNCTION Square(n)\n'
            '  RETURN n * n\n'
            'ENDFUNC\n',
            '21 - 36\n',
        ),
        # 3. DO WHILE + IF/ELSE/ENDIF + string functions SUBSTR/AT/UPPER
        (
            's = "dBase"\n'
            'out = ""\n'
            'k = 1\n'
            'DO WHILE k <= LEN(s)\n'
            '  ch = SUBSTR(s, k, 1)\n'
            '  IF ch $ "aeiouAEIOU"\n'
            '    out = out + UPPER(ch)\n'
            '  ELSE\n'
            '    out = out + ch\n'
            '  ENDIF\n'
            '  k = k + 1\n'
            'ENDDO\n'
            '?? out, LTRIM(STR(AT("As", out)))\n',
            'dBAsE 3',
        ),
        # 4. DO CASE + PROCEDURE/WITH + ASC/CHR
        (
            'DO Classify WITH 10\n'
            'DO Classify WITH 25\n'
            'DO Classify WITH 99\n'
            'PROCEDURE Classify\n'
            '  PARAMETERS x\n'
            '  DO CASE\n'
            '    CASE x < 20\n'
            '      ?? "S"\n'
            '    CASE x >= 20 .AND. x < 50\n'
            '      ?? "M"\n'
            '    OTHERWISE\n'
            '      ?? "L"\n'
            '  ENDCASE\n'
            'ENDPROC\n',
            'SML',
        ),
    ],
}

bad = {
    'dbase77059': 'IF .T.\n  ?? "missing endif"\n',
}


def register(reg):
    reg(
        'dbase77059',
        'python',
        ['-B', '/tools/exp77059b.py', 'dbase77059'],
        tests['dbase77059'],
        'https://en.wikipedia.org/wiki/DBase',
    )
