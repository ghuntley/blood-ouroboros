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


def _escape_gojo_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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


def emit_gojo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_gojo_str(left) + D + _escape_gojo_str(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'gojo88041')


wrap = {
    'gojo88041': emit_gojo,
}


# --- Positive controls & negative checks ---

_GOJO_CTRL_1 = """\
// Struct defaults, ?T optionals, T ! E with try/catch, closures, method chains, and interpolation
use std/os

struct Config {
    name: String
    port: int = 8080
    proxy: ?String
}

fn load(path: str) -> Config ! os.Error {
    let text = try os.readText(path)
    Config{name: text.trim().toString()}
}

fn main() {
    let cfg = load("app.toml") catch e {
        eprintln("using defaults:", e)
        .{name: "app"}
    }
    let backups = [8081, 80, 9000]
        .filter(p => p > 1024)
        .map(p => ":${p}")
    println("${cfg.name} on :${cfg.port}, backups ${backups.join(", ")}, proxy: ${cfg.proxy ?? "none"}")
}
"""

_GOJO_CTRL_2 = """\
// Methods, extend, inout parameters with &, copy structs, and tuple destructuring
struct Counter {
    n: int = 0

    fn new(start: int) -> Counter {
        return Counter{n: start}
    }

    fn value(self) -> int {
        return self.n
    }

    fn bump(inout self) {
        self.n += 1
    }
}

extend Counter {
    fn reset(inout self) { self.n = 0 }
}

copy struct Point {
    x: int
    y: int
}

fn add_ten(inout x: int) {
    x += 10
}

fn divmod(a: int, b: int) -> (int, int) {
    (a / b, a % b)
}

fn main() {
    var c = Counter.new(10)
    c.bump()
    c.bump()
    let v1 = c.value()
    c.reset()
    let c2 = Counter(5)
    var num = 32
    add_ten(&num)
    let p = Point{x: 3, y: 4}
    let p2 = p
    let (q, r) = divmod(47, 5)
    println("v1=${v1} reset=${c.value()} c2=${c2.value()} num=${num} p=(${p.x},${p2.y}) dm=(${q},${r})")
}
"""

_GOJO_CTRL_3 = """\
/* Enums, pattern matching with guards, labeled loops, defer, and recursion */
enum Shape {
    Dot,
    Circle(int),
    Rect(int, int),
}

fn area_score(s: Shape) -> int {
    match s {
        .Dot => 1,
        .Circle(r) if r > 5 => r * r * 3,
        .Circle(r) => r * r,
        .Rect(w, h) => w * h,
    }
}

fn fib(n: int) -> int {
    if n <= 1 { n } else { fib(n - 1) + fib(n - 2) }
}

fn trace_defer() {
    defer print("D2 ")
    defer print("D1 ")
    print("BODY ")
}

fn main() {
    trace_defer()
    var hits = 0
    outer: for i in 0..5 {
        var j = 0
        while j < 5 {
            if i == 2 && j == 3 {
                break outer
            }
            hits += 1
            j += 1
        }
    }
    let s1 = Shape.Circle(6)
    let s2 = Shape.Rect(4, 7)
    println("a1=${area_score(s1)} a2=${area_score(s2)} hits=${hits} fib7=${fib(7)}")
}
"""

_GOJO_CTRL_4 = """\
// Grouped std imports, newtypes, if-let, maps, list comprehensions, and formatting
use std/{fmt, math, strings}

const FACTOR: int = 3
type Celsius f64

fn footer() -> Vec[String] {
    ["end"]
}

fn main() {
    let temp: Celsius = 36.654
    let maybe_err: ?String = "warn"
    let todos = ["a", "bb", "ccc"]
    let rows = [
        "head",
        if let e = maybe_err { strings.upper(e) },
        for t in todos { "${t}:${t.len()}" },
        ..footer(),
    ]
    let m: Map[String, int] = ["x": 10, "y": 20]
    let missing = m.get("z") ?? -1
    let res = fmt.format("{}|{}|{}", rows.join("/"), m["x"] * FACTOR + missing, math.floor(temp))
    println("${res}|t=${temp:.2}")
}
"""


SPECS = {
    'gojo88041': (
        'gojo',
        'Gojo systems language (fn main/functions, let/var/const, type, struct/extend/enum/interface, if/if-let/match/for/while/loop, defer/errdefer, T ! E try/catch, ?T none/??/?., inout &, move checks, closures, ${} interpolation, print/println, std/{fmt,math,strings,os}) / CPython WASI',
        'https://github.com/egoist/gojo',
        [
            (_GOJO_CTRL_1, 'app on :8080, backups :8081, :9000, proxy: none\n'),
            (_GOJO_CTRL_2, 'v1=12 reset=0 c2=5 num=42 p=(3,4) dm=(9,2)\n'),
            (_GOJO_CTRL_3, 'BODY D1 D2 a1=108 a2=28 hits=13 fib7=13\n'),
            (_GOJO_CTRL_4, 'head/WARN/a:1/bb:2/ccc:3/end|29|36|t=36.65\n'),
        ],
        [
            'fn helper() { println("no main") }\n',
            'fn main() {\n    let x = nil\n}\n',
            'fn main() {\n    let x = 1\n    x = 2\n}\n',
            'fn bump(inout x: int) { x += 1 }\nfn main() {\n    var v = 1\n    bump(v)\n}\n',
            'use std/os\nfn fail() -> int ! os.Error {\n    let _ = try os.readText("a")\n    1\n}\nfn main() {\n    fail()\n}\n',
            'fn main() {\n    let s = "abc"\n    let t = s\n    println(s)\n}\n',
            'use std/fmt\nfn main() {\n    println("unused")\n}\n',
            'fn main() {\n    print("unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88041a.py', k], tests, ref)
