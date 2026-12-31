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


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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


def emit_septionlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'COP "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nHX\n'
    return _make_source(raw, prog, 'septionlang85025')


def emit_cf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    prog = '"' + _escape_c_double(raw.split(D)[0]) + D + _escape_c_double(raw.split(D)[1]) + '" write\n'
    return _make_source(raw, prog, 'cf85025')


wrap = {
    'septionlang85025': emit_septionlang,
    'cf85025': emit_cf,
}


_SEPTION_CTRL_1 = """\
COP "Hello "
CALL world
NL
HX

world:
COP "WORLD"
RET
"""

_SEPTION_CTRL_2 = """\
; Arithmetic stack operations
PUSH 10
PUSH 4
ADD
PUSH 3
MUL
PUSH 5
SUB
DP
PRINT
COP ":"
PUSH 5
DIV
PRINT
COP ":"
PUSH 37
PUSH 5
MOD
PRINT
NL
HX
"""

_SEPTION_CTRL_3 = """\
; Countdown loop with JEQ0 and JMP
PUSH 5
loop:
JEQ0 done
PRINT
COP ","
PUSH 1
SUB
JMP loop
done:
POP
COP "0"
NL
HX
"""

_SEPTION_CTRL_4 = """\
; Conditional branch subroutine with JGT0
PUSH 7
CALL classify
COP ";"
PUSH 0
CALL classify
NL
HX

classify:
JGT0 pos
COP "nonpos"
POP
RET
pos:
COP "pos:"
PRINT
POP
RET
"""

_CF_CTRL_1 = """\
** Variables, arithmetic, and output **
[2 * 3 +] inc3 set
10 inc3;.
"val=" write println
"""

_CF_CTRL_2 = """\
** Combinators: unfold, map, fold, cond **
1 [5 >] [] [1 +] unfold.
[dup. *] map.
0 [+] fold.
[50 >] [drop. "big"] [drop. "small"] cond.
println
"""

_CF_CTRL_3 = """\
** Pattern matching, shuffle patterns, and strings **
[1 2 [3 4 5]] [ [a b [c C]] c C [a b] ] )
drop.
drop.
to-string write
":" write
1 2 3 abc-cba
+ + println
"""

_CF_CTRL_4 = """\
** Big integer factorial and dip combinator **
25 5 + fac. println
10 20 30 [+] ` + println
"""


SPECS = {
    'septionlang85025': (
        'SeptionLang',
        'Stack-based VM language (PUSH/COP/PRINT/NL/ADD/SUB/MUL/DIV/MOD/DP/SWP/POP/JMP/JEQ0/JGT0/CALL/RET/HX/HLT) / CPython WASI',
        'https://github.com/Zer0SuperNova/SeptionLang',
        [
            (_SEPTION_CTRL_1, 'Hello WORLD\n'),
            (_SEPTION_CTRL_2, '37:7:2\n'),
            (_SEPTION_CTRL_3, '5,4,3,2,1,0\n'),
            (_SEPTION_CTRL_4, 'pos:7;nonpos\n'),
        ],
        [
            'JMP missing_label\n',
            'PUSH 1\nPUSH 0\nDIV\nHX\n',
            'UNKNOWN_OP 42\n',
        ],
    ),
    'cf85025': (
        'cf',
        'XY/F-inspired concatenative language (stack X, queue Y, env E, set/;/./)/(/`/\'/$/$$, shuffle patterns, prelude combinators) / CPython WASI',
        'https://github.com/doublec/cf',
        [
            (_CF_CTRL_1, 'val=23\n'),
            (_CF_CTRL_2, 'big\n'),
            (_CF_CTRL_3, '3:6\n'),
            (_CF_CTRL_4, '265252859812191058636308480000000\n60\n'),
        ],
        [
            'undefined_sym; println\n',
            '1 0 % println\n',
            '[1 2 + unclosed\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85025a.py', k], tests, ref)
