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
        elif c == '\a':
            out.append('\\a')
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


def emit_skye(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Skye wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    @println("%", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'skye93038')


wrap = {
    'skye93038': emit_skye,
}


_SKYE_CTRL_1 = """\
// Structs, impl, sum type enums, interfaces, and @cast
struct Dog {
    age: i32
}

impl Dog {
    fn speak(const self) {
        @println("Woof:%", self.age);
    }
}

struct Cat {}
impl Cat {
    fn speak(const self) {
        @println("Meow");
    }
}

struct Silent {}

interface Animal {
    fn speak(const self) {
        @println("<default>");
    }
} for Dog, Cat, Silent;

enum Pet {
    DogVariant(Dog),
    CatVariant(Cat),
    Other
}

fn main() {
    let d = Dog.{ age: 4 };
    let iface = @cast(Animal, d);
    iface.speak();
    let unwrapped = @cast(Dog, iface).unwrap();
    @println("age=%", unwrapped.age);

    let c = @cast(Animal, Cat.{});
    c.speak();
    let s = @cast(Animal, Silent.{});
    s.speak();

    let p = Pet::DogVariant(Dog.{ age: 7 });
    if p.kind == Pet::Kind::DogVariant {
        @println("pet=%", p.DogVariant.age);
    }
}
"""

_SKYE_CTRL_2 = """\
// Generics, compile-time switch on type, Option, Result, try, and AST macros
macro dbl(x) x * 2;

macro printAll(items*) {
    for item; items {
        @println("item=%", item);
    }
}

fn classify[T: AnyInt | AnyFloat](x: T) {
    switch T {
        u32 -> @println("u32:%", x);
        i32 -> @println("i32:%", x);
        f32 -> @println("f32:%", x);
        else -> @unreachable;
    }
}

fn someIfPositive(x: i32) ?i32 {
    if x < 0 {
        return (?i32)::None;
    }
    return (?i32)::Some(x);
}

fn checkedHalf(x: i32) i32!i32 {
    if x < 0 {
        return (i32!i32)::Error(x);
    }
    return (i32!i32)::Ok(x / 2);
}

fn runResult(x: i32) i32!i32 {
    let v = try checkedHalf(x);
    return (i32!i32)::Ok(@dbl(v));
}

fn main() {
    classify[u32](12u32);
    classify[i32](-5i32);
    classify[f32](2.5f32);
    let o1 = someIfPositive(9);
    let o2 = someIfPositive(-1);
    @println("opt=%:%", o1.unwrap(), o2.isNone());
    let r1 = runResult(10);
    let r2 = runResult(-3);
    @println("res=%:%", r1.unwrap(), r2);
    @printAll("alpha", "beta");
}
"""

_SKYE_CTRL_3 = """\
// Pointers, references, arrays, defer, operator overloading, and loops
struct Vector {
    x: i32,
    y: i32
}

impl Vector {
    fn new(x: i32, y: i32) Self {
        return Self.{ x, y };
    }

    fn __add__(const self, const other: &const Self) Self {
        return Vector.{ x: self.x + other.x, y: self.y + other.y };
    }
}

fn addRefs(const a: &const i32, const b: &const i32) i32 {
    return a + b;
}

fn testDefer() i32 {
    let arr = Array::new[i32]();
    defer arr.free();
    arr.push(42);
    arr.push(99);
    return arr[0] + arr[1];
}

fn main() {
    let a = 10;
    let p: *i32 = &a;
    *p = *p + 5;
    let r = addRefs(a, 7);

    let rep = [2 + 2; 4];
    let sl: Slice[i32] = {10, 20, 30};
    let mut_sum = 0;
    for el; sl {
        mut_sum += el;
    }

    let c = 3;
    let do_cnt = 0;
    do {
        do_cnt++;
    } while --c;

    let v1 = Vector::new(3, 4);
    let v2 = Vector::new(5, 6);
    let v3 = v1 + v2;
    @println("%|%|%|%|%|%|%,%", a, r, rep[3], mut_sum, testDefer(), do_cnt, v3.x, v3.y);
}
"""

_SKYE_CTRL_4 = """\
/* Namespaces, :: / super::, forward declarations, numeric bases, switch, ternary */
fn ambiguous() {
    @println("outside");
}

namespace inner {
    fn ambiguous() {
        @println("inside");
    }

    fn check() {
        ambiguous();
        ::ambiguous();
        super::ambiguous();
    }
}

fn even(n: i32) bool;
fn odd(n: i32) bool {
    if n == 0 {
        return false;
    }
    return even(n - 1);
}
fn even(n: i32) bool {
    if n == 0 {
        return true;
    }
    return odd(n - 1);
}

fn main() {
    inner::check();
    let bin = 0b101010;
    let oct = 0o77;
    let hex = 0x1A;
    let base_sum = bin + oct + hex;
    let tag: u8 = 2u8;
    switch tag {
        3 | 4 | 5 {
            @println("low");
        }
        0 -> @println("zero");
        2 -> @println("two:%", base_sum);
        else {
            @println("other");
        }
    }
    let msg = even(6) ? "even" : "odd";
    let ch = @cast(char, 65);
    let s: String = "Skye";
    @println("%|%|%|%", msg, ch, s.length, odd(5));
}
"""


SPECS = {
    'skye93038': (
        'skye-lang',
        'Skye retrofuturistic systems programming language (fn main(), i8..i64/u8..u64/usz/f32/f64/char/String, @cast, Slice/Array, pointers/refs, struct/enum sum types/impl/namespace, generics, ?T/T!E/try, macros, interfaces, operator overloading, @println) / CPython WASI',
        'https://github.com/m561247/skye-lang',
        [
            (
                _SKYE_CTRL_1,
                'Woof:4\n'
                'age=4\n'
                'Meow\n'
                '<default>\n'
                'pet=7\n',
            ),
            (
                _SKYE_CTRL_2,
                'u32:12\n'
                'i32:-5\n'
                'f32:2.5\n'
                'opt=9:true\n'
                'res=10:Error(-3)\n'
                'item=alpha\n'
                'item=beta\n',
            ),
            (
                _SKYE_CTRL_3,
                '15|22|4|60|141|3|8,10\n',
            ),
            (
                _SKYE_CTRL_4,
                'inside\n'
                'outside\n'
                'outside\n'
                'two:131\n'
                'even|A|4|true\n',
            ),
        ],
        [
            'fn main() {\n    const x = 1;\n    x = 2;\n}\n',
            'fn main() {\n    let a: i32 = 1i32;\n    let b: u64 = a;\n}\n',
            'fn main() {\n    let xs = {};\n}\n',
            'fn main() {\n    let x = 10 / 0;\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'skye93038': ['/tools/exp93038a.py', '/tools/lang_skye.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93038a.py', k], tests, ref)
