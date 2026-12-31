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


def emit_zyq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zyq wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '>"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'zyq85022')


def emit_awiselang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('awiselang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'awiselang85022')


def emit_tessel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tessel wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'tessel85022')


def emit_ayrton(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ayrton wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'ayrton85022')


wrap = {
    'zyq85022': emit_zyq,
    'awiselang85022': emit_awiselang,
    'tessel85022': emit_tessel,
    'ayrton85022': emit_ayrton,
}


# --- Positive controls ---

_ZYQ_CTRL_1 = """\
# Vector arithmetic, ranges, pipes, filter, and prefix reduction
>+/(1..100)^2
>1..10|?(_%2==0)|(_^2)
>1..5|(_*_)
"""

_ZYQ_CTRL_2 = """\
# Dicts, get with default, JSON roundtrip, and string helpers
d={"a":1}; >get(d,"z",10)
payload=from_json("{\\"items\\":[{\\"name\\":\\"a\\",\\"price\\":5},{\\"name\\":\\"b\\",\\"price\\":20}]}")
>to_json(payload["items"]|?(_["price"]>10)|(_["name"]))
>find("hello","l")
>repeat("ab",3)
"""

_ZYQ_CTRL_3 = """\
# Functions, recursion, group_by, and fold
f(x)=x^2+1; >1..5|f
fact(n)=if(n<=1, 1, n*fact(n-1))
>fact(6)
>group_by(["ant","bee","ape"],(_[0]))
>fold(1..5, 0, (_1 + _2))
"""

_ZYQ_CTRL_4 = """\
# Lazy fallback operator (??) and product reduction (*/)
>count(lines("missing.log")) ?? 0
>*/(1..6)
"""

_AWISE_CTRL_1 = """\
# Explicit types, constants, mutable vars, and functions
int base = 10
const SCALE = 3
mut int counter = 0
counter = counter + 1

fn add(a: int, b: int) -> int:
    return a + b

fn square(x: int) -> int: x * x

auto double = (x: int) => x * 2
fn apply_twice(x: int, f: auto) -> int:
    return f(f(x))

print(add(base, SCALE) + counter)
print(square(5))
print(apply_twice(3, double))
"""

_AWISE_CTRL_2 = """\
# Structs, impl methods, and loops
struct Point:
    x: int
    y: int

impl Point:
    fn new(x: int, y: int) -> Point:
        return Point(x, y)

    fn manhattan(self, other: Point) -> int:
        mut int dx = self.x - other.x
        mut int dy = self.y - other.y
        if dx < 0:
            dx = -dx
        if dy < 0:
            dy = -dy
        return dx + dy

Point p1 = Point.new(1, 2)
Point p2 = Point.new(4, 6)
print(p1.manhattan(p2))

mut int acc = 0
for n in [2, 4, 6, 8]:
    acc = acc + n
print(acc)
"""

_AWISE_CTRL_3 = """\
# Control flow: if-elif-else, while, enum + match
enum Status:
    Success
    Error

fn classify(score: int) -> str:
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    else:
        return "C"

Status st = Status::Success
str msg = match st:
    Status::Success -> "OK"
    Status::Error -> "Failed"
    _ -> "Unknown"

mut int i = 0
mut int prod = 1
while i < 4:
    i = i + 1
    prod = prod * i

print(classify(85))
print(msg)
print(prod)
"""

_AWISE_CTRL_4 = """\
# Higher-order lambda composition and string concatenation
auto inc = (x: int) => x + 1
auto mul3 = (x: int) => x * 3
fn compose(f: auto, g: auto) -> auto:
    return (x: int) => f(g(x))

auto h = compose(inc, mul3)
print("val=" + str(h(7)))
"""

_TESSEL_CTRL_1 = """\
// Expression-based if-else and string concatenation
const a = 2 * 2;
const b = a + 3;
const c = if (a < b) { a + 3; } else { b; };
var s = "foo";
const t = "bar";
s = s + t;
s + ":" + if (c == 7) { "7"; } else { "other"; };
"""

_TESSEL_CTRL_2 = """\
// While loop with break, continue, and per-iteration const
var a = "";
var i = 0;
while (i < 5) {
    if (i == 2) {
        a = a + "two ";
        i = i + 1;
        continue;
    };
    const b = "local ";
    a = a + b;
    i = i + 1;
}
a;
"""

_TESSEL_CTRL_3 = """\
// First-class functions, closures, and recursion
const call_fn = fn(x, y) {
    x(y);
};
const dbl = fn(x) { return 2 * x; };
const fact = fn(n) {
    if (n <= 1) { return 1; } else { return n * fact(n - 1); }
};
call_fn(dbl, 4) + fact(5);
"""

