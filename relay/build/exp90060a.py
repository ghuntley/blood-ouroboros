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


def _escape_lsm_str(s):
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


def emit_lsm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'sput "' + _escape_lsm_str(left) + D + _escape_lsm_str(right) + '";\n'
    return _make_source(raw, prog, 'lsm90060')


wrap = {
    'lsm90060': emit_lsm,
}


_LSM_CTRL_1 = """\
,lsm subroutine and arithmetic control
goto >start;

>addxy;
    add @x @y @z;
    back;

>start;
    def @x 5;
    def @y 2;
    goto >>addxy;
    sput @x " + " @y " is " @z "\\n";
    mul @x @y @p;
    sub @p @y @d;
    sput "prod=" @p " diff=" @d "\\n";
"""

_LSM_CTRL_2 = """\
,lsm loop, conditional prefixes, and conversions
def @i 1;
def @sum 0;

>loop;
    add @sum @i @sum;
    add @i 1 @i;
    lt @i 6;
    &goto >loop;

tostr @sum @s;
eq @s "15";
&sput "sum=" @s "\\n";
!sput "bad\\n";
tonum "27" @n;
div @n 3 @q;
sput "q=" @q " line=" [line] "\\n";
"""

_LSM_CTRL_3 = """\
,lsm array, pow, gt, put, and exit
arrdef a 10 20 30;
arrget a 2 @v;
pow 2 4 @pw;
gt @v @pw;
&sput "gt:ok ";
!sput "gt:no ";
put 65;
put 10;
arrset a 2 99;
arrget a 2 @v2;
sput "v2=" @v2 "\\n";
exit 0;
sput "unreachable\\n";
"""


SPECS = {
    'lsm90060': (
        'lsm',
        'Lua-hosted imperative call/register language (, comments, semicolon-terminated calls, @registers, sput/put, arithmetic, eq/gt/lt with &/! prefixes, arrays, >label/goto >>/back, [line]/[file]) / CPython WASI',
        'https://github.com/LuaDist-testing/lsm',
        [
            (_LSM_CTRL_1, '5 + 2 is 7\nprod=10 diff=8\n'),
            (_LSM_CTRL_2, 'sum=15\nq=9 line=17\n'),
            (_LSM_CTRL_3, 'gt:ok A\nv2=99\n'),
        ],
        [
            'sput "missing_semicolon"\n',
            'goto >no_such_label;\n',
            'unknowncall 1 2;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90060a.py', k], tests, ref)
