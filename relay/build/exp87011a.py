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


def _escape_eelios_dq(s):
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


def emit_eelios(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Eelios wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_eelios_dq(left) + D + _escape_eelios_dq(right) + '"\n'
    return _make_source(raw, prog, 'eelios87011')


wrap = {
    'eelios87011': emit_eelios,
}


# --- Positive controls & negative checks ---

_EEL_CTRL_1 = """\
# Pure recursion (self), higher-order functions, arrays, and while loop
[
    fact <- | n: Number | -> Number [
        if n <= 1 then eval 1,
        eval n * self(n - 1)
    ],
    apply <- | x: Number, fn: | Number | -> Number | -> Number [
        eval fn(x)
    ],
    addScale <- | x: Number | -> Number eval x * 2. + .5,
    src <- [1, 2, 3, 4],
    dst <- [],
    idx <- 0,
    while idx < len src do [
        dst[idx] <- apply(src[idx], addScale),
        idx <- idx + 1
    ],
    print "fact=" . fact(5),
    print dst
]
"""

_EEL_CTRL_2 = """\
# Closures capturing mutable outer state, instruction arrays, and callbacks
[
    count <- 10,
    bump <- (step: Number) => Instruction [
        count <- count + step,
        eval []
    ],
    bump(5),
    print count,
    instrs <- [ print "first", print "second", print "third" ],
    instrs[1],
    instrs[0],
    multiply <- | a: Number, b: Number, cb: Instruction | -> Instruction [
        product <- a * b,
        cb,
        eval []
    ],
    multiply(6, 7, print "a=" . a . " b=" . b . " p=" . product)
]
"""

_EEL_CTRL_3 = """\
# exec/eval ternary emulation, string indexing, conversions, and boolean logic
[
    block <- [
        x <- 2,
        eval x ^ 3 + 4,
        print "unreachable"
    ],
    val <- exec block,
    chosen <- exec if (val = 12) & (isNumber "42") & (false = false) then eval toNumber "42" else eval 0,
    flag <- (isBoolean "true") & (toBoolean "true") & (10 % 3 != 0),
    word <- "Eelios",
    i <- 0,
    rev <- "",
    while i < len word do [
        rev <- word[i] + rev,
        i <- i + 1
    ],
    print "val=" + toString val + " chosen=" + toString chosen,
    print flag,
    print rev
]
"""


SPECS = {
    'eelios87011': (
        'Eelios',
        'Eelios dynamically-executed language with first-class Instruction arrays, pure functions (|...|->T, self), lexical closures ((...)=>T), eval/exec, if-then-else, while-do, and # comments / CPython WASI',
        'https://github.com/VimHax/Eelios',
        [
            (_EEL_CTRL_1, 'fact=120\n[2.5, 4.5, 6.5, 8.5]\n'),
            (_EEL_CTRL_2, '15\nsecond\nfirst\na=6 b=7 p=42\n'),
            (_EEL_CTRL_3, 'val=12 chosen=42\ntrue\nsoileE\n'),
            (
                emit_eelios('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print 1 + "two"\n',
            'print missing_var\n',
            '[ a <- [ x <- 2 ], print exec a ]\n',
            '[ g <- 10, f <- | x: Number | -> Number [ eval x + g ], print f(1) ]\n',
            '[ print "unterminated ]\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87011a.py', k], tests, ref)
