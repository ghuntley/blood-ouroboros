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


def emit_huskog(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('huskog wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() {\n    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'huskog84029')


def emit_pietra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pietra wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main :: () {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'pietra84029')


def emit_halang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('halang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'halang84029')


def emit_ezcode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ez-code wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'writeln("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ezcode84029')


def emit_humc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HumC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'humc84029')


def emit_loaf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('loaf wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'loaf84029')


wrap = {
    'huskog84029': emit_huskog,
    'pietra84029': emit_pietra,
    'halang84029': emit_halang,
    'ezcode84029': emit_ezcode,
    'humc84029': emit_humc,
    'loaf84029': emit_loaf,
}


_HUSKOG_CTRL_1 = """\
fn calculate(operation: string, a: int, b: int) -> Result<int, string> {
    match operation {
        "add" => Ok(a + b),
        "subtract" => Ok(a - b),
        "multiply" => Ok(a * b),
        "divide" => {
            if b == 0 {
                Err("Division by zero")
            } else {
                Ok(a / b)
            }
        },
        _ => Err("Unknown operation")
    }
}

fn eval_twice(a: int, b: int) -> Result<int, string> {
    let q = calculate("divide", a, b)?;
    Ok(q + 3)
}

fn main() {
    match calculate("add", 10, 5) {
        Ok(value) => println(format!("Result: {}", value)),
        Err(msg) => println(format!("Error: {}", msg))
    }
    match eval_twice(20, 4) {
        Ok(v) => println(format!("Twice: {}", v)),
        Err(e) => println(e)
    }
    match eval_twice(20, 0) {
        Ok(v) => println(format!("Twice: {}", v)),
        Err(e) => println(format!("Err: {}", e))
    }
}
"""

_HUSKOG_CTRL_2 = """\
struct Person {
    name: string,
    age: int,
}

enum Status {
    Active(int),
    Idle,
}

fn main() {
    let p = Person { name: "Bob", age: 30 };
    let arr = [10, 20, 30, 40, 50];
    let slice = arr[1..4];
    let total = 0;
    for x in slice {
        total = total + x;
    }
    let st = Status::Active(total);
    match st {
        Status::Active(n) => println(format!("{}:{} len={}", p.name, n, slice.len())),
        Status::Idle => println("idle")
    }
}
"""

_HUSKOG_CTRL_3 = """\
fn fib(n: int) -> int {
    if n <= 1 {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
}

fn main() {
    let raw = "  Hello Husk  ";
    let trimmed = raw.trim();
    let parts = "a,b,c".split(",");
    let sum = 0;
    for i in 0..5 {
        sum = sum + i;
    }
    println(trimmed.toUpperCase());
    println(trimmed.substring(0, 5).toLowerCase());
    println(format!("fib6={} sum={} parts={} cast={}", fib(6), sum, parts.len(), ("42" as int) + 8));
}
"""

_PIETRA_CTRL_1 = """\
factorial :: (x: i64): i64 {
    result := 1
    i := 1
    while i < x + 1 {
        result := result * i
        i = i + 1
    }
    return result
}

main :: () {
    fact := factorial(5)
    print("Factorial of 5 is", fact)
}
"""

_PIETRA_CTRL_2 = """\
main :: () {
    arr := make_array()
    arr.push("Hello")
    arr.push("World")
    print(arr.repr())
    print("Last:", arr.end())
    n := int("42") + 8
    print("Num=" + str(n))
}
"""

_PIETRA_CTRL_3 = """\
MACRO_BASE :: 100
const BONUS := 25

safe_check :: (v: i64) {
    if v > 120 {
        print("high", v)
    } else {
        print("low", v)
    }
}

main :: () {
    buf := make_array()
    buffer_append(buf, "ok-")
    buffer_append(buf, str(MACRO_BASE + BONUS))
    print(buffer_get(buf), buffer_size(buf))
    safe_check(MACRO_BASE + BONUS)
    empty := None
    if empty.is_none {
        print("none-ok")
    }
}
"""

_HALANG_CTRL_1 = """\
func make_acc(a) {
    func ho(b) {
        a = a + b
        return a
    }
    return ho
}

func A(a) {
    func B(b) {
        func C(c) {
            return a + b + c
        }
        return C
    }
    return B
}

var acc = make_acc(5)
print(acc(1))
print(acc(1))
print(acc(8))
var fnB = A("a")
var fnC = fnB("b")
print(fnC("c"))
"""

_HALANG_CTRL_2 = """\
func fact(n) {
    if (n == 0)
        return 1
    return n * fact(n - 1)
}

var sum = 0
for (var i = 1; i <= 5; i++) {
    sum = sum + i
}
print(sum)
print(fact(6))
var a = 100
if (a > 0)
    a = -a
if (a > 0) { print(-a) } else { print(a + 100) }
"""

_HALANG_CTRL_3 = """\
var s = "Hello ".__add__("world!")
print(s)
var n = 40
print(n.__add__(2))
var k = 0
while (k < 3) {
    k++
}
print(k)
"""

_EZCODE_CTRL_1 = """\
def target = 10;
def primes = [2, 3, 5, 7];

fn is_prime(x, divisors) {
    def i = 0;
    while (1) {
        def d = divisors[i];
        if (d*d > x)
            ret 1;
        if (x % d == 0)
            ret 0;
        i += 1;
    }
}

def n = 9;
while (1) {
    if (is_prime(n, primes)) {
        push(primes, n);
        if (len(primes) == target) {
            writeln("primes[" . target . "] = " . primes[target-1]);
            break;
        }
    }
    n += 2;
}
"""

_EZCODE_CTRL_2 = """\
def cfg = {"name": "pi", "arr": [10, 20, 30]};
def acc = 0;
def i = 0;
while (i < 5) {
    i += 1;
    if (i == 3)
        cont;
    acc += i;
}
if (acc == 10) {
    writeln("ten");
} elsif (acc == 12) {
    writeln(cfg{"name"} . ":" . cfg{"arr"}[2] . ":" . acc);
} else {
    writeln("other");
}
"""

_EZCODE_CTRL_3 = """\
def r = 'raw\\nstr';
def e = "esc\\nline";
def v = 10;
v *= 3;
v -= 6;
v /= 4;
writeln(r . "|" . v);
writeln(e);
"""

_HUMC_CTRL_1 = """\
fn main
    let a = 10
    let b = 32
    print a + b
    return 0
"""

_HUMC_CTRL_2 = """\
let score = 75
if score >= 90
    print "Excellent"
elif score >= 70
    print "Good"
else
    print "Fail"

let numbers = [1, 2, 3, 4, 5]
let total = 0
for number in numbers
    if number == 3
        continue
    total += number
print total
"""

_HUMC_CTRL_3 = """\
fn add(int a, int b) -> int
    return a + b

let tag: unsigned long = 42
let sum = add(10, 20)
switch sum
    case 10
        print "ten"
        break
    case 30
        print "thirty-" + tag
        break
    default
        print "other"
"""

_LOAF_CTRL_1 = """\
struct User {
    id int
    username string
    private
    password string
}

func (u *User) me?(id int) bool {
    return u.id == id
}

u := User{}
u2 := User{
    id: 101,
    username: "paked"
}

if u2.me?(101) && u.id == 0 {
    println("I am 101!", u2.username)
}
"""

_LOAF_CTRL_2 = """\
/* outer /* nested */ comment */
var count int
var label string
var flag bool

func ready?() bool {
    return !flag && count >= 0
}

func add_n(n int) int {
    if n <= 1 {
        return n
    }
    return n + add_n(n - 1)
}

if ready?() {
    println(label, add_n(6))
}
"""

_LOAF_CTRL_3 = """\
x := 100
var y int = 40
if (x >= 100 || y < 0) && x != y {
    println(x - y)
} else {
    println(0)
}
"""


SPECS = {
    'huskog84029': (
        'huskog',
        'Husk Rust-inspired scripting language (fn/main, let, struct, enum, match, Option/Result/?, for/while/loop, as casts, format!, println) / CPython WASI',
        'https://github.com/fcoury/huskog',
        [
            (_HUSKOG_CTRL_1, 'Result: 15\nTwice: 8\nErr: Division by zero\n'),
            (_HUSKOG_CTRL_2, 'Bob:90 len=3\n'),
            (_HUSKOG_CTRL_3, 'HELLO HUSK\nhello\nfib6=8 sum=10 parts=3 cast=50\n'),
        ],
        [
            'fn main() {\n    println(missing_var);\n}\n',
            'fn main() {\n    match 42 {\n        1 => println("one")\n    }\n}\n',
        ],
    ),
    'pietra84029': (
        'Pietra',
        'Pietra compile/runtime language (:= vars, const, :: macros & typed functions, if/else, while, make_array/.push/.repr/.end, buffer_*, print) / CPython WASI',
        'https://github.com/pedroGoffi/Pietra',
        [
            (_PIETRA_CTRL_1, 'Factorial of 5 is 120\n'),
            (_PIETRA_CTRL_2, "['Hello', 'World']\nLast: World\nNum=50\n"),
            (_PIETRA_CTRL_3, 'ok-125 6\nhigh 125\nnone-ok\n'),
        ],
        [
            'const K := 10\nK = 20\nprint(K)\n',
            'main :: () {\n    print(undefined_sym)\n}\n',
        ],
    ),
    'halang84029': (
        'halang',
        'HaLang JS-like dynamic language (var, strings +/__add__, prototype methods, if/else, while, for, recursive func, mutable closures, print) / CPython WASI',
        'https://github.com/vincentdchan/halang',
        [
            (_HALANG_CTRL_1, '6\n7\n15\nabc\n'),
            (_HALANG_CTRL_2, '15\n720\n0\n'),
            (_HALANG_CTRL_3, 'Hello world!\n42\n3\n'),
        ],
        [
            'print(missing_ident)\n',
            'var x = 10\nx(5)\n',
        ],
    ),
    'ezcode84029': (
        'ez-code',
        'EZ-code C-like scripting language (def, +=/-=/*=/=, fn/ret, if/elsif/else, while/break/cont, arrays, hashes h{k}, . concat, writeln) / CPython WASI',
        'https://github.com/RodionGork/ez-code',
        [
            (_EZCODE_CTRL_1, 'primes[10] = 29\n'),
            (_EZCODE_CTRL_2, 'pi:30:12\n'),
            (_EZCODE_CTRL_3, 'raw\\nstr|6\nesc\nline\n'),
        ],
        [
            'writeln(not_defined);\n',
            'break;\n',
        ],
    ),
    'humc84029': (
        'HumC',
        'HumC indentation-based C-style language (let with type inference/checks, bounds-checked arrays, fn/->/main, if/elif/else, while, for..in, switch, print) / CPython WASI',
        'https://github.com/qvelop/HumC',
        [
            (_HUMC_CTRL_1, '42\n'),
            (_HUMC_CTRL_2, 'Good\n12\n'),
            (_HUMC_CTRL_3, 'thirty-42\n'),
        ],
        [
            'let arr = [1, 2, 3]\nprint arr[5]\n',
            'let x = 1\nlet x = 2\nprint x\n',
            'let uninit\n',
        ],
    ),
    'loaf84029': (
        'loaf',
        'Loaf Go/Ruby/C-style typed language (nested /* /* */ */ comments, := and var zero-defaults, struct with private fields, ?/! methods, if, println) / CPython WASI',
        'https://github.com/paked/loaf',
        [
            (_LOAF_CTRL_1, 'I am 101! paked\n'),
            (_LOAF_CTRL_2, ' 21\n'),
            (_LOAF_CTRL_3, '60\n'),
        ],
        [
            'struct S { a int private b int }\ns := S{}\nprintln(s.b)\n',
            'println(missing_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84029a.py', k], tests, ref)
