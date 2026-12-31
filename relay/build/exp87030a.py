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


def _escape_xell_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit_xell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xell wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_xell_double(left) + D + _escape_xell_double(right) + '")\n'
    return _make_source(raw, prog, 'xell87030')


wrap = {
    'xell87030': emit_xell,
}


_XELL_CTRL_1 = """\
# Variables, types, arithmetic, string interpolation, and inline statements
-->
  Multi-line comment in Xell
<--
name = "Xell"
x = 1 . y = x + 6
val = (10 / 2) * 5 + 30
print("{name}:{typeof(7)}:{typeof(7.0)}:{1 == 1.0}:{val}:{x + y}")
"""

_XELL_CTRL_2 = """\
# Lists, maps, -> access, unquoted map keys, for/while loops, ++/--
k = "dyn"
config = {
    "host": "localhost",
    "ports": [3000, 8080],
    k: 99
}
total = 0
for p in config->ports :
    total = total + p
;
c = 0
acc = 0
while c < 4 :
    acc = acc + ++c
;
post = acc--
print("{config->host}:{config[k]}:{total}:{acc}:{post}:{'ok' in 'book'}")
"""

_XELL_CTRL_3 = """\
# Functions, give, recursion, lexical closures, and if/elif/else
base = 100
fn make_adder(delta) :
    fn add_fn(v) :
        give base + delta + v
    ;
    give add_fn
;
fn fib(n) :
    if n == 0 :
        give 0
    elif n == 1 :
        give 1
    else :
        give fib(n - 1) + fib(n - 2)
    ;
;
f = make_adder(7)
r = fib(7)
if r is 13 and not (r is not 13) :
    print("fib7={r} closure={f(5)}")
;
"""

_XELL_CTRL_4 = """\
# Classes, inheritance, belong, and type/length utilities
class Animal : ;
class Dog inherits Animal : ;
d = Dog()
items = [1, "two", true, none]
s = num("42") + len(items)
print("{d belong Animal}:{d belong Dog}:{not (items belong Dog)}:{s}:{str(false)}")
"""


SPECS = {
    'xell87030': (
        'Xell-language',
        'Xell scripting language (variables, int/float/bool/string/list/map/none, {expr} string interpolation, :...; blocks, if/elif/else, for/while, fn/give closures, class/inherits/belong, -> map access, ++/--, print/typeof/str/num/len) / CPython WASI',
        'https://github.com/Creamy-pie-96/Xell-language',
        [
            (_XELL_CTRL_1, 'Xell:int:float:true:55:8\n'),
            (_XELL_CTRL_2, 'localhost:99:11080:9:10:true\n'),
            (_XELL_CTRL_3, 'fib7=13 closure=112\n'),
            (_XELL_CTRL_4, 'true:true:true:46:false\n'),
        ],
        [
            'x = 1 y = 2\n',
            'x = 1.\n',
            'print(missing_var)\n',
            'print(10 / 0)\n',
            'fn f(a) : give a ; . f(1, 2)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87030a.py', k], tests, ref)
