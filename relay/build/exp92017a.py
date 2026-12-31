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


def _escape_noveris(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == "'":
            out.append("\\'")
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


def emit_noveris(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Noveris wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_noveris(left) + D + _escape_noveris(right) + '"\n'
    return _make_source(raw, prog, 'noveris92017')


wrap = {
    'noveris92017': emit_noveris,
}


_NOVERIS_CTRL_1 = """\
set x 10
set y 20
set name "Noveris"

hello(
    print "Hello"
    res true
)

math1(
    if x = 10:
        do x y + 20
        if x = 90:
            print x
            out
        out
    res true
)

if name = "Noveris":
    run math1()
    set x 10

    if hello() = true:
        print "hello is true"
    else:
        print "hello is false"

    stop

print "unreachable"
"""

_NOVERIS_CTRL_2 = """\
fib(n
    if n <= 1:
        res n
    res fib(n - 1) + fib(n - 2)
)

set acc 0
set i 1
while i <= 4:
    do acc acc + i * i
    do i i + 1
print "sum=" + acc

for k 1 4:
    print "fib(" + k + ")=" + fib(k)
"""

_NOVERIS_CTRL_3 = """\
set a 3
set b 5
set c 5
set d 9
if a < b <= c < d:
    print "chain_ok"
else:
    print "chain_fail"

if (false && (1 / 0 = 0)) || (true || (1 / 0 = 0)):
    print "short_ok"

classify(v
    if v < 0:
        res "neg"
    else if v = 0:
        res "zero"
    else:
        res "pos"
)

print classify(-4)
print classify(0)
print classify(7)
"""

_NOVERIS_CTRL_4 = """\
// Escapes and float arithmetic
set half 2.5
set total half * 3 + 1.5
print total
print "A\\tB\\nC\\\\D\\"E\\'F"
set lim 3
for n 1 lim:
    do lim lim - 0
    print "item:" + (n * 10)
"""


SPECS = {
    'noveris92017': (
        'Noveris',
        'Noveris dynamically-typed imperative language (set/do, functions with res/out/stop, if/else, while/for, chained comparisons, short-circuit logic, print escapes) / CPython WASI',
        'https://github.com/noverisp3/Noveris',
        [
            (_NOVERIS_CTRL_1, 'Hello\nhello is true\n'),
            (_NOVERIS_CTRL_2, 'sum=30\nfib(1)=1\nfib(2)=1\nfib(3)=2\nfib(4)=3\n'),
            (_NOVERIS_CTRL_3, 'chain_ok\nshort_ok\nneg\nzero\npos\n'),
            (_NOVERIS_CTRL_4, '9\nA\tB\nC\\D"E\'F\nitem:10\nitem:20\nitem:30\n'),
        ],
        [
            'print 10 / 0\n',
            'print missing_var\n',
            'print "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92017a.py', k], tests, ref)
