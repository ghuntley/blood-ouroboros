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


def emit_kryndel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kryndel wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() -> Nil {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'kryndel87020')


def emit_argonaut(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'proc main() {\n'
        '    print("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
        'main();\n'
    )
    return _make_source(raw, prog, 'argonaut87020')


wrap = {
    'kryndel87020': emit_kryndel,
    'argonaut87020': emit_argonaut,
}


# --- Positive controls & negative checks ---

_KRY_CTRL_1 = """\
// Forward call before declaration, recursion, and default params
let answer: Int = factorial(6)
println("factorial = " + str(answer))
println(greet("Ada"))
println(greet("Ada", "Hi"))

fn factorial(n: Int) -> Int {
    if n <= 1 {
        return 1
    }
    return n * factorial(n - 1)
}

fn greet(name: String, greeting: String = "Hello") -> String {
    return greeting + ", " + name
}
"""

_KRY_CTRL_2 = """\
// Tail recursion trampoline, negative slicing, and string_format
fn sum_tail(n: Int, acc: Int = 0) -> Int {
    if n <= 0 {
        return acc
    }
    return sum_tail(n - 1, acc + n)
}

fn main() -> Nil {
    let total: Int = sum_tail(5000)
    let sub: String = string_slice("Kryndel!", 1, -1)
    let nums: Array[Int] = [10, 20, 30, 40]
    let sliced: Array[Int] = array_slice_range(nums, 1, -1)
    let pairs: Array[Any] = array_zip(array_indices(sliced), sliced)
    println(string_format("sum={} sub={{{}}} pairs={}", total, sub, pairs))
}
"""

_KRY_CTRL_3_FIXED = """\
// Overloads, structs, enums, const, and loops
const LIMIT: Int = 3

enum Mode {
    Fast,
    Safe,
}

struct Point {
    x: Int
    y: Int = 10
}

fn describe(v: Int) -> String {
    return "int:" + str(v)
}

fn describe(v: String) -> String {
    return "str:" + v
}

fn loop_sum(limit: Int) -> Int {
    let total: Int = 0
    for n in [1, 2, 3, 4, 5] {
        if n == 2 {
            continue
        }
        if n > limit {
            break
        }
        println(describe(n) + " " + describe("ok"))
    }
    return total
}

fn main() -> Nil {
    let p: Point = Point { x: 4 }
    loop_sum(LIMIT)
    println("pt=" + str(p.x + p.y) + " same=" + str(Mode.Fast == Mode.Fast))
}
"""

_KRY_CTRL_4 = """\
import "crypto"

fn main() -> Nil {
    let msg: Bytes = string_to_bytes("hello from Kryndel")
    let digest: String = sha256_hex(msg)
    let b64: String = base64url_encode(string_to_bytes("Kryndel!"))
    let dec: Bytes = base64url_decode(b64)
    let eq: Bool = crypto_constant_time_equal(dec, string_to_bytes("Kryndel!"))
    println(digest)
    println(b64 + ":" + str(eq))
}
"""

_ARG_CTRL_1 = """\
// Recursive fibonacci and procedure call
func fibonacci(num : int) -> int {
    if (num <= 1) { return num; }
    return fibonacci(num - 1) + fibonacci(num - 2);
}

proc main() {
    var num : int := 8;
    print("fibonacci(%d) = %d\\n", num, fibonacci(num));
}

main();
"""

_ARG_CTRL_2 = """\
// Loops, break/continue, := assignment, and ++/--
proc main() {
    var sum : int := 0;
    var i : int := 0;
    while (i < 6) {
        i++;
        if (i == 3) {
            continue;
        }
        if (i == 6) {
            break;
        }
        sum := sum + i;
    }
    for (var j : int := 1; j <= 4; ++j) {
        sum := sum + j;
    }
    var k : int := 10;
    var pre : int := --k;
    var post : int := k--;
    print("sum=%d pre=%d post=%d k=%d\\n", sum, pre, post, k);
}

main();
"""

_ARG_CTRL_3 = """\
// Nested functions, lexical scope, structs, and custom-range / 2D arrays
struct Pair {
    var a : int;
    var b : int;
}

proc main() {
    var base : int := 100;
    func add_base(x : int) -> int {
        return base + x;
    }
    var arr : int[1..3];
    arr[1] := 10;
    arr[2] := 20;
    arr[3] := 30;
    var grid : int[2][2];
    grid[0][1] := 7;
    grid[1][0] := 8;
    var p : Pair;
    p.a := add_base(arr[2]);
    p.b := grid[0][1] + grid[1][0];
    print("pa=%d pb=%d sum3=%d\\n", p.a, p.b, arr[1] + arr[2] + arr[3]);
}

main();
"""

_ARG_CTRL_4 = """\
// Arithmetic, logic, float, char, and format specifiers
func clamp(v : int, lo : int, hi : int) -> int {
    if (v < lo) {
        return lo;
    } else if (v > hi) {
        return hi;
    } else {
        return v;
    }
}

proc main() {
    var f : float := 7.5;
    var c : char := 'A';
    var ok : bool := (10 > 3) && !(false || (2 == 5));
    var r : int := (17 % 5) + (9 / 2);
    print("c=%c f=%f r=%d clamp=%d ok=%d %%\\n", c, f, r, clamp(25, 0, 12), ok);
}

main();
"""


SPECS = {
    'kryndel87020': (
        'Kryndel',
        'Kryndel statically-checked procedural/functional language (fn/let/const/struct/enum/if-else/while/for/default params/overloads/tail recursion/println/crypto/string_format) / CPython WASI',
        'https://github.com/Xyraniz/Kryndel',
        [
            (_KRY_CTRL_1, 'factorial = 720\nHello, Ada\nHi, Ada\n'),
            (_KRY_CTRL_2, 'sum=12502500 sub={ryndel} pairs=[[0, 20], [1, 30]]\n'),
            (_KRY_CTRL_3_FIXED, 'int:1 str:ok\nint:3 str:ok\npt=14 same=true\n'),
            (
                _KRY_CTRL_4,
                '07dfd4d6c5dbf3a2ad9bf62f27267c532ecf4fcc69489d15b4f2074d500709fb\nS3J5bmRlbCE:true\n',
            ),
        ],
        [
            'fn bad(a: Int = 1, b: Int) -> Int {\n    return a + b\n}\nfn main() -> Nil {\n    println("x")\n}\n',
            'fn main() -> Nil {\n    let x: Int = 1\n    x = 2\n}\n',
            'fn main() -> Nil {\n    println("val=" + 42)\n}\n',
            'fn main() -> Nil {\n    println(missing)\n}\n',
        ],
    ),
    'argonaut87020': (
        'Argonaut',
        'Argonaut statically-typed procedural language (func/proc/var/struct/arrays/:=/++/--/if-else/while/for/nested funcs/print %d/%f/%c/%s) / CPython WASI',
        'https://github.com/zestones/Argonaut',
        [
            (_ARG_CTRL_1, 'fibonacci(8) = 21\n'),
            (_ARG_CTRL_2, 'sum=22 pre=9 post=9 k=8\n'),
            (_ARG_CTRL_3, 'pa=120 pb=15 sum3=60\n'),
            (_ARG_CTRL_4, 'c=A f=7.5 r=6 clamp=12 ok=1 %\n'),
        ],
        [
            'proc main() { var x : int = 1; }\nmain();\n',
            '/* unsupported multiline */\nproc main() { print("hi\\n"); }\nmain();\n',
            'proc bad() { return 1; }\nbad();\n',
            'proc main() { print("%d\\n", nope); }\nmain();\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87020a.py', k], tests, ref)
