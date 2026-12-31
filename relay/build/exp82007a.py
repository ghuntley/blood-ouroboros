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


def _escape_single(s):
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
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_rim(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rim wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'val main = builtIn.js.console.log "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'rim82007')


def emit_compost(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Compost wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'lets\n'
        '    Main: String\n'
        "        '" + _escape_single(left) + D + _escape_single(right) + "'\n"
    )
    return _make_source(raw, prog, 'compost82007')


def emit_uu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'uu82007')


def emit_mort(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mort wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() -> int {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mort82007')


def emit_interex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('InterpretedExpression wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'System.Console.WriteLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'interex82007')


wrap = {
    'rim82007': emit_rim,
    'compost82007': emit_compost,
    'uu82007': emit_uu,
    'mort82007': emit_mort,
    'interex82007': emit_interex,
}


# --- Positive controls & negative checks ---

_RIM_CTRL_1 = """\
# nested modules and let..in #
val fullPrice =
    let
        mod basket where
            val banana = 100
            val apple = 75
    in
        basket.banana + basket.apple

let
    mod prices where
        mod gadgets where
            val laptop = 70000
        mod food where
            val banana = 100
            val apple = 75
in
    val main = builtIn.js.console.log (toString (prices.food.banana + prices.gadgets.laptop))
"""

_RIM_CTRL_2 = """\
let
    mod numbers where
        let val
            privatePrice1 = 150
            privatePrice2 = 200
        in
            val fullPrice = privatePrice1 + privatePrice2
    val add1 input = input + 1
    val calc = (\\x y = x + y % 10)
in
    let
        val num = 5 < calc $ 1 + 2
    in
        val main = builtIn.js.console.log (toString (numbers.fullPrice + add1 num))
"""

_RIM_CTRL_3 = """\
let val 3d = "three dimensions!"
in
    let
        val val = .3d
        val let = "let"
        val if_res = if true then 1 + 2 else 0
    in
        val main = log val < chainEff > log (let ++ ":" ++ toString if_res)
"""

_COMPOST_CTRL_1 = """\
mod Point
    class
        x: Int
        y: Int
    traits
        X: Int
        Y: Int
        Opposite: Point
    defs
        X: x
        Y: y
        Opposite
            Point
                x: -.X
                y: -.Y
        String: .X.String + ', ' + .Y.String

lets
    MyPoint: Point
        Point
            x: 1
            y: 2

    Main: Point
        MyPoint.Opposite
"""

_COMPOST_CTRL_2 = """\
mod Name
    class(value: String)
    defs(String: value)

mod Age
    class(value: Int)
    defs(Int: value, String: value.String)

mod Human
    class(name: Name, age: Age)
    defs(Name: name, Age: age)

mod Animal
    class(name: Name, age: Age)
    defs(Name: name, Age: age)

lets
    Greeting: (greeted: Human | Animal) -> String
        'Hello, ' + greeted.Name.String

    NameAndAge: (subject: @Name & @Age) -> String
        subject.Name.String + ' (' + subject.Age.String + ')'

    Bob: Human
        Human
            name: Name(value: 'Bob')
            age: Age(value: 20)

    Fifi: Animal
        Animal
            name: Name(value: 'Fifi')
            age: Age(value: 3)

    Main: String
        Greeting(greeted: Bob) + '. '
        + Greeting(greeted: Fifi) + '. '
        + NameAndAge(subject: Bob) + '. '
        + NameAndAge(subject: Fifi)
"""

_COMPOST_CTRL_3 = """\
mod Point
    class
        x: Int
        y: Int
    traits
        X: Int
        Y: Int
    defs
        X: x
        Y: y
        String: .X.String + ', ' + .Y.String

mod Rectangle
    traits
        TopLeft: Point
        BottomRight: Point
        Width: Int
        Height: Int
    defs
        TopLeft
            Point
                x: .BottomRight.X - .Width
                y: .BottomRight.Y - .Height
        BottomRight
            Point
                x: .TopLeft.X + .Width
                y: .TopLeft.Y + .Height
        Width: .BottomRight.X - .TopLeft.X
        Height: .BottomRight.Y - .TopLeft.Y

mod RectangleBySize
    class
        topLeft: Point
        width: Int
        height: Int
    defs
        Rectangle\\TopLeft: topLeft
        Rectangle\\Width: width
        Rectangle\\Height: height

mod RectangleByPoints
    class
        topLeft: Point
        bottomRight: Point
    defs
        Rectangle\\TopLeft: topLeft
        Rectangle\\BottomRight: bottomRight

lets
    A: Rectangle
        RectangleBySize
            topLeft
                Point
                    x: 10
                    y: 5
            width: 20
            height: 10

    B: Rectangle
        RectangleByPoints
            topLeft
                Point
                    x: 10
                    y: 5
            bottomRight
                Point
                    x: 15
                    y: 15

    Main: String
        'BottomRight of A: ' + A.BottomRight.String
        + '. Width and Height of B: ' + B.Width.String
        + ', ' + B.Height.String
"""

_UU_CTRL_1 = """\
func test() {
    wer = 5;
    if (wer == 1) {
        print("one");
    } else if (wer == 5) {
        println("five");
    }
    for (i = 4309; i < 4312; i = i + 1) {
        println(i);
    }
}
test();
"""

_UU_CTRL_2 = """\
func fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}
func apply(f, x) {
    return f(x);
}
addTen = lambda(z) { return z + 10; };
println(apply(addTen, fact(5)));
"""

_UU_CTRL_3 = """\
arr = array(3);
arr[0] = min(9, 4);
arr[1] = max(2, 7);
arr[2] = arr[0] + arr[1];
st = stack();
push(arr[2], st);
push(car(cons(99, 100)), st);
nd = node();
setValue(nd, pop(st));
println(getValue(nd), ":", peek(st));
"""

_MORT_CTRL_1 = """\
// Fibonacci in Mort
fn fib(n: int) -> int {
    if n < 2 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() -> int {
    let i = 0;
    while i < 7 {
        print(fib(i));
        i += 1;
    }
    return 0;
}
"""

_MORT_CTRL_2 = """\
/* nestable /* block comment */ check */
struct Point {
    x: i64,
    y: i64,
}

enum Msg {
    Quit,
    Move(i64, i64),
}

fn main() -> int {
    let p = Point { x: 3, y: 4 };
    p.x += 7;
    const tag: i64 = 0x10;
    let m = Msg.Move(p.x, p.y);
    match m {
        Msg.Quit => print(0),
        Msg.Move(a, b) => print(a + b + tag),
    }
    let tup = (42, true, "ok");
    print(tup.0);
    print(tup.2);
    return 0;
}
"""

_MORT_CTRL_3 = """\
fn divide(a: int, b: int) -> Result<int, int> {
    if b == 0 {
        return Result.Err(-1);
    }
    return Result.Ok(a / b);
}

fn compute() -> Result<int, int> {
    defer print(99);
    let q = try divide(20, 4);
    let sum = 0;
    for i: u32 in 1..=4 {
        sum += i as int;
    }
    print(q + sum);
    return Result.Ok(0);
}

fn main() -> int {
    compute();
    return 0;
}
"""

_INTEREX_CTRL_1 = """\
k_Using(System)
k_Using(System.Text)
k_Using(System.Collections.Generic)

$list = List(String)().init("a", "b", "c")
Console.WriteLine(String.Join(", ", list))

$dictionary = Dictionary(String, Int32)().init({ q: 5, a: 10 })
dictionary.forEach(^(kv) {
    Console.WriteLine(StringBuilder()
        .Append(kv.Key)
        .Append(": ")
        .Append(kv.Value)
    )
})
"""

_INTEREX_CTRL_2 = """\
k_Using(System)

$test = TestClass()
test.Func1 = ^(a) { a + 1 }
Console.WriteLine(test.Func1.Invoke(41))

$i = 0
$len = 3
i.lt(len).k_While((
    Console.WriteLine(i)
    i = i.add(1)
))
"""

_INTEREX_CTRL_3 = """\
k_Using(System)

$x = 10
$y = 3
$greet = ^{ $"sum=${x + y} fmt=${52:F2}" }
Console.WriteLine(greet.Invoke())
Console.WriteLine(x > y && y != 0)
"""


SPECS = {
    'rim82007': (
        'rim',
        'Rim purely-functional indentation-based modular language (mod..where, let..in, val, lambdas, $/</>, console.log) / CPython WASI',
        'https://github.com/userfriendanonymous/rim',
        [
            (_RIM_CTRL_1, '70100\n'),
            (_RIM_CTRL_2, '359\n'),
            (_RIM_CTRL_3, 'three dimensions!\nlet:3\n'),
        ],
        [
            'val value = 1\nval anotherValue = value\nval main = builtIn.js.console.log anotherValue\n',
            'let mod numbers where\n    let val p1 = 150 in val full = p1\nin\n    val main = builtIn.js.console.log numbers.p1\n',
        ],
    ),
    'compost82007': (
        'compost',
        'Compost statically-typed trait-based compositional language (lets, mod, class, traits, defs, using, &/|/@Trait) / CPython WASI',
        'https://github.com/sytzez/compost',
        [
            (_COMPOST_CTRL_1, '-1, -2\n'),
            (_COMPOST_CTRL_2, 'Hello, Bob. Hello, Fifi. Bob (20). Fifi (3)\n'),
            (_COMPOST_CTRL_3, 'BottomRight of A: 30, 15. Width and Height of B: 5, 10\n'),
        ],
        [
            'lets\n    Helper: Int\n        42\n',
            'mod Box\n    class(x: Int)\nlets\n    Main: Box\n        Box(x: 1)\n',
        ],
    ),
    'uu82007': (
        'uu',
        'Double u dynamic language (func, lambda, if/else, while/for/break, array, cons/car/cdr, stack, node, print/println) / CPython WASI',
        'https://github.com/willingham/uu',
        [
            (_UU_CTRL_1, 'five\n4309\n4310\n4311\n'),
            (_UU_CTRL_2, '130\n'),
            (_UU_CTRL_3, '99:11\n'),
        ],
        [
            'print("missing semicolon")\n',
            'println(undefined_var);\n',
        ],
    ),
    'mort82007': (
        'Mort',
        'Mort statically-typed C-targeting systems language (fn, struct, enum, match, let/const, ranges, defer, Option/Result, print) / CPython WASI',
        'https://github.com/0xmortuex/Mort',
        [
            (_MORT_CTRL_1, '0\n1\n1\n2\n3\n5\n8\n'),
            (_MORT_CTRL_2, '30\n42\nok\n'),
            (_MORT_CTRL_3, '15\n99\n'),
        ],
        [
            'fn main() -> int {\n    const x = 1;\n    x = 2;\n    return 0;\n}\n',
            'fn main() -> int {\n    if 1 {\n        print(1);\n    }\n    return 0;\n}\n',
        ],
    ),
    'interex82007': (
        'InterpretedExpression',
        'InterEx dynamic C#-interop scripting language ($var, ^ delegates, k_Using/k_While, operator methods, $"..." interpolation) / CPython WASI',
        'https://github.com/bt7s7k7/InterpretedExpression',
        [
            (_INTEREX_CTRL_1, 'a, b, c\nq: 5\na: 10\n'),
            (_INTEREX_CTRL_2, '42\n0\n1\n2\n'),
            (_INTEREX_CTRL_3, 'sum=13 fmt=52.00\ntrue\n'),
        ],
        [
            'undeclared = 5\n',
            'System.Console.WriteLine("unterminated)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82007a.py', k], tests, ref)
