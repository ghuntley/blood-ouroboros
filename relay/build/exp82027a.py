D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_c(s, extra_brace=False):
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
        .replace('\0', '\\0')
    )
    if any(ord(c) < 32 or ord(c) == 127 for c in s):
        s = ''.join(f'\\x{ord(c):02x}' if (ord(c) < 32 or ord(c) == 127) else c for c in s)
    if extra_brace:
        s = s.replace('{', '\\{')
    return s


def _encode_split(raw, extra_brace=False):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _esc_c(left, extra_brace) + D + _esc_c(right, extra_brace)


def emit_linea(raw):
    if raw.endswith('\n'):
        body = (
            'import std.io\n'
            'fn main() -> Result[UInt8, io.IoError] {\n'
            '  io.println("' + _encode_split(raw[:-1], extra_brace=True) + '")?\n'
            '  .Ok(0)\n'
            '}\n'
        )
    else:
        body = (
            'import std.io\n'
            'fn main() -> Result[UInt8, io.IoError] {\n'
            '  io.print("' + _encode_split(raw, extra_brace=True) + '")?\n'
            '  .Ok(0)\n'
            '}\n'
        )
    return _make_source(raw, body, 'linea82027')


def emit_basiccode(raw):
    if not raw.endswith('\n'):
        raise ValueError('BasicCode wrapper requires trailing LF')
    return _make_source(raw, 'print("' + _encode_split(raw[:-1]) + '");\n', 'basiccode82027')


def emit_idem(raw):
    if raw.endswith('\n'):
        body = 'fn main(args: Array[String]) -> Unit = {\n  println("' + _encode_split(raw[:-1]) + '")\n}\n'
    else:
        body = 'fn main(args: Array[String]) -> Unit = {\n  print("' + _encode_split(raw) + '")\n}\n'
    return _make_source(raw, body, 'idem82027')


def emit_ceul(raw):
    return _make_source(raw, 'write "' + _encode_split(raw) + '"\n', 'ceul82027')


def emit_donut(raw):
    if raw.endswith('\n'):
        body = 'require donut\nfun main():\n  println("' + _encode_split(raw[:-1]) + '")\nend\n'
    else:
        body = 'require donut\nfun main():\n  print("' + _encode_split(raw) + '")\nend\n'
    return _make_source(raw, body, 'donut82027')


def emit_szlang(raw):
    if raw.endswith('\n'):
        return _make_source(raw, 'println("' + _encode_split(raw[:-1]) + '");\n', 'szlang82027')
    return _make_source(raw, 'print("' + _encode_split(raw) + '");\n', 'szlang82027')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'linea82027': emit_linea,
    'basiccode82027': emit_basiccode,
    'idem82027': emit_idem,
    'ceul82027': emit_ceul,
    'donut82027': emit_donut,
    'szlang82027': emit_szlang,
}


# ---- Control Programs ----

_LINEA_TIP = """\
import std.io

fn add_tip(inout bill: UInt64) {
    bill += bill / 10
}

fn main() -> Result[UInt8, io.IoError] {
    var bill = UInt64(40)
    add_tip(&bill)
    io.println("Total: {bill}")?
    .Ok(0)
}
"""

_LINEA_TASK = """\
import std.io
import std.mem
import std.task

fn square(sink n: UInt64) -> UInt64 {
    n * n
}

fn main() -> Result[UInt8, io.IoError] {
    var items: mem.Vec[UInt64] = mem.Vec.new()
    for n in 1..=4 {
        &items.push(n).unwrap()
    }
    defer let squares = task.map(items, square)
    for squared in squares.as_slice() {
        io.println("{*squared}")?
    }
    .Ok(0)
}
"""

_LINEA_DEFER = """\
import std.io

fn step() -> Result[UInt64, io.IoError] {
    defer io.print("B")?
    io.print("A")?
    .Ok(1)
}

fn main() -> Result[UInt8, io.IoError] {
    let v = step()?
    if v == 1 {
        io.println("")?
    }
    .Ok(0)
}
"""

_BC_README = """\
// Variable declarations
let x = 10;
let y = 20;
let result = x + y;

// Function definition
function multiply(a, b) {
    return a * b;
}

// Function call and output
let product = multiply(x, y);
print("Sum:", result);
print("Product:", product);

// Conditional statements
if (result > 25) {
    print("Result is greater than 25");
} else {
    print("Result is 25 or less");
}

// Loops
for (let i = 1; i <= 5; i = i + 1) {
    print("Iteration:", i);
}
"""

_BC_FACT = """\
function fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}
let k = 5;
print("fact=" + fact(k));
"""

_BC_BRANCH = """\
let i = 0;
let sum = 0;
while (i < 6) {
    i = i + 1;
    if (i == 3 || i == 6) {
        continue;
    }
    sum = sum + i;
}
print("sum=" + sum);
"""

_IDEM_FACT = """\
fn factorial(n: Int) -> Int =
    if n <= 1 then 1 else n * factorial(n - 1)

fn main(args: Array[String]) -> Unit = {
    println(factorial(10))
}
"""

_IDEM_MATCH = """\
fn label(x: Int | String) -> String =
    match x {
        case 1 => "one",
        case 2 => "two",
        case _ => "other"
    }

fn main(args: Array[String]) -> Unit = {
    let v = 1 + 1;
    println(label(v))
}
"""

_IDEM_ARRAY = """\
fn pick(xs: Array[Int], i: Int) -> Int = xs[i] + xs[i + 1]

fn main(args: Array[String]) -> Unit = {
    let arr = [3, 6, 9];
    let bonus = if len(arr) == 3 then 0 else 100;
    println(pick(arr, 1) + bonus)
}
"""

_CEUL_LOOP = """\
loop 0 10 1 write "Hello"
"""

