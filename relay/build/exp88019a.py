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


def _escape_sober_double(s):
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


def emit_sober(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n') and D in raw[:-1]:
        body = raw[:-1]
        fn_name = 'println'
    else:
        body = raw
        fn_name = 'print'
    left, right = body.split(D)
    prog = (
        'package main\n'
        'func main() int {\n'
        f'    {fn_name}("' + _escape_sober_double(left) + D + _escape_sober_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'sober88019')


def emit_qed(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n') and D in raw[:-1]:
        body = raw[:-1]
        fn_name = 'println'
    else:
        body = raw
        fn_name = 'print'
    left, right = body.split(D)
    prog = (
        'fn main() -> int {\n'
        f'    {fn_name}("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'qed88019')


def emit_helium_rust(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'function main()\n'
        '{\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'heliumrust88019')


def emit_lge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'let main: int = () -> str_print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lge88019')


wrap = {
    'sober88019': emit_sober,
    'qed88019': emit_qed,
    'heliumrust88019': emit_helium_rust,
    'lge88019': emit_lge,
}


# --- Positive controls & negative checks ---

_SOBER_CTRL_1 = """\
// Collatz steps, error types, catch, and task.Map
package main

import "std/iter"
import "std/task"

type TooLarge error {
    n int
}

func steps(n int) (int, error?) {
    if n > 1000000000 {
        return 0, TooLarge{n: n}
    }
    mut x := n
    mut k := 0
    while x != 1 {
        x = if x % 2 == 0 { x / 2 } else { 3 * x + 1 }
        k += 1
    }
    return k, nil
}

func main() int {
    mut ns := mut []int{}
    for i <- iter.Range(1, 11) {
        ns = append(ns, i)
    }
    ks, err := task.Map(ns, (n) => steps(n) catch -1)
    if err != nil {
        return 1
    }
    mut best := 0
    for k <- ks {
        if k > best {
            best = k
        }
    }
    println("longest: ${best}")
    return 0
}
"""

_SOBER_CTRL_2 = """\
// Expression-oriented if/else and string interpolation
package main

func classify(x int) string {
    return if x < 0 {
        "neg"
    } else if x == 0 {
        "zero"
    } else {
        "pos"
    }
}

func main() int {
    a := classify(-5)
    b := classify(0)
    c := classify(7)
    println("kind=${a},${b},${c}")
    return 0
}
"""

_SOBER_CTRL_3 = """\
// While loop, break/continue, and multi-return catch
package main

type BadInput error {
    val int
}

func safe_div(a int, b int) (int, error?) {
    if b == 0 {
        return 0, BadInput{val: a}
    }
    return a / b, nil
}

func main() int {
    mut i := 0
    mut sum := 0
    while i < 8 {
        i += 1
        if i == 4 {
            continue
        }
        if i == 7 {
            break
        }
        sum += i
    }
    q := safe_div(20, 0) catch 99
    println("sum=${sum} q=${q}")
    return 0
}
"""

_SOBER_CTRL_4 = """\
// Block comments and boolean logic
package main

/* Multi-line
   block comment */
func main() int {
    ok := (3 < 5) && !(1 == 2)
    tag := if ok { "yes" } else { "no" }
    println("ok=${tag}")
    return 0
}
"""

_QED_CTRL_1 = """\
// Imports, arrays, for-in loop, prove, and f-string
import math { clamp_i };

fn sum(arr: int[]) -> int {
    let total = 0;
    for x in arr {
        total += x;
    }
    return total;
}

fn main() -> int {
    let nums = [10, 20, 30, 40];
    prove(nums.len == 4);
    println(f"clamped={clamp_i(150, 0, 100)}, sum={sum(nums)}");
    return 0;
}
"""

_QED_CTRL_2 = """\
// Byte slice casts and bytes.to_hex
import bytes;

fn main() {
    let data = [0 as u8, 255 as u8, 65 as u8];
    let hex = bytes.to_hex(data);
    println(data.len, hex);
}
"""

_QED_CTRL_3 = """\
// Recursion, conditionals, and while/break
fn fib(n: int) -> int {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() -> int {
    let i = 0;
    let acc = 0;
    while i < 6 {
        i += 1;
        if i == 3 {
            continue;
        }
        acc += i;
    }
    println(f"fib7={fib(7)} acc={acc}");
    return 0;
}
"""

_QED_CTRL_4 = """\
/* Block comment, string escape, and boolean ops */
fn main() -> int {
    let ok = (10 > 2) && !(3 == 4);
    if ok {
        println("{\\"name\\":\\"qed\\"}");
    } else {
        println("fail");
    }
    return 0;
}
"""

_HELIUM_CTRL_1 = """\
fetch <std_lib>

function add(dec a : Integer, dec b : Integer) -> Integer
{
    return a + b;
}

function main()
{
    dec result = add(10, 20);
    print(result);
    return 0;
}
"""

_HELIUM_CTRL_2 = """\
function main()
{
    dec name = "Helium";
    dec age = 10;
    dec ch = 'a';
    print("Hello, ");
    print(name);
    print(" ");
    print(age);
    print(" ");
    print(ch);
    print("\\n");
    return 0;
}
"""

_HELIUM_CTRL_3 = """\
class Player
{
    dec health : Integer;

    function take_damage(dec amount : Integer, dec this : Player)
    {
        this.health = this.health - amount;
    }
}

function main()
{
    dec p = Player(100);
    p.take_damage(35, p);
    p.take_damage(15);
    print(p.health);
    print("\\n");
    return 0;
}
"""

_HELIUM_CTRL_4 = """\
function multiply(dec a : Integer, dec b : Integer) -> Integer
{
    return a * b;
}

function main()
{
    dec size = 4;
    dec buf = [Integer, size];
    dec numbers = [1, 2, 3, 4, 5];
    buf[2] = multiply(numbers[3], numbers[4]);
    print(buf[2]);
    print(",");
    print(buf[0]);
    print("\\n");
    return 0;
}
"""

_LGE_CTRL_1 = """\
# Arithmetic, helper functions, and int_to_str
let double: int = (x: int) -> x * 2
let calc: int = (a: int, b: int) -> double(a) + b
let main: int = () -> str_print(int_to_str(calc(10, 22)))
"""

_LGE_CTRL_2 = """\
# String builtins and backslash line continuation
let base: str = () -> "hello world"
let tail: str = () -> str_sub(base(), 6, str_len(base()))
let main: int = () -> \\
    str_print(str_sub("xxworldyy", str_find("xxworldyy", tail()), 7))
"""

_LGE_CTRL_3 = """\
# Higher-order func type and float conversion
let inc: int = (n: int) -> n + 1
let twice: int = (f: func, x: int) -> f(f(x))
let scale: float = (v: float) -> v * 2.0
let main: int = () -> str_print(float_to_str(scale(str_to_float("3.5")) + twice(inc, 1) * 0.0))
"""

_LGE_CTRL_4 = """\
# str_cmp, str_to_int, and str_at
let main: int = () -> str_print(int_to_str(str_cmp("lge", "lge") * 100 + str_to_int("23") + str_len("ab")))
"""


SPECS = {
    'sober88019': (
        'sober',
        'Sober value-oriented Go-like expression-oriented language (package/import/type error/func/mut/:=/if-else/while/for-in/catch/=> lambdas/${} interp/println) / CPython WASI',
        'https://github.com/sober-lang/sober',
        [
            (_SOBER_CTRL_1, 'longest: 19\n'),
            (_SOBER_CTRL_2, 'kind=neg,zero,pos\n'),
            (_SOBER_CTRL_3, 'sum=17 q=99\n'),
            (_SOBER_CTRL_4, 'ok=yes\n'),
        ],
        [
            'package main\nfunc helper() int { return 1 }\n',
            'package main\nfunc main() int {\n    println("unterminated)\n    return 0\n}\n',
            'package main\nfunc main() int {\n    println(unknown_var)\n    return 0\n}\n',
            'package main\nfunc main() int {\n    x := 1 / 0\n    return x\n}\n',
        ],
    ),
    'qed88019': (
        'qed',
        'QED statically-typed C-compatible systems language with verification (import/fn/let/for-in/if-else/prove/as casts/bytes/math/f-strings/println) / CPython WASI',
        'https://github.com/sqweeet/qed',
        [
            (_QED_CTRL_1, 'clamped=100, sum=100\n'),
            (_QED_CTRL_2, '3 00ff41\n'),
            (_QED_CTRL_3, 'fib7=13 acc=18\n'),
            (_QED_CTRL_4, '{"name":"qed"}\n'),
        ],
        [
            'fn main() -> int { prove(1 == 2); return 0; }\n',
            'fn helper() -> int { return 1; }\n',
            'fn main() -> int { println("unterminated); return 0; }\n',
            'fn main() -> int { println(missing_ident); return 0; }\n',
        ],
    ),
    'heliumrust88019': (
        'Helium-Rust',
        'Helium-Rust compiled experimental language (fetch/function ->/class/this/dec/sized and literal arrays/return/print) / CPython WASI',
        'https://github.com/hamelech2008/Helium-Rust',
        [
            (_HELIUM_CTRL_1, '30'),
            (_HELIUM_CTRL_2, 'Hello, Helium 10 a\n'),
            (_HELIUM_CTRL_3, '50\n'),
            (_HELIUM_CTRL_4, '20,0\n'),
        ],
        [
            'function helper() { return 1; }\n',
            'function main() { print("unterminated); return 0; }\n',
            'function main() { print(missing_var); return 0; }\n',
            'function main() { dec x = 10 / 0; print(x); }\n',
        ],
    ),
    'lge88019': (
        'lge-compiler',
        'LGE (Lambda g(e)) typed functional language (let name: type = (p: type) -> expr, int/float/char/str/func, str_*/int_to_str/float_to_str, # comments, \\ cont) / CPython WASI',
        'https://github.com/weyh/lge-compiler',
        [
            (_LGE_CTRL_1, '42'),
            (_LGE_CTRL_2, 'world'),
            (_LGE_CTRL_3, '7.0'),
            (_LGE_CTRL_4, '125'),
        ],
        [
            'let main: int = () -> unknown_fn(1)\n',
            'let main: int = () -> str_print("unterminated)\n',
            'let main = () -> 1\n',
            'let main: int = () -> str_len(123)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88019a.py', k], tests, ref)
