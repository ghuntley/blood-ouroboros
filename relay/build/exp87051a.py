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
            raise ValueError(f'Unsupported control char {o}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_sharp_str(s):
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
        elif c == '$':
            out.append('\\$')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control char {o}')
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


def emit_laszlo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'laszlo87051')


def emit_nara(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nara print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'nara87051')


def emit_sharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'mod app;\n'
        'def main() {\n'
        '    print("' + _escape_sharp_str(left) + D + _escape_sharp_str(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'sharp87051')


wrap = {
    'laszlo87051': emit_laszlo,
    'nara87051': emit_nara,
    'sharp87051': emit_sharp,
}


# --- Laszlo positive controls ---

_LASZLO_CTRL_1 = """\
// Variables, print/println, if/else if/else, for ranges & arrays
println("Hello, world!")
print("Ans=");
println(42);

let temperature = 22;
if temperature > 25 {
    println("hot");
} else if temperature > 15 {
    println("warm");
} else {
    println("cold");
}

let sum = 0;
for i in 1..=4 {
    sum = sum + i;
}
println("sum=" + sum);
"""

_LASZLO_CTRL_2 = """\
// Functions, forward calls from functions, and pass-by-reference vs copy
function main() {
    let a = 10;
    twice_ref(a);
    assert(a == 20);
    println("ref=" + a);
    twice_copy(10);
    println("add=" + add(19, 23));
}

function twice_ref(n: I32) {
    n = n * 2;
}

function twice_copy(n: I32) {
    let n = n;
    n = n * 2;
    println("copy=" + n);
}

function add(lhs: I32, rhs: I32) ~> I32 {
    return lhs + rhs;
}

main();
"""

_LASZLO_CTRL_3 = """\
// While loops, break/continue, arrays, strings, .size/.length, type erasure ?/[?]
function calculate_length(any_array: [?]) ~> I32 {
    return any_array.size;
}

function print_anything(anything: ?) {
    println(anything);
}

let i = 0;
let acc = 0;
while i < 6 {
    i = i + 1;
    if i == 2 {
        continue;
    }
    if i == 5 {
        break;
    }
    acc = acc + i;
}
println("acc=" + acc);

let text = "Laszlo";
assert(text.length == text.size);
let nums = [40, 2];
print_anything(calculate_length(nums));
for k in 0..nums.size {
    println((k + 1) + ". " + nums[k]);
}
for c in "ab" {
    print(c);
}
println();
"""

_LASZLO_CTRL_4 = """\
// Char literals, array concatenation, and wildcard loops
let ch = 'Z';
let combined = [1, 2] + [3];
let ticks = 0;
for _ in 0..3 {
    ticks = ticks + 1;
}
println(ch + ":" + combined.size + ":" + ticks);
"""


# --- Nara positive controls ---

_NARA_CTRL_1 = """\
# Bindings, f-strings, floor division, and boolean precedence
val name = "Nara";
val x = 10;
val y = 3;
print(f"Hello {name}! sum={x + y} fdiv={-7 // 2}");
print(!(1 == 2) && 3 >= 3);
print("con" + "cat");
"""

_NARA_CTRL_2 = """\
# Expression-oriented if/else if/else, lexical blocks, and truthiness
val score = 10;
val label = if score > 50 { "high" } else if score > 5 { "big" } else { "small" };
val blk = { val a = 4; val b = 5; a * b };
val flag = if "" || 0 || [] { "truthy" } else { "falsy" };
print(f"{label}:{blk}:{flag}");
"""

_NARA_CTRL_3 = """\
# Functions, recursion, and for..in range / list
fn double(n) { n + n };
fn fact(n) { if n <= 1 { 1 } else { n * fact(n - 1) } };
print(double(21));
print(fact(5));
for i in range(3) { print(i * i) };
for s in ["a", "b"] { print(f"{s}:{len(s)}") };
"""

_NARA_CTRL_4 = """\
# Closures, range(a, b), and multiline expression continuation
fn make_adder(k) {
    fn inner(v) { k + v };
    inner
};
val add7 = make_adder(7);
val diff = 20
- 5;
print(f"{add7(8)}:{diff}:{len(range(2, 6))}");
"""


# --- SHARP-PROGRAMING-LANGUAGE positive controls ---

_SHARP_CTRL_1 = """\
/* Module header, variables, string concat, interpolation, print/println */
mod app;

def main() {
    x := 10;
    var y = 32;
    name := "Sharp";
    print("Hello ");
    println(name + "!");
    println("sum=${x + y}");
}
"""

_SHARP_CTRL_2 = """\
// Loops: for < N, for var < array, and C-style for(var i = 0; ...)
mod app;

count := 0;
def inc_count() := count++;

def main() {
    for < 4: inc_count();
    nums := { 10, 20, 30 };
    total := 0;
    for i < nums: {
        total += nums[i];
    }
    prod := 1;
    for (var j = 1; j <= 4; j++) {
        prod *= j;
    }
    println("count=${count} total=${total} prod=${prod}");
}
"""

