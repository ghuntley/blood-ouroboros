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


def emit_obiwan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Obiwan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'obiwan82051')


def emit_muplex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'muplex82051')


def emit_pelin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pelin wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'imp std_io\n\n'
        'std_io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'pelin82051')


def emit_foldr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Foldr wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() -> int {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n\n'
        'main();\n'
    )
    return _make_source(raw, prog, 'foldr82051')


def emit_antril(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Antril wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import System;\n\n'
        'into namespace Relay\n'
        '{\n'
        '    Main()\n'
        '    {\n'
        '        Console.WriteLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'antril82051')


def emit_mickey(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fun main(): int {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mickey82051')


wrap = {
    'obiwan82051': emit_obiwan,
    'muplex82051': emit_muplex,
    'pelin82051': emit_pelin,
    'foldr82051': emit_foldr,
    'antril82051': emit_antril,
    'mickey82051': emit_mickey,
}


# --- Positive controls & negative checks ---

_OBIWAN_CTRL_1 = """\
fn add(a, b) async {
    return a + b;
}

fn willThrow() async {
    return 2 + "focc!";
}

fn caller() async {
    try {
        await willThrow();
    } catch (err) {
        print "caught:", err;
    }
}

add(0, 1)
    ->then(fn(data) {
        return data + 1;
    })
    ->then(fn(data) {
        return data * 2;
    })
    ->then(fn(v) {
        println(v);
    });

caller();
"""

_OBIWAN_CTRL_2 = """\
fn make_adder(k) {
    return fn(x) { return x + k; };
}

var add5 = make_adder(5);
var g = 0;
while (g < 3) {
    println(switch (g) {
        0 => "zero",
        1 => "one",
        _ => "other"
    });
    g = g + 1;
}
println(add5(10));
"""

_OBIWAN_CTRL_3 = """\
const returnArray = fn() {
    return [10, 20];
};

var [x, y] = returnArray();
local { a: b, c: d } = { a: "Dog", c: "Cat" };
var calc = {
    mul: fn(u, v) { return u * v; }
};
print b, d, calc.mul(x, y);
"""

_MUPLEX_CTRL_1 = """\
(call
 (fun map (l op)
  (if (unit? l)
      unit
      (pair (call op (fst l))
            (call map (snd l) op))))
 (list 1 7 8 4) (lambda (x) (* x x)))
"""

_MUPLEX_CTRL_2 = """\
(let
 ((f (lambda (x y) (+ x y)))
  (add10 (call f 10)))
 (call add10 3))
"""

_MUPLEX_CTRL_3 = """\
(module m
 (public sq (lambda (x) (* x x))))

(mut a 10
 (let ((f (lambda (x) (+ x a))))
  (set! a 3
   (+ (call f 11) (dot (record (x 5) (y 6)) y) (call m.sq 4)))))
"""

_PELIN_CTRL_1 = """\
imp std_num
imp std_io

fn num calc(num a, num b) {
    std_num.multiply(std_num.add(a, b), std_num.subtract(a, b))
}

std_io.print(calc(7, 3))
"""

_PELIN_CTRL_2 = """\
imp std_comp
imp std_logic
imp std_convert
imp std_io

std_io.print(std_comp.eq(3, 3))
std_io.print(std_logic.xor(true, false))
std_io.print(std_convert.to_str(std_comp.lt(2, 5)))
"""

_PELIN_CTRL_3 = """\
imp std_num
imp std_io

fn num apply_twice(any f, num x) {
    f(f(x))
}

fn num inc3(num v) {
    std_num.add(v, 3)
}

std_io.print(apply_twice(inc3, std_num.sqrt(144)))
"""

_FOLDR_CTRL_1 = """\
func fibonacci(n: int) -> int {
    if (n <= 1) {
        return n;
    }
    return fibonacci(n - 1) + fibonacci(n - 2);
}

func main() -> int {
    let n: int = 10;
    print("Fibonacci(" + str(n) + ") = " + str(fibonacci(n)));
    return 0;
}

main();
"""

_FOLDR_CTRL_2 = """\
func getGrade(score: int) -> string {
    if (score >= 90) {
        return "A";
    } else {
        if (score >= 80) {
            return "B";
        } else {
            return "C";
        }
    }
}

func main() -> int {
    let scores: array = [95, 87, 72];
    for (score in scores) {
        print(str(score) + ":" + getGrade(score));
    }
    return 0;
}

main();
"""

_FOLDR_CTRL_3 = """\
const FACTOR: int = 2;

func main() -> int {
    let nums: array = [45, 23, 78, 12, 90];
    let i: int = 0;
    let mx: int = nums[0];
    while (i < len(nums)) {
        if (nums[i] > mx) {
            mx = nums[i];
        }
        i += 1;
    }
    print(mx * FACTOR);
    return 0;
}

main();
"""

_ANTRIL_CTRL_1 = """\
import System;

into namespace People
{
    public record class Person
    {
        public:
            str Name;
            i32 Age;
            new(str Name, i32 Age);
    }

    Main()
    {
        Person ana = new Person("Ana", 31);
        Person older = ana with { Age = 32 };
        Console.WriteLine(ana);
        Console.WriteLine(ana == new Person("Ana", 31));
        if (older is Person(var name, > 31))
            Console.WriteLine(name + " is " + older.Age);
    }
}
"""

_ANTRIL_CTRL_2 = """\
import System;
import System.Reactive;

into namespace Ui
{
    public class Cart
    {
        public:
            reactive i32 items = 0;
            reactive f64 price = 2.5;
            computed f64 Total => items * price;
    }

    Main()
    {
        Cart cart = new Cart();
        Effect shown = effect { Console.WriteLine("total: " + cart.Total); };
        cart.items = 2;
        Reactive.Batch(() => { cart.items = 3; cart.price = 4.0; });
        shown.Dispose();
        cart.items = 9;
    }
}
"""

_ANTRIL_CTRL_3 = """\
import System;

into namespace MathDemo
{
    i32 SumTo(i32 n)
    {
        i32 s = 0;
        i32 i = 1;
        while (i <= n)
        {
            s = s + i;
            i = i + 1;
        }
        return s;
    }

    Main()
    {
        Console.WriteLine("sum=" + SumTo(10));
    }
}
"""

_MICKEY_CTRL_1 = """\
var label: char ptr = "Fact(5)="

fun factorial(x: int): int {
    if (x <= 0)
        1
    else
        x * factorial(x - 1)
}

fun main(): int {
    var x: int = factorial(5);
    print(label);
    print(int_to_str(x));
    printchar('\\n');
    0
}
"""

_MICKEY_CTRL_2 = """\
var array: int ptr = [2, 34, 6, 43, 43, 5]

fun main(): int {
    var i: int = 0;
    while (i < 3)
        i = i + 1;
    array[4] = 8;
    println(int_to_str({i = i + 1; i}));
    println(int_to_str(array[4]));
    0
}
"""

_MICKEY_CTRL_3 = """\
type Pair = {
    left: int,
    right: int
}

fun sum_pair(p: Pair): int {
    p.left + p.right
}

fun main(): int {
    var p: Pair = Pair(17, 25);
    if (true & !false | false)
        println(int_to_str(sum_pair(p)));
    0
}
"""


SPECS = {
    'obiwan82051': (
        'obiwan',
        'Obiwan scripting language (var/const/local, destructuring, fn/closures, async/await/->then/->error, switch, try/catch) / CPython WASI',
        'https://github.com/HolliShake/obiwan',
        [
            (_OBIWAN_CTRL_1, '4\ncaught: Type error in +: int and str\n'),
            (_OBIWAN_CTRL_2, 'zero\none\nother\n15\n'),
            (_OBIWAN_CTRL_3, 'Dog Cat 200\n'),
        ],
        [
            'const x = 1;\nx = 2;\n',
            'println(2 + "bad");\n',
            'fn broken( {\n',
        ],
    ),
    'muplex82051': (
        'mupl-ex',
        'MUPLex Scheme-like language (fun/lambda, currying call, let/mut/set!, pair/list/record/module, StaticCheck) / CPython WASI',
        'https://github.com/adrianton3/mupl-ex',
        [
            (_MUPLEX_CTRL_1, '(1 49 64 16)\n'),
            (_MUPLEX_CTRL_2, '13\n'),
            (_MUPLEX_CTRL_3, '36\n'),
        ],
        [
            '(+ 10 #f)',
            '(snd (record (a 1) (b 2)))',
            '(let a 10 (+ a undeclared))',
        ],
    ),
    'pelin82051': (
        'pelin',
        'Pelin modular language (imp std_*, fn <type>, closures, num/str/bool/nun, std_num/comp/logic/convert/io) / CPython WASI',
        'https://github.com/Chafficui/pelin',
        [
            (_PELIN_CTRL_1, '40\n'),
            (_PELIN_CTRL_2, 'true\ntrue\ntrue\n'),
            (_PELIN_CTRL_3, '18\n'),
        ],
        [
            'imp std_io\nstd_io.print(std_num.add(1, 2))\n',
            'imp std_io\nfn num f(num x) { x }\nstd_io.print(f("bad"))\n',
        ],
    ),
    'foldr82051': (
        'Foldr',
        'Foldr statically-typed language (func -> ret, let/const, int/float/string/bool/array, if/else, for-in, while) / CPython WASI',
        'https://github.com/NikolasRoufas/Foldr',
        [
            (_FOLDR_CTRL_1, 'Fibonacci(10) = 55\n'),
            (_FOLDR_CTRL_2, '95:A\n87:B\n72:C\n'),
            (_FOLDR_CTRL_3, '180\n'),
        ],
        [
            'const X: int = 1;\nX = 2;\n',
            'print(missing_var);\n',
        ],
    ),
    'antril82051': (
        'Antril',
        'Antril OOP/reactive language (into namespace, record class, with, is pattern matching, reactive/computed/effect/Batch) / CPython WASI',
        'https://github.com/Antril-Organization/Antril',
        [
            (_ANTRIL_CTRL_1, 'Person { Name = Ana, Age = 31 }\ntrue\nAna is 32\n'),
            (_ANTRIL_CTRL_2, 'total: 0\ntotal: 5\ntotal: 12\n'),
            (_ANTRIL_CTRL_3, 'sum=55\n'),
        ],
        [
            'import System;\ninto namespace Empty { }\n',
            'import System;\ninto namespace Bad { Main() { Console.WriteLine(unknown); } }\n',
        ],
    ),
    'mickey82051': (
        'mickey',
        'Mickey statically-typed imperative language (type struct, var, fun expression blocks, if/while, arrays, print/int_to_str) / CPython WASI',
        'https://github.com/tristanmcd130/mickey',
        [
            (_MICKEY_CTRL_1, 'Fact(5)=120\n'),
            (_MICKEY_CTRL_2, '4\n8\n'),
            (_MICKEY_CTRL_3, '42\n'),
        ],
        [
            'fun helper(): int { 1 }\n',
            'fun main(): int { var x: int = "bad"; 0 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82051a.py', k], tests, ref)
