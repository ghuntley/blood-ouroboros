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


def _escape_aion_double(s):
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


def emit_nubo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nubo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'nubo84053')


def emit_tesla(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tesla wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'tesla84053')


def emit_aion(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Aion wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_aion_double(left) + D + _escape_aion_double(right) + '")\n'
    return _make_source(raw, prog, 'aion84053')


wrap = {
    'nubo84053': emit_nubo,
    'tesla84053': emit_tesla,
    'aion84053': emit_aion,
}


_NUBO_CTRL_1 = """\
fn greet(name: string) string {
    return "Hello, " + name + "!"
}

const label = "Nubo"
let total: int = 0
let numbers = [1, 2, 3, 4]

for value in numbers {
    total = total + value
}

println(greet(label))
println(label, total)
"""

_NUBO_CTRL_2 = """\
struct User {
    name: string
}

impl User {
    fn init(self: User, name: string) void {
        self.name = name
    }

    fn greet(self: User) string {
        return "Hello, " + self.name
    }
}

let user = User("Martin")
println(user.greet())

catch err {
    panic("Something went wrong")
}

if !isNil(err) {
    println(err.message)
}
"""

_NUBO_CTRL_3 = """\
let who = "<Nubo & Co>"
let page = <main><h1>Hello, {who}!</h1><p>!{"<b>raw</b>"}</p></main>
println(page)

let cfg = dict[string, any] {
    message: "Hello from Nubo",
    ok: true
}
println(cfg.message, cfg.ok)
"""

_NUBO_CTRL_4 = """\
import hash from "@std/hash"

fn make_counter(start: int) any {
    let n = start
    return fn(step: int) int {
        n = n + step
        return n
    }
}

let c = make_counter(10)
println(c(5), c(7))
println(hash.sha256("hello"))
"""


_TESLA_CTRL_1 = """\
// Fibonacci and arithmetic with string coercion
fn fib(n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

for (i : range(1, 7)) {
    print("fib(" + to_string(i) + ") = " + to_string(fib(i)));
}
"""

_TESLA_CTRL_2 = """\
fn bubble_sort(arr) {
    let n = len(arr);
    for (i : range(n)) {
        for (j : range(n - i - 1)) {
            if (arr[j] > arr[j + 1]) {
                let temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
            }
        }
    }
    return arr;
}

print(bubble_sort([64, 34, 25, 12, 22, 11, 90]));
"""

_TESLA_CTRL_3 = """\
fn square(x) {
    x * x;
}

fn apply(f, x) {
    return f(x);
}

const FACTOR = 3;
let acc = 0;
for (i : range(10)) {
    if (i == 3) continue;
    if (i == 7) break;
    acc += i;
}
print(apply(square, 5));
print("ha" * FACTOR);
print(acc);
"""

_TESLA_CTRL_4 = """\
let sized = array(3);
sized[1] = 42;
push(sized, 99);
let last = pop(sized);
print(last);
print(len(sized));
print(type(sized));
print(to_int("42") + abs(-8));
print(sqrt(9));
"""


_AION_CTRL_1 = """\
import math

type Shape(name: String, sides: Int = 0) {
    fn describe() = if sides == 0 { "$name (round)" } else { "$name with $sides sides" }
}

println(Shape("square", sides: 4).describe())
println(Shape("circle").describe())

for r in 1..=3 {
    println("radius", r, "floor_pi", math.floor(math.pi * r * r))
}
"""

_AION_CTRL_2 = """\
fn twice(f: (Int) -> Int) = { x: Int -> f(f(x)) }
println(twice { it * 3 }(2))

interface Geom { fn area() -> Float }
type Circle(r: Float) { fn area() = 3.0 * r * r }
type Rect(w: Float, h: Float) { fn area() = w * h }

shapes: List<Geom> = [Circle(2), Rect(2, 3)]
println(shapes.map { it.area() })
"""

_AION_CTRL_3 = """\
ages := {"ann": 31, "bob": 25}
println(ages.entries().filter { it.value > 30 }.map { it.key })

fn lookup(name: String) -> Int? = ages.getOrNull(name)
println(lookup("bob") ?: -1, lookup("zed") ?: -1)

try {
    println(10 / (ages["bob"] - 25))
} catch e {
    println("oops:", e)
}
"""

_AION_CTRL_4 = """\
fn minmax(xs: List<Int>) {
    lo := xs[0]
    hi := xs[0]
    for x in xs {
        lo = x < lo ? x : lo
        hi = x > hi ? x : hi
    }
    return (lo, hi)
}

fn with_defer() {
    defer println("deferred")
    println("body")
}

lo, hi := minmax([9, 3, 14, 1, 7])
println(lo, hi)
with_defer()
"""


SPECS = {
    'nubo84053': (
        'nubo',
        'Nubo web/scripting language (fn/return, let/const, struct/impl with init, for-in/while/if-else, catch/panic/isNil, HTML <tag>{expr}!{expr}</tag>, dict/list, @std/hash, println) / CPython WASI',
        'https://github.com/nubolang/nubo',
        [
            (_NUBO_CTRL_1, 'Hello, Nubo!\nNubo 10\n'),
            (_NUBO_CTRL_2, 'Hello, Martin\nSomething went wrong\n'),
            (_NUBO_CTRL_3, '<main><h1>Hello, &lt;Nubo &amp; Co&gt;!</h1><p><b>raw</b></p></main>\nHello from Nubo true\n'),
            (_NUBO_CTRL_4, '15 22\n2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824\n'),
        ],
        [
            'const x = 1\nx = 2\n',
            'let x: int = "bad"\n',
            'println(missing_var)\n',
        ],
    ),
    'tesla84053': (
        'Tesla',
        'Tesla dynamically-typed bytecode VM language (let/const, fn with explicit/implicit return, if/else, while, for-in/range, break/continue, arrays/push/pop, string +/* coercion, 15 builtins) / CPython WASI',
        'https://github.com/rootahmad/Tesla',
        [
            (_TESLA_CTRL_1, 'fib(1) = 1\nfib(2) = 1\nfib(3) = 2\nfib(4) = 3\nfib(5) = 5\nfib(6) = 8\n'),
            (_TESLA_CTRL_2, '[11, 12, 22, 25, 34, 64, 90]\n'),
            (_TESLA_CTRL_3, '25\nhahaha\n18\n'),
            (_TESLA_CTRL_4, '99\n3\narray\n50\n3.0\n'),
        ],
        [
            'const MAX = 10;\nMAX = 20;\n',
            'print(10 / 0);\n',
            'print(undefined_ident);\n',
        ],
    ),
    'aion84053': (
        'aion',
        'Aion statically-typed script-like language (type with defaults/named args, interface, fn, trailing lambdas with it, for ..=/while/if-else expr/ternary/defer/try-catch, lists/maps/tuples, Int?/?:, interpolation, println) / CPython WASI',
        'https://github.com/aionlang/aion',
        [
            (_AION_CTRL_1, 'square with 4 sides\ncircle (round)\nradius 1 floor_pi 3\nradius 2 floor_pi 12\nradius 3 floor_pi 28\n'),
            (_AION_CTRL_2, '18\n[12.0, 6.0]\n'),
            (_AION_CTRL_3, '[ann]\n25 -1\noops: Division by zero\n'),
            (_AION_CTRL_4, '1 14\nbody\ndeferred\n'),
        ],
        [
            'x: Int = "oops"\n',
            'println(10 / 0)\n',
            'println(missing_sym)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84053a.py', k], tests, ref)
