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


def emit_lemur(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'lemur84051')


def emit_rapter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern fn printf(format: *char, ...) -> int;\n'
        'fn main() -> int {\n'
        '    printf("%s", "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rapter84051')


def emit_pigeon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pigeon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'prinltn("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pigeon84051')


wrap = {
    'lemur84051': emit_lemur,
    'rapter84051': emit_rapter,
    'pigeon84051': emit_pigeon,
}


_LEMUR_CTRL_1 = """\
// Lemur variables, const, assignment ops, prefix/postfix ++/--
const base = 3;
let number = 7;
number = 8;
let old = number++;
let nxt = ++number;
number += base;
println(old, nxt, number);

/* Multi-line
   comment test */
let s = "Helo World";
println(s[0], s[5], len(s));
println("ab" < "ac" && 4 <= 4 && !(3 > 5 || false));
"""

_LEMUR_CTRL_2 = """\
// Closures, named functions with default arguments, and recursion
function increment(x, inc = 1) {
    return x + inc;
}

const fibonacci = function(x) {
    if (x == 0) { return 0; }
    if (x == 1) { return 1; }
    fibonacci(x - 1) + fibonacci(x - 2);
};

let makeAdder = function(a) {
    return function(b) { a + b; };
};
let add10 = makeAdder(10);

println(increment(6));
println(increment(6, 2));
println(fibonacci(10));
println(add10(25));
"""

_LEMUR_CTRL_3 = """\
// While loop, arrays, hashes, and builtins
let i = 3;
while (i > 0) {
    println(i);
    i--;
}

let arr = [3, 6, 9];
let arr2 = push(arr, 12);
println(first(arr2), last(arr2), len(rest(arr2)));

let h = {"name": "Mark", "age": 12};
println(h["name"], h["missing"]);
"""

_LEMUR_CTRL_4 = """\
// Early return from while loop inside function and string concat
function find_first_over(limit) {
    let n = 1;
    let acc = 0;
    while (n <= 10) {
        acc += n;
        if (acc > limit) {
            return n;
        }
        n++;
    }
    return -1;
}

print("idx=");
println(find_first_over(12));
println(10 / 3, 2 - 9);
"""


_RAPTER_CTRL_1 = """\
// Rapter-Lang recursion and for-range loop
extern fn printf(format: *char, ...) -> int;

fn fibonacci(n: int) -> int {
    if n <= 1 {
        return n;
    }
    return fibonacci(n - 1) + fibonacci(n - 2);
}

fn main() -> int {
    let n = 7;
    for i : 0..n {
        let fib = fibonacci(i);
        printf("fib(%d)=%d\\n", i, fib);
    }
    return 0;
}
"""

_RAPTER_CTRL_2 = """\
// Structs and nested field access
extern fn printf(format: *char, ...) -> int;

struct Point {
    x: int,
    y: int
}

struct Rectangle {
    top_left: Point,
    width: int,
    height: int
}

fn area(rect: Rectangle) -> int {
    return rect.width * rect.height;
}

fn main() -> int {
    let rect = Rectangle {
        top_left: Point { x: 3, y: 4 },
        width: 10,
        height: 20
    };
    let a = area(rect);
    printf("origin=(%d,%d) area=%d\\n", rect.top_left.x, rect.top_left.y, a);
    return 0;
}
"""

_RAPTER_CTRL_3 = """\
// Match expressions and error propagation (?)
extern fn printf(format: *char, ...) -> int;

fn half_even(n: int) -> Result<int, string> {
    if n % 2 != 0 {
        return Result::Err("odd");
    }
    return Result::Ok(n / 2);
}

fn quarter_even(n: int) -> Result<int, string> {
    let h = half_even(n)?;
    let q = half_even(h)?;
    return Result::Ok(q);
}

fn report(r: Result<int, string>) {
    match r {
        Result::Ok(value) => printf("ok:%d\\n", value),
        Result::Err(msg) => printf("err:%s\\n", msg),
    }
}

fn main() -> int {
    report(quarter_even(20));
    report(quarter_even(10));
    return 0;
}
"""

_RAPTER_CTRL_4 = """\
// While loop, ternary, pointers with new/delete, and Option
extern fn printf(format: *char, ...) -> int;

fn main() -> int {
    let p = new 42;
    let sum = 0;
    let k = 1;
    while k <= 5 {
        sum = sum + k;
        k = k + 1;
    }
    let tag = sum > 10 ? "big" : "small";
    printf("ptr=%d sum=%d tag=%s\\n", *p, sum, tag);
    delete p;
    return 0;
}
"""


