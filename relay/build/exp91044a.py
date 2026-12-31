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


def _escape_c_double(s, escape_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif escape_dollar and c == '$':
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


def emit_tress(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tress wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'disp("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'tress91044')


def emit_kalvita(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kalvita wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '[SCRIPTTYPE KALVITA VERSION 1]\n'
        'kal.OnStart {\n'
        '    con.Print("'
        + _escape_c_double(left, escape_dollar=True)
        + D
        + _escape_c_double(right, escape_dollar=True)
        + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'kalvita91044')


def emit_zime(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import "std/io"\n'
        'fn main() -> i32 {\n'
        '    io_print("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zime91044')


wrap = {
    'tress91044': emit_tress,
    'kalvita91044': emit_kalvita,
    'zime91044': emit_zime,
}


_TRESS_CTRL_1 = """\
class Animal {
    init str: name
    fnc Animal(name: str) {
        this.name = name
    }
    fnc speak() {
        disp(this.name + " makes a sound")
    }
}

class Dog extend Animal {
    fnc Dog(name: str) {
        parent.Animal(name)
    }
    fnc speak() {
        disp(this.name + " barks!")
    }
}

let pet = Dog("Buddy")
pet.speak()
init int: age = 25
let str: msg = $"Name={pet.name},Age={age}"
disp(msg)
"""

_TRESS_CTRL_2 = """\
@memoize
fnc fib:int(n: int) {
    if n <= 1 { return n; }
    return fib(n - 1) + fib(n - 2);
}

@pre[b != 0]
@post[result == a / b]
fnc safe_div:int(a:int, b:int) {
    return a / b;
}

let addOne = fnc? x:int -> x + 1
let triple = fnc? x:int -> x * 3
let piped = 4 |> addOne() |> triple()
disp(fib(10), safe_div(27, 4), piped)
"""

_TRESS_CTRL_3 = """\
source "std_math.trs" as math
source "std_json.trs" as json

init int: n = 64
let steps = 0
converge (n) while (n > 1) {
    n = n / 2
    steps = steps + 1
}

try {
    let bad = 10 / 0
    disp(bad)
} expect err {
    disp("caught:" + err)
} final {
    disp("steps=" + str(steps), "fib7=" + str(math.fibonacci(7)))
}

let obj = json.load("{\\"k\\": 99}")
disp(obj.k)
"""

_TRESS_CTRL_4 = """\
let list = [10, 20, 30, 40, 50]
let total = 0
for item in list {
    if item == 30 { cont }
    if item == 50 { break }
    total = total + item
}

fnc classify(x: int) {
    match (x) {
        case 1 -> disp("one")
        case 2 -> disp("two")
        default -> disp("other")
    }
}

classify(2)
classify(9)
disp(total)
"""


_KALVITA_CTRL_1 = """\
[SCRIPTTYPE KALVITA VERSION 1]
kal.OnStart {
    var local names array = ["nova", "kael", "lyra"]
    for (name in var.names) {
        con.Print("hi ${var.name}!")
    }
    var local add function = (a, b) {
        return(arg.a + arg.b)
    }
    con.Print(add(19, 23))
}
"""

_KALVITA_CTRL_2 = """\
[SCRIPTTYPE KALVITA VERSION 1]
var global base number = 10
kal.OnStart {
    var local acc number = 0
    for (i in 1..6) {
        if (var.i == 3) {
            continue
        }
        var.acc += var.i
    }
    var local greet function = (who = "World") {
        return("Hello, " + arg.who)
    }
    con.Print(var.base + var.acc)
    con.Print(greet())
    con.Print(greet("Kalvita"))
}
"""

_KALVITA_CTRL_3 = """\
[SCRIPTTYPE KALVITA VERSION 1]
kal.OnStart {
    var local a string = "Kalvita"
    var local b string = "kalvita"
    con.Print(var.a == var.b)
    con.Print(var.a === var.b)
    var local bits number = (12 & 10) | (1 << 2)
    con.Print(var.bits)
    try {
        throw(MyErr, "boom")
    } catch (MyErr) {
        con.Print(var.err.type + ":" + var.err.message)
    }
}
"""

_KALVITA_CTRL_4 = """\
[SCRIPTTYPE KALVITA VERSION 1]
kal.OnStart {
    var local nums array = [1, 2, 3, 4, 5]
    var local doubled array = arr.Map(var.nums, (x) { return(arg.x * 2) })
    var local total number = arr.Reduce(var.doubled, (acc, x) { return(arg.acc + arg.x) }, 0)
    con.Print(var.total)
    switch (var.total) {
        case 30 { con.Print("thirty") }
        default { con.Print("other") }
    }
}
"""


_ZIME_CTRL_1 = """\
cimport "stdio.h"

fn main() -> i32 {
    local x: i32 = 5;
    local p: i32* = &x;
    *p = *p + 1;
    printf("%d\\n", x);
    return 0;
}
"""

_ZIME_CTRL_2 = """\
import "std/io"

fn fib(n: i32) -> i32
    if n <= 1 then
        return n
    else
        return fib(n - 1) + fib(n - 2)
    end
end

fn main() -> i32 {
    local sum: i32 = 0
    for i = 1 to 6 step 1 do
        sum += i
    end
    io_println_i32(sum)
    io_println_i32(fib(8))
    return 0
}
"""

_ZIME_CTRL_3 = """\
import "std/io"
import "std/str"

struct Pair {
    a: i32;
    b: i32;
}

fn main() -> i32 {
    local p: Pair = { a: 7, b: 13 }
    local mx: i32 = p.a > p.b ? p.a : p.b
    local tag: str = mx > 10 ? "big" : "small"
    io_print("tag=")
    io_println(tag)
    io_println_i32(str_len(tag) + p.a)
    return 0
}
"""

_ZIME_CTRL_4 = """\
import "std/io"

fn main() -> i32 {
    local acc: i32 = 0
    local i: i32 = 0
    while i < 8 {
        i++
        if i == 4 {
            continue
        }
        if i == 7 {
            break
        }
        acc += i
    }
    local mask: i32 = (6 << 1) ^ 5
    io_println_i32(acc)
    io_println_i32(mask)
    return 0
}
"""


SPECS = {
    'tress91044': (
        'Tress',
        'Tress statically-typed OOP/functional scripting language (init/let/const, fnc/fnc?, class/extend, match, converge, @pre/@post/@memoize, |>, $ interpolation, disp) / CPython WASI',
        'https://github.com/Bennnto/Tress',
        [
            (_TRESS_CTRL_1, 'Buddy barks!\nName=Buddy,Age=25\n'),
            (_TRESS_CTRL_2, '55 6 15\n'),
            (_TRESS_CTRL_3, 'caught:Division by zero\nsteps=6 fib7=13\n99\n'),
            (_TRESS_CTRL_4, 'two\nother\n70\n'),
        ],
        [
            'const int: k = 5\nk = 6\ndisp(k)\n',
            'init int: n = 4\nconverge (n) while (n > 0) {\n    n = n + 1\n}\n',
            'disp(undefined_var)\n',
        ],
    ),
    'kalvita91044': (
        'kalvita',
        'kalvita array-first expression scripting language ([SCRIPTTYPE KALVITA VERSION 1], kal.OnStart, var/arg namespaces, functions, if/for/while/switch, 0..10 ranges, try/catch/throw, con.Print) / CPython WASI',
        'https://github.com/lannositooay53666/kalvita',
        [
            (_KALVITA_CTRL_1, 'hi nova!\nhi kael!\nhi lyra!\n42\n'),
            (_KALVITA_CTRL_2, '22\nHello, World\nHello, Kalvita\n'),
            (_KALVITA_CTRL_3, 'true\nfalse\n12\nMyErr:boom\n'),
            (_KALVITA_CTRL_4, '30\nthirty\n'),
        ],
        [
            'kal.OnStart {\n    con.Print("missing header")\n}\n',
            '[SCRIPTTYPE KALVITA VERSION 1]\nkal.OnStart {\n    assert(false, "failed")\n}\n',
            '[SCRIPTTYPE KALVITA VERSION 1]\nkal.OnStart {\n    con.Print(var.not_defined)\n}\n',
        ],
    ),
    'zime91044': (
        'zime',
        'zime compiled Lua/C-hybrid language (fn/struct/local, pointers &x/*p, arithmetic/bitwise/ternary/++/--, if/elseif/else, while, for to/until/step, {}/end blocks, io_print/io_println/printf) / CPython WASI',
        'https://github.com/bulba2280/zime',
        [
            (_ZIME_CTRL_1, '6\n'),
            (_ZIME_CTRL_2, '21\n21\n'),
            (_ZIME_CTRL_3, 'tag=big\n10\n'),
            (_ZIME_CTRL_4, '17\n9\n'),
        ],
        [
            'fn helper() -> i32 { return 1 }\n',
            'fn main() -> i32 { io_println_i32(missing_var); return 0 }\n',
            'fn main() -> i32 { local z: i32 = 10 / 0; return z }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91044a.py', k], tests, ref)
