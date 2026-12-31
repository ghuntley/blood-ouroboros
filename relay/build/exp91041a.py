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


def emit_zspie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zspie wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'zspie91041')


def emit_huckle(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('huckle wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'huckle91041')


wrap = {
    'zspie91041': emit_zspie,
    'huckle91041': emit_huckle,
}


_ZSPIE_CTRL_1 = """\
// Scope and conditional test
let a = 1;
{
    let a = 2;
    print a;
}
print a;
if (a == 1) {
    print "A is infact 1";
} else {
    print "A is not 1";
}
"""

_ZSPIE_CTRL_2 = """\
let undef;
print undef;
let sum = 0;
for (let i = 1; i <= 5; i = i + 1) {
    sum = sum + i * 2;
}
print sum;
let w = 10;
while (w > 4) {
    w = w - 3;
}
print w;
"""

_ZSPIE_CTRL_3 = """\
fn greet(name) {
    print "Hello " + name;
}
greet("Zspie");
let x = 2.5;
let y = x * 2 + 1.5;
print y;
let ok = (true and !false) or (1 != 1);
print ok;
"""

_ZSPIE_CTRL_4 = """\
let base = 10;
fn report(delta) {
    let val = base + (-delta);
    if (val >= 5 and val < 9) {
        print "mid";
    } else {
        print "edge";
    }
}
report(3);
report(8);
"""

_HUCKLE_CTRL_1 = """\
x = 10
y = 20
print(x * y)
a = 2 ^ 3
c = 10 % 3
print(a, c)
print(5 > 3 == 3)
print(not_initialized_yet)
x += 20
print(x -= 10)
del x
print(x)
"""

_HUCKLE_CTRL_2 = """\
val = -5
if val >= 4:
    print("high")
elif val < 0:
    print("neg")
else:
    print("zero_to_three")

n = 6
acc = 0
while n > 3:
    acc += n
    n--
print(acc, n)
"""

_HUCKLE_CTRL_3 = """\
say_hello = fn(name):
    print("Hello " + name)

say_hello("world")

root = infix fn(r, x):
    return x ^ (1 / r)

print(3 root 8)
sqrt = root(2)
print(sqrt(100))
"""

_HUCKLE_CTRL_4 = """\
m1 = [1, 2; 3, 4]
m2 = transpose(m1)
print(m2)
print(m1 + m2)
row = [5, 6, 7]
print(transpose(row))
"""


SPECS = {
    'zspie91041': (
        'zspie',
        'Zspie dynamic C-VM language (let, lexical {} blocks, int/float/string/bool/null, arithmetic/logic/comparison ops, if/else, while, for, fn, // comments, print) / CPython WASI',
        'https://github.com/prashantrahul141/zspie',
        [
            (_ZSPIE_CTRL_1, '2\n1\nA is infact 1\n'),
            (_ZSPIE_CTRL_2, 'null\n30\n4\n'),
            (_ZSPIE_CTRL_3, 'Hello Zspie\n6.5\ntrue\n'),
            (_ZSPIE_CTRL_4, 'mid\nedge\n'),
        ],
        [
            'print missing_var;\n',
            'let x = 1 + "bad";\n',
            'let x = 10 / 0;\n',
        ],
    ),
    'huckle91041': (
        'huckle',
        'huckle Python-like dynamic language (# comments, =/+=/-= expr assignments, --, del, ^/% operators, chained comparisons, if/elif/else, while, fn & infix fn currying, matrices & transpose, print) / CPython WASI',
        'https://github.com/Mwexim/huckle',
        [
            (_HUCKLE_CTRL_1, '200\n8 1\nTrue\nNone\n20\nNone\n'),
            (_HUCKLE_CTRL_2, 'neg\n15 3\n'),
            (_HUCKLE_CTRL_3, 'Hello world\n2\n10\n'),
            (_HUCKLE_CTRL_4, '[1, 3; 2, 4]\n[2, 5; 5, 8]\n[5; 6; 7]\n'),
        ],
        [
            'x = 1 / 0\n',
            'm = [1, 2; 3]\n',
            'x = 1 2\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91041a.py', k], tests, ref)
