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


def _escape_sedge_str(s):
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


def emit_zef(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zef wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'zef89025')


def emit_sedge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sedge wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() {\n  print("' + _escape_sedge_str(left) + D + _escape_sedge_str(right) + '")\n}\n'
    return _make_source(raw, prog, 'sedge89025')


wrap = {
    'zef89025': emit_zef,
    'sedge89025': emit_sedge,
}


_ZEF_CTRL_1 = """\
# Classes, inheritance, accessors, static members, arrays
class Shape {
    fn area 0
}

class Rectangle : Shape {
    my width, height
    fn (w, h) {
        width = w
        height = h
    }
    fn area width * height
}

class Point {
    my x, y
    fn (inX, inY) {
        x = inX
        y = inY
    }
    fn distanceFromOrigin {
        (x * x + y * y).sqrt
    }
    fn toString "Point(" + x.toString + ", " + y.toString + ")"
}

class Person {
    readable name
    accessible age
    static my count = 0
    fn (inName) {
        name = inName
        age = 0
        Person.count += 1
    }
}

my p = Point(3, 4)
println(p.toString)
println(p.distanceFromOrigin)

my alice = Person("Alice")
my bob = Person("Bob")
alice.age = 25
println(alice.name + ":" + alice.age.toString)
println(Person.count)

my nums = [1, 2, 3]
nums.push(4)
nums[1] = 20
println(nums)
println(nums.size)

my r = Rectangle(3, 4)
println(r.area)
"""

_ZEF_CTRL_2 = """\
# Packages, nested packages, extension, and conditionals
package math {
    fn add(a, b) a + b
    fn subtract(a, b) a - b

    package geometry {
        class Point {
            my x, y
            fn (a, b) { x = a; y = b }
            fn toString "(" + x.toString + ", " + y.toString + ")"
        }
    }
}

package math {
    fn multiply(a, b) a * b
}

println(math.add(2, 3))
println(math.multiply(4, 5))
my pt = math.geometry.Point(7, 8)
println(pt.toString)

my x = 42
if (x > 50) {
    println("big")
} else if (x > 25) {
    println("medium")
} else {
    println("small")
}
"""

_ZEF_CTRL_3 = """\
# Nested classes with closures + dynamic inheritance
fn makeCounter {
    my count = 0

    class Counter {
        fn () { }
        fn increment {
            count += 1
            count
        }
        fn decrement {
            count -= 1
            count
        }
        fn get count
    }

    Counter()
}

my c1 = makeCounter()
my c2 = makeCounter()
println(c1.increment)
println(c1.increment)
println(c2.increment)
println(c1.decrement)

fn makeBaseClass(value) {
    class Base {
        readable val
        fn () val = value
    }
    Base
}

my x = 42
class MyClass : if (x == 42) makeBaseClass(100) else makeBaseClass(200) {
    fn () super()
}
println(MyClass().val)
"""

_ZEF_CTRL_4 = """\
# Closures, recursion, and while loops
fn makeMultiplier(factor) {
    fn (x) x * factor
}

fn fib(n) {
    if (n < 2) {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
}

my triple = makeMultiplier(3)
println(triple(7))
println(fib(8))

my i = 0
my sum = 0
while (i < 5) {
    sum += i
    i += 1
}
println(sum)
"""

_SEDGE_CTRL_1 = """\
// Enums, exhaustive pattern matching, closures, and interpolation
enum Shape {
    Circle(Float),
    Rect(Float, Float),
}

fn area(s: Shape) -> Float {
    match s {
        Circle(r) => 3.14159 * r * r,
        Rect(w, h) => w * h,
    }
}

fn main() {
    let shapes = [Circle(1.0), Rect(2.0, 3.5)]
    let total = shapes.map(area).fold(0.0, fn(a, b) => a + b)
    print("total area: ${total.fixed(2)}")
}
"""

