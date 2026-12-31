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


def emit_spitfire(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Spitfire wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'P "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'spitfire86004')


def emit_cellc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CellC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "echo '" + _escape_py_str(left) + D + _escape_py_str(right) + "';\n"
    return _make_source(raw, prog, 'cellc86004')


wrap = {
    'spitfire86004': emit_spitfire,
    'cellc86004': emit_cellc,
}


# --- Positive controls & negative checks ---

_SPITFIRE_CTRL_1 = """\
$ Recursive gcd with ternary operator
DF N gcd (N x, N y){
  R x % y == 0 ? y : gcd(y, x % y)
}
P gcd(48, 18)
P gcd(35, 14)
"""

_SPITFIRE_CTRL_2 = """\
$ Classes, arrays, negative indexing, push, and LF iteration
DC point {
  N x
  N y
  S color
}
point a = point(4, 5, "purple")
point b = point(-3, 0, "red")
[point] pts = [a]
pts += b
P pts[-1].color
LF pt pts
  P pt.x + pt.y
"""

_SPITFIRE_CTRL_3 = """\
$ Numeric loops, while loop, conditionals, powers, octal/hex
N sum = 0
LF i 2 7 2
  sum = sum + i * i
P sum
N dec = 012 + 0x10
P dec
N x = 7
LW x > 4
  I x == 6
    P "six"
  EI x == 5
    P "five"
  E
    P x ^ 2
  x = x - 1
"""

_SPITFIRE_CTRL_4 = """\
$$ Block comment
   across lines $$
N _base = 3
S word = "Spitfire"
C ch = '!'
P word[4..8] + ch
P word[4..]
P "Spitfire is quick" % "is"
N k = 0
LU k == _base
  k = k + 1
P k
P T || F ? "yes" : "no"
"""

_CELLC_CTRL_1 = """\
# Cell manipulation and DATA inspection
add 5;
new;
next;
add -2;
new;
next;
add;
echo NOW;
next -1;
echo NOW;
echo DATA;
"""

_CELLC_CTRL_2 = """\
# Loop until NOW equals 10, then check if condition
while (NOW ~ 10) {
    add;
}
if (1 < NOW) {
    echo 'reached';
    echo NOW;
}
"""

_CELLC_CTRL_3 = """\
# Comparisons and del command
new;
next;
add 7;
del;
echo NOW;
echo (9 > 0);
echo (2 = 3);
"""

_CELLC_CTRL_4 = """\
# Negative cell values and string output
add -3;
if (NOW < 0) {
    echo 'neg';
}
echo 'Hello World!';
"""


SPECS = {
    'spitfire86004': (
        'Spitfire',
        'Terse FORTRAN-keyword statically-typed language (DF/DC/I/EI/E/L/LU/LF/LW/P/R, _const, slices) / CPython WASI',
        'https://github.com/jcrawley/Spitfire',
        [
            (_SPITFIRE_CTRL_1, '6\n7\n'),
            (_SPITFIRE_CTRL_2, 'red\n9\n-3\n'),
            (_SPITFIRE_CTRL_3, '56\n26\n49\nsix\nfive\n'),
            (_SPITFIRE_CTRL_4, 'fire!\nfire\n9\n3\nyes\n'),
        ],
        [
            'N BADNAME = 1\nP BADNAME\n',
            'N _c = 5\n_c = 6\nP _c\n',
            'P 10 / 0\n',
            'DF f() {\n  P 1\n',
        ],
    ),
    'cellc86004': (
        'CellC',
        'C-syntax cell-memory esoteric language (add, next, new, del, NOW, DATA, $, echo, if, while) / CPython WASI',
        'https://github.com/theneon-Hacker/CellC',
        [
            (_CELLC_CTRL_1, '1\n-2\n[5, -2, 1]\n'),
            (_CELLC_CTRL_2, 'reached\n10\n'),
            (_CELLC_CTRL_3, '0\nTrue\nFalse\n'),
            (_CELLC_CTRL_4, 'neg\nHello World!\n'),
        ],
        [
            'bogus;\n',
            'next -1;\n',
            'if (1 < 2) { echo 1;\n',
            "echo 'unterminated;\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86004a.py', k], tests, ref)
