D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_brute(s):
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


def _vyom_chunks(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'char({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def _vyom_concat(parts):
    if not parts:
        return '""'
    while len(parts) > 1:
        nxt = [f'concat({parts[i]},{parts[i + 1]})' for i in range(0, len(parts) - 1, 2)]
        if len(parts) % 2 == 1:
            nxt.append(parts[-1])
        parts = nxt
    return parts[0]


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


# --- Wrappers ---

def emit_brute(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Brute println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() -> void {\n'
        '    println("' + _escape_brute(left) + D + _escape_brute(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'brute88058')


def emit_vyom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('VYOM print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = _vyom_chunks(left) + [f'"{D}"'] + _vyom_chunks(right)
    prog = 'print(' + _vyom_concat(parts) + ')\n'
    return _make_source(raw, prog, 'vyom88058')


wrap = {
    'brute88058': emit_brute,
    'vyom88058': emit_vyom,
}


# --- Positive controls & negative checks ---

_BRUTE_CTRL_1 = """\
// Match, string interpolation, pipeline, and operator sections
fn main() -> void {
    let name = "world";
    match name {
        "world" => println("hello, ${name}!"),
        _       => println("hi anyway"),
    }

    [1, 2, 3, 4, 5]
        |> map(*2)
        |> filter(>4)
        |> println();
}
"""

_BRUTE_CTRL_2 = """\
// Generic struct, constructor, and method dispatch
struct Point<T> {
    x: T,
    y: T,

    pub fn new(x: T, y: T) -> Point<T> {
        Point { x, y }
    }

    pub fn distance_from_origin(this) -> float {
        return ((this.x * this.x + this.y * this.y) as float).sqrt();
    }
}

let p = Point::new(3.0, 4.0);
println("Distance: " + p.distance_from_origin().to_string());
"""

_BRUTE_CTRL_3 = """\
// Result<T, E> error handling, match binding, and lambda pipeline
fn divide(a: int, b: int) -> Result<float, string> {
    if b == 0 {
        return Result::Err("division by zero");
    }
    return Result::Ok(a as float / b as float);
}

match divide(10, 2) {
    Result::Ok(v)  => println("Result: " + v.to_string()),
    Result::Err(e) => println("Error: " + e),
}

match divide(10, 0) {
    Result::Ok(v)  => println("Result: " + v.to_string()),
    Result::Err(e) => println("Error: " + e),
}

let count = "  hello world  "
    |> str_trim
    |> str_uppercase
    |> (s => s + "!")
    |> (s => s.len());
println("len=" + count.to_string());
"""

_BRUTE_CTRL_4 = """\
// For-range loop, mutable variable, and async runtime block_on
async fn compute(n: int) -> int {
    let mut acc = 0;
    for i in 1..=n {
        acc += i * i;
    }
    return acc;
}

fn main() -> void {
    let rt = AsyncRuntime::new();
    let ans = rt.block_on(compute(5));
    println("sum_sq=${ans}");
}
"""


_VYOM_CTRL_1 = """\
# Recursive Fibonacci and range loop
def fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

for i in range(8):
    print(fib(i))
"""

_VYOM_CTRL_2 = """\
# Typed variables, const, C-style for loop, and 1D/2D arrays with zero-fill
const int LIMIT = 4
int a[5] = {10, 20, 30}
int m[2][2]
m[0][1] = 7
m[1][0] = 9

int sum = 0
for (int i = 0; i < len(a); i = i + 1):
    if i == 3:
        continue
    sum = sum + a[i]

print(sum, m[0][1] + m[1][0], LIMIT)
"""

_VYOM_CTRL_3 = """\
# String indexing, ascii/char/concat, logical short-circuit, and elif/else
string s = "Vyom"
int code = ascii(s[0])
string joined = concat(char(code + 1), s)
double half = 7 / 2
int floor_div = 7 // 2

if code == 86 and half > 3.0:
    print(joined, floor_div, half)
elif not 0:
    print("unreachable")
else:
    print("fail")
"""

_VYOM_CTRL_4 = """\
# While loop, break, modulo, and early exit
int x = 10
int acc = 0
while x > 0:
    x = x - 1
    if x % 3 == 0:
        continue
    if x == 2:
        break
    acc = acc + x

print("acc=", acc)
exit(0)
print("after_exit")
"""


SPECS = {
    'brute88058': (
        'brute',
        'Brute statically-typed Rust-implemented language (fn/struct/pub fn/this generics, Result::Ok/Err, match, |> pipelines, => and operator-section lambdas, if/for..in, as casts, ${...} interpolation, println) / CPython WASI',
        'https://github.com/w0wzahh/brute',
        [
            (_BRUTE_CTRL_1, 'hello, world!\n[6, 8, 10]\n'),
            (_BRUTE_CTRL_2, 'Distance: 5\n'),
            (_BRUTE_CTRL_3, 'Result: 5\nError: division by zero\nlen=12\n'),
            (_BRUTE_CTRL_4, 'sum_sq=55\n'),
        ],
        [
            'fn main() -> void {\n    println("unterminated\n}\n',
            'fn main() -> void {\n    println(10 / 0);\n}\n',
            'fn main() -> void {\n    let x = "hi" + 5;\n    println(x);\n}\n',
            'fn main() -> void {\n    println(unknown_var);\n}\n',
        ],
    ),
    'vyom88058': (
        'VYOM',
        'Vyom explicit C-implemented indentation scripting language (int/double/string/const, bounds-checked 1D/2D fixed arrays, // %, and/or/not, if/elif/else, while, C-style & range for, def/return, print/len/ascii/char/concat/exit) / CPython WASI',
        'https://github.com/bharadwajsanket/VYOM',
        [
            (_VYOM_CTRL_1, '0\n1\n1\n2\n3\n5\n8\n13\n'),
            (_VYOM_CTRL_2, '60 16 4\n'),
            (_VYOM_CTRL_3, 'WVyom 3 3.5\n'),
            (_VYOM_CTRL_4, 'acc= 24\n'),
        ],
        [
            'print(10 / 0)\n',
            'int a[3]\nprint(a[5])\n',
            'const int X = 1\nX = 2\n',
            'print(undefined_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88058a.py', k], tests, ref)
