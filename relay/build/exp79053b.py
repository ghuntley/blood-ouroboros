D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _encode_word_items(s):
    items = []
    run = []
    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch not in ('"', '\\'):
            run.append(ch)
        else:
            if run:
                items.append('"' + ''.join(run) + '"')
                run.clear()
            items.append(str(o))
    if run:
        items.append('"' + ''.join(run) + '"')
    return items


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    items = _encode_word_items(left) + [f'"{D}"'] + _encode_word_items(right) + ['0']
    prog = (
        '#Data DO:\n'
        f'    WORD 0 {", ".join(items)};\n'
        'END\n'
        '#Main DO:\n'
        '    WHILE DS DO\n'
        '        MOV CC, DS;\n'
        '        WRT CC;\n'
        '        ADD DP, 1;\n'
        '    END\n'
        '    EXIT\n'
        'END\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'aqqoyunlu79053': [
        'Aq Qoyunlu',
        'PSTF Aq Qoyunlu tape+stack+3-accumulator BF derivative (#Data WORD, MOV/ADD/CMP/JNZ/WHILE/IF, pictogram syntax) / QuickJS WASI',
    ],
}

wrap = {'aqqoyunlu79053': emit}

tests = {
    'aqqoyunlu79053': [
        (
            '#Data DO:\n'
            '    WORD 13 "Aq Qoyunlu!", 10, 0;\n'
            'END\n'
            '#Main DO:\n'
            '    MOV CC, DS;\n'
            '    WRT CC;\n'
            '    ADD DP, 1;\n'
            '    CMP DP, 12;\n'
            '    JNZ Main;\n'
            '    JMP End;\n'
            'END\n'
            '#End DO:\n'
            '    EXIT\n'
            'END\n',
            'Aq Qoyunlu!\n',
        ),
        (
            '#Main {:\n'
            '    = AX, 6;\n'
            '    * AX, 7;\n'
            '    = BX, AX;\n'
            '    ? BX, 42;\n'
            '    \u21e50 Done;\n'
            '    @\n'
            '}\n'
            '#Done {:\n'
            '    OPT BX;\n'
            '    . 10;\n'
            '    @\n'
            '}\n',
            '42\n',
        ),
        (
            '#Main DO:\n'
            '    MOV AX, 10;\n'
            '    MOV BX, 3;\n'
            '    DIV AX, BX;\n'
            '    PUSH AX;\n'
            '    MOV CX, 10;\n'
            '    MOD CX, BX;\n'
            '    ADD TP, 2;\n'
            '    MOV CC, CX;\n'
            '    POP AX;\n'
            '    IF AX == 3 DO\n'
            '        ADD CC, 48;\n'
            '        WRT CC;\n'
            '    ELSE DO\n'
            '        WRT 63;\n'
            '    END\n'
            '    ADD AX, 62;\n'
            '    WRT AX;\n'
            '    WRT 10;\n'
            '    EXIT\n'
            'END\n',
            '1A\n',
        ),
    ],
}

bad = {
    'aqqoyunlu79053': (
        '#Main DO:\n'
        '    MOV AX, 10;\n'
        '    DIV AX, 0;\n'
        '    EXIT\n'
        'END\n'
    ),
}


def register(reg):
    reg(
        'aqqoyunlu79053',
        'qjs',
        ['--std', '--script', '/tools/exp79053b_aqqoyunlu79053.js'],
        tests['aqqoyunlu79053'],
        'https://esolangs.org/wiki/Aq_Qoyunlu',
    )
