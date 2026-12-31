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


def emit_surgescript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SurgeScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'object "Application"\n'
        '{\n'
        '    state "main"\n'
        '    {\n'
        '        Console.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '        Application.exit();\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'surgescript84001')


def emit_moksha(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Moksha wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'moksha84001')


def emit_nialang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NiaLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() i32 {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'nialang84001')


def emit_ferrule(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ferrule wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'package main;\n'
        'import std.io { println };\n'
        'function main() -> i32 with cap io: Io {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '", io);\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ferrule84001')


def emit_bscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bscript84001')


def emit_ataraxia(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ataraxia wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ataraxia84001')


wrap = {
    'surgescript84001': emit_surgescript,
    'moksha84001': emit_moksha,
    'nialang84001': emit_nialang,
    'ferrule84001': emit_ferrule,
    'bscript84001': emit_bscript,
    'ataraxia84001': emit_ataraxia,
}


# --- Positive controls & negative checks ---

_SURGE_CTRL_1 = """\
// README hello world + exit
object "Application"
{
    state "main"
    {
        Console.print("Hello, world!");
        Application.exit();
    }
}
"""

_SURGE_CTRL_2 = """\
// State transitions, fields, and arithmetic
object "Application"
{
    count = 0;
    sum = 0;

    state "main"
    {
        count = 1;
        state = "loop";
    }

    state "loop"
    {
        if (count <= 5) {
            sum += count * count;
            count += 1;
            state = "loop";
        } else {
            Console.print("sumsq=" + sum);
            Application.exit();
        }
    }
}
"""

_SURGE_CTRL_3 = """\
// Object spawning, methods, arrays, and for-loop
object "Greeter"
{
    prefix = "hi:";
    fun format(name) {
        return prefix + name;
    }
    state "main"
    {
        Console.print(format("surge"));
    }
}

object "Application"
{
    state "main"
    {
        var g = spawn("Greeter");
        var xs = [10, 20, 30];
        var total = 0;
        for (var i = 0; i < xs.length; i += 1) {
            total += xs[i];
        }
        Console.print(g.format("world") + ":" + total);
        Application.exit();
    }
}
"""

_SURGE_CTRL_4 = """\
// Recursive method and while loop
object "Application"
{
    fun fib(n) {
        if (n <= 1) return n;
        return fib(n - 1) + fib(n - 2);
    }

    state "main"
    {
        var i = 5;
        while (i <= 7) {
            Console.print(fib(i));
            i += 1;
        }
        Application.exit();
    }
}
"""

_MOKSHA_CTRL_1 = """\
// README borrow + NLL reborrow example
int data = 10;
*mut int m1 = &data;
*view int v = &*m1;
int read = *v;
println(read);
*m1 = 20;
println(data);
"""

_MOKSHA_CTRL_2 = """\
// Functions, recursion, and control flow
int fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

int main() {
    int i = 1;
    int sum = 0;
    while (i <= 5) {
        sum += i;
        i += 1;
    }
    println(sum);
    println(fact(5));
    return 0;
}
"""

_MOKSHA_CTRL_3 = """\
// Unsafe block, arrays, and decimals
decimal rate = 1.25;
int[] vals = [3, 6, 9];
int acc = 0;
int idx = 0;
while (idx < len(vals)) {
    acc += vals[idx];
    idx += 1;
}
unsafe {
    println("acc=" + acc + ",rate=" + rate);
}
"""

_MOKSHA_CTRL_4 = """\
// Conditional branching and boolean logic
bool check_range(int x, int lo, int hi) {
    return x >= lo && x <= hi;
}

int a = 15;
if (check_range(a, 10, 20) && !(a == 0)) {
    println("in_range");
} else {
    println("out_of_range");
}
"""

_NIA_CTRL_1 = """\
// Named vectors, dot product, and element-wise ops
vector Vec2 i32 [X, Y]

fn main() i32 {
    let u = Vec2 [X: 1, Y: 2];
    let v = Vec2 [X: 3, Y: 4];
    println(u + v);
    println(u @ v);
    println(3 * u);
    0
}
"""

_NIA_CTRL_2 = """\
// Matrix multiplication, outer product, and determinant
fn main() i32 {
    let a = matrix([
        [1, 2, 3],
        [4, 5, 6],
    ]);
    let b = matrix([
        [7, 8],
        [9, 10],
        [11, 12],
    ]);
    let c = a @ b;
    println(c);
    let sq = matrix([
        [1, 2, 0],
        [2, 5, 1],
        [0, 1, 3],
    ]);
    println(sq.det());
    let o = outer(<1, 2>, <10, 20>);
    println(o);
    drop(o);
    drop(sq);
    drop(c);
    drop(b);
    drop(a);
    0
}
"""

_NIA_CTRL_3 = """\
// Dynamic List[T], modules, bitwise, and for-loops
mod math {
    fn add(a: i32, b: i32) i32 {
        a + b
    }
}

fn main() i32 {
    let bytes = list_new[u8]();
    bytes.push(10);
    bytes.push(20);
    bytes.insert(1, 15);
    bytes[2] = 25;
    let sum = 0;
    for b in bytes {
        sum += b;
    }
    println(math::add(sum, 2));
    let flags: u8 = 12;
    println((flags & 10) << 1);
    drop(bytes);
    0
}
"""

_NIA_CTRL_4 = """\
// Enum match, impl methods, and gpu block
enum Shape {
    Dot,
    Circle(i32),
    Rect(i32, i32),
}

struct Counter {
    value: i32,
}

impl Counter {
    fn new(value: i32) Counter {
        Counter { value: value }
    }
    fn inc(self) Counter {
        Counter { value: self.value + 1 }
    }
    fn get(&self) i32 {
        self.value
    }
}

fn area(s: Shape) i32 {
    match s {
        Shape::Dot => 0,
        Shape::Circle(r) => r * r,
        Shape::Rect(w, h) => w * h,
    }
}

fn main() i32 {
    let c = Counter::new(10).inc();
    println(c.get());
    println(area(Shape::Rect(3, 7)));
    let y = 0;
    gpu {
        let local = 41;
        y = 1 + local;
    }
    println(y);
    0
}
"""

_FERRULE_CTRL_1 = """\
// Error domain, check propagation, and match
package demo.errors;
import std.io { println };

error NotFound { code: u32 }
type IoError = NotFound;

function lookup(flag: bool) -> i32 error IoError {
    if flag {
        return ok 42;
    }
    return err NotFound { code: 404 };
}

function doubleLookup(flag: bool) -> i32 error IoError {
    const v = check lookup(flag);
    return ok v * 2;
}

function main(args: Args) -> i32 with cap io: Io {
    match doubleLookup(true) {
        ok n => println("ok=" + n, io),
        err e => println("err", io),
    }
    match doubleLookup(false) {
        ok n => println("ok=" + n, io),
        err e => println("err=" + e.code, io),
    }
    return 0;
}
"""

_FERRULE_CTRL_2 = """\
// Explicit effect propagation and while loop
package demo.effects;
import std.io { println };

function step(n: i32) -> i32 effects [compute] {
    var i: i32 = 1;
    var acc: i32 = 0;
    while i <= n {
        acc = acc + i;
        i = i + 1;
    }
    return acc;
}

function main() -> i32 effects [compute] with cap io: Io {
    const total = step(6);
    println("sum=" + total, io);
    return 0;
}
"""

_FERRULE_CTRL_3 = """\
// Capabilities passed explicitly as cap parameter
package demo.caps;
import std.io { println };

function greet(who: String, cap out_io: Io) -> void {
    println("hello " + who, out_io);
}

function main() -> i32 with cap io: Io {
    greet("ferrule", io);
    return 0;
}
"""

_BSCRIPT_CTRL_1 = """\
# Closure + self map binding from README
const BASE = 1;

def makeAdder() {
    localVar := BASE;
    return b => localVar + b;
}

def main() {
    fx := makeAdder();
    print(fx(5));
    player := {
        isAlive: self => self.lives > 0,
        lives: 3,
    };
    print(player.isAlive());
}
"""

_BSCRIPT_CTRL_2 = """\
# Control flow, compound updates, and default arguments
def add(a, b=10) {
    return a + b;
}

def main() {
    x := 0;
    x :+ 5;
    if (x = 5) {
        print("eq5");
    } if else (x > 5) {
        print("gt5");
    } else {
        print("lt5");
    }
    i := 1;
    acc := 0;
    while (i <= 4) {
        acc :+ i;
        i :+ 1;
    }
    print(add(acc));
    print(add(acc, 2));
}
"""

_BSCRIPT_CTRL_3 = """\
# Arrays, maps, del, and stdlib higher-order helpers
def main() {
    xs := [1, 2, 3, 4];
    del xs[1];
    evens := array_filter(xs, n => n % 2 = 0);
    sum := array_reduce(xs, 0, (a, b) => a + b);
    print(array_join(evens, ","));
    print(sum);
    m := { a: 7, b: 9 };
    del m.a;
    print(len(keys(m)));
}
"""

_ATARAXIA_CTRL_1 = """\
// Transitive mutability, desks, and :copy
mut mutable_desk = [1, 2, x = 3, y = 4];
let immutable_desk_copy = mutable_desk;
print(mutable_desk.x);
print(immutable_desk_copy.x);
mutable_desk.x = 12;
print(immutable_desk_copy.x);
mut copied = mutable_desk:copy;
copied.x = 99;
print(copied.x);
print(mutable_desk.x);
"""

_ATARAXIA_CTRL_2 = """\
// Expression blocks, shadowing, and closures
mut foo = 5;
let bar = 6;
let res = {
    foo = 8;
    let bar = 9;
    bar + foo
};
print(res);
print(foo);
print(bar);
mut cell = [5];
let get_cell = fn() cell[0];
print(get_cell());
cell[0] = 8;
print(get_cell());
"""

_ATARAXIA_CTRL_3 = """\
// Currying, : property/method dispatch, and desk-arg shorthand
let add = fn(x) fn(y) x + y;
let inc = add(1);
print(inc(41));
let example = [
    a_property = fn(self) 5,
    a_method = fn(self) fn(x, y) {
        self:a_property + x + y
    }
];
print(example:a_property);
print(example:a_method(3, 4));
let show_first = fn(d) print(d[0]);
show_first[34];
"""

_ATARAXIA_CTRL_4 = """\
// Recursive fn and while loop
fn fact(n) if n <= 1 { 1 } else { n * fact(n - 1) }
mut acc = 0;
mut i = 1;
while i <= 5 {
    acc = acc + i;
    i = i + 1;
}
print(acc);
print(fact(5));
"""


SPECS = {
    'surgescript84001': (
        'surgescript',
        'SurgeScript state-machine OOP game scripting language (object/state/Console.print/Application.exit/fun) / CPython WASI',
        'https://github.com/alemart/surgescript',
        [
            (_SURGE_CTRL_1, 'Hello, world!\n'),
            (_SURGE_CTRL_2, 'sumsq=55\n'),
            (_SURGE_CTRL_3, 'hi:surge\nhi:world:60\n'),
            (_SURGE_CTRL_4, '5\n8\n13\n'),
        ],
        [
            'object "Other" { state "main" { Console.print("x"); } }\n',
            'object "Application" { state "idle" { Console.print("x"); } }\n',
            'object "Application" { state "main" { Console.print(missing_var); } }\n',
        ],
    ),
    'moksha84001': (
        'Moksha',
        'Moksha statically-typed systems language (*mut/*view NLL borrow checker/unsafe/functions/println) / CPython WASI',
        'https://github.com/Moksha-Programming-Language/Moksha',
        [
            (_MOKSHA_CTRL_1, '10\n20\n'),
            (_MOKSHA_CTRL_2, '15\n120\n'),
            (_MOKSHA_CTRL_3, 'acc=18,rate=1.25\n'),
            (_MOKSHA_CTRL_4, 'in_range\n'),
        ],
        [
            'int data = 10;\n*mut int m1 = &data;\n*view int v = &*m1;\n*v = 5;\nprintln(data);\n',
            'int data = 10;\n*mut int m1 = &data;\n*view int v = &*m1;\n*m1 = 20;\nprintln(*v);\n',
            'int x = "not_an_int";\nprintln(x);\n',
        ],
    ),
    'nialang84001': (
        'nialang',
        'NiaLang Rust-like numeric & linear-algebra language (vector/matrix/@/det/List[T]/struct/enum/match/impl/println) / CPython WASI',
        'https://github.com/N1ghtStorm/nialang',
        [
            (_NIA_CTRL_1, '(i32 {"X": 4, "Y": 6})\n11\n(i32 {"X": 3, "Y": 6})\n'),
            (_NIA_CTRL_2, '[[58, 64], [139, 154]]\n2\n[[10, 20], [20, 40]]\n'),
            (_NIA_CTRL_3, '52\n16\n'),
            (_NIA_CTRL_4, '11\n21\n42\n'),
        ],
        [
            'fn helper() i32 { println(1); 0 }\n',
            'fn main() i32 { let a = matrix([[1, 2], [3, 4]]); let b = matrix([[1], [2], [3]]); println(a @ b); 0 }\n',
            'fn main() i32 { let a = matrix([[1, 2, 3], [4, 5, 6]]); println(a.det()); 0 }\n',
        ],
    ),
    'ferrule84001': (
        'ferrule',
        'Ferrule effect-and-capability systems language (package/import/error/type/with cap/effects/const/var/check/match/println) / CPython WASI',
        'https://github.com/karol-broda/ferrule',
        [
            (_FERRULE_CTRL_1, 'ok=84\nerr=404\n'),
            (_FERRULE_CTRL_2, 'sum=21\n'),
            (_FERRULE_CTRL_3, 'hello ferrule\n'),
        ],
        [
            'package p;\nimport std.io { println };\nfunction main() -> i32 with cap io: Io { const x = 1; x = 2; return 0; }\n',
            'package p;\nimport std.io { println };\nfunction main() -> i32 { println("no cap", io); return 0; }\n',
            'package p;\nimport std.io { println };\nfunction eff() -> i32 effects [net] { return 1; }\nfunction main() -> i32 with cap io: Io { println(eff(), io); return 0; }\n',
        ],
    ),
    'bscript84001': (
        'bscript',
        'bscript dynamic Go-hosted scripting language (const/:=/def/closures/self maps/if-if else-else/while/del/print) / CPython WASI',
        'https://github.com/uzudil/bscript',
        [
            (_BSCRIPT_CTRL_1, '6\ntrue\n'),
            (_BSCRIPT_CTRL_2, 'eq5\n20\n12\n'),
            (_BSCRIPT_CTRL_3, '4\n8\n1\n'),
        ],
        [
            'def helper() { print(1); }\n',
            'const K = 5;\ndef main() { K := 9; print(K); }\n',
            'def main() { assert(1 = 2); }\n',
        ],
    ),
    'ataraxia84001': (
        'ataraxia',
        'Ataraxia expression-based desk language with transitive mutability (let/mut), currying, : property dispatch, and print / CPython WASI',
        'https://github.com/Quinntyx/ataraxia',
        [
            (_ATARAXIA_CTRL_1, '3\n3\n12\n99\n12\n'),
            (_ATARAXIA_CTRL_2, '17\n8\n6\n5\n8\n'),
            (_ATARAXIA_CTRL_3, '42\n5\n12\n34\n'),
            (_ATARAXIA_CTRL_4, '15\n120\n'),
        ],
        [
            'let a = 5;\na = 8;\n',
            'let a = 5;\nmut d = a;\n',
            'let d = [x = 1];\nd.x = 2;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84001a.py', k], tests, ref)