_SEDGE_CTRL_2 = """\
// Structs, impl methods, Option, and ? early return
struct Point {
    x: Int,
    y: Int,
}

impl Point {
    fn new(x: Int, y: Int) -> Point {
        Point { x: x, y: y }
    }

    fn norm2(self) -> Int {
        self.x * self.x + self.y * self.y
    }
}

fn safe_div(a: Int, b: Int) -> Option[Int] {
    if b == 0 {
        None
    } else {
        Some(a / b)
    }
}

fn chain_div(x: Int, y: Int, z: Int) -> Option[Int] {
    let p = safe_div(x, y)?
    let q = safe_div(p, z)?
    Some(q + 1)
}

fn main() {
    let p = Point.new(3, 4)
    print(p.norm2())
    match chain_div(100, 5, 2) {
        Some(v) => print("ok:${v}"),
        None => print("none"),
    }
    match chain_div(100, 0, 2) {
        Some(v) => print("ok:${v}"),
        None => print("div0"),
    }
}
"""

_SEDGE_CTRL_3 = """\
// let (by-value) vs var (by-reference) closure capture + guarded/or match + Result
fn make_counter(start: Int) -> fn(Int) -> Int {
    var acc = start
    fn(step: Int) -> Int {
        acc += step
        acc
    }
}

fn check_num(n: Int) -> Result[Int, String] {
    if n < 0 {
        Err("neg")
    } else {
        Ok(n * 2)
    }
}

fn classify(n: Int) -> String {
    match n {
        0 | 1 => "small",
        k if k < 0 => "negative",
        _ => "large",
    }
}

fn main() {
    let base = 10
    let snap = fn() => base
    let c = make_counter(5)
    print(c(3))
    print(c(4))
    print(snap())
    print(classify(1))
    print(classify(-5))
    print(classify(9))
    match check_num(-2) {
        Ok(v) => print(v),
        Err(e) => print(e),
    }
}
"""

_SEDGE_CTRL_4 = """\
// Generics, Map, recursion, and multiline method chains
fn max_val[T: Ord](a: T, b: T) -> T {
    if a > b { a } else { b }
}

fn fib(n: Int) -> Int {
    if n < 2 { n } else { fib(n - 1) + fib(n - 2) }
}

fn main() {
    let m = Map.new()
    m.set("fib7", fib(7))
    m.set("max", max_val(19, 42))
    let total = [1, 2, 3, 4]
        .filter(fn(x) => x % 2 == 0)
        .map(fn(x) => x * 10)
        .fold(0, fn(a, b) => a + b)
    print(total)
    match m.get("fib7") {
        Some(v) => print(v),
        None => print(0),
    }
    match m.get("max") {
        Some(v) => print(v),
        None => print(0),
    }
}
"""


SPECS = {
    'zef89025': (
        'zef',
        'Zef dynamic OOP scripting language (my, fn closures, classes/inheritance, readable/accessible/static, nested classes, packages, arrays, if/while, println) / CPython WASI',
        'https://github.com/pizlonator/zef',
        [
            (_ZEF_CTRL_1, 'Point(3, 4)\n5\nAlice:25\n2\n[1, 20, 3, 4]\n4\n12\n'),
            (_ZEF_CTRL_2, '5\n20\n(7, 8)\nmedium\n'),
            (_ZEF_CTRL_3, '1\n2\n1\n1\n100\n'),
            (_ZEF_CTRL_4, '21\n21\n10\n'),
        ],
        [
            'class P { readable name; fn (n) name = n }\nmy p = P("A")\np.name = "B"\n',
            'println(undefined_var)\n',
            'println(10 / 0)\n',
        ],
    ),
    'sedge89025': (
        'sedge',
        'Sedge statically-typed scripting language (enum/struct/impl, generics, HM-style checking, closures with let/var capture, exhaustive match, Option/Result/?, interpolation, print) / CPython WASI',
        'https://github.com/integral0909/sedge',
        [
            (_SEDGE_CTRL_1, 'total area: 10.14\n'),
            (_SEDGE_CTRL_2, '25\nok:11\ndiv0\n'),
            (_SEDGE_CTRL_3, '8\n12\n10\nsmall\nnegative\nlarge\nneg\n'),
            (_SEDGE_CTRL_4, '60\n13\n42\n'),
        ],
        [
            'enum Shape { Circle(Float), Rect(Float, Float) }\nfn area(s: Shape) -> Float { match s { Circle(r) => r } }\nfn main() { print(1) }\n',
            'fn main() {\n  let x = 1\n  x = 2\n}\n',
            'fn main() {\n  print(unknown_ident)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89025a.py', k], tests, ref)
