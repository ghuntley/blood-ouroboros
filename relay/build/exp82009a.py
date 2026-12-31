"""Module contract for exp820 lane 09: CTilde, zolt, The-Volodya--, NolQu-L, Plutum."""
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw: str, text: str, k: str) -> Source:
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_dq(s: str, escape_braces: bool = False) -> str:
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif escape_braces and ch == '{':
            out.append('\\{')
        elif escape_braces and ch == '}':
            out.append('\\}')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_ctilde(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'using System;\n'
        'public static class P{[EntryPoint]public static void Main(){'
        f'Console.Write("{_esc_dq(left)}{D}{_esc_dq(right)}");'
        '}}\n'
    )
    return _make_source(raw, code, 'ctilde82009')


def emit_zolt(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zolt print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = (
        'fn main(){\n'
        f'print("{_esc_dq(left, True)}{D}{_esc_dq(right, True)}")\n'
        '}\n'
    )
    return _make_source(raw, code, 'zolt82009')


def emit_volodya(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'fn i32 main(){'
        f'print("{_esc_dq(left)}{D}{_esc_dq(right)}");'
        'return 0;}\n'
    )
    return _make_source(raw, code, 'volodya82009')


def emit_nolqul(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'write("{_esc_dq(left)}{D}{_esc_dq(right)}")\n'
    return _make_source(raw, code, 'nolqul82009')


def emit_plutum(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Plutum print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'print("{_esc_dq(left)}{D}{_esc_dq(right)}");\n'
    return _make_source(raw, code, 'plutum82009')


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP82009@@'
    while tag in t:
        tag += '@'
    res = f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join('{D}'));\n"
    assert res.count(D) == 1 and res.isascii()
    return res


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP82009@@'
    while tag in t:
        tag += '@'
    res = f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, '{D}'), end='')\n"
    assert res.count(D) == 1 and res.isascii()
    return res


wrap = {
    'ctilde82009': emit_ctilde,
    'zolt82009': emit_zolt,
    'volodya82009': emit_volodya,
    'nolqul82009': emit_nolqul,
    'plutum82009': emit_plutum,
}

_CTILDE_CTRL1 = """\
using System;
public sealed class Counter
{
    public int Value;
    public Counter(int value) { Value = value; }
}
public static class Program
{
    private static int Read(Counter counter)
    {
        defer Console.WriteLine("leaving Read");
        if (counter == null) { throw new ArgumentException(); }
        return counter.Value;
    }
    [EntryPoint]
    public static void Main()
    {
        Counter counter = new Counter(42);
        Console.WriteLine(Read(counter));
    }
}
"""

_CTILDE_CTRL2 = """\
using System;
public delegate double Transform(double value);
public static class Program
{
    [EntryPoint]
    public static void Main()
    {
        double offset = 0.5d;
        Transform adjust = [offset] value => Math.Sqrt(value) + offset;
        rune marker = r'C';
        Console.Write(marker);
        Console.Write(": ");
        Console.WriteLine(adjust(9.0d));
    }
}
"""

_CTILDE_CTRL3 = """\
using System;
using System.Simd;
public static class Program
{
    [EntryPoint]
    public static void Main()
    {
        F32x4 values = F32x4.Create(1.0f, 2.0f, 3.0f, 4.0f);
        F32x4 result = values * F32x4.Splat(2.0f);
        int sum = 0;
        for (int i = 1; i <= 5; i = i + 1) { sum += i; }
        Console.Write(result.GetLane<3>());
        Console.Write(",");
        Console.WriteLine(sum);
    }
}
"""

_ZOLT_CTRL1 = """\
struct User {
    name: string
    age: int = 18

    fn greet(self) -> string {
        return "hi, I'm {self.name}"
    }
}

fn main() {
    const users = [User { name: "Sam", age: 24 }, User { name: "Kim" }]
    let total = 0
    for user in users {
        total += user.age
    }
    print(users[0].greet(), total)
    print(users.filter((user) => user.age > 20).map((user) => user.name))

    const ages = {"sam": 24}
    ages["kim"] = 18
    print(ages["kim"] ?? 0)
}
"""

