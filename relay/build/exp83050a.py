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


def emit_toyoyo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('toyoyo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out := "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nyell out\n'
    return _make_source(raw, prog, 'toyoyo83050')


wrap = {
    'toyoyo83050': emit_toyoyo,
}


_TOYOYO_CTRL_1 = """\
// initializing the variable with text
text := "Hello world!"

// printing it out
yell text

// length of the base side of a triangle
a := 5

// height of a triangle
h := 3

P := a * h / 2
yell P
"""

_TOYOYO_CTRL_2 = """\
// operator precedence, unary negation, modulo, and parentheses
x := (2 + 3) * 4 - 9 % 4
y := -x + 30
yell x
yell y
"""

_TOYOYO_CTRL_3 = """\
prefix := "sum="
a := 12
b := 8
a := a + b * 2
yell a
msg := prefix + "ok"
yell msg
"""

_TOYOYO_CTRL_4 = """\
w := 7
h := 4
area := w * h
perim := 2 * (w + h)
yell "rect\\tinfo"
yell area
yell perim
"""


SPECS = {
    'toyoyo83050': (
        'toyoyo',
        'Toyoyo imperative expression language (// comments, := assignment, string/numeric exprs, + - * / %, yell stdout) / CPython WASI',
        'https://github.com/bemxio/toyoyo',
        [
            (_TOYOYO_CTRL_1, 'Hello world!\n7.5\n'),
            (_TOYOYO_CTRL_2, '19\n11\n'),
            (_TOYOYO_CTRL_3, '28\nsum=ok\n'),
            (_TOYOYO_CTRL_4, 'rect\tinfo\n28\n22\n'),
        ],
        [
            'yell missing_var\n',
            'a := 1 / 0\nyell a\n',
            'yell "unterminated\n',
            ':= 5\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83050a.py', k], tests, ref)
