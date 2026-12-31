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


def emit_tzdlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('TzdLanguage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'tzdlang84061')


def emit_simi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('simi-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'let io = require("std/io"); '
        'io.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'similang84061')


def emit_kilogram(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kilogram wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'kilogram84061')


def emit_simsys(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\x00' in raw:
        raise ValueError('SimSysCompiler wrapper cannot embed NUL byte')
    left, right = raw.split(D)
    prog = (
        'var b: ptr<char> = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'var n: num = 0;\n'
        'while *(b + n) != 0:\n'
        '  n = n + 1;\n'
        'syscall 1, 1, b, n;\n'
    )
    return _make_source(raw, prog, 'simsys84061')


wrap = {
    'tzdlang84061': emit_tzdlang,
    'similang84061': emit_simi,
    'kilogram84061': emit_kilogram,
    'simsys84061': emit_simsys,
}


# --- Positive controls & negative checks ---

_TZD_CTRL_1 = """\
// Variables, functions, string concat, and toString
var x = 42;
var string greeting = "Hello, TzdLang!";
fun add(a, b) {
    return a + b;
}
print(greeting + " " + toString(add(x, 8)));
"""

_TZD_CTRL_2 = """\
// Classes, inheritance, super constructor, and in-check
class Animal {
    var string name;
    Animal(name) {
        this.name = name;
    }
    fun speak() {
        print(this.name + " makes a sound.");
    }
}

class Dog extends Animal {
    Dog(name) : super(name) {}
    fun speak() {
        print(this.name + " barks: Woof! Woof!");
    }
}

var pet = new Dog("Buddy");
pet.speak();
print(pet in Animal);
"""

_TZD_CTRL_3 = """\
// Exception handling with try-catch-throw and Error
try {
    throw new Error("Disk read failure", "E_IO");
} catch (err) {
    if (err in Error) {
        print("Caught [" + err.code + "]: " + err.message);
    }
}
"""

_TZD_CTRL_4 = """\
// Multi-return ret, tuple destructuring, for/while loops
fun divmod(a, b) {
    ret (a / b, a % b, a + b);
}

var q = 0;
var r = 0;
var s = 0;
(q, r, s) = divmod(17, 5);
print("q=" + toString(q) + ",r=" + toString(r) + ",s=" + toString(s));

var sum = 0;
for (var i = 0; i < 6; i++) {
    if (i == 2) {
        continue;
    }
    if (i == 5) {
        break;
    }
    sum += i;
}
print("sum=" + toString(sum));
"""

_SIMI_CTRL_1 = """\
// README hello world with require and <> concatenation
let io = require("std/io")

fn greet(name)
    io.println("Hello, " <> name <> "!")

greet("Simi")
"""

_SIMI_CTRL_2 = """\
// README pipeline |> and <| with iter.fold_while and break/continue
let io = require("std/io")
let iter = require("std/iter")

let res = [1, 2, 3, 4]
|> list.iter()
|> iter.fold_while(0) <| fn(total, value)
    if value == 4 then
        iter.break(total)
    else
        iter.continue(total + value)
    end

io.println(res)
"""

_SIMI_CTRL_3 = """\
// do-end blocks, lexical closures, map/filter/fold, and number.to_string
let io = require("std/io")

let total = do
    let offset = 10
    [1, 2, 3, 4, 5]
    |> list.iter()
    |> iter.filter(fn(x) x % 2 == 0)
    |> iter.map(fn(x) x + offset)
    |> iter.fold(0, fn(acc, x) acc + x)
end

io.println("sum=" <> number.to_string(total))
"""

_SIMI_CTRL_4 = """\
// Recursive function, else-if expression, string.upper, and type()
let io = require("std/io")

fn fib(n)
    if n <= 1 then
        n
    else if n == 2 then
        1
    else
        fib(n - 1) + fib(n - 2)
    end

let label = string.upper("string")
io.println("fib=" <> number.to_string(fib(7)) <> ":" <> label <> ":" <> type(label))
"""

_KG_CTRL_1 = """\
-- README Sequence enum, recursion, case-of-end, factorial, and print
enum Sequence['T]
    Nil,
    Cons('T, Sequence['T])
end

let rec length = function(seq: Sequence): int
    case seq of
        Cons(num, next) -> 1 + length(next),
        Nil -> 0
    end
end

let rec factorial = function(x: int): int
    if x == 0 then
        1
    else
        x * factorial(x - 1)
end

let xs = Sequence[int].Cons(0, Sequence[int].Cons(1, Sequence[int].Nil))
print(int_to_string(factorial(5)) + ":" + int_to_string(length(xs)))
"""

_KG_CTRL_2 = """\
// Record type construction, field access, and string comparison
record Pair['T, 'S]
    first: 'T,
    second: 'S
end

let user = Pair[string, int] { first: "gmisail", second: 22 }
let tag = if user.second >= 18 then "adult" else "minor"
print(user.first + ":" + int_to_string(user.second) + ":" + tag)
"""

_KG_CTRL_3 = """\
// Recursive AST evaluator using enum ADT and pattern matching
enum Expr
    Lit(int),
    Add(Expr, Expr),
    Mul(Expr, Expr)
end

let rec eval = function(e: Expr): int
    case e of
        Lit(n) -> n,
        Add(a, b) -> eval(a) + eval(b),
        Mul(a, b) -> eval(a) * eval(b)
    end
end

let tree = Add(Lit(2), Mul(Lit(3), Lit(4)))
print("eval=" + int_to_string(eval(tree)))
"""

_KG_CTRL_4 = """\
// Higher-order functions, closures, and boolean operators
let compose = function(f, g)
    function(x) f(g(x)) end
end

let inc = function(n: int): int n + 1 end
let dbl = function(n: int): int n * 2 end
let h = compose(dbl, inc)
let ok = (h(20) == 42) && !(1 > 2)
print("twice=" + int_to_string(h(20)) + ":" + (if ok then "true" else "false"))
"""

_SIMSYS_CTRL_1 = """\
fn print(buffer: ptr<char>, length: num) -> num:
  syscall 1, 1, buffer, length;
  return 0;

print("Hello, World!\\n", 14);
"""

_SIMSYS_CTRL_2 = """\
var buf: ptr<char> = "____\\n";
var i: num = 0;
for i -> 4:
  *(buf + i) = 'A' + i;
syscall 1, 1, buf, 5;
"""

_SIMSYS_CTRL_3 = """\
fn fact(n: num) -> num:
  if n <= 1:
    return 1;
  return n * fact(n - 1);

var v: num = fact(5);
var out: ptr<char> = "000\\n";
var idx: num = 2;
while idx >= 0:
  *(out + idx) = '0' + (v % 10);
  v = v / 10;
  idx = idx - 1;
syscall 1, 1, out, 4;
"""

_SIMSYS_CTRL_4 = """\
var msg: ptr<char> = "___OK\\n";
var p: ptr<char> = msg + 3;
var diff: num = p - msg;
if diff == 3 && !0:
  syscall 1, 1, p, 3;
else:
  syscall 1, 1, msg, 1;
"""


SPECS = {
    'tzdlang84061': (
        'TzdLanguage',
        'TzdLang object-oriented language (var/fun/ret/class/extends/super/try-catch-throw/for/while/print) / CPython WASI',
        'https://github.com/tzdwindows/TzdLanguage',
        [
            (_TZD_CTRL_1, 'Hello, TzdLang! 50\n'),
            (_TZD_CTRL_2, 'Buddy barks: Woof! Woof!\ntrue\n'),
            (_TZD_CTRL_3, 'Caught [E_IO]: Disk read failure\n'),
            (_TZD_CTRL_4, 'q=3,r=2,s=22\nsum=8\n'),
        ],
        [
            'throw new Error("boom", "E_FAIL");\n',
            'print(undeclared_var);\n',
            'fun f(a, b) { return a + b; }\nprint(f(1));\n',
        ],
    ),
    'similang84061': (
        'simi-lang',
        'Simi expression-oriented scripting language (let/fn/if-then-else-end/do-end/|>/<|/<>/require/std/iter) / CPython WASI',
        'https://github.com/Microwave-WYB/simi-lang',
        [
            (_SIMI_CTRL_1, 'Hello, Simi!\n'),
            (_SIMI_CTRL_2, '6\n'),
            (_SIMI_CTRL_3, 'sum=26\n'),
            (_SIMI_CTRL_4, 'fib=13:STRING:string\n'),
        ],
        [
            'let x = require("std/nonexistent")\n',
            'let io = require("std/io")\nio.println(1 + "bad")\n',
            'fn f(a, b) a + b\nlet io = require("std/io")\nio.println(f(1))\n',
        ],
    ),
    'kilogram84061': (
        'kilogram',
        'Kilogram OCaml/Lua-inspired functional language (enum/record/let rec/function/case-of-end/if-then-else/print) / CPython WASI',
        'https://github.com/gmisail/kilogram',
        [
            (_KG_CTRL_1, '120:2\n'),
            (_KG_CTRL_2, 'gmisail:22:adult\n'),
            (_KG_CTRL_3, 'eval=14\n'),
            (_KG_CTRL_4, 'twice=42:true\n'),
        ],
        [
            'print(123)\n',
            'let x = if 1 then 2 else 3\nprint(int_to_string(x))\n',
            'enum E A, B end\nlet y = case A of B -> 1 end\n',
        ],
    ),
    'simsys84061': (
        'SimSysCompiler',
        'Simple System Compiler indentation-based statically-typed systems language (var/fn/for->/while/if/*(p+i)/syscall) / CPython WASI',
        'https://github.com/Appa002/SimSysCompiler',
        [
            (_SIMSYS_CTRL_1, 'Hello, World!\n'),
            (_SIMSYS_CTRL_2, 'ABCD\n'),
            (_SIMSYS_CTRL_3, '120\n'),
            (_SIMSYS_CTRL_4, 'OK\n'),
        ],
        [
            'var x: num = "not_a_num";\n',
            'fn f(a: num) -> num:\n  return "bad";\nf(1);\n',
            'var b: ptr<char> = "hi";\nsyscall 1, 1, b, 999;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84061a.py', k], tests, ref)
