D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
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
    assert res.count(D) == 1
    return res


def _escape_bu_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\' or c == '"' or o < 32 or o >= 127:
            out.append(f'\\{o:03d}')
        else:
            out.append(c)
    return ''.join(out)


def emit_brainunfuck(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    loop_lines = [
        'STORE 7 h',
        'COPYMV e f g h a',
        'WHILE a',
        'OUT 1 a',
        'ADD h 1 h',
        'EQ h 0 c',
        'ADD g c g',
        'EQ g 0 d',
        'AND c d c',
        'ADD f c f',
        'EQ f 0 d',
        'AND c d c',
        'ADD e c e',
        'COPYMV e f g h a',
        'ENDWHILE',
    ]
    if '\x00' not in left and '\x00' not in right:
        lines = [
            'DATA a c d e f g h z',
            f'STORE "{_escape_bu_str(left)}{D}{_escape_bu_str(right)}\\000" z',
            *loop_lines,
        ]
    else:
        lines = ['DATA a c d e f g h z']
        if left:
            lines.append(f'STORE "{_escape_bu_str(left)}" z')
            lines.append(f'OUT {len(left)} z')
        lines.append(f'STORE "{D}\\000" z')
        lines.extend(loop_lines)
        if right:
            lines.append(f'STORE "{_escape_bu_str(right)}" z')
            lines.append(f'OUT {len(right)} z')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'brainunfuck93000')


wrap = {
    'brainunfuck93000': emit_brainunfuck,
}


_BU_CTRL_1 = """\
; Strings, decimal escapes, arithmetic, DIV, and subscripted OUT
DATA msg[5] a b c[3] q r nl
STORE "Hi\\034!\\010" msg
OUT 5 msg
STORE 25 a
STORE 11 b
DIV a b q r
ADD q 48 q
ADD r 48 r
STORE 10 nl
STORE "Q=" c
OUT 2 c
OUT 1 q
STORE " R=" c
OUT 3 c
OUT 1 r
OUT 1 nl
"""

_BU_CTRL_2 = """\
; Procedures (PROC/ENDPROC, DO, DO_) and COPYVV
PROC Cube number result
    MUL number number result
    MUL number result result
ENDPROC

PROC Add4 n1 n2 n3 n4 res
    ADD n1 n2 res
    ADD n3 res res
    ADD n4 res res
ENDPROC

DATA x y z[6] outc
STORE 4 x
DO Cube x y
ADD y 1 y
COPYVV y outc
OUT 1 outc
STORE "\\005\\010\\020\\028" z
DO_ Add4 z
OUT 1 z[4]
STORE "\\010" outc
OUT 1 outc
"""

_BU_CTRL_3 = """\
; WHILE loop, comparisons, and boolean operations
DATA i cond ch sep flags[7] nl
STORE 1 i
STORE 10 nl
LTE i 5 cond
WHILE cond
    ADD i 48 ch
    OUT 1 ch
    ADD i 1 i
    LTE i 5 cond
ENDWHILE
STORE "|" sep
OUT 1 sep
LT 2 3 flags[0]
GTE 7 12 flags[1]
GT 9 4 flags[2]
EQ 10 10 flags[3]
NOT 7 flags[4]
OR 0 5 flags[5]
AND 99 99 flags[6]
ADD flags[0] 48 flags[0]
ADD flags[1] 48 flags[1]
ADD flags[2] 48 flags[2]
ADD flags[3] 48 flags[3]
ADD flags[4] 48 flags[4]
ADD flags[5] 48 flags[5]
ADD flags[6] 48 flags[6]
OUT 7 flags
OUT 1 nl
"""

_BU_CTRL_4 = """\
; Dynamic 4-byte addressing (ADDRESS, COPYVM, COPYMV) and late DATA declaration
STORE 65 a
STORE "OK" hi
STORE 10 nl
COPYVM a 5 0 0 0
COPYMV 5 0 0 0 out
OUT 1 out
ADDRESS hi p0 p1 p2 p3
COPYMV p0 p1 p2 p3 out
OUT 1 out
ADD p3 1 p3
COPYMV p0 p1 p2 p3 out
OUT 1 out
OUT 1 nl
DATA a out p0 p1 p2 p3 hi[2] nl
"""


SPECS = {
    'brainunfuck93000': (
        'BrainUnfuck-to-Brainfuck-Compiler',
        'BrainUnfuck procedural command-based language (DATA/STORE/OUT/IN, arithmetic/DIV, comparisons/booleans, 4-byte dynamic ADDRESS/COPY*, non-recursive PROC/DO/DO_, WHILE) / CPython WASI',
        'https://github.com/FuzzyCat444/BrainUnfuck-to-Brainfuck-Compiler',
        [
            (_BU_CTRL_1, 'Hi"!\nQ=2 R=3\n'),
            (_BU_CTRL_2, 'A?\n'),
            (_BU_CTRL_3, '12345|1011011\n'),
            (_BU_CTRL_4, 'AOK\n'),
        ],
        [
            'DATA n msg[3]\nSTORE "abc" msg\nSTORE 2 n\nOUT n msg\n',
            'DATA f\nLTE 0 3 f\n',
            'PROC Loop x\nDO Loop x\nENDPROC\nDATA v\nDO Loop v\n',
            'DATA a\nSTORE 300 a\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93000a.py', k], tests, ref)
