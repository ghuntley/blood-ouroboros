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


def _emit_cstar_chunk(s):
    if not s:
        return ''
    nums = ' '.join(str(ord(c)) for c in s)
    return f'# {nums} [-1](<>) <=\n'


def emit_cstar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_emit_cstar_chunk(left))
    parts.append('"' + D + '"[-1](<>) <=\n')
    if right:
        parts.append(_emit_cstar_chunk(right))
    prog = ''.join(parts)
    return _make_source(raw, prog, 'cstar92048')


wrap = {
    'cstar92048': emit_cstar,
}


_CSTAR_CTRL_1 = """\
"Hi!\\n" [-1](<>) <=
# 0 0 0
+65 +0x1a -1 <> ~-1 <%> ~10 <=
"""

_CSTAR_CTRL_2 = """\
# 3 65 0 66
@start
?(-> +1 <- -1)
>> @tail
<< -> <%
-> !?(+67) <=
^tail ??(+2) <=
^start !??(~48) <=
~10 <=
"""

_CSTAR_CTRL_3 = """\
&bump(+1)
&classify(??*bump !??~255)
&emit(<% ->)
# 0 5 0 1 10
[-1](*classify ->) *classify
<<
[-1](*emit) <%
~10 <=
"""

_CSTAR_CTRL_4 = """\
# 0 1 2 7 0 0
@c0 -> @c1 -> @c2 -> @c3 -> @c4 -> @c5
<<
[5]({0:65,1:66,::90} <= ->)
<< -> -> ->
{{90:c1,::c4}}
<%
<<
{{99:c2,::c5}}
+79 <=
~10 <=
"""


SPECS = {
    'cstar92048': (
        'CStar',
        'C* (CStar) tape-based esolang (# dec/hex & "..." tape init, ->/<-/<</>>, +/-/~ cell arithmetic, <=/<%/<>/<%> I/O, [N] loops, ?/!?/??/!??/C?, @/^ bookmarks, &/* functions, {...} maps, {{...}} jump tables) / CPython WASI',
        'https://github.com/Archaversine/CStar',
        [
            (_CSTAR_CTRL_1, 'Hi!\nZ255\n'),
            (_CSTAR_CTRL_2, '68CD0\n'),
            (_CSTAR_CTRL_3, '2556255211\n'),
            (_CSTAR_CTRL_4, 'ABZZA66O\n'),
        ],
        [
            '(+1)\n',
            '[2]([3](+1))\n',
            '*undefined_func\n',
            '^missing_bm\n',
            '<< <-\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92048a.py', k], tests, ref)
