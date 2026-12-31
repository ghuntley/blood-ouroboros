"""Wave 860 Lane 27 build module (SlackerScript)."""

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


def emit_slacker(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SlackerScript wrapper requires trailing LF')
    if '\r' in raw:
        raise ValueError('SlackerScript SAY is line-based and cannot embed CR')
    lines = raw[:-1].split('\n')
    prog = 'END VARS\n' + ''.join('SAY ' + ln + '\n' for ln in lines)
    return _make_source(raw, prog, 'slacker86027')


wrap = {
    'slacker86027': emit_slacker,
}


_CTRL_1 = """\
one = 1
two = 2
thirty = 30
END VARS
ADD one,two
ADD one, two
SUBTRACT two, one
MULTIPLY two, one
DIVIDE thirty, two
"""

_CTRL_2 = """\
a = 5
b = 5
x = 10
y = 2
END VARS
ADD a,b MULTIPLY
ADD x,y MULTIPLY SUBTRACT ADD
"""

_CTRL_3 = """\
a = 0
b = 1
p = 5
q = 6
END VARS
# count 1 to 4 and evaluate chained loop
FOR:4 ADD a,b
FOR:2 ADD p,q MULTIPLY
SAY Done counting!
"""

_CTRL_4 = """\
END VARS
#This is a comment
SAY See the comment?
SAY   indented: 123 !@#
SAY 
"""


SPECS = {
    'slacker86027': (
        'SlackerScript',
        'SlackerScript imperative math/FOR/SAY language (var=N, END VARS, ADD/SUBTRACT/MULTIPLY/DIVIDE + chaining, FOR:N, FOREVER, SAY, # comments) / CPython WASI',
        'https://github.com/f-prime/SlackerScript',
        [
            (_CTRL_1, '3\n5\n-3\n-15\n-2\n'),
            (_CTRL_2, '50\n24\n'),
            (_CTRL_3, '1\n2\n3\n4\n66\n432\nDone counting!\n'),
            (_CTRL_4, 'See the comment?\n  indented: 123 !@#\n\n'),
        ],
        [
            'SAY missing end vars\n',
            'a = 1\nEND VARS\nADD a,missing_var\n',
            'a = 5\nb = 0\nEND VARS\nDIVIDE a,b\n',
            'END VARS\nUNKNOWN_CMD foo\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86027a.py', k], tests, ref)
