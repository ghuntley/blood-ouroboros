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


_IKL_ESC = {
    '\\': '\\\\',
    '"': '\\"',
    '\n': '\\n',
    '\t': '\\t',
    '\r': '\\r',
    '\x00': '\\0',
}


def _is_ikl_str_char(c):
    o = ord(c)
    return (32 <= o < 127) or c in _IKL_ESC


def _escape_ikl_str(s):
    return ''.join(_IKL_ESC.get(c, c) for c in s)


def _emit_ikl_segment(s, lines, has_byte_buf):
    i = 0
    n = len(s)
    while i < n:
        if _is_ikl_str_char(s[i]):
            j = i
            while j < n and _is_ikl_str_char(s[j]):
                j += 1
            chunk = s[i:j]
            esc = _escape_ikl_str(chunk)
            if '\x00' not in chunk:
                lines.append(f'"{esc}" print')
            else:
                lines.append(f'{len(chunk)} "{esc}" write drop')
            i = j
        else:
            if not has_byte_buf[0]:
                lines.append('1 1 mem __b let')
                has_byte_buf[0] = True
            lines.append(f'{ord(s[i])} 0 __b load set')
            lines.append('1 __b write drop')
            i += 1


def emit_iklang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['"std.ikl" include']
    has_byte_buf = [False]
    _emit_ikl_segment(left, lines, has_byte_buf)
    lines.append(f'"{D}" print')
    _emit_ikl_segment(right, lines, has_byte_buf)
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'iklang93029')


wrap = {
    'iklang93029': emit_iklang,
}


_IKL_CTRL_1 = """\
; Includes, string escapes, arithmetic, dump, print, and write
"std.ikl" include

"A\\"B\\\\C\\tD\\n" print
10 3 - dump
4 5 * dump
23 5 / dump
23 5 % dump
3 "OK\\n" write drop
"""

_IKL_CTRL_2 = """\
; Stack operations, comparisons, logic, and scoped if/else bindings
"std.ikl" include

1 2 swap dump dump
1 2 3 rot dump dump dump
10 20 over + dump drop
10 20 nip dump
5 9 tuck + + dump
5 3 > dump
3 3 >= dump
3 4 != dump
0 ! dump
7 ! dump

1 cond let
cond if
    42 val let
    val dump
else
    99 val let
    val dump
end
0 cond set
cond if
    11 val let
    val dump
else
    22 val let
    val dump
end
"""

_IKL_CTRL_3 = """\
; While loop, mutable bindings, typed mem/load/load set, and raw l8 pointer reads
"std.ikl" include

1 i let
0 sum let
while i 10 <= do
    i sum + sum set
    i 1 + i set
end
sum dump

3 8 mem nums let
10 0 nums load set
20 1 nums load set
30 2 nums load set
0 nums load dump
1 nums load dump
2 nums load dump

"Hello" s let
s     l8 dump
s 1 + l8 dump
"""

_IKL_CTRL_4 = """\
; Macros, non-recursive procedures, and argc/argv
"std.ikl" include

double macro
    2 *
end

quadruple macro
    double double
end

add3 proc int int int -- int
    c let
    b let
    a let
    a b + c +
end

compute proc int -- int
    x let
    x 1 2 add3 quadruple
end

3 quadruple dump
4 compute dump
argc dump
argv l64 print
"\\n" print
"""


SPECS = {
    'iklang93029': (
        'iklang',
        'iklang statically type-checked stack-based language (let/set scoped bindings, if/else/end, while/do/end, bounds-checked mem/load, l8/l16/l32/l64, macros, non-recursive proc, std.ikl, syscall3) / CPython WASI',
        'https://github.com/iKryxx/iklang',
        [
            (_IKL_CTRL_1, 'A"B\\C\tD\n7\n20\n4\n3\nOK\n'),
            (_IKL_CTRL_2, '1\n2\n1\n3\n2\n30\n20\n23\n1\n1\n1\n1\n0\n42\n22\n'),
            (_IKL_CTRL_3, '55\n10\n20\n30\n72\n101\n'),
            (_IKL_CTRL_4, '12\n28\n1\niklang\n'),
        ],
        [
            '1 + dump\n',
            '1 if 42 end\n',
            '10 20 +\n',
            '10 0 / dump\n',
            '3 8 mem arr let\n5 arr load dump\n',
            '1 x let\n2 x let\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93029a.py', k], tests, ref)
