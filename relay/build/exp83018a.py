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


def _escape_namingless(s):
    out = []
    for c in s:
        if c == '_':
            out.append('U_')
        elif c == '/':
            out.append('Z_')
        elif c == '\\':
            out.append('N_')
        elif c == '\n':
            out.append('J_')
        elif c == '.':
            out.append('i_')
        elif c == ' ':
            out.append('L_')
        elif c == "'":
            out.append('I_')
        elif c == '"':
            out.append('Y_')
        else:
            out.append(c)
    return ''.join(out)


def _escape_solarforth(s):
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
            raise ValueError(f'Unsupported control byte {o:#x} in Solar Forth string literal')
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


def emit_namingless(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = _escape_namingless(left) + D + _escape_namingless(right)
    return _make_source(raw, prog, 'namingless83018')


def emit_solarforth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_solarforth(left) + D + _escape_solarforth(right) + '" print\n'
    return _make_source(raw, prog, 'solarforth83018')


wrap = {
    'namingless83018': emit_namingless,
    'solarforth83018': emit_solarforth,
}


# --- Positive controls & negative checks ---

_NAMINGLESS_CTRL_1 = (
    '12^_34^_+_'
    '1i_00^_3^_z_'
    '2^_3^_x_'
    '^_L_^_D_v_'
    'J_'
    '._ignored tail'
)

_NAMINGLESS_CTRL_2 = (
    'pre,the,post^_,^_E_H_p^_)_V_-^_D_v_'
    'J_'
)

_NAMINGLESS_CTRL_3 = (
    '1^_2^_3^_^_4^_5^_6^_^_^_2^_2^_#_'
    '10^_+_'
    'H_$_G_-^_D_'
    '^_L_^_D_v_'
    'J_'
)

_NAMINGLESS_CTRL_4 = (
    '123^_bad^_^_C_;^_D_'
    '1^_0^_W_T_'
    '1^_|_'
    '^_;^_D_v_'
    'J_'
)

_SOLARFORTH_CTRL_1 = """\
: greet "Hello from definition" print cr ;
greet

\\ one-shot timers using numbers and quotations
uv:timer 500 0 [ drop "first tick" print cr ] uv:timer-start
uv:timer 1000 0 [ drop "done" print cr bye ] uv:timer-start
uv:run
"""

_SOLARFORTH_CTRL_2 = """\
( stack dup/drop, base-0 numbers, and nested quotation capture inside word definition )
: emit-twice dup print print ;
: make-runner [ "nested " print dup print cr ] ;
"ab" emit-twice cr
123 0xFF 010 drop drop drop
make-runner uv:timer 10 0 [ drop "t0" print cr ] uv:timer-start
uv:timer 5 0 [ drop "early" print cr ] uv:timer-start
uv:run
drop
"""

_SOLARFORTH_CTRL_3 = """\
\\ repeating timer stopped explicitly via uv:timer-stop, plus uv:close and strings with escapes
uv:timer dup 10 10 [ "tick\\t1\\n" print uv:timer-stop ] uv:timer-start
uv:timer dup 25 0 [ "tick\\t2\\"ok\\"\\\\" print cr uv:close ] uv:timer-start
uv:run
drop drop
"""

_SOLARFORTH_CTRL_4 = """\
: header "===\\n" print ;
header
"line1" print cr
bye
"unreachable" print cr
"""


SPECS = {
    'namingless83018': (
        'the_namingless_programming_language',
        'The namingless programming language (tacit stack/tree ops ^_/v_/|_/#_/m_/H_/X_/G_/A_/$_, decimal string arith +_/-_/x_/z_, predicates/booleans/strings/filter, ._ exit) / CPython WASI',
        'https://github.com/akalenuk/the_namingless_programming_language',
        [
            (_NAMINGLESS_CTRL_1, '46 0.33 6\n'),
            (_NAMINGLESS_CTRL_2, 'pre-post\n'),
            (_NAMINGLESS_CTRL_3, '2 13-16\n'),
            (_NAMINGLESS_CTRL_4, '123;0;1;123;0\n'),
        ],
        [
            'q_',
            'abc^_1^_+_',
            '2^_T_',
            '1^_0^_z_',
            'secret^_b_',
        ],
    ),
    'solarforth83018': (
        'solar-forth',
        'Solar Forth stack/quotation/evented language (: name ... ;, [ ... ] quotations, 64-bit base-0 ints, escaped strings, dup/drop/print/cr/words/bye, virtualized uv:timer/uv:run) / CPython WASI',
        'https://github.com/RickCarlino/solar-forth',
        [
            (_SOLARFORTH_CTRL_1, 'Hello from definition\nfirst tick\ndone\n'),
            (_SOLARFORTH_CTRL_2, 'abab\nearly\nt0\n'),
            (_SOLARFORTH_CTRL_3, 'tick\t1\ntick\t2"ok"\\\n'),
            (_SOLARFORTH_CTRL_4, '===\nline1\n'),
        ],
        [
            '123 print',
            'unknown_word',
            '"unterminated',
            '[ "x" print',
            ': broken "hi" print',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83018a.py', k], tests, ref)
