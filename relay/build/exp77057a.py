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


def _emit_td_cmds(text):
    cmds = []
    buf = []
    for c in text:
        o = ord(c)
        if 32 <= o <= 126 and c != '"':
            buf.append(c)
        else:
            if buf:
                cmds.append('"' + ''.join(buf) + '"')
                buf = []
            cmds.append(f'OUT {o}')
    if buf:
        cmds.append('"' + ''.join(buf) + '"')
    return cmds


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cmds = _emit_td_cmds(left) + ['"' + D + '"'] + _emit_td_cmds(right) + ['END']
    prog = '\n'.join(cmds) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'twoducks77057': [
        'twoducks',
        'Zzo38 TwoDucks imperative time-travel esolang (SET, IF, GOTO, GOSUB, FORGET, SEND, THREAD, OUT/NOUT, "str") / QuickJS WASI',
    ],
}

wrap = {'twoducks77057': emit}

tests = {
    'twoducks77057': [
        (
            "SET i TO 1\nSET s TO 0\nLABEL loop\nIF i>4 THEN GOTO done\nSET s TO s+i*i\nSET i TO i+1\nGOTO loop\nLABEL done\n\"sumsq=\"\nNOUT s\nOUT 10\nEND\n",
            'sumsq=30\n',
        ),
        (
            "SET g[1][2] TO 'A'\nOUT g[1][2]\nOUT '''\nOUT 'A'+1\nEND\n",
            "A'B",
        ),
        (
            "// Retroactive sum via SEND\nSET a TO 1;\nNOUT z;\nSET x TO 6;\nSET y TO 7;\nSET z TO x*y+3;\nSEND z TO 1~0~{a}=1;\nOUT 10;\nEND\n",
            '45\n',
        ),
        (
            "SET p TO 40;\nGOSUB add5;\nTHREAD child;\nLABEL wait;\nIF done=0 THEN GOTO wait;\nNOUT p;\nOUT 10;\nEND;\nLABEL add5;\nSET p TO p+5;\nGOSUB skipme;\nRETURN;\nLABEL skipme;\nFORGET 1;\nRETURN;\nLABEL child;\nSET @p TO @p+2;\nSET @done TO 1;\nEND\n",
            '47\n',
        ),
    ],
}

bad = {
    'twoducks77057': (
        "// Time-travel paradox\nSET x TO 0;\nSET y TO 1;\nNOUT x;\nSET x TO 1-x;\nSEND x TO 1~0~{y}=1;\n"
    ),
}


def register(reg):
    reg(
        'twoducks77057',
        'qjs',
        ['--std', '--script', '/tools/exp77057a_twoducks77057.js'],
        tests['twoducks77057'],
        'esolangs.org/wiki/TwoDucks',
    )