_ZOLT_CTRL2 = """\
enum Shape {
    circle(float)
    rect(float, float)
}

fn area(shape: Shape) -> float {
    return match shape {
        circle(r) => 3.14 * r * r
        rect(width, height) => width * height
    }
}

fn parse_age(text: string) -> int! {
    const age = try text.to_int().or_error("not a number")
    if age < 0 {
        return error("nobody is that young")
    }
    return age
}

fn main() {
    print(area(Shape.rect(2, 3)))
    match parse_age("12x") {
        ok(age) => print(age)
        err(reason) => print("sorry: {reason}")
    }
    print(parse_age("30") ?? 0)
}
"""

_ZOLT_CTRL3 = """\
fn fib(n: int) -> int {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

fn main() {
    const items = [1, 2, 3]
    print(attempt(() => items[7]) ?? 99)
    print(fib(9))
}
"""

_VOLODYA_CTRL1 = """\
fn u32 char(text: string[]) {
    return text[0];
}

fn i32 main() {
    string[12] buffer;
    string[2] current = "1";

    for (i32 i = 0; i < 11; i = i + 1) {
        buffer[i] = char(current);
        current[0] = current[0] + (u32)1;
    }

    buffer[11] = (u32)0;
    print(buffer, "\\n");

    return 0;
}
"""

_VOLODYA_CTRL2 = """\
fn i64 fact(n: i64) {
    if (n <= (i64)1) {
        return (i64)1;
    }
    return n * fact(n - (i64)1);
}

fn i32 main() {
    i32 acc = 0;
    i32 k = 1;
    while (k < 10) {
        if (k == 5) {
            break;
        }
        acc = acc + k;
        k = k + 1;
    }
    print("sum=", acc, " fact6=", fact((i64)6), "\\n");
    return 0;
}
"""

_VOLODYA_CTRL3 = """\
struct Pair {
    i32 a;
    i32 b;
}

fn i32 main() {
    Pair p;
    p.a = 17;
    p.b = 25;
    bool ok = (p.a < p.b) && (p.a + p.b == 42);
    print(ok, ":", p.a * 2 - p.b, "\\n");
    return 0;
}
"""

_NOLQUL_CTRL1 = """\
func fact(n) {
    if n == 0 {
        return 1
    }
    return n * fact(n - 1)
}

print fact(5)
"""

_NOLQUL_CTRL2 = """\
fn step(x: i64) -> i64 {
    let i = 0
    let acc = 0
    while i < x {
        i = i + 1
        if (i % 2) == 0 {
            continue
        }
        acc = acc + i
        if acc > 10 {
            break
        }
    }
    return acc
}

fn main() -> i64 {
    let a = ((1 << 5) | 3) & ~1
    let b = (-17) % 5
    let c = not (a == 0) and (b < 0)
    print step(10)
    print a + b + c
    return 0
}
"""

_NOLQUL_CTRL3 = """\
fn main() -> i64 {
    let n = write("NQL:")
    print n * 10 + 1
    return 0
}
"""

_PLUTUM_CTRL1 = """\
fn outer() {
    let x = 7;
    fn inner(y) {
        return x * y;
    }
    return inner;
}

let mul7 = outer();
print(mul7(6));
"""

_PLUTUM_CTRL2 = """\
enum Color {
    RED,
    GREEN,
    BLUE
}

let l2 = [10, 20, 30];
l2[1] = 25;
let m2 = {1: "one", 2: "two"};
m2[2] = "changed";
let c = Color.GREEN;
match c: {
    Color.RED => print("red");,
    Color.GREEN => {
        let score = l2[1] + 5;
        print(score > 20 ? m2[2] : "low");
    },
    _ => print("other");,
}
"""

_PLUTUM_CTRL3 = """\
let a = 1;
let b = ++a;
let c = a++;
let add = fn (x, y) {
    return x + y;
};
if a > 2: {
    echo add(b, c);
} else {
    echo 0;
}
"""

