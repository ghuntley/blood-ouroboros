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


def _escape_drim(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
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


def emit_drim(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('drim-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'wake("' + _escape_drim(left) + D + _escape_drim(right) + '")\n'
    return _make_source(raw, prog, 'drim88037')


wrap = {
    'drim88037': emit_drim,
}


# --- Positive controls & negative checks ---

_DRIM_CTRL_1 = """\
// Variables, multi-assignment, string interpolation, arithmetic & bitwise ops
name = "Drimmer"
x = 10, y = 20
p = 2 ^ 5 + (x & 6) | 1
s = (1 << 4) >> 1
wake("Hello, {name}! x={x} y={y} p={p} s={s}")
"""

_DRIM_CTRL_2 = """\
// Functions, recursion, and if / else if / else control flow
func factorial(n) {
    if n <= 1 {
        return 1
    } else if n == 2 {
        return 2
    } else {
        return n * factorial(n - 1)
    }
}

wake("Factorial of 5: " + factorial(5))
"""

_DRIM_CTRL_3 = """\
// Loops (drimming, drimagain, stopdrim) and dynamic arrays
arr = [10, 20, 30, 40]
arr[1] = 25
i = 0
sum = 0
drimming i < 4 {
    if i == 2 {
        i = i + 1
        drimagain
    }
    if i == 3 {
        sum = sum + arr[i]
        stopdrim
    }
    sum = sum + arr[i]
    i = i + 1
}
wake("sum={sum} elem2=" + arr[2])
"""

_DRIM_CTRL_4 = """\
// Stack, Queue, type(), physics & unit conversion builtins
s = stack_create()
stack_push(s, 1)
stack_push(s, 2)
q = queue_create()
queue_enqueue(q, "first")
queue_enqueue(q, "second")
f = force(10, 9.8)
tempF = convert(25, "c_f")
wake(type(10) + " " + type("hi") + " " + type(3.14))
wake("pop=" + stack_pop(s) + " ssize=" + stack_size(s) + " dq=" + queue_dequeue(q) + " qsize=" + queue_size(q))
wake("F={f} tempF={tempF}")
"""


SPECS = {
    'drim88037': (
        'drim-lang',
        'Drim Lang C++-style dynamic imperative/functional language (// comments, multi-assignment, {var} string interpolation, + concat, arithmetic/^/bitwise/logical ops, if/else if/else, drimming/stopdrim/drimagain, func/return recursion, arrays, stack/queue, type/force/convert builtins, wake/drim I/O) / CPython WASI',
        'https://github.com/hasanakhiar/drim-lang',
        [
            (_DRIM_CTRL_1, 'Hello, Drimmer! x=10 y=20 p=35 s=8\n'),
            (_DRIM_CTRL_2, 'Factorial of 5: 120\n'),
            (_DRIM_CTRL_3, 'sum=75 elem2=30\n'),
            (
                _DRIM_CTRL_4,
                "<type 'int'> <type 'string'> <type 'float'>\n"
                'pop=2 ssize=1 dq=first qsize=1\n'
                'F=98 tempF=77\n',
            ),
        ],
        [
            'wake("unterminated\n',
            'if 1 == 1 {\n  wake("missing brace")\n',
            'stopdrim\n',
            'wake(undefined_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88037a.py', k], tests, ref)