_SHARP_CTRL_3 = """\
// Classes, inheritance (base), mutate class, extension methods, new {...}
mod app;

alias var as Dollar

class Vehicle {
    licensePlate := "";
    wheels := 4;
}

class Truck base Vehicle {
    make := "";
    model := "";
}

mutate class Vehicle {
    tag := "OK";
}

def Vehicle.summary() : string {
    return "${licensePlate}:${wheels}:${tag}";
}

def main() {
    car := new Truck {
        make = "Ford",
        model = "F-150",
        licensePlate = "ZSY"
    };
    veh := new Vehicle {"ABC"};
    price : Dollar = 12;
    println("${car.make}:${car.summary()}|${veh.summary()}|${price}");
}
"""

_SHARP_CTRL_4 = """\
// Lambdas (fn ... := { ... -> (...) ... }), function pointers, and dicts
mod app;

def double(n : int) : int {
    return n * 2;
}

def main() {
    fn dp := double;
    fn sum_sizes := { data : object[] -> (var)
        total := 0;
        for i < data: {
            total += sizeof(data[i]);
        }
        return total;
    };
    days := {
        0 : "Mon",
        1 : "Tue"
    };
    codes := { as <int, string>
        200 : "OK",
        404 : "Missing"
    };
    arr := { 1, 2, 3 };
    println("dp=${dp(21)} sz=${sum_sizes(arr)} d=${days[1]} c=${codes[200]}");
}
"""


SPECS = {
    'laszlo87051': (
        'laszlo',
        'Laszlo imperative/functional language (// comments, let/=, function..~> with Lvalue pass-by-reference and ?/[?] type erasure, if/else if/else, for..in ranges/arrays/strings, while/break/continue/return, assert, .size/.length, print/println) / CPython WASI',
        'https://github.com/mgerhold/laszlo',
        [
            (_LASZLO_CTRL_1, 'Hello, world!\nAns=42\nwarm\nsum=10\n'),
            (_LASZLO_CTRL_2, 'ref=20\ncopy=20\nadd=42\n'),
            (_LASZLO_CTRL_3, 'acc=8\n2\n1. 40\n2. 2\nab\n'),
            (_LASZLO_CTRL_4, 'Z:3:3\n'),
        ],
        [
            'assert(false);\n',
            'function twice(n: I32) { n = n * 2; }\ntwice(10);\n',
            'function clen(a: [?]) ~> I32 { return a.size; }\nprintln(clen("Hello"));\n',
            'let s = "unterminated\n',
        ],
    ),
    'nara87051': (
        'nara',
        'Nara expression-oriented language (# comments, val immutable bindings, ; statement separators, Number/Float/String/Bool/List/Unit, f-strings, // floor div, strict numeric typing, if/else/for/while expressions, fn closures, print/len/range) / CPython WASI',
        'https://github.com/neonid0/nara',
        [
            (_NARA_CTRL_1, 'Hello Nara! sum=13 fdiv=-4\ntrue\nconcat\n'),
            (_NARA_CTRL_2, 'big:20:falsy\n'),
            (_NARA_CTRL_3, '42\n120\n0\n1\n4\na:1\nb:1\n'),
            (_NARA_CTRL_4, '15:15:4\n'),
        ],
        [
            'print(1 + 2.0);\n',
            'val x = 1; x = 2;\n',
            'print(missing_var);\n',
            'print(10 // 0);\n',
        ],
    ),
    'sharp87051': (
        'SHARP-PROGRAMING-LANGUAGE',
        'Sharp OOP/imperative language (mod app, // and /* */ comments, def main/functions/inline :=, var/:=/typed decls, for < N / for x < arr / C-for, class/base/new/mutate class/extension methods, fn lambdas, arrays/dicts, ${expr} interpolation, print/println) / CPython WASI',
        'https://github.com/rohitmaurya-png/SHARP-PROGRAMING-LANGUAGE',
        [
            (_SHARP_CTRL_1, 'Hello Sharp!\nsum=42\n'),
            (_SHARP_CTRL_2, 'count=4 total=60 prod=24\n'),
            (_SHARP_CTRL_3, 'Ford:ZSY:4:OK|ABC:4:OK|12\n'),
            (_SHARP_CTRL_4, 'dp=42 sz=12 d=Tue c=OK\n'),
        ],
        [
            'def main() { println("missing mod"); }\n',
            'mod app;\ndef helper() { println("no main"); }\n',
            'mod app;\ndef main() { println(undeclared_var); }\n',
            'mod app;\ndef main() { println(10 / 0); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87051a.py', k], tests, ref)
