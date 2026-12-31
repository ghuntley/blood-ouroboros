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


def emit_zcythe(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '@cout << "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'zcythe87031')


def emit_katulang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('katu-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'katulang87031')


wrap = {
    'zcythe87031': emit_zcythe,
    'katulang87031': emit_katulang,
}


# --- Positive controls & negative checks ---

_ZCYTHE_CTRL_1 = """\
# Variables, dat singleton, functions, control flow, and @cout/@pl
dat AppState { host: str, port: i32 }
AppState.host = "localhost"
AppState.port = 8080

fn add(a: i32, b: i32) -> i32 {
    ret a + b
}

x := add(20, 22)
MAX: i32 : 42
if x == MAX {
    @cout << AppState.host << ":" << AppState.port << " ok" << @endl
} elif x < MAX {
    @pl("low")
} else {
    @pl("high")
}
"""

_ZCYTHE_CTRL_2 = """\
# Structs with methods, anonymous struct return, lambdas, and defer
struct Counter {
    n: i32,

    pub fn inc(self: @self) { self.n += 1 }
    pub fn get(self: @self) -> i32 { ret self.n }
}

struct Point { x: i32, y: i32 }
fn origin() -> Point { ret .{ .x = 3, .y = 4 } }

fn run_demo() {
    defer @pl("deferred")
    c := Counter{ .n = 10 }
    c.inc()
    c.inc()
    double := (k: i32 => i32) { ret k * 2 }
    p := origin()
    @pf("c={} dbl={} pt=({},{})\\n", c.get(), double(7), p.x, p.y)
}

run_demo()
"""

_ZCYTHE_CTRL_3 = """\
# Tagged unions, enums, type switch, and loops
enum Dir { NORTH, SOUTH, EAST, WEST }
unn Shape => enum {
    circle: f64,
    rectangle: f64,
}

fn describe(x: any) {
    T :: @type(x)
    switch T {
        i32 => { @pl("type=int") },
        str => { @pl("type=str") },
        _   => { @pl("type=other") },
    }
}

d : Dir = .NORTH
switch d {
    .NORTH => { @pl("north") },
    _      => { @pl("other") },
}

s : Shape = Shape.circle{5.0}
switch s {
    .circle    => |r| { @pf("r={}\\n", r) },
    .rectangle => |w| { @pf("w={}\\n", w) },
}

describe(99)
sum := 0
for _ => 0..5 { sum += 2 }
@pl(sum)
"""

_ZCYTHE_CTRL_4 = """\
# String builtins, @list, catch fallback, and @math
s := "hello"
full := @str::cat(s, " world")
@pl(@str::up(full))

items := @list(i32)
items.add(10)
items.add(20)
items.add(30)
total := 0
for e => items { total += e }
parsed := @i32("not_a_num") catch 7
@pf("total={} parsed={} sqrt={}\\n", total, parsed, @i32(@math::sqrt(49.0)))
"""

_KATU_CTRL_1 = """\
// Variables, functions, closures, and control flow
fn saudacao(nome) {
    return "ola, " + nome + "!"
}

var dobrar = fn(x) { return x * 2 }
var x = dobrar(7)
if x > 10 {
    print(saudacao("katu") + " x=" + str(x))
} else {
    print("pequeno")
}
"""

_KATU_CTRL_2 = """\
// Structs (type), for-in, and while loops
type Pessoa {
    nome
    idade
}

var p = Pessoa { nome: "Gaalv", idade: 30 }
var sum = 0
for i in [1, 2, 3, 4] {
    sum = sum + i
}
var k = 0
while k < 3 {
    k = k + 1
}
print(p.nome + ":" + str(p.idade) + " sum=" + str(sum) + " k=" + str(k))
"""

_KATU_CTRL_3 = """\
// Errors as values (is_error) and std/convert
import "std/convert"

fn dividir(a, b) {
    return a / b
}

var r1 = dividir(20, 4)
var r2 = dividir(10, 0)
if is_error(r2) {
    print("r1=" + str(r1) + " err=" + str(r2))
}
var n = convert.toInt("123")
var bad_n = convert.toInt("xyz")
print("n=" + str(n) + " bad=" + str(is_error(bad_n)))
"""

_KATU_CTRL_4 = """\
// Standard library modules: std/strings, std/math, std/json
import "std/strings"
import "std/math"
import "std/json"

var s = strings.trim("  katu lang  ")
var up = strings.upper(strings.replace(s, " ", "-"))
var root = math.sqrt(64)
var enc = json.encode([1, 2, 3])
print(up + " root=" + str(math.floor(root)) + " json=" + enc)
"""


SPECS = {
    'zcythe87031': (
        'Zcythe',
        'Zcythe Zig-transpiled systems language (:= / ::, fn/ret/lambdas, dat/struct/enum/unn, if/elif/else/for/while/switch/defer, @pl/@pf/@cout<<@endl/@str::*/@math::*) / CPython WASI',
        'https://github.com/cjRem44x/Zcythe',
        [
            (_ZCYTHE_CTRL_1, 'localhost:8080 ok\n'),
            (_ZCYTHE_CTRL_2, 'c=12 dbl=14 pt=(3,4)\ndeferred\n'),
            (_ZCYTHE_CTRL_3, 'north\nr=5\ntype=int\n10\n'),
            (_ZCYTHE_CTRL_4, 'HELLO WORLD\ntotal=60 parsed=7 sqrt=7\n'),
        ],
        [
            'PI :: 3.14\nPI = 2.71\n',
            '@pl(missing_ident)\n',
            'ret 123\n',
        ],
    ),
    'katulang87031': (
        'katu-lang',
        'Katu Go-hosted scripting language (var/fn/closures/type structs, if-else/for-in/while/return, is_error, print/str, std/math/strings/convert/json) / CPython WASI',
        'https://github.com/gaalv/katu-lang',
        [
            (_KATU_CTRL_1, 'ola, katu! x=14\n'),
            (_KATU_CTRL_2, 'Gaalv:30 sum=10 k=3\n'),
            (_KATU_CTRL_3, 'r1=5 err=division by zero\nn=123 bad=true\n'),
            (_KATU_CTRL_4, 'KATU-LANG root=8 json=[1, 2, 3]\n'),
        ],
        [
            'print(missing_var)\n',
            'type P { a }\nvar p = P { b: 1 }\n',
            'var s = "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87031a.py', k], tests, ref)