_TESSEL_CTRL_4 = """\
// Arrays, append(), and hashmaps
var xs = [10, 20];
append(xs, 30);
const m = {"k": xs[2], 1: true};
if (m[1]) { m["k"] + len(xs); } else { 0; };
"""

_AYRTON_CTRL_1 = """\
# Command execution, _out=Capture, _out=None, and nested piping
echo('Hello, World!')
hw = echo('captured', _out=Capture)
print(hw.strip())
if grep(cat('/etc/passwd'), 'root', _out=None):
    print('found-root')
"""

_AYRTON_CTRL_2 = """\
# Piping with |, redirection < / >, and bash brace expansion
if cat('/etc/passwd') | grep('mdione', _out=None):
    print('pipe-ok')
grep('mdione') < '/etc/passwd' > '/tmp/out.txt'
out = cat('/tmp/out.txt', _out=Capture)
print('lines=' + str(len(out.splitlines())))
print(','.join(bash('Elevation/{a,b}.txt')))
"""

_AYRTON_CTRL_3 = """\
# cd context manager, pwd(), export(), and -f unary operator
with cd('bin'):
    print(pwd())
print(pwd())
export(GREETING='hi')
print(GREETING)
print(-f('/etc/passwd'))
"""

_AYRTON_CTRL_4 = """\
# remote() block and Python control flow
a = 42
with remote('localhost'):
    print(a)
    a = 27
print(a)
"""


SPECS = {
    'zyq85022': (
        'Zyq',
        'ZYQ vector and lazy-stream language (../+/*/|/|?/_/??/lists/dicts/JSON/closures) / CPython WASI',
        'https://github.com/Ruraam/Zyq',
        [
            (_ZYQ_CTRL_1, '338350\n[4, 16, 36, 64, 100]\n[1, 4, 9, 16, 25]\n'),
            (_ZYQ_CTRL_2, '10\n["b"]\n2\nababab\n'),
            (_ZYQ_CTRL_3, '[2, 5, 10, 17, 26]\n720\n{"a": ["ant", "ape"], "b": ["bee"]}\n15\n'),
            (_ZYQ_CTRL_4, '0\n720\n'),
        ],
        [
            '>missing_var\n',
            '>1/0\n',
            '>"unterminated\n',
        ],
    ),
    'awiselang85022': (
        'awiselang',
        'Awiselang statically-typed indentation-scoped language (fn/lambdas/struct/impl/match/if-elif-else/while/for) / CPython WASI',
        'https://github.com/aWiseKing/awiselang',
        [
            (_AWISE_CTRL_1, '14\n25\n12\n'),
            (_AWISE_CTRL_2, '7\n20\n'),
            (_AWISE_CTRL_3, 'B\nOK\n24\n'),
            (_AWISE_CTRL_4, 'val=22\n'),
        ],
        [
            'const X = 10\nX = 20\n',
            'int x = "not_an_int"\n',
            'print(undefined_ident)\n',
        ],
    ),
    'tessel85022': (
        'tessel',
        'Tessel expression-oriented bytecode-VM language (var/const/if-else/while/fn closures/arrays/hashmaps) / CPython WASI',
        'https://github.com/aditya-rajagopal/tessel',
        [
            (_TESSEL_CTRL_1, 'foobar:7\n'),
            (_TESSEL_CTRL_2, 'local local two local local \n'),
            (_TESSEL_CTRL_3, '128\n'),
            (_TESSEL_CTRL_4, '33\n'),
        ],
        [
            'const c = 1; c = 2;\n',
            'var x = 1; var x = 2;\n',
            'undeclared + 1;\n',
        ],
    ),
    'ayrton85022': (
        'ayrton',
        'ayrton Python3-based shell scripting language (commands/_out/pipes/redir/cd/export/bash/-f/remote) / CPython WASI',
        'https://github.com/StyXman/ayrton',
        [
            (_AYRTON_CTRL_1, 'Hello, World!\ncaptured\nfound-root\n'),
            (_AYRTON_CTRL_2, 'pipe-ok\nlines=1\nElevation/a.txt,Elevation/b.txt\n'),
            (_AYRTON_CTRL_3, '/home/ayrton/bin\n/home/ayrton\nhi\nTrue\n'),
            (_AYRTON_CTRL_4, '42\n27\n'),
        ],
        [
            'print(undefined_var)\n',
            'nonexistent_cmd_xyz()\n',
            'if True print("syntax_error")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85022a.py', k], tests, ref)
