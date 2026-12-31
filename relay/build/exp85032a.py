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


def _escape_onechar2(s):
    out = []
    for c in s:
        if c == '\0':
            raise ValueError('OneChar2 string literal cannot contain NUL')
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


def emit_zarf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zarf wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'zarf85032')


def emit_onechar2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '"'
        + _escape_onechar2(left)
        + D
        + _escape_onechar2(right)
        + '":1+0$($)0@1-(0@\'-@#)'
    )
    return _make_source(raw, prog, 'onechar285032')


wrap = {
    'zarf85032': emit_zarf,
    'onechar285032': emit_onechar2,
}


# --- Positive controls & negative checks ---

_ZARF_CTRL_1 = """\
say "Hello World!"
let tag = "Zarf-"
let ver = 2
say tag + ver
"""

_ZARF_CTRL_2 = """\
let num = 6
let fact = 1
let i = 1

!loop
fact = fact * i
i = i + 1
if i <= num {
    goto loop
}

say "Factorial of"
say num
say "is"
say fact
"""

_ZARF_CTRL_3 = """\
let num = 7
if (num % 2 == 0) {
    say "Even"
} else {
    say "Odd"
}
let calc = (3 + 4) * 5 - 8 / 2
say calc
"""

_ZARF_CTRL_4 = """\
let a = 10
let b = -3
if (a > 5 && b < 0) {
    say "ok:\\"\\\\" + "\\t" + (a + b * 2)
} else if (a == 0) {
    say "zero"
} else {
    say "other"
}
"""

_ONECHAR2_CTRL_1 = '"Hello World!"(,#)10#'

_ONECHAR2_CTRL_2 = '0~:[:@#1-:@].'

_ONECHAR2_CTRL_3 = '{:0<[.0}]}0$0 5-0@?48+#7 0@?48+#10#'

_ONECHAR2_CTRL_4 = """\
\\\\\\ block comment \\\\\\
2 5` \\ 32
3 5| \\ 7
+ 26+ \\ 65 = 'A'
#
1 3'< 58+ \\ 66 = 'B'
#
10#
"""


SPECS = {
    'zarf85032': (
        'Zarf',
        'Zarf JVM-targeted imperative language (let, assign, int/str concat, if/else, !label/goto, say) / CPython WASI',
        'https://github.com/a1usha/Zarf',
        'python',
        ['-B', '/tools/exp85032a.py', 'zarf85032'],
        [
            (_ZARF_CTRL_1, 'Hello World!\nZarf-2\n'),
            (_ZARF_CTRL_2, 'Factorial of\n6\nis\n720\n'),
            (_ZARF_CTRL_3, 'Odd\n31\n'),
            (_ZARF_CTRL_4, 'ok:"\\\t4\n'),
        ],
        [
            'say missing_var\n',
            'goto missing_label\n',
            'let x = 1\nif x == 1 {\n    say x\n',
            'say (10 / 0)\n',
        ],
    ),
    'onechar285032': (
        'OneChar2',
        'OneChar2 minimalistic 64-bit stack-based VM language (strings, memory @/$, [/] while, (/) for, {/}/? procs, #/_ I/O) / QuickJS WASI',
        'https://github.com/bsoelch/OneChar2',
        'qjs',
        ['--std', '--script', '/tools/exp85032a_onechar285032.js'],
        [
            (_ONECHAR2_CTRL_1, 'Hello World!\n'),
            (_ONECHAR2_CTRL_2, '0~:[:@#1-:@].'),
            (_ONECHAR2_CTRL_3, '07\n'),
            (_ONECHAR2_CTRL_4, 'AB\n'),
        ],
        [
            '"unterminated',
            '\\\\\\ unclosed block comment',
            '[1 2',
            '10 0/',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
