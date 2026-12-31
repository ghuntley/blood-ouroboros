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


def _emit_ocanada_piece(lines, s):
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            if buf:
                lines.append('  apologize "' + ''.join(buf) + '"')
                buf = []
            lines.append(f'  apologize puck {o}')
        else:
            buf.append(ch)
    if buf:
        lines.append('  apologize "' + ''.join(buf) + '"')


def emit_ocanada(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['o_canada main []']
    _emit_ocanada_piece(lines, left)
    lines.append('  apologize "' + D + '"')
    _emit_ocanada_piece(lines, right)
    lines.append('eh?')
    lines.append('')
    lines.append('please main []')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'ocanada82015')


def emit_fluence(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fluence wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func Main() => {\n'
        '    printl("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'fluence82015')


def emit_tigr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tigr wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tigr82015')


def emit_h4x(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('H4X wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'h4x82015')


def emit_dovplang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dov-plang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'dovplang82015')


def emit_qed(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    has_nl = raw.endswith('\n')
    body = raw[:-1] if has_nl else raw
    left, right = body.split(D)
    fn = 'println' if has_nl else 'print'
    prog = (
        'import "io";\n'
        f'{fn}("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'qed82015')


def emit_opl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OPL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'opl82015')


wrap = {
    'ocanada82015': emit_ocanada,
    'fluence82015': emit_fluence,
    'tigr82015': emit_tigr,
    'h4x82015': emit_h4x,
    'dovplang82015': emit_dovplang,
    'qed82015': emit_qed,
    'opl82015': emit_opl,
}


# --- Positive controls ---

_OCANADA_CTRL_1 = """\
o_canada factorial [value]
  oot mountie[value 1]
    1
  aboot canuck
    (value * please factorial [(value - 1)])
  eh?
eh?

o_canada main []
  apologize please factorial [6]
  apologize puck 10
eh?

please main []
"""

_OCANADA_CTRL_2 = """\
o_canada fibonacci [times]
  syrup {numbers} [0 1]
  syrup {temp} 0
  syrup {i} 0
  play_hockey not mountie[{i} times]
    apologize loonie 0 {numbers}
    apologize puck 32
    syrup {temp} loonie 0 {numbers}
    syrup {numbers} tuque {numbers} loonie 0 {numbers}
    poutine {numbers}
    syrup loonie 0 {numbers} (loonie 0 {numbers} + {temp})
    syrup {i} ({i} + 1)
  eh?
eh?

o_canada main []
  please fibonacci [8]
  apologize puck 10
eh?

please main []
"""

_OCANADA_CTRL_3 = """\
o_canada classify [x]
  oot (x < 0)
    "neg"
  aboot mountie[x 0]
    "zero"
  aboot canuck
    "pos"
  eh?
eh?

o_canada main []
  apologize please classify [-3]
  apologize ":"
  apologize please classify [0]
  apologize ":"
  apologize please classify [9]
  apologize puck 10
eh?

please main []
"""

_FLUENCE_CTRL_1 = """\
func fib(n) =>
    match n {
        n <= 0 -> 0;
        1 -> 1;
        rest -> fib(n - 1) + fib(n - 2);
    };

func ByRef(a, ref b) => {
    b += 5;
    return a + b;
}

func Main() => {
    a, b <~| 1, 2;
    res = ByRef(a, ref b);
    printl(f"{fib(10)}:{res}:{b}");
}
"""

_FLUENCE_CTRL_2 = """\
trait named {
    name;
    func label();
}

struct Vector2 impl named {
    x = 0;
    y = 0;
    func init(x, y) => {
        self.name, self.x, self.y <~| "v", x, y;
    }
    func label() => f"{self.name}({self.x},{self.y})";
    func op_add(other) => Vector2(self.x + other.x, self.y + other.y);
}

func Main() => {
    v1 = Vector2(2, 3);
    v2 = Vector2(4, 5);
    v3 = v1 + v2;
    sum = [1..5] |>>= (0, (acc, n) => acc + n);
    txt = "   fluence  " |> .trim() |> .upper() |> .sub(3);
    printl(f"{v3.label()}:{v3 is named}:{sum}:{txt}");
}
"""

_FLUENCE_CTRL_3 = """\
func Main() => {
    list = [10, 20, 30];
    x = nil;
    try {
        printl(list[x]);
    }
    catch ex {
        printl("caught");
    }
    u, v <~| 3, 9;
    u >< v;
    unless u < v -> printl(f"{u}>{v}");
}
"""

_TIGR_CTRL_1 = """\
def fibonacci(n: int) -> int:
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)

print(fibonacci(10))
"""

_TIGR_CTRL_2 = """\
import base64

total: int = 0
for value in range(100):
    total = total + value * value
print(base64.b64_encode([84, 105, 103, 114]), total)
"""

_TIGR_CTRL_3 = """\
#if feature("ui-debug")
print("debug")
#else
def clamp(x: int, lo: int, hi: int) -> int:
    if x < lo:
        return lo
    elif x > hi:
        return hi
    return x

nums: list[int] = [5, 12, -3, 8]
acc: int = 0
for n in nums:
    acc = acc + clamp(n, 0, 10)
print(acc)
#endif
"""

_H4X_CTRL_1 = """\
~ Fibonacci in H4X
{ multi-line
  comment }
(define fib
  (fn (n)
    (if (<= n 2)
      1
      (+ (fib (- n 1)) (fib (- n 2)))
    )
  )
)
(print fib 10)
"""

_H4X_CTRL_2 = """\
(define make-adder
  (fn (x)
    (fn (y) (+ x y))
  )
)
(define add7 (make-adder 7))
(print (add7 35) (* 6 7))
"""

_H4X_CTRL_3 = """\
(define fact
  (fn (n acc)
    (if (<= n 1)
      acc
      (fact (- n 1) (* n acc))
    )
  )
)
(print (concat "fact=" (fact 6 1)))
"""

_DOV_CTRL_1 = """\
agent Counter {
    var total: i64 = 0;
    on add(n: i64) { total = total + n; }
    on report() { print("total = ", total); }
}

fn main() {
    let c = spawn Counter;
    send c.add(5);
    send c.add(37);
    send c.report();
}
"""

_DOV_CTRL_2 = """\
struct Point { x: i64, y: i64 }
enum Shape { Circle(Point, i64), Dot }

fn first<T>(xs: [T]) -> Option<T> {
    if len(xs) == 0 {
        return None;
    }
    return Some(xs[0]);
}

fn main() {
    var p = Point { x: 1, y: 2 };
    p.x = 10;
    defer print("bye");
    match first([Shape::Circle(p, 3), Shape::Dot]) {
        Some(s) => {
            match s {
                Shape::Circle(c, r) => { print("circle x=", c.x, " r=", r); }
                Shape::Dot => { print("dot"); }
            }
        }
        None => { print("empty"); }
    }
}
"""

_DOV_CTRL_3 = """\
fn fib(n: i64) -> i64 {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() {
    let msg = concat("fib=", to_str(fib(9)));
    print(msg, " (", len(msg), ")");
}
"""

_QED_CTRL_1 = """\
import "io";
import "math";
import "linalg";

func solve(A: Matrix, b: Vector): Vector throws MathError {
  if A.det ~= 0 within 1e-12 {
    throw MathError("Matrix is singular");
  }
  return A.inv * b;
}

func leastSquares(A: Matrix, b: Vector): Vector throws MathError =>
  solve(A.T * A, A.T * b);

const singular = <1.0, 2.0; 2.0, 4.0>;
let x = try {
  leastSquares(singular, <1.0, 2.0>)
} catch {
  e: MathError => {
    println("Recovered: " + e.message);
    zeroVec(2)
  }
} finally {
  println("Done: " + 5!);
};
println(x);
"""

_QED_CTRL_2 = """\
import "io";

const base: List<Int> = [1 to 5];
let copy = base;
copy.push(10);
println("base = " + base + ", copy = " + copy);
println("approx = " + (2.0001 ~= 2 +- 1e-3));
"""

_QED_CTRL_3 = """\
import "io";
import "math";

let total = 0;
for k in [0 until 10 by 2] {
  total = total + k;
}
println(gcd(48, 18) + ":" + total + ":" + round(2pi));
"""

_OPL_CTRL_1 = """\
struct Engine {
    power int,
    status string
}

fn (e Engine) start() {
    e.status = "RUNNING";
}

fn main() {
    let my_engine = Engine { power: 9000, status: "OFF" };
    my_engine.start();
    println("Status:", my_engine.status, my_engine.power);
}
"""

_OPL_CTRL_2 = """\
fn main() {
    let sum = 0;
    for i from 0 to 5 {
        sum = sum + i;
    }
    let temp = 98.6;
    if temp > 90.0 {
        println("sum =", sum);
    }
}
"""

_OPL_CTRL_3 = """\
fn fact(n int) int {
    if n <= 1 {
        return 1;
    }
    return n * fact(n - 1);
}

fn main() {
    let buf = malloc(256);
    println(fact(6), buf > 0);
}
"""


SPECS = {
    'ocanada82015': (
        'OCanada',
        'OCanada Canadian-slang Lisp/Ruby-like language (o_canada/eh?/please/apologize/puck/oot/aboot/mountie/syrup/play_hockey/loonie/tuque/poutine) / CPython WASI',
        'https://github.com/ZeroPlayerRodent/OCanada',
        [
            (_OCANADA_CTRL_1, '720\n'),
            (_OCANADA_CTRL_2, '0 1 1 2 3 5 8 13 \n'),
            (_OCANADA_CTRL_3, 'neg:zero:pos\n'),
        ],
        [
            'o_canada main []\n  apologize "unclosed\neh?\nplease main []\n',
            'o_canada main []\n  apologize please missing [1]\neh?\nplease main []\n',
        ],
    ),
    'fluence82015': (
        'Fluence',
        'Fluence multi-paradigm scripting language (func/Main/solid/match/pipes/traits/structs/try-catch/ref/printl) / CPython WASI',
        'https://github.com/GreyCardinal69/Fluence',
        [
            (_FLUENCE_CTRL_1, '55:8:7\n'),
            (_FLUENCE_CTRL_2, 'v(6,8):true:15:ENCE\n'),
            (_FLUENCE_CTRL_3, 'caught\n9>3\n'),
        ],
        [
            'func Main() => {\n    solid x = 10;\n    x = 2;\n}\n',
            'func Helper() => printl("no main");\n',
        ],
    ),
    'tigr82015': (
        'Tigr',
        'Tigr statically-typed Python-syntax language (def/type annotations/for-in-range/base64/#if feature/print) / CPython WASI',
        'https://github.com/conkiubebong/Tigr',
        [
            (_TIGR_CTRL_1, '55\n'),
            (_TIGR_CTRL_2, 'VGlncg== 328350\n'),
            (_TIGR_CTRL_3, '23\n'),
        ],
        [
            'x: int = "wrong"\nprint(x)\n',
            'def f(n: int) -> int:\n    return "bad"\nprint(f(1))\n',
        ],
    ),
    'h4x82015': (
        'h4x_langjam',
        'H4X Lisp-like embeddable scripting language (~ and {} comments/define/fn/if/closures/print) / CPython WASI',
        'https://github.com/tgum/h4x_langjam',
        [
            (_H4X_CTRL_1, '55\n'),
            (_H4X_CTRL_2, '42 42\n'),
            (_H4X_CTRL_3, 'fact=720\n'),
        ],
        [
            '(define x 10\n(print x)\n',
            '(print undefined_var)\n',
        ],
    ),
    'dovplang82015': (
        'dov-plang',
        '.dov pLang agentic immutable C11-targeting language (fn main/let/var/agent/spawn/send/struct/enum/match/defer/print) / CPython WASI',
        'https://github.com/braylo777/dov-plang',
        [
            (_DOV_CTRL_1, 'total = 42\n'),
            (_DOV_CTRL_2, 'circle x=10 r=3\nbye\n'),
            (_DOV_CTRL_3, 'fib=34 (6)\n'),
        ],
        [
            'fn main() {\n    let x = 1;\n    x = 2;\n}\n',
            'fn main() {\n    let xs = [1, 2];\n    print(xs[5]);\n}\n',
        ],
    ),
    'qed82015': (
        'QED-lang-ts',
        'QED math-first statically typed language (import io/math/linalg, const/let, Vector/Matrix, ~=, !, try/catch/finally, print/println) / CPython WASI',
        'https://github.com/allan-brunner/QED-lang-ts',
        [
            (_QED_CTRL_1, 'Recovered: Matrix is singular\nDone: 120\n<0, 0>\n'),
            (_QED_CTRL_2, 'base = [1, 2, 3, 4, 5], copy = [1, 2, 3, 4, 5, 10]\napprox = true\n'),
            (_QED_CTRL_3, '6:20:6\n'),
        ],
        [
            'import "io";\nconst xs: List<Int> = [1, 2];\nxs.push(3);\n',
            'println("missing import io");\n',
        ],
    ),
    'opl82015': (
        'optimised-programming-language-OPL',
        'OPL systems language (struct/receiver methods/fn main/let/inclusive for from..to/if/malloc/println) / CPython WASI',
        'https://github.com/PythagourusTheyrom/optimised-programming-language-OPL',
        [
            (_OPL_CTRL_1, 'Status: RUNNING 9000\n'),
            (_OPL_CTRL_2, 'sum = 15\n'),
            (_OPL_CTRL_3, '720 True\n'),
        ],
        [
            'fn helper() {\n    println("no main");\n}\n',
            'fn main() {\n    let x = 1 / 0;\n    println(x);\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82015a.py', k], tests, ref)
