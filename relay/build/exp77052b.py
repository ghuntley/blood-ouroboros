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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _rpg_expr(s):
    if not s:
        return "''"
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if o < 32 or o == 127:
            if buf:
                parts.append("'" + ''.join(buf) + "'")
                buf = []
            parts.append("x'%02x'" % o)
        elif c == "'":
            buf.append("''")
        else:
            buf.append(c)
    if buf:
        parts.append("'" + ''.join(buf) + "'")
    return ' + '.join(parts)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = [
        '**free',
        "dcl-pr printf int(10) extproc('printf');",
        '  fmt pointer value options(*string);',
        '  arg pointer value options(*string);',
        'end-pr;',
    ]
    if left:
        lines.append("printf('%s': " + _rpg_expr(left) + ');')
    lines.append("printf('%s': '" + D + "');")
    if right:
        lines.append("printf('%s': " + _rpg_expr(right) + ');')
    lines.append('return;')
    prog = '\n'.join(lines) + '\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'rpg77052': [
        'RPG',
        'IBM RPG fixed-format columnar (H/D/C/O specs, indicators, EXSR, EXCEPT) & RPG IV free-form / CPython WASI',
    ],
}

wrap = {'rpg77052': emit}

tests = {
    'rpg77052': [
        (
            '      * Classic columnar RPG D/C/O specifications and subroutine\n'
            '     D ACC             S              5i 0 INZ(0)\n'
            '     D CNT             S              5i 0 INZ(1)\n'
            '     D MSG             S             30a   INZ(\'SUM=\')\n'
            '     C     CNT           DOWLE     4\n'
            '     C                   EXSR      ADDSUB\n'
            '     C                   ADD       1             CNT\n'
            '     C                   ENDDO\n'
            '     C                   EVAL      MSG = %trim(MSG) + %char(ACC)\n'
            '     C                   EXCEPT    OUTREC\n'
            '     C                   SETON                                        LR\n'
            '     C                   RETURN\n'
            '     C     ADDSUB        BEGSR\n'
            '     C                   ADD       CNT           ACC\n'
            '     C                   ENDSR\n'
            '     OQSYSPRT  E            OUTREC\n'
            '     O                       MSG\n',
            'SUM=10\n',
        ),
        (
            '**free\n'
            'ctl-opt main(MainProc);\n'
            'dcl-proc Fact;\n'
            '  dcl-pi *n int(10);\n'
            '    n int(10);\n'
            '  end-pi;\n'
            '  if n <= 1;\n'
            '    return 1;\n'
            '  endif;\n'
            '  return n * Fact(n - 1);\n'
            'end-proc;\n'
            'dcl-proc MainProc;\n'
            '  dcl-s r int(10);\n'
            '  r = Fact(5);\n'
            "  dsply ('5!=' + %char(r));\n"
            'end-proc;\n',
            '5!=120\n',
        ),
        (
            '**free\n'
            'dcl-s arr varchar(20) dim(3);\n'
            'dcl-s i int(10);\n'
            "arr(1) = 'alpha';\n"
            "arr(2) = 'beta';\n"
            "arr(3) = 'gamma';\n"
            'for i = 1 to %elem(arr);\n'
            '  dsply %upper(%subst(arr(i): 1: 2));\n'
            'endfor;\n'
            'return;\n',
            'AL\nBE\nGA\n',
        ),
        (
            '**free\n'
            "dsply 'Hello World';\n"
            'return;\n',
            'Hello World\n',
        ),
    ],
}

bad = {
    'rpg77052': '**free\ndcl-s x int(10);\nif x = 1;\ndsply x;\n',
}


def register(reg):
    reg(
        'rpg77052',
        'python',
        ['-B', '/tools/exp77052b.py', 'rpg77052'],
        tests['rpg77052'],
        'https://pldb.io/concepts/ibm-rpg.html',
    )
