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


def emit_exinast(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print -raw "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'exinast82039')


def emit_omglang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OMG wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = ';;;omg\nemit "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'omglang82039')


def emit_mitoy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn Main() {\n'
        '    Trace("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'mitoy82039')


def emit_ball(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'let _ = io_stdout(1, "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '") in io_set_exit(0)\n'
    )
    return _make_source(raw, prog, 'ball82039')


def emit_cshift(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CShift wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'using System;\n'
        'int Main() {\n'
        '    Console.WriteLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cshift82039')


def emit_plank(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Plank wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'plank82039')


def emit_brainforge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'brainforge82039')


def emit_flylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Flylang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('&', '\\&')
    er = _escape_c_double(right).replace('&', '\\&')
    prog = 'std.out("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'flylang82039')


wrap = {
    'exinast82039': emit_exinast,
    'omglang82039': emit_omglang,
    'mitoy82039': emit_mitoy,
    'ball82039': emit_ball,
    'cshift82039': emit_cshift,
    'plank82039': emit_plank,
    'brainforge82039': emit_brainforge,
    'flylang82039': emit_flylang,
}


# --- Positive controls & negative checks ---

_EXINAST_CTRL_1 = """\
def reverse(s)
    str new
    int index = s.len()

    while index
        index -= 1
        new += s[index]

    return new

str s2, s1 = "abracadabra"
s2 = reverse(s1)
print -raw s1, " reversed is ", s2, 2 * "\\n"
"""

_EXINAST_CTRL_2 = """\
int count = 0
int sum = 0
do
    count += 1
    if count == 3
        continue
    sum += count
    if count == 5
        break
while 1
print "sum=", sum, "count=", count
"""

_EXINAST_CTRL_3 = """\
def fact(n)
    if n <= 1
        return 1
    return n * fact(n - 1)

print -raw "5!=", fact(5), "\\n"
"""

_OMGLANG_CTRL_1 = """\
;;;omg
alloc greeting := "Hello"
alloc name := "world"
emit f"{greeting}, {name}!"
emit f"{3.14159:.2} {7:03} [{name:>7}]"
alloc [first, _, last] := [10, 20, 30]
[first, last] := [last, first]
emit f"{first}:{last}"
"""

_OMGLANG_CTRL_2 = """\
;;;omg
proc make_counter() {
    alloc n := 0
    proc tick() {
        n += 1
        return n
    }
    return tick
}
alloc c := make_counter()
emit f"{c()},{c()},{c()}"
emit [x * x for x in 1..=5 if x % 2 == 1]
"""

_OMGLANG_CTRL_3 = """\
;;;omg
class Shape {
    static alloc created := 0
    proc init(name) {
        self.name := name
        Shape.created += 1
    }
    proc area() { return 0.0 }
}
class Rect extends Shape {
    proc init(w, h) {
        super.init("Rect")
        self.w := w
        self.h := h
    }
    proc area() { return float(self.w * self.h) }
}
alloc r := Rect(3, 4)
facts r is Rect and r is Shape
try {
    alloc xs := [1, 2]
    emit xs[9]
} except err: IndexError {
    emit f"{r.name}={r.area()} total={Shape.total() if false else Shape.created}"
}
"""

_MITOY_CTRL_1 = """\
import t "testing"

fn Fact(n) {
    if n < 1 { ret 1 };
    ret n * Fact(n - 1);
}

fn Test() {
    t.Describe("Factorial", fn (Case) {
        Case("!0", fn (Test) {
            Test(Fact(0)).ToBeEqual(1);
        });
        Case("!5", fn (Test) {
            Test(Fact(5)).ToBeEqual(120);
        });
    });
}

fn Main() {
    Test();
    TraceNl(Fact(4));
    TraceNl(Fact(5));
}
"""

_MITOY_CTRL_2 = """\
fn Main() {
    s = "MitoyLang";
    Trace(StrSlice(s, 0, 5));
    Trace(":");
    TraceNl(StrLen(s));
}
"""

_MITOY_CTRL_3 = """\
fn Fib(n) {
    if n <= 1 { ret n };
    ret Fib(n - 1) + Fib(n - 2);
}

fn Main() {
    TraceNl(Str(Int("7") + Int("5")) + ":" + Str(Fib(7)));
}
"""

_BALL_CTRL_1 = """\
def copies = fn(text, count) =>
  join("", map(fn(ignored) => text, range(count)))

def word = fn(n) =>
  let fizz = n % 3 == 0 in
  let buzz = n % 5 == 0 in
  let plain = 1 - min(1, fizz + buzz) in
  copies("Fizz", fizz) ++ copies("Buzz", buzz) ++ copies(str(n), plain)

range(15) |> map(fn(i) => word(i + 1)) |> join(",")
"""

_BALL_CTRL_2 = """\
def xs = [1, 2, 3, 4, 5, 6]
let evens = xs |> keep(fn(n) => n % 2 == 0) in
let total = evens |> foldl(fn(a, b) => a + b, 0) in
let rec = {name: "tea", price: 4} in
let rec2 = with({price: total}, rec) in
rec2.name ++ ":" ++ str(rec2.price) ++ ":" ++ str(choose(total > 10, 100, 0))
"""

_BALL_CTRL_3 = """\
def d = empty_dict |> put("b", 2) |> put("a", 1)
let ks = items(d) |> sort_by(fn(it) => it.value) |> map(fn(it) => it.key ++ "=" ++ str(it.value)) in
join(";", ks)
"""

_CSHIFT_CTRL_1 = """\
using System;

interface IShape { double Area(); }

struct Circle : IShape
{
    double R;
    double Area() { return 3.0 * R * R; }
}

struct Square : IShape
{
    double Side;
    double Area() { return Side * Side; }
}

union Shape : IShape { Circle, Square }

Error<int> Parse(string text)
{
    if (text.ParseInt() is int value)
        return value;
    return error($"'{text}' is not a number");
}

int Main()
{
    var shapes = List<Shape>.Create();
    shapes.Add(Circle { R = 2.0 });
    shapes.Add(Square { Side = 3.0 });
    shapes.ForEach(s => Console.WriteLine($"area {s.Area()}"));
    int n = try Parse("42");
    Console.WriteLine(n);
    return 0;
}
"""

_CSHIFT_CTRL_2 = """\
using System;

int Fact(int n)
{
    if (n <= 1) return 1;
    return n * Fact(n - 1);
}

int Main()
{
    int i = 1;
    int sum = 0;
    while (i <= 5) {
        sum += i;
        i += 1;
    }
    Console.WriteLine($"{sum}:{Fact(5)}");
    return 0;
}
"""

_CSHIFT_CTRL_3 = """\
using System;

int Main()
{
    string raw = "hi {world}";
    Console.WriteLine(raw);
    Console.WriteLine($"ok={{1}}");
    return 0;
}
"""

_PLANK_CTRL_1 = """\
enum Shape {
  circle(r: float)
  rect(w: float, h: float)

  fn area() -> float {
    match self {
      .circle(r) { return 3.0 * r * r }
      .rect(w, h) { return w * h }
    }
  }
}

fn main() {
  let shapes = [Shape.circle(1.0), Shape.rect(w: 2.0, h: 3.0)]
  let big = shapes.filter(fn(s) => s.area() > 4.0)
  print("\\(len(big)) of \\(len(shapes)) are big:", big)
}
"""

_PLANK_CTRL_2 = """\
fn sum_to(n: int) -> int
  requires { n >= 0 }
  ensures { result * 2 == n * (n + 1) }
{
  let total = 0
  let i = 0
  while i < n
    invariant { total * 2 == i * (i + 1) }
    decreases { n - i }
  {
    i = i + 1
    total = total + i
  }
  return total
}

fn main() {
  print(sum_to(10))
}
"""

_PLANK_CTRL_3 = """\
fn main() {
  let xs = [3, 1, 4, 1, 5]
  let big = xs.filter(fn(x) => x >= 3)
  print(big.sum(), big.max())
}
"""

_BRAINFORGE_CTRL_1 = """\
; BrainForge: classic BF plus macros, decimal print, and literal strings
@clear{[-]}
@put65{+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++}

@clear
@put65
.! "A"
"""

_BRAINFORGE_CTRL_2 = """\
@add5{+++++}
@add10{$add5 $add5}
$add10 ! ">" > $add5 + ! "\\n"
"""

_BRAINFORGE_CTRL_3 = """\
+++++ [->+++++ +++++<] > ++++++ . [-] "BF-OK\\n"
"""

_FLYLANG_CTRL_1 = """\
list: {0, 1}
for(range(6), fn(i,
    list.add(list.-2 + list.-1)
    std.out("Number #&(i): &(list.-1)")
))
"""

_FLYLANG_CTRL_2 = """\
number: "7".asNbr()
if(number % 2 = 0,
    std.out("even")
)else(
    std.out("odd")
)
"""

_FLYLANG_CTRL_3 = """\
import maths only (factorial)
|Compute factorial using loop and stdlib|
factorialOf: 5
out: 1
for(range(1, factorialOf + 1), fn(v,
    out*: v
))
std.out("!&(factorialOf) = &(out) / &(factorial(factorialOf))")
"""


# Use cleaner ctrl3 for omglang without Python ternary inside f-string
_OMGLANG_CTRL_3 = """\
;;;omg
class Shape {
    static alloc created := 0
    proc init(name) {
        self.name := name
        Shape.created += 1
    }
    proc area() { return 0.0 }
}
class Rect extends Shape {
    proc init(w, h) {
        super.init("Rect")
        self.w := w
        self.h := h
    }
    proc area() { return float(self.w * self.h) }
}
alloc r := Rect(3, 4)
facts r is Rect and r is Shape
try {
    alloc xs := [1, 2]
    emit xs[9]
} except err: IndexError {
    emit f"{r.name}={r.area()} total={Shape.created}"
}
"""


SPECS = {
    'exinast82039': (
        'EXIN-AST-The-Experimental-Interpreter',
        'EXIN-AST Basic/C/Python-inspired AST language (def/str/int/while/do-while/if/.len()/string repeat/print -raw/print) / CPython WASI',
        'https://github.com/erikdelange/EXIN-AST-The-Experimental-Interpreter',
        [
            (_EXINAST_CTRL_1, 'abracadabra reversed is arbadacarba\n\n'),
            (_EXINAST_CTRL_2, 'sum= 12 count= 5\n'),
            (_EXINAST_CTRL_3, '5!=120\n'),
        ],
        [
            'int x = "not an int"\nprint x\n',
            'break\n',
        ],
    ),
    'omglang82039': (
        'omglang',
        'OMG language (;;;omg, alloc/:=, destructuring, proc/closures, class/extends, match, comprehensions, f-strings, try/facts, emit) / CPython WASI',
        'https://github.com/sentrychris/omglang',
        [
            (_OMGLANG_CTRL_1, 'Hello, world!\n3.14 007 [  world]\n30:10\n'),
            (_OMGLANG_CTRL_2, '1,2,3\n[1, 9, 25]\n'),
            (_OMGLANG_CTRL_3, 'Rect=12.0 total=1\n'),
        ],
        [
            ';;;omg\nalloc x := 1\nalloc x := 2\n',
            ';;;omg\nfacts 1 == 2\n',
        ],
    ),
    'mitoy82039': (
        'mitoy',
        'Mitoy language (fn Main, recursion, if/ret, testing Describe/ToBeEqual, Str/Int/StrSlice/StrLen, TraceNl/Trace) / CPython WASI',
        'https://github.com/michaelkryukov/mitoy',
        [
            (_MITOY_CTRL_1, '24\n120\n'),
            (_MITOY_CTRL_2, 'Mitoy:9\n'),
            (_MITOY_CTRL_3, '12:13\n'),
        ],
        [
            'fn Helper() { TraceNl("no main"); }\n',
            'fn Main() { TraceNl(undefined_var); }\n',
        ],
    ),
    'ball82039': (
        'ball',
        'BALL loopless branchless curried functional language (def/let-in/fn=>/|>/++/records/lists/choose/map/keep/foldl) / CPython WASI',
        'https://github.com/llm-generated-lang/ball',
        [
            (_BALL_CTRL_1, '1,2,Fizz,4,Buzz,Fizz,7,8,Fizz,Buzz,11,Fizz,13,14,FizzBuzz\n'),
            (_BALL_CTRL_2, 'tea:12:100\n'),
            (_BALL_CTRL_3, 'a=1;b=2\n'),
        ],
        [
            'if 1 then 2 else 3\n',
            'for x in [1, 2] => x\n',
        ],
    ),
    'cshift82039': (
        'CShift',
        'CShift C#-like systems language (using System, interface/struct/union, Error<T>/try, List<T>, lambdas, $"...", Console.WriteLine) / CPython WASI',
        'https://github.com/Robert-Schneckenhaus/CShift',
        [
            (_CSHIFT_CTRL_1, 'area 12\narea 9\n42\n'),
            (_CSHIFT_CTRL_2, '15:120\n'),
            (_CSHIFT_CTRL_3, 'hi {world}\nok={1}\n'),
        ],
        [
            'using System;\nError<int> Bad() { return error("boom"); }\nint Main() { int x = try Bad(); return 0; }\n',
            'using System;\nint Helper() { return 0; }\n',
        ],
    ),
    'plank82039': (
        'plank',
        'Plank language (enum/match, fn/=>, contracts requires/ensures/invariant/decreases, \\(...) interpolation, print) / CPython WASI',
        'https://github.com/nulljosh/plank',
        [
            (_PLANK_CTRL_1, '1 of 2 are big: [rect(w: 2, h: 3)]\n'),
            (_PLANK_CTRL_2, '55\n'),
            (_PLANK_CTRL_3, '12 5\n'),
        ],
        [
            'fn f(x: int) -> int requires { x > 0 } { return x }\nfn main() { print(f(-1)) }\n',
            'fn helper() { print("no main") }\n',
        ],
    ),
    'brainforge82039': (
        'brainforge-jit',
        'BrainForge Brainfuck superset (@name{...} macros, $name cycle-checked calls, ! decimal print, ; comments, "..." strings) / CPython WASI',
        'https://github.com/sudeanb/brainforge-jit',
        [
            (_BRAINFORGE_CTRL_1, 'A65A'),
            (_BRAINFORGE_CTRL_2, '10>6\n'),
            (_BRAINFORGE_CTRL_3, '8BF-OK\n'),
        ],
        [
            '@a{$b}\n@b{$a}\n$a\n',
            '++[--\n',
        ],
    ),
    'flylang82039': (
        'flylang-src',
        'Flylang minimalist language (|...| comments, var: expr, {0,1} lists, .add/.-1, for/if/else, &(expr) interpolation, maths, std.out) / CPython WASI',
        'https://github.com/Flymeth/flylang-src',
        [
            (_FLYLANG_CTRL_1, 'Number #0: 1\nNumber #1: 2\nNumber #2: 3\nNumber #3: 5\nNumber #4: 8\nNumber #5: 13\n'),
            (_FLYLANG_CTRL_2, 'odd\n'),
            (_FLYLANG_CTRL_3, '!5 = 120 / 120\n'),
        ],
        [
            'std.out(missing_var)\n',
            '|unclosed comment\nstd.out("hi")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82039a.py', k], tests, ref)
