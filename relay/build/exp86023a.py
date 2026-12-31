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


def emit_stack_sharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)

    def esc(s):
        return s.replace('\\', '\\\\').replace('"', '\\"')

    prog = (
        '0 . [p 1 >> 1 + ( > p )! -1 >> ) ] "'
        + esc(left)
        + D
        + esc(right)
        + '" p\n'
    )
    return _make_source(raw, prog, 'stacksharp86023')


wrap = {
    'stacksharp86023': emit_stack_sharp,
}


_STACKSHARP_CTRL_1 = """\
/* Arithmetic, bitwise, and stack manipulation */
0 .
10 5 + 3 * 9 - 6 / 48 + >
65 66 67 68 2 <> > > > -1 >>
77 2 >> -1 >> + 60 - >
12 10 & 48 + >
12 10 | 48 + >
12 10 ^ 48 + >
5 ~ 10 + 48 + >
10 >
"""

_STACKSHARP_CTRL_2 = """\
// Recursive factorial, decimal formatter, and if/else/endif
0 .
[print_digit 48 + > ]
[print_num
    1 >> 10 % 0 <>
    10 /
    1 >> @+ (
        print_num
    )!
        -1 >>
    )
    print_digit
]
[fact
    1 >> 1 - @+ (
        1 >> 1 - fact *
    )!
        -1 >> 1
    )
]
6 fact print_num 10 >
5 fact print_num 10 >
"""

_STACKSHARP_CTRL_3 = """\
// Variables (:v, *v, set/get), constant macros (:k;v), and fn vs macro binding
:base;48
:x :ptr
42 x set
x ptr set
**ptr 6 + 0 . >
x get 7 + 0 . >

[f 1 + ]
[g f ]
[;hm f ]
[f 2 + ]
10 g base + 0 . >
10 hm base + 0 . >
10 0 . >
"""

_STACKSHARP_CTRL_4 = """\
// Heap allocation (#+/#-), memory I/O, counted strings (#'...'), and { } + !?
4 #+ :buf buf set
72 *buf . >
105 *buf 1 + . >
33 *buf 2 + . >
*buf . < 0 . >
*buf 1 + . < 0 . >
*buf 2 + . < 0 . >
4 *buf #-
#'XY'
:cnt cnt set
{
    cnt get @ (
        0 . !?
    )!
        0 . >
        cnt get 1 - cnt set
    )
}
"""


SPECS = {
    'stacksharp86023': (
        'stack_sharp',
        'Forth-inspired stack-based language (data/var/heap stacks, RPN math/bitwise, >>/<>, ./</>/set/get, #+/#-, @/@+, {}/()/()!, :var/*var, [fn|alias], [;macro], strings) / QuickJS WASI',
        'https://github.com/HexoKnight/stack_sharp',
        [
            (_STACKSHARP_CTRL_1, '6ACB^8>65\n'),
            (_STACKSHARP_CTRL_2, '720\n120\n'),
            (_STACKSHARP_CTRL_3, '01;<\n'),
            (_STACKSHARP_CTRL_4, 'Hi!XY\n'),
        ],
        [
            "'unterminated string literal\n",
            '( 1 2 +\n',
            '1 #+\n',
            '1 0 /\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp86023a_{k}.js'], tests, ref)
