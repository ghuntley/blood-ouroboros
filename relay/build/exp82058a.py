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


def emit_gors(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Gors wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'gors82058')


def emit_doka(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('doka_lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'module Relay\n\n'
        'IO.out("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'doka82058')


def emit_mcfl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MCFL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = '$print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'mcfl82058')


def emit_huco(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('huco wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = 'say "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'huco82058')


def emit_parasito(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '# guardar a "' + _escape_c_double(left) + D + _escape_c_double(right) + '" b mostrar c\n'
    return _make_source(raw, prog, 'parasito82058')


def emit_skimskript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SkimSkript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'skimskript82058')


def emit_itmoscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('itmoscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'itmoscript82058')


wrap = {
    'gors82058': emit_gors,
    'doka82058': emit_doka,
    'mcfl82058': emit_mcfl,
    'huco82058': emit_huco,
    'parasito82058': emit_parasito,
    'skimskript82058': emit_skimskript,
    'itmoscript82058': emit_itmoscript,
}


# --- Positive controls ---

_GORS_CTRL_1 = """\
struct Point {
    x: int,
    y: int,
}

fn (p: &Point) norm2() -> int {
    return p.x * p.x + p.y * p.y
}

fn main() {
    let p = Point { x: 3, y: 4 }
    println(p.norm2())
    println(p.x)
}
"""

_GORS_CTRL_2 = """\
fn checked_div(a: int, b: int) -> Result<int, string> {
    if b == 0 {
        return Err("div0")
    }
    return Ok(a / b)
}

fn compute(x: int, d: int) -> Result<int, string> {
    let q = checked_div(x, d)?
    return Ok(q + 5)
}

fn main() {
    match compute(40, 4) {
        Ok(v) => println(v, "ok"),
        Err(e) => println("err", e),
    }
    if let Err(msg) = compute(10, 0) {
        println(msg)
    }
    match checked_div(9, 0) {
        Ok(v) => println(v),
        Err(e) => println("caught", e),
    }
}
"""

_GORS_CTRL_3 = """\
struct Counter {
    val: int,
}

fn (c: &mut Counter) inc(by: int) {
    c.val = c.val + by
}

fn main() {
    let mut c = Counter { val: 10 }
    c.inc(5)
    let nums = [1, 2, 3, 4]
    let mut total = c.val
    for n in nums {
        total = total + n
    }
    println(total)
}
"""

_DOKA_CTRL_1 = """\
module CalculateAverage

    fun calc_average(data):
        sum =: (a, b) -> a + b end
        divide =: (a, b) -> a / b end

        initial_value = 0

        <-  List.reduce(data, :(acc, current) -> sum(acc, current) end , initial_value)
            |> divide(List.length(data))
    end

    grades = [10.0, 8.9, 5, 7.9]

    IO.out("The average is")
    IO.out(calc_average(grades))
"""

_DOKA_CTRL_2 = """\
module PipesAndLambdas

    double = (x) => x * 2
    add_k =: (x, k) =>
        <- x + k
    end

    fun classify(n):
        if (n > 10):
            <- "big"
        else if (n == 10):
            <- "ten"
        else:
            <- "small"
        end
    end

    nums = [1, 3, 5]
    mapped = List.map(nums, double)
    IO.out(mapped)
    IO.out(4 |> add_k(6) |> classify())
"""

_DOKA_CTRL_3 = """\
module RecursionTest
    fun fact(n):
        if (n <= 1):
            <- 1
        else:
            <- n * fact(n - 1)
        end
    end

    IO.out(fact(6))
"""

_MCFL_CTRL_1 = """\
$const const_value = 12
$const other_const = 13

tellraw @a {"text":"${const_value + other_const}"}
$const const_string = "const_value+other_const = ${const_value + other_const}"
$print(const_string)
"""

_MCFL_CTRL_2 = """\
$let output = ""
$for ($let i = 1; i <= 6; i++) {
  $if (i % 3 == 0) {
    $output += "Fizz"
  }
  $if (i % 5 == 0) {
    $output += "Buzz"
  }
  $if (output == "") {
    $output = i
  }
  tellraw @a "${output}"
  $output = ""
}
"""

_MCFL_CTRL_3 = """\
$fn fib(n) {
  $if (n <= 1) {
    $return n
  }
  $return fib(n - 1) + fib(n - 2)
}

$global-let x = 2
$x <<= 3
$print("fib=", fib(7), " x=", ++x)
"""

_HUCO_CTRL_1 = """\
set guests to a list of "Ada", "Grace" and "Alan"

for each guest in guests:
    if guest is "Ada":
        say "Welcome back, {guest}."
    otherwise:
        say "Nice to meet you, {guest}."
"""

_HUCO_CTRL_2 = """\
to decide if n (Integer) is divisible by d (Integer):
    return remainder of n and d is 0

for each n from 1 to 6:
    if n is divisible by 3:
        say "Fizz"
    otherwise if n is divisible by 2:
        say "Even"
    otherwise:
        say n
"""

_HUCO_CTRL_3 = """\
a Person has:
    a name (Text)
    an age (Integer), default 0

set ada to a new Person with name "Ada" and age 36
set copy_ada to ada
add 1 to the age of ada
say "{the name of ada} is {the age of ada}, copy is {the age of copy_ada}."

try:
    set bad to quotient of 10 and 0
    say bad
if it fails with problem:
    say "failed: {problem}"
"""

_PARASITO_CTRL_1 = """\
def login(user):
    # Limpiar Nodo  Almacenar Usuario  "LOS_NUMEROS_" Modulo  Unir Buffer  "SON_SOLO_" Entrada
    # Mostrar Salto Salto Linea
    return user == "admin"
"""

_PARASITO_CTRL_2 = """\
# guardar Inicio 5 Contador
# destino Paso Bucle Ir mostrar Espacio
# espacio Rayo restar Operacion 1 Final
# revisar Cond Bucle Ahora salto Fin
x = 123
"""

_PARASITO_CTRL_3 = """\
# guardar A 6 B archivar C X D multiplicar E X F sumar G 6 H dividir I 7 J mostrar K salto L
"""

_SKIM_CTRL_1 = """\
int Factorial(int number)
{
    if (number == 0 || number == 1)
    {
        return 1;
    }
    else
    {
        return number * Factorial(number - 1);
    }
}

print("fact=" + Factorial(5))
"""

_SKIM_CTRL_2 = """\
def int sum_up(int limit):
    int acc = 0
    int i = 1
    while i <= limit:
        acc = acc + i
        i = i + 1
    return acc

print(sum_up(10))
"""

_SKIM_CTRL_3 = """\
Define integer function f(Integer 'n') :
If n is 0 or n is 1, return 1. Otherwise, return n multiplied by the value of f(n-1).

declare int ans as f(6)
print("f(6)=" + ans)
"""

_ITMO_CTRL_1 = """\
nums = [1, 2, 3, 4, 5]
print(nums[1:4])
print("ha" * 3)

fib = function(n)
    if n == 0 then return 0 end if
    a = 0
    b = 1
    for i in range(1, n, 1)
        c = a + b
        a = b
        b = c
    end for
    return b
end function

print(fib(10))
"""

_ITMO_CTRL_2 = """\
make_adder = function(k)
    return function(x)
        return x + k
    end function
end function

add7 = make_adder(7)
print(add7(35))
print(2 ^ 3 ^ 2)
"""

_ITMO_CTRL_3 = """\
for i in range(1, 6)
    s = "Fizz" * (i % 3 == 0) + "Buzz" * (i % 5 == 0)
    if s == "" then print(i) else print(s) end if
end for
"""


SPECS = {
    'gors82058': (
        'Gors',
        'GoRs compiled language with ownership/borrow checking (struct/fn/methods/let mut/&T/&mut T/Option/Result/?/match/println) / CPython WASI',
        'https://github.com/gors-lang/Gors',
        [
            (_GORS_CTRL_1, '25\n3\n'),
            (_GORS_CTRL_2, '15 ok\ndiv0\ncaught div0\n'),
            (_GORS_CTRL_3, '25\n'),
        ],
        [
            'struct S { x: int }\nfn main() {\n    let a = S { x: 1 }\n    let b = a\n    println(a.x)\n}\n',
            'fn main() {\n    let x = 1\n    x = 2\n}\n',
            'fn helper() {\n    println("no main")\n}\n',
        ],
    ),
    'doka82058': (
        'doka_lang',
        'Doka functional module language (module/fun/<-/lambdas => and ->/pipe |>/if-else/List.map/List.reduce/IO.out) / CPython WASI',
        'https://github.com/giu7d/doka_lang',
        [
            (_DOKA_CTRL_1, 'The average is\n7.949999999999999\n'),
            (_DOKA_CTRL_2, '[2, 6, 10]\nten\n'),
            (_DOKA_CTRL_3, '720\n'),
        ],
        [
            'IO.out("missing module header")\n',
            'module lowerCase\nIO.out(1)\n',
        ],
    ),
    'mcfl82058': (
        'MCFL',
        'Minecraft Function Language ($let/$const/$global-let/$if/$for/$while/$fn/$print/command lines with ${...} templating) / CPython WASI',
        'https://github.com/JulieWoolie/MCFL',
        [
            (_MCFL_CTRL_1, 'tellraw @a {"text":"25"}\nconst_value+other_const = 25\n'),
            (_MCFL_CTRL_2, 'tellraw @a "1"\ntellraw @a "2"\ntellraw @a "Fizz"\ntellraw @a "4"\ntellraw @a "Buzz"\ntellraw @a "Fizz"\n'),
            (_MCFL_CTRL_3, 'fib=13 x=17\n'),
        ],
        [
            '$const k = 10\n$k = 20\n',
            '$if (1 == 1) {\n$print("unclosed")\n',
        ],
    ),
    'huco82058': (
        'huco',
        'HUCO plain-English statically-typed language (set/let/say/if-otherwise/for each/records/phrases/value-copy/try-fails) / CPython WASI',
        'https://github.com/tgakathunderr/huco',
        [
            (_HUCO_CTRL_1, 'Welcome back, Ada.\nNice to meet you, Grace.\nNice to meet you, Alan.\n'),
            (_HUCO_CTRL_2, '1\nEven\nFizz\nEven\n5\nFizz\n'),
            (_HUCO_CTRL_3, 'Ada is 37, copy is 36.\nfailed: division by zero\n'),
        ],
        [
            'say unknown_var\n',
            'set x to "unterminated\n',
        ],
    ),
    'parasito82058': (
        'parasito',
        'Parasito steganographic VM living in Python # comments (odd VM ISA + even Ghost acrostic glue/labels/loops) / CPython WASI',
        'https://github.com/Cristiangarcia913/parasito',
        [
            (_PARASITO_CTRL_1, 'LOS_NUMEROS_SON_SOLO_\n'),
            (_PARASITO_CTRL_2, '5 4 3 2 1 \n'),
            (_PARASITO_CTRL_3, '6\n'),
        ],
        [
            'x = 42  # no comments with parasito opcodes\n',
            '# badopcode a mostrar b\n',
            '# saltar a missing_lbl b\n',
        ],
    ),
    'skimskript82058': (
        'SkimSkript',
        'SkimSkript multi-style interpreted language (C/Python/English syntax, functions, recursion, if-otherwise, while, try-raise, print) / CPython WASI',
        'https://github.com/SebastianBathrick/SkimSkript',
        [
            (_SKIM_CTRL_1, 'fact=120\n'),
            (_SKIM_CTRL_2, '55\n'),
            (_SKIM_CTRL_3, 'f(6)=720\n'),
        ],
        [
            'print(undeclared_var)\n',
            'int f(int x) {\nprint(x)\n',
        ],
    ),
    'itmoscript82058': (
        'itmoscript',
        'ITMOScript dynamically-typed scripting language (numbers/strings/lists/slicing/closures/if-then-end if/for-range/print) / CPython WASI',
        'https://github.com/notakeith/itmoscript',
        [
            (_ITMO_CTRL_1, '[2, 3, 4]\nhahaha\n55\n'),
            (_ITMO_CTRL_2, '42\n512\n'),
            (_ITMO_CTRL_3, '1\n2\nFizz\n4\nBuzz\n'),
        ],
        [
            'if true then\nprint(1)\n',
            'print(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82058a.py', k], tests, ref)
