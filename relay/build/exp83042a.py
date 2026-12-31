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


def emit_nylon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'nylon83042')


def emit_tisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tisp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tisp83042')


wrap = {
    'nylon83042': emit_nylon,
    'tisp83042': emit_tisp,
}


# --- Positive controls & negative checks ---

_NYLON_CTRL_1 = """\
#HELLO "Hello, "

#WORLD {
    "world!"
}

HELLO WORLD
'\\n
"""

_NYLON_CTRL_2 = """\
10 3 + 2 * d " " @d
"""

_NYLON_CTRL_3 = """\
4 ?! { 3 * } ! { 0 } ":" 5 5 = { "eq:" } ! { "ne:" } 2 9 > { "gt" } ! { "le" }
"""

_NYLON_CTRL_4 = """\
"nolyN" Rs ":" 25E8 ":" 1.5 2.5 + ":" 'A
"""

_TISP_CTRL_1 = """\
(let first 0)
(let second 1)
(let fib)
(let n 0)

(while (< n 5)
    (let fib (+ first second))
    (let second first)
    (let first fib)

    (let n (+ n 1))
    (print fib)
)
"""

_TISP_CTRL_2 = """\
(let x 300)
(print "Hello world" (+ 2 (- 1 x)))
"""

_TISP_CTRL_3 = """\
(let i 1)
(let fact 1)
(while (<= i 6)
    (let fact (* fact i))
    (let i (+ i 1))
)
(print fact (/ 47 5) (% 47 5) (> fact 500) (== 3 4))
"""

_TISP_CTRL_4 = """\
; Tisp string concatenation and unary minus
(let a (+ "ti" "sp"))
(let b (- 15))
(print a b (+ 10 20 30))
"""


SPECS = {
    'nylon83042': (
        'Nylon',
        'Nylon stack-based functional golfing language (longs/doubles/chars/strings/{...} functions/#MACRO/@ capture/? > < = ! conditionals/Rs/stack output) / CPython WASI',
        'https://github.com/aedans/Nylon',
        [
            (_NYLON_CTRL_1, 'Hello, world!\n'),
            (_NYLON_CTRL_2, '25 Function([Push(Long(1)), -])'),
            (_NYLON_CTRL_3, '12:5eq:2le'),
            (_NYLON_CTRL_4, 'Nylon:2500000000:4.0:A'),
        ],
        [
            '"unterminated string\n',
            '1 +\n',
            '10 0 /\n',
            '{ 1 2 +\n',
        ],
    ),
    'tisp83042': (
        'tisp',
        'Tisp (Toy Lisp) S-expression language (let declarations/rebindings, while loops, nested prefix arithmetic/comparison ops, strings, print) / CPython WASI',
        'https://github.com/faraazahmad/tisp',
        [
            (_TISP_CTRL_1, '1\n1\n2\n3\n5\n'),
            (_TISP_CTRL_2, 'Hello world -297\n'),
            (_TISP_CTRL_3, '720 9 2 1 0\n'),
            (_TISP_CTRL_4, 'tisp -15 60\n'),
        ],
        [
            '(print missing_var)\n',
            '(let x 10\n',
            '(print (/ 10 0))\n',
            '(print (/ 10))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83042a.py', k], tests, ref)
