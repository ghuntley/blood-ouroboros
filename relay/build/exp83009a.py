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


def emit_golfasm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"$\n'
    return _make_source(raw, prog, 'golfasm83009')


wrap = {
    'golfasm83009': emit_golfasm,
}


# --- Positive controls & negative checks ---

_GOLFASM_CTRL_1 = """\
[A a a [a 1 - f. *] [B 1] ? .]F
5 f. $ " " $
6 f. $ "\\n" $
"""

_GOLFASM_CTRL_2 = """\
"hello" S
s | $ ":" $ s # $ "\\n" $
"ab" "cd" : $ "\\n" $
"""

_GOLFASM_CTRL_3 = """\
0 S 6 N
[n [s n + S n 1 - N l.] [0 P] ? .] L
l. s $ ":" $
100 7 / $ "," $ 100 7 % $ "\\n" $
"""

_GOLFASM_CTRL_4 = """\
[10 20] [30 +] : . $ ":" $ $ "\\n" $
[7 8 9] # | $ "\\n" $
"""


SPECS = {
    'golfasm83009': (
        'GolfASM',
        'GolfASM stack-machine esolang (A-Z/a-z registers, Int/Char/List, +-*/%, |/#/:, [..] lists, . call, ? ternary, $ print, int & "..." literals) / CPython WASI',
        'https://github.com/alexj136/GolfASM',
        [
            (_GOLFASM_CTRL_1, '120 720\n'),
            (_GOLFASM_CTRL_2, 'h:ello\nabcd\n'),
            (_GOLFASM_CTRL_3, '21:14,2\n'),
            (_GOLFASM_CTRL_4, '50:10\n8\n'),
        ],
        [
            '[1 2 +\n',
            'x $\n',
            '10 0 / $\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83009a.py', k], tests, ref)
