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


def _check_balanced_brackets(s):
    depth = 0
    for ch in s:
        if ch == '[':
            depth += 1
        elif ch == ']':
            depth -= 1
            if depth < 0:
                raise ValueError('boodew wrapper requires balanced [] brackets')
    if depth != 0:
        raise ValueError('boodew wrapper requires balanced [] brackets')


def emit_boodew(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('boodew wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    _check_balanced_brackets(left)
    _check_balanced_brackets(right)
    prog = 'echo [' + left.replace('@', '@@') + D + right.replace('@', '@@') + ']\n'
    return _make_source(raw, prog, 'boodew86014')


def emit_rpnesolang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n.\n'
    return _make_source(raw, prog, 'rpnesolang86014')


wrap = {
    'boodew86014': emit_boodew,
    'rpnesolang86014': emit_rpnesolang,
}


# --- Positive controls & negative checks ---

_BOODEW_CTRL_1 = """\
loop i 6 [? (< ($ i) 4) [echo ($ i)] [continue]]
"""

_BOODEW_CTRL_2 = """\
var fn [echo ($ in_upper_scope)]; (var in_upper_scope bim); ($ fn)
var greet [echo ($ 0)]; ($ greet) boum
"""

_BOODEW_CTRL_3 = """\
var i 4; echo [hop@(int ($ i))]
echo [hop@@($ i)]
"""

_BOODEW_CTRL_4 = """\
var bind [^ [[@@($ 0) @@($ 1) ($ 0)]]]
var plus (($ bind) + 2)
echo (($ plus) 3)
loop k 10 [? (< 3 ($ k)) [break] [echo (+ ($ k) 10)]]
"""

_RPN_CTRL_1 = """\
"sum="
.
10
20
+
.
",diff="
.
20
7
-
.
",div="
.
15
4
/
.
",mod="
.
17
5
%
.
"\\n"
.
"""

_RPN_CTRL_2 = """\
5
10
<
.
":"
.
10
10
=
.
":"
.
7
8
>
.
":"
.
4
4
<=
.
":"
.
9
3
>=
.
":"
.
42
99
1
*
.
"\\n"
.
"""

_RPN_CTRL_3 = """\
4
4
[
0
*
.
1
-
0
*
]
"\\n"
.
"""

_RPN_CTRL_4 = """\
sum_down:
0
*
0
=
1
-
[
0
*
1
-
call sum_down
+
0
]
return
5
call sum_down
.
"\\n"
.
"""


SPECS = {
    'boodew86014': (
        'boodew',
        'CubeScript-inspired dynamically-scoped string-substitution language ((), [], @(), @@, loop, ?, $, var, ^, echo) / CPython WASI',
        'https://github.com/bsegovia/boodew',
        [
            (_BOODEW_CTRL_1, '0\n1\n2\n3\n'),
            (_BOODEW_CTRL_2, 'bim\nboum\n'),
            (_BOODEW_CTRL_3, 'hop4\nhop@($ i)\n'),
            (_BOODEW_CTRL_4, '5\n10\n11\n12\n13\n'),
        ],
        [
            'echo ($ missing_var)\n',
            'echo [unclosed\n',
            'unknown_command 1 2\n',
            'break\n',
        ],
    ),
    'rpnesolang86014': (
        'rpn-esolang',
        'Line-oriented Reverse Polish Notation stack language (+ - / % = < > <= >=, * deref, . print, , input, [ ] loop, call/return) / CPython WASI',
        'https://github.com/Heathcorp/rpn-esolang',
        [
            (_RPN_CTRL_1, 'sum=30,diff=13,div=3.75,mod=2\n'),
            (_RPN_CTRL_2, '1:1:0:1:1:42\n'),
            (_RPN_CTRL_3, '4321\n'),
            (_RPN_CTRL_4, '15\n'),
        ],
        [
            '"hello" + 1\n',
            '10\n0\n/\n.\n',
            'call missing_fn\n',
            '"abc"\n1\n+\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86014a.py', k], tests, ref)