_CEUL_MIX = """\
write "\\"Hello\\" 100 times!\\n"
loop 0 3 1 write "Hi! " sleep 10
exit
write "UNREACHABLE"
"""

_CEUL_RAW = """\
loop 5 0 -2 write "x"
write n"a\\nb"
"""

_DONUT_CAKE = """\
require donut
require cake

class Main
  fun main() extend cake.App:
    cake.write("Hello World!");
  end
end
"""

_DONUT_OBJ = """\
require donut

class Square
  fun init(x, y, color):
    this.x = x
    this.y = y
    this.color = color
  end
end

fun main():
  sq = new Square(3, 4, "green")
  if sq.x == 3:
    sq.color = "yellow"
  else:
    sq.color = "red"
  end
  println(sq.color + ":" + (sq.x + sq.y))
end
"""

_DONUT_LOOP = """\
require donut

fun fib(n):
  if n <= 1:
    return n
  end
  return fib(n - 1) + fib(n - 2)
end

fun main():
  s = 0
  for i in range(1, 5):
    s = s + i
  end
  println("sum=" + s + ",fib=" + fib(7))
end
"""

_SZ_README = """\
var x = 12f;
println(x);
var arr=[1,2,3];
for(var i = 0;i<arrlen(arr);i=i+1){
    println("Array at index "+to_string(i)+" is "+to_string(arr[i]));
}
"""

_SZ_FUNC = """\
func sum_odds(n) {
    var i = 0;
    var acc = 0;
    while (i < n) {
        i = i + 1;
        if (i % 2 == 0) {
            continue;
        }
        acc += i;
    }
    return acc;
}
println("acc=" + to_string(sum_odds(8)));
"""

_SZ_COND = """\
var a = 2.5f * 4f;
if (a > 12) {
    println("big");
} else if (a == 10) {
    println(to_string(a) + ":ok");
} else {
    println("small");
}
"""


SPECS = {
    'linea82027': (
        'linea',
        'Systems language with linear ownership, inout/&/sink/defer, mem.Vec, task.map, io.println / CPython WASI',
        'https://github.com/arthurgeek/linea',
        [
            (_LINEA_TIP, 'Total: 44\n'),
            (_LINEA_TASK, '1\n4\n9\n16\n'),
            (_LINEA_DEFER, 'AB\n'),
            (emit_linea('a"b\\c{x}\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{x}\nd\nZ\n'),
        ],
        [
            'fn helper() { io.println("no main") }',
            'fn main() { io.println("unclosed) }',
            'fn main() { io.println("{missing_var}")? }',
        ],
    ),
    'basiccode82027': (
        'BasicCode-Compiler',
        'C-like .bac imperative language with let, function, if/else, for/while, print / CPython WASI',
        'https://github.com/Shailesh-Singh-Bisht/BasicCode-Compiler',
        [
            (
                _BC_README,
                'Sum: 30\nProduct: 200\nResult is greater than 25\n'
                'Iteration: 1\nIteration: 2\nIteration: 3\nIteration: 4\nIteration: 5\n',
            ),
            (_BC_FACT, 'fact=120\n'),
            (_BC_BRANCH, 'sum=12\n'),
            (emit_basiccode('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'let x = 1\nprint(x);\n',
            'print("unclosed);',
            'print(missing_var);',
        ],
    ),
    'idem82027': (
        'idem',
        'Deterministic expression-oriented language with typed fn, if/then/else, match, arrays, println / CPython WASI',
        'https://github.com/ImLecus/idem',
        [
            (_IDEM_FACT, '3628800\n'),
            (_IDEM_MATCH, 'two\n'),
            (_IDEM_ARRAY, '15\n'),
            (emit_idem('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn helper(n: Int) -> Int = n',
            'fn main(args: Array[String]) -> Unit = { println(1 / 0) }',
            'fn main(args: Array[String]) -> Unit = { println(missing) }',
        ],
    ),
    'ceul82027': (
        'ceul',
        'Lightweight command language with write, n"..." raw strings, loop start end step, exit / CPython WASI',
        'https://github.com/DaviAlmada-MensaBrasilJB/ceul',
        [
            (_CEUL_LOOP, 'Hello' * 10),
            (_CEUL_MIX, '"Hello" 100 times!\nHi! Hi! Hi! '),
            (_CEUL_RAW, 'xxxa\\nb'),
            (emit_ceul('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'write "unclosed',
            'loop 0 5 0 write "bad"',
            'unknown_cmd "hi"',
        ],
    ),
    'donut82027': (
        'donutscript',
        'CoffeeScript/MoonScript/Ruby-inspired language with require, fun/end, class/new, println / CPython WASI',
        'https://github.com/flashcontent/donutscript',
        [
            (_DONUT_CAKE, 'Hello World!'),
            (_DONUT_OBJ, 'yellow:7\n'),
            (_DONUT_LOOP, 'sum=10,fib=13\n'),
            (emit_donut('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'require donut\nfun other():\n  println("no main")\nend\n',
            'require donut\nfun main():\n  println("missing end")\n',
            'require donut\nfun main():\n  println(unknown_var)\nend\n',
        ],
    ),
    'szlang82027': (
        'szlang',
        'C/Kotlin-style interpreted language with var, 12f floats, arrays, arrlen/to_string, println / CPython WASI',
        'https://github.com/SakizciAdam/szlang',
        [
            (
                _SZ_README,
                '12\nArray at index 0 is 1\nArray at index 1 is 2\nArray at index 2 is 3\n',
            ),
            (_SZ_FUNC, 'acc=16\n'),
            (_SZ_COND, '10:ok\n'),
            (emit_szlang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'var x = 1\nprintln(x);\n',
            'println("unclosed);',
            'println(unknown_var);',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82027a.py', k], tests, ref)
