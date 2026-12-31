D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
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
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print(('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _encode_cfunge_seg(s):
    out = []
    run = []

    def flush():
        if run:
            out.append('o"' + ''.join(run) + '"')
            run.clear()

    for c in s:
        o = ord(c)
        if 32 <= o < 127 and o != 34:
            run.append(c)
        else:
            flush()
            if o == 10:
                out.append('t,')
            elif o <= 9:
                out.append(f'{o},')
            elif o < 100:
                q, r = divmod(o, 10)
                out.append(f'{q}t*{r}+,')
            else:
                q, r = divmod(o - 100, 10)
                out.append(f'tt*{q}t*+{r}+,')
    flush()
    return ''.join(out)


def emit_cfunge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = _encode_cfunge_seg(left) + 'o"' + D + '"' + _encode_cfunge_seg(right) + 'e'
    return _make_source(raw, prog, 'cfunge83035')


wrap = {
    'cfunge83035': emit_cfunge,
}


_CFUNGE_FIZZBUZZ = 'N@1[NiN@ N3%F@ N5%B@ F0=[o"Fizz"0] B0=[o"Buzz"0] F[B[N.0]0] t, Ntt*=!]e'
_CFUNGE_FIZZBUZZ_OUT = ''.join(
    (
        'FizzBuzz\n' if n % 15 == 0 else
        'Fizz\n' if n % 3 == 0 else
        'Buzz\n' if n % 5 == 0 else
        f'{n}\n'
    )
    for n in range(1, 101)
)

_CFUNGE_FACT = '1A@6N@N[AN*A@NdN@N]A.t,e'

_CFUNGE_2D_STACK = (
    '>32*6-v\n'
    'v     _"!KO",,,t,e\n'
    '>o"OK"t,e'
)

SPECS = {
    'cfunge83035': (
        'Cfunge',
        '2D Befunge-93-based esolang with A-Z/@ registers, [...] loops, and o"..." string output / CPython WASI',
        'https://github.com/Acerx-AMJ/Cfunge',
        [
            (_CFUNGE_FIZZBUZZ, _CFUNGE_FIZZBUZZ_OUT),
            (_CFUNGE_FACT, '720\n'),
            (_CFUNGE_2D_STACK, 'OK!\n'),
            (emit_cfunge('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'o"unterminated',
            '123]e',
            '0[123e',
            'o"no_halt"',
            '10/e',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83035a.py', k], tests, ref)