_PIGEON_CTRL_1 = """\
// Pigeon datatypes, let/const, operators, and prinltn
let age = 12
const name = "duck"
age = 13
age += 2
age -= 1
age *= 2
age /= 4
let before = age++
let after = ++age

let greeting = format("Hello {}!", name)
prinltn(greeting, before, after)

let arr = [1, "duck", true]
append(arr, null)
let info = {name: 'pigeon', count: 4}
prinltn(len(arr), info.name, type(info), type(true))
"""

_PIGEON_CTRL_2 = """\
// Functions, anonymous fn, while loop, and README square algorithm
fn square(num) {
    let result = num
    while num > 0 {
        num--
        result += num
    }
    return result
}

let combine = fn (a, b) {
    return a + "-" + to_string(b)
}

prinltn(square(4), square(5))
prinltn(combine("sq", square(3)))
"""

_PIGEON_CTRL_3 = """\
// For loop, break/continue, if/else if/else, and multiline backtick string
let acc = 0
for let i = 0; i < 10; i++ {
    if i == 2 {
        continue
    } else if i == 7 {
        break
    } else {
        acc += i
    }
}

let ml = `line1
line2`
prinltn(acc)
prinltn(ml)
"""

_PIGEON_CTRL_4 = """\
// Conversions and logical operators
let n = to_number("25")
let f = to_number("2.5")
let ok = to_boolean("yes") && !to_boolean(0)
if ok && (n > 20 || false) {
    prinltn(n * f, to_string(ok))
}
"""


SPECS = {
    'lemur84051': (
        'lemur',
        'Lemur dynamically-typed language (let/const, reassignment, +=/-=/*=/ /=, ++/--, while, closures & default-arg functions, string indexing/cmp, arrays/hashes, print/println) / CPython WASI',
        'https://github.com/rhwilr/lemur',
        [
            (_LEMUR_CTRL_1, '8 10 13\nH W 10\ntrue\n'),
            (_LEMUR_CTRL_2, '7\n8\n55\n35\n'),
            (_LEMUR_CTRL_3, '3\n2\n1\n3 12 3\nMark null\n'),
            (_LEMUR_CTRL_4, 'idx=5\n3 -7\n'),
        ],
        [
            'const x = 5;\nx = 6;\n',
            'y = 10;\n',
            'let a = 1 / 0;\n',
        ],
    ),
    'rapter84051': (
        'Rapter-Lang',
        'Rapter statically-typed self-hosted systems language (extern fn printf, fn main, struct, match, Option/Result, ?, for .., while, new/delete) / CPython WASI',
        'https://github.com/Rapter-Lang/Rapter-Lang',
        [
            (_RAPTER_CTRL_1, 'fib(0)=0\nfib(1)=1\nfib(2)=1\nfib(3)=2\nfib(4)=3\nfib(5)=5\nfib(6)=8\n'),
            (_RAPTER_CTRL_2, 'origin=(3,4) area=200\n'),
            (_RAPTER_CTRL_3, 'ok:5\nerr:odd\n'),
            (_RAPTER_CTRL_4, 'ptr=42 sum=15 tag=big\n'),
        ],
        [
            'fn main() -> int {\n    let x: int = "bad";\n    return 0;\n}\n',
            'fn helper() -> int { return 1; }\n',
            'extern fn printf(format: *char, ...) -> int;\nfn main() -> int {\n    let x = 10 / 0;\n    return x;\n}\n',
        ],
    ),
    'pigeon84051': (
        'pigeon',
        'Pigeon dynamically-typed imperative language (let/const, fn/anonymous fn, while/for, break/continue, arrays/maps, multi-line strings, prinltn, format) / CPython WASI',
        'https://github.com/duckdoe/pigeon',
        [
            (_PIGEON_CTRL_1, 'Hello duck! 7 9\n4 pigeon map boolean\n'),
            (_PIGEON_CTRL_2, '10 15\nsq-6\n'),
            (_PIGEON_CTRL_3, '19\nline1\nline2\n'),
            (_PIGEON_CTRL_4, '62.5 true\n'),
        ],
        [
            'const name = "duck"\nname = "jumper"\n',
            'missing = 1\n',
            'let x = to_number("notanumber")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84051a.py', k], tests, ref)
