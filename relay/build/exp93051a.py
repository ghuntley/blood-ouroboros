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


def _encode_bitsm_emit(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('"' + ''.join(buf) + '" @print')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != '"':
            buf.append(ch)
        else:
            flush()
            parts.append(f'{o} putchar')
    flush()
    return parts


def emit_bitsm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    stmts.extend(_encode_bitsm_emit(left))
    stmts.append('"' + D + '" @print')
    stmts.extend(_encode_bitsm_emit(right))
    prog = (
        '@main\n'
        'print: putchar dup ^print pop ret\n'
        'main:\n'
        + ' '.join(stmts)
        + '\n'
    )
    return _make_source(raw, prog, 'bitsm93051')


wrap = {
    'bitsm93051': emit_bitsm,
}


_BITSM_CTRL_1 = """\
# Control 1: Strings, subroutines, unconditional/conditional jumps, char literals
@main

print:
    putchar
    dup
    ^print
    pop
    ret

main:
    "Hello, Sammy!" @print
    10 putchar
    &after_dead
    "DEAD" @print
after_dead:
    'O putchar
    'K putchar
    10 putchar
"""

_BITSM_CTRL_2 = """\
# Control 2: Arithmetic (+, -, *, /, %), ddup, swap, and recursive integer printing
@main

print_uint:
    dup 9 > ?print_uint_rec
    '0 + putchar
    ret

print_uint_rec:
    dup 10 / @print_uint
    10 %
    ret

print_int:
    dup 0 < ?print_neg
    @print_uint
    ret

print_neg:
    '- putchar
    0 swap -
    ret

main:
    20 5 - 3 * @print_int '| putchar
    100 7 / @print_int '| putchar
    100 7 % @print_int '| putchar
    3 4 ddup + + + @print_int '| putchar
    10 3 swap - @print_int 10 putchar
"""

_BITSM_CTRL_3 = """\
# Control 3: Iterative Fibonacci loop using <, >, !, ^, ? conditional call
@main

print_uint:
    dup 9 > ?print_uint_rec
    '0 + putchar
    ret

print_uint_rec:
    dup 10 / @print_uint
    10 %
    ret

print_str:
    putchar
    dup
    ^print_str
    pop
    ret

emit_no:
    "BAD" @print_str
    ret

emit_yes:
    ":OK" @print_str
    ret

main:
    0 1
fib_loop:
    swap
    dup @print_uint
    ddup +
    swap pop
    swap
    dup 21 < ! ^fib_done
    swap
    ', putchar
    &fib_loop
fib_done:
    pop pop
    0 ?emit_no
    1 ?emit_yes
    10 putchar
"""

_BITSM_CTRL_4 = """\
# Control 4: Leading-zero int literal, nested calls, char arithmetic, <, >, !
@main

print:
    putchar dup ^print pop ret

print_digit:
    '0 + putchar
    ret

inner:
    "END" @print
    ret

outer:
    @inner
    ret

main:
    'A 5 + putchar ': putchar
    00042 dup 10 / @print_digit 10 % @print_digit ': putchar
    2 4 < @print_digit ': putchar
    2 4 > @print_digit ': putchar
    1 ! @print_digit ': putchar
    0 ! @print_digit ': putchar
    5 ! @print_digit ': putchar
    @outer
    10 putchar
"""


SPECS = {
    'bitsm93051': (
        'bitsm',
        'Bitsm Sammy Stack Machine and Juniper stack language (# comments, int and \'c char literals, reversed null-terminated "..." string literals, label:, @/? calls, &/^ jumps, ret, dup/ddup/swap/pop, +-*/%<>!, putchar stdout) / CPython WASI',
        'https://github.com/MinecraftPublisher/bitsm',
        [
            (_BITSM_CTRL_1, 'Hello, Sammy!\nOK\n'),
            (_BITSM_CTRL_2, '45|14|2|14|-7\n'),
            (_BITSM_CTRL_3, '0,1,1,2,3,5,8,13:OK\n'),
            (_BITSM_CTRL_4, 'F:42:1:0:0:1:0:END\n'),
        ],
        [
            '@missing\n',
            '10 0 / pop\n',
            'main:\n    dup\n',
            '"unclosed string\n',
            'main:\n    unknown_op\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'bitsm93051': ['/tools/exp93051a.py', '/tools/lang_bitsm.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93051a.py', k], tests, ref)