SPECS = {
    'ctilde82009': (
        'CTilde',
        'C#-style systems language with ARC, defer, lambdas, F32x4, and Console.Write / CPython WASI',
        'https://github.com/sbarisic/CTilde',
        [
            (_CTILDE_CTRL1, 'leaving Read\n42\n'),
            (_CTILDE_CTRL2, 'C: 3.5\n'),
            (_CTILDE_CTRL3, '8,15\n'),
            (emit_ctilde('a"b\\c\td\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\td\nZ'),
        ],
        [
            'using System;\npublic static class P{[EntryPoint]public static void Main(){Console.Write("unterminated);}}\n',
            'using System;\npublic static class P{public static void Helper(){}}\n',
            'using System;\npublic static class P{[EntryPoint]public static void Main(){throw new Exception();}}\n',
            'using System;\npublic static class P{[EntryPoint]public static void Main(){int x = 1 / 0;}}\n',
        ],
    ),
    'zolt82009': (
        'zolt',
        'Statically typed language with no null, error types, match, and string interpolation / CPython WASI',
        'https://github.com/x7/zolt',
        [
            (_ZOLT_CTRL1, "hi, I'm Sam 42\n[Sam]\n18\n"),
            (_ZOLT_CTRL2, '6\nsorry: not a number\n30\n'),
            (_ZOLT_CTRL3, '99\n34\n'),
            (emit_zolt('a"b\\c{d}\t\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{d}\t\nZ\n'),
        ],
        [
            'fn main() {\n    print("unterminated\n}\n',
            'fn main() {\n    const items = [1, 2]\n    print(items[9])\n}\n',
            'fn helper() {\n    print(1)\n}\n',
            'fn fail() -> int! { return error("boom") }\nfn main() {\n    const x = try fail()\n}\n',
        ],
    ),
    'volodya82009': (
        'The-Volodya--',
        'Volodya-- statically typed procedural language with structs, string[N], and variadic print / CPython WASI',
        'https://github.com/nojura1/The-Volodya--',
        [
            (_VOLODYA_CTRL1, '123456789:;\n'),
            (_VOLODYA_CTRL2, 'sum=10 fact6=720\n'),
            (_VOLODYA_CTRL3, 'true:9\n'),
            (emit_volodya('a"b\\c\td\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\td\nZ'),
        ],
        [
            'fn i32 main() {\n    i32 x;\n    print(x);\n    return 0;\n}\n',
            'fn i32 helper() { return 1; }\n',
            'fn i32 main() {\n    print("missing semi")\n    return 0;\n}\n',
            'fn i32 main() {\n    i32 z = 1 / 0;\n    return 0;\n}\n',
        ],
    ),
    'nolqul82009': (
        'NolQu-L',
        'Auditable systems language with func/fn, checked i64 ops, print, and write(bytes) / CPython WASI',
        'https://github.com/NolQuDev/NolQu-L',
        [
            (_NOLQUL_CTRL1, '120\n'),
            (_NOLQUL_CTRL2, '16\n33\n'),
            (_NOLQUL_CTRL3, 'NQL:41\n'),
            (emit_nolqul('a"b\\c\td\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\td\nZ'),
        ],
        [
            'print 10 / 0\n',
            'print 1 << 64\n',
            'func broken() {\n',
            'print undefined_var\n',
        ],
    ),
    'plutum82009': (
        'Plutum',
        'Dynamically typed language with closures, lists, maps, enum/match, and print/echo / CPython WASI',
        'https://github.com/plu7o/Plutum',
        [
            (_PLUTUM_CTRL1, '42\n'),
            (_PLUTUM_CTRL2, 'changed\n'),
            (_PLUTUM_CTRL3, '4\n'),
            (emit_plutum('a"b\\c\td\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\td\nZ\n'),
        ],
        [
            'let x = 1 / 0;\n',
            'print(missing_name);\n',
            'exit(1);\n',
            'let y = "unterminated;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82009a.py', k], tests, ref)
