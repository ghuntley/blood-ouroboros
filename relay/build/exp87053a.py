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


def emit_brainfix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'include "std.bfx"\n'
        'function main() {\n'
        '    prints("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'brainfix87053')


def emit_calang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'calang87053')


def emit_thunder(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Thunder_Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'thunder87053')


wrap = {
    'brainfix87053': emit_brainfix,
    'calang87053': emit_calang,
    'thunder87053': emit_thunder,
}


# --- Positive controls & negative checks ---

_BFX_CTRL_1 = """\
// Constants, arrays, range-for by reference, and std.bfx IO
include "std.bfx"
const SIZE = 4;

function main() {
    println("Hello, World!");
    let [] arr = #[SIZE, 7];
    for (let &x : arr)
        ++x;
    for (let i = 0; i != sizeof(arr); ++i) {
        printd(arr[i]);
        if (i + 1 != sizeof(arr))
            prints(",");
    }
    endl();
}
"""

_BFX_CTRL_2 = """\
/* Structs, nested structs, overloading by arity, and ref vs value params */
include "std.bfx"

struct Vec3 {
    x, y, z;
};

struct Particle {
    [struct Vec3] pos, [struct Vec3] vel;
    id;
};

function bestNumber(x) {
    printd(x);
    println(" is best");
}

function bestNumber() {
    bestNumber(42);
}

function bump(&v) {
    v.x += 5;
}

function main() {
    let [struct Particle] p;
    p.id = 9;
    p.pos = Vec3{1, 2, 3};
    p.vel = Vec3{4, 5, 6};
    bump(p.pos);
    printc('(');
    printd(p.pos.x); prints(",");
    printd(p.vel.z); prints(",");
    printd(sizeof(p));
    prints(")\\n");
    bestNumber();
    bestNumber(69);
}
"""

_BFX_CTRL_3 = """\
// Return variables, div-mod / mod-div, non-short-circuit &&/||, and switch
include "std.bfx"

function z = bar(x, y) {
    let z = x + y;
}

function b = trace(tag, res) {
    prints(tag);
    let b = res;
}

function main() {
    let x = 42;
    let y = 5;
    let r = (x /=% y);
    printd(x); prints(":"); printd(r); endl();

    let a = 42;
    let q = (a %=/ 5);
    printd(a); prints(":"); printd(q); endl();

    let c1 = trace("A", false) && trace("B", true);
    endl();
    printd(c1); endl();

    let s = bar(10, 12);
    switch (s) {
        case 20: println("twenty");
        case 22: println("twentytwo");
        default: println("other");
    }
}
"""

_BFX_CTRL_4 = """\
// Global variables, for*/while*, continue, break, and power ^
include "std.bfx"

global g;
global [3]vec;

function init() {
    g = 2 ^ 5;
    vec = #(10, 20, 30);
}

function main() {
    init();
    printd(g); endl();
    for* (let i = 0; i != 6; ++i) {
        if (i == 2)
            continue;
        if (i == 5)
            break;
        printd(i);
    }
    endl();
    let k = 0;
    while* (k < 3) {
        printd(vec[k]);
        prints(" ");
        ++k;
    }
    endl();
}
"""

_CA_CTRL_1 = """\
// Basic CA main, variables, functions, print and dbgprint
fn add(a: i32, b: i32) -> i32 {
    return a + b;
}

fn main() {
    let greeting = "Hello, CA!\\n";
    print(greeting);
    let sum = add(19, 23);
    print "sum=";
    dbgprint(sum);
}
"""

_CA_CTRL_2 = """\
// Struct, impl, extern fn printf, typeof, and dbgprinttype
extern fn printf(fmt: *char, ...) -> i32;

fn fibonacci_at(index: i32) -> u64 {
    if (index == 0 || index == 1) {
        return 1;
    }
    let a = 1u64;
    let b = 1u64;
    let c = 0;
    let t = 0u64;
    index -= 1;
    while (c < index) {
        t = a;
        a = b;
        b = t + a;
        c = c + 1;
    }
    return b;
}

struct Integer {
    value: i64
}

impl Integer {
    fn new(value: i64) -> Integer {
        return Integer {value};
    }

    fn fibonacci(self) -> u64 {
        return fibonacci_at(self->value as i32);
    }
}

fn main() -> i32 {
    let f10 = fibonacci_at(10);
    printf("fib10=%llu\\n", f10);
    dbgprinttype(typeof(f10));
    let v1 = Integer::new(12);
    printf("fib12=%llu\\n", v1.fibonacci());
    dbgprinttype(typeof(v1));
    return 0;
}
"""

_CA_CTRL_3 = """\
// Binary literals, __zero_init__, for..in range, box/drop, and casts
fn main() {
    let mask = 0b1010;
    let flags = 0b0101;
    let z = __zero_init__;
    let acc = box z;
    for i in 1..5 {
        acc += i;
    }
    let combined = (mask + flags) as i32;
    print("combined=");
    dbgprint(combined);
    print("acc=");
    dbgprint(acc);
    drop acc;
}
"""

