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
        elif o < 32 or o >= 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_namul_fmt(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '`':
            out.append('\\`')
        elif c == '$':
            out.append('\\$')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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


def emit_namul(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '`' + _escape_namul_fmt(left) + D + _escape_namul_fmt(right) + '`;\n'
    return _make_source(raw, prog, 'namul87010')


def emit_langx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('langX wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'langx87010')


wrap = {
    'namul87010': emit_namul,
    'langx87010': emit_langx,
}


# --- Positive controls & negative checks ---

_NAMUL_CTRL_1 = """\
`Hello, World!\\n`;
i32 A = 19;
i32 B = 23;
i32 answer = A + B;
`sum=$answer next=$`, answer + 1;
`\\n`;
"""

_NAMUL_CTRL_2 = """\
// Chained comparisons and ternary format expressions
i32 y1 = 1900;
i32 y2 = 2000;
i32 y3 = 2024;
y1 % 4 == 0 != y1 % 100 || y1 % 400 == 0 ? `1` : `0`;
y2 % 4 == 0 != y2 % 100 || y2 % 400 == 0 ? `1` : `0`;
y3 % 4 == 0 != y3 % 100 || y3 % 400 == 0 ? `1` : `0`;
`\\n`;
"""

_NAMUL_CTRL_3 = """\
// Tuple patterns, while loop, hoisted recursive fn
i32 a = 48;
i32 b = 18;
(i32 c, i32 d) = (a, b);
while d != 0 {
    (c, d) = (d, c % d);
}
i32 g = gcd(a, b);
i32 lcm = a / g * b;
`loop=$c rec=$g lcm=$lcm\\n`;

fn gcd(i32 x, i32 y) i32 {
    y == 0 ? x : gcd(y, x % y)
}
"""

_NAMUL_CTRL_4 = """\
// Fixed arrays, rep counter loops, compound assignment
[i32; 6] A;
i32 i = 0;
rep idx, 6 {
    A[idx] = (idx * 2) % 4;
}
i32 count = 0;
rep k, 6 {
    count += A[k] == 2 ? 1 : 0;
}
i32 reps = 0;
rep 4 {
    reps += 3;
}
`count=$count reps=$reps\\n`;
"""

_LANGX_CTRL_1 = """\
// Variables, constants, negative numbers, arithmetic
let a = 10
let b = -5
final let c = a + b
let sq = c * c - 4
print("sum=" + c + " sq=" + sq + " mod=" + (29 % 6) + " div=" + (20 / 4))
"""

_LANGX_CTRL_2 = """\
// Objects, dot access, typeof, and Number conversion
let person = {
  name: "John",
  age: 30,
  city: "New York"
}
let n = Number("12") + 8
print(person.name + ":" + person.city + ":" + n)
print(typeof(person) + "," + typeof(person.age) + "," + typeof(print) + "," + typeof(true) + "," + typeof(null))
"""

_LANGX_CTRL_3 = """\
// Nested functions, closures, and lexical shadowing
final let a = 5
final let b = 7

fn add(a, b) {
  a + b
}

fn outerFunc(x) {
  fn innerFunc(y) {
    x + y
  }
  innerFunc
}

let closure = outerFunc(10)
print("add=" + add(b, a) + " closure=" + closure(5))
"""

_LANGX_CTRL_4 = """\
// Implicit return functions, arrays, and date.time native object
fn square(x) {
  x * x
}

fn applyTwice(f, v) {
  f(f(v))
}

let arr = [1, 2, 3]
let ts = date.time()
print("sq4=" + applyTwice(square, 2) + " arr=" + typeof(arr) + " fn=" + typeof(square) + " dt=" + typeof(ts))
"""


SPECS = {
    'namul87010': (
        'namul',
        'Namul competitive programming language (backtick format strings, typed/pattern decls, arrays, rep/while, hoisted recursive fn, chained comparisons, ? : ternary) / CPython WASI',
        'https://github.com/kiwiyou/namul',
        [
            (_NAMUL_CTRL_1, 'Hello, World!\nsum=42 next=43\n'),
            (_NAMUL_CTRL_2, '011\n'),
            (_NAMUL_CTRL_3, 'loop=6 rec=6 lcm=144\n'),
            (_NAMUL_CTRL_4, 'count=3 reps=12\n'),
        ],
        [
            '`missing=$unknown`;\n',
            'i32 x = 10 / 0;\n',
            '|i32 missing_input|\n`$missing_input`;\n',
            '`unterminated\n',
        ],
    ),
    'langx87010': (
        'langX',
        'langX lexically scoped language (let/final let, objects, fn implicit return, closures, shadowing, print/typeof/Number/date.time) / CPython WASI',
        'https://github.com/gurvirbaraich/langX',
        [
            (_LANGX_CTRL_1, 'sum=5 sq=21 mod=5 div=5\n'),
            (_LANGX_CTRL_2, 'John:New York:20\nobject,number,native-fn,boolean,null\n'),
            (_LANGX_CTRL_3, 'add=12 closure=15\n'),
            (_LANGX_CTRL_4, 'sq4=16 arr=array fn=function dt=number\n'),
        ],
        [
            'final let k = 10\nk = 20\nprint(k)\n',
            'print(undefined_ident)\n',
            'print(Number("not_a_num"))\n',
            'print("unterminated)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87010a.py', k], tests, ref)