_CA_CTRL_4 = """\
// Arrays, indexing, mutation, break/continue, and logical operators
fn main() {
    let arr = [10, 20, 30, 40];
    arr[2] = arr[0] + arr[1] + 5;
    let total = 0;
    for x in arr {
        if (x == 20) {
            continue;
        }
        if (x > 35 && !(x == 99)) {
            break;
        }
        total += x;
    }
    print("total=");
    dbgprint(total);
}
"""

_TH_CTRL_1 = """\
# Comments, types, arithmetic, and logical ops
/* multiline
   comment */
print("Hello World!");
const int base = 17;
int rem = base % 5;
int quot = base // 5;
bool ok = (quot == 3) and (rem == 2) and not False;
print(quot, rem, ok);
"""

_TH_CTRL_2 = """\
# Fibonacci with tuple assignment and postfix decrement
int fib(int n){
    if (n == 1 or n == 2){
        return 1;
    }
    int a = 1, b = 1;
    while (n > 2){
        tuple(a, b) = (b, a+b);
        n--;
    }
    return b;
}
print(fib(1), fib(2), fib(7));
"""

_TH_CTRL_3 = """\
# Arrays passed by pointer and range for loop
int[] l = new(int, 6);
int[] changeArray(int[] l_temp){
  for (const i : [0..6]){
    l_temp[i] = 10*i;
  }
  return l_temp;
}
changeArray(l);
print(l);
"""

_TH_CTRL_4 = """\
# Nested functions, tuples, compound assignments, and string concat
<<int, string>> makePair(int k, string s){
    int scale = 3;
    int mul(int v){
        return v * scale;
    }
    string label = s;
    label += "!";
    return (mul(k), label);
}
<<int, string>> p = makePair(4, "ok");
print(p);
"""


SPECS = {
    'brainfix87053': (
        'brainfix',
        'BrainFix C/JS-style imperative/structured language compiled to Brainfuck (include "std.bfx", function/return-var, overloading by arity, & ref vs value params, no recursion, let/const/global/struct, #{}/#[]/#() arrays, sizeof, if/else/switch, for/for*/while/while*, range-for, break/continue/return, ++/--/^//=%/%=/, non-short-circuit &&/||, prints/println/printd/printc/endl, // and /* */ comments) / CPython WASI',
        'https://github.com/jorenheit/brainfix',
        [
            (_BFX_CTRL_1, 'Hello, World!\n8,8,8,8\n'),
            (_BFX_CTRL_2, '(6,6,7)\n42 is best\n69 is best\n'),
            (_BFX_CTRL_3, '8:2\n2:8\nAB\n0\ntwentytwo\n'),
            (_BFX_CTRL_4, '32\n0134\n10 20 30 \n'),
        ],
        [
            'include "std.bfx"\nfunction f(n) { f(n); }\nfunction main() { f(1); }\n',
            'include "std.bfx"\nfunction main() { let x = -5; }\n',
            'include "std.bfx"\nfunction main() { printd(missing_var); }\n',
            'include "std.bfx"\nfunction main() { let [] a = #{1, 2}; a[5] = 3; }\n',
            'include "std.bfx"\nfunction helper() { println("no main"); }\n',
        ],
    ),
    'calang87053': (
        'ca-lang',
        'CA statically-typed Rust/C-inspired LLVM language (fn/extern fn printf, struct/impl, self->field, let with type inference, typed/binary integer literals, __zero_init__, as casts, typeof/dbgprinttype, if/else, while, for..in, print/dbgprint, // comments) / CPython WASI',
        'https://github.com/zuojianfa/ca-lang',
        [
            (_CA_CTRL_1, 'Hello, CA!\nsum=42\n'),
            (_CA_CTRL_2, 'fib10=89\nsize = 8, type: t:u64\nfib12=233\nsize = 8, type: t:{Integer;value:i64}\n'),
            (_CA_CTRL_3, 'combined=15\nacc=10\n'),
            (_CA_CTRL_4, 'total=45\n'),
        ],
        [
            'fn helper() { print("no main"); }\n',
            'fn main() { let x = missing_var; }\n',
            'fn main() { let x = 10 / 0; }\n',
            'struct S { a: i32 }\nfn main() { let s = S { a: 1 }; dbgprint(s.b); }\n',
            'fn main() { if (true) { print("unclosed"); }\n',
        ],
    ),
    'thunder87053': (
        'Thunder_Language',
        'Thunder statically-typed imperative language (int/string/bool/none/Type[]/<<...>> tuples, const, new(type, size), nested functions, tuple(a, b) = (b, a+b), if/else, while, for..in [a..b], // integer division, and/or/not, print, # and /* */ comments) / CPython WASI',
        'https://github.com/flail1123/Thunder_Language',
        [
            (_TH_CTRL_1, 'Hello World!\n3 2 True\n'),
            (_TH_CTRL_2, '1 1 13\n'),
            (_TH_CTRL_3, '[0,10,20,30,40,50]\n'),
            (_TH_CTRL_4, '(12, ok!)\n'),
        ],
        [
            'int x = "wrong type";\nprint(x);\n',
            'const int c = 10;\nc = 20;\n',
            'int f(int n) { return "bad"; }\nprint(f(1));\n',
            'int f(int n) { return n; }\nprint(f("bad"));\n',
            'int x = 1 // 0;\nprint(x);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87053a.py', k], tests, ref)
