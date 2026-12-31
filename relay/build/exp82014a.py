"""Builder module for Wave 820 Lane 14 (exp82014): kraber, ingoly, snake, dingleberry."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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


def _escape_double(s):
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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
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


def emit_kraber(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'declare x as text\n'
        'set x to "' + _escape_double(left) + D + _escape_double(right) + '"\n'
        'x\n'
    )
    return _make_source(raw, prog, 'kraber82014')


def emit_ingoly(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ingoly println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_double(left) + D + _escape_double(right) + '")\n'
    return _make_source(raw, prog, 'ingoly82014')


def emit_snake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_double(left) + D + _escape_double(right) + '")\n'
    return _make_source(raw, prog, 'snake82014')


def emit_dingleberry(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_single(left) + D + _escape_single(right) + "');\n"
    return _make_source(raw, prog, 'dingleberry82014')


labels = {
    'kraber82014': ['kraber', 'Rust-hosted expression/imperative language (declare/set/while/fun/scoped blocks/nand/add/multiply) / QuickJS'],
    'ingoly82014': ['ingoly', 'Go-hosted INLY imperative/OOP language (var :=/if-else/for range/while/declare/class/arrays/println) / QuickJS'],
    'snake82014': ['snake', 'Dynamic expression-oriented language (fn/if-else/while/recursion/variadic raw print) / QuickJS'],
    'dingleberry82014': ['dingleberry', 'Rust-hosted dynamic language (fn/module/struct/constructor/this/first-class fn/raw print) / QuickJS'],
}

wrap = {
    'kraber82014': emit_kraber,
    'ingoly82014': emit_ingoly,
    'snake82014': emit_snake,
    'dingleberry82014': emit_dingleberry,
}

bad = {
    'kraber82014': [
        '',
        'declare x as text\nset x to "unterminated',
        'declare x as whole\nset x to 0\nwhile lt(x 4) {\n  declare y as whole\n  set x to add(x 1)\n  set y to multiply(x 2)\n}\ny',
        'declare x\n',
        'divide(10 0)',
    ],
    'ingoly82014': [
        '',
        'println("unterminated)',
        'var x := ',
        'println(10 / 0)',
        'println(missing_var)',
    ],
    'snake82014': [
        '',
        'print("unterminated)',
        'fn bad(x) { x + 1',
        'print(10 / 0)',
        'print(missing_var)',
    ],
    'dingleberry82014': [
        '',
        "print('unterminated);",
        'print(123)',
        'print(10 / 0);',
        'print(missing_var);',
    ],
}


_KRABER_CTRL1 = """\
declare word as text
set word to "OK, "
set word to multiply(word 2)
set word to join(word "thanks for making Kraber!")
word
"""

_KRABER_CTRL2 = """\
declare a as boolean
set a to nand(true true)
declare b as float
set b to add(1 2)
set b to multiply(b 2)
set b to raise(b 2)
join(a ":" b "\\n")
"""

_KRABER_CTRL3 = """\
declare factorial as function
set factorial to fun (n as whole) as whole
{
  while equal(n 0) {
    return 1
  }
  return multiply(n factorial(add(n -1)))
}
join("fact=" factorial(6) "\\n")
"""

_INGOLY_CTRL1 = """\
var x := 6
var y := 6.89
if (x > 3) && (y > 6) {
    println("true")
} else {
    println("false")
}
for i in [0; 3) {
    println("c1 " + string(i))
}
for i in [0; 4; 2] {
    println("c3 " + string(i))
}
var temp := 1
while temp < 5 {
    if temp == 3 {
        break
    }
    println("w", temp)
    temp = temp + 1
}
"""

_INGOLY_CTRL2 = """\
require @builtins.math

declare simpleSum(x int, y float) -> int {
    return int(x + y)
}

class Vector {
    x float
    y float
    declare get_length() -> float {
        return sqrt(this.x * this.x + this.y * this.y)
    }
}

var z := simpleSum(5, 6.7)
println(z)
var xy := Vector(3, 4)
println(xy.get_length())
var arr := int -> [4, 5, 6]
var str := "abc"
for i in [0; |arr|) {
    println(arr[i], ":", str[i])
}
"""

_INGOLY_CTRL3 = """\
declare fact(n int) -> int {
    if n <= 1 {
        return 1
    }
    return n * fact(n - 1)
}
println("fact=" + string(fact(6)))
"""

_SNAKE_CTRL1 = """\
// calc fibonacci number
fn fib(n) {
    if n < 1 { 0 }
    else {
        if n <= 2 { 1 }
        else { fib(n - 1) + fib(n - 2) }
    }
}

n = 10
print("fib(", n, ") = ", fib(n), "\\n")
"""

_SNAKE_CTRL2 = """\
fn sum_squares(limit) {
    i = 1
    acc = 0
    while i <= limit {
        acc = acc + i * i
        i = i + 1
    }
    acc
}
print("sq=", sum_squares(5))
"""

_SNAKE_CTRL3 = """\
fn classify(x) {
    if x < 0 { "neg" }
    else if x == 0 { "zero" }
    else { "pos" }
}
print(classify(-3), ",", classify(0), ",", classify(7))
"""

_DINGLE_CTRL1 = """\
fn hello_world(name) {
    print('Hello, ', 'World! Hello, ', name);
}
hello_world('Bob');
"""

_DINGLE_CTRL2 = """\
module Foo {
    module Bar {
        fn other_func {
            print('Other func');
        }
    }

    fn foo {
        this.bar('Dave');
    }

    fn bar(name) {
        print('Hello ', name, '! ');
        this.Bar.other_func();
    }
}

fn call_fn(f) = f();
call_fn(Foo.foo);
"""

_DINGLE_CTRL3 = """\
struct Foo(a, b) {
    fn my_fields {
        print('My fields, a: ', this.a, ', b: ', this.b, ';');
    }
}
Foo(10, 20).my_fields();
Foo.my_fields();
"""


def register(reg):
    reg(
        'kraber82014',
        'qjs',
        ['--std', '--script', '/tools/exp82014a_kraber82014.js'],
        [
            (_KRABER_CTRL1, 'OK, OK, thanks for making Kraber!'),
            (_KRABER_CTRL2, 'false:36\n'),
            (_KRABER_CTRL3, 'fact=720\n'),
            (emit_kraber('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'https://github.com/intfract/kraber',
    )
    reg(
        'ingoly82014',
        'qjs',
        ['--std', '--script', '/tools/exp82014a_ingoly82014.js'],
        [
            (_INGOLY_CTRL1, 'true\nc1 0\nc1 1\nc1 2\nc3 0\nc3 2\nc3 4\nw 1\nw 2\n'),
            (_INGOLY_CTRL2, '11\n5\n4 : a\n5 : b\n6 : c\n'),
            (_INGOLY_CTRL3, 'fact=720\n'),
            (emit_ingoly('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        'https://github.com/qnbhd/ingoly',
    )
    reg(
        'snake82014',
        'qjs',
        ['--std', '--script', '/tools/exp82014a_snake82014.js'],
        [
            (_SNAKE_CTRL1, 'fib(10) = 55\n'),
            (_SNAKE_CTRL2, 'sq=55'),
            (_SNAKE_CTRL3, 'neg,zero,pos'),
            (emit_snake('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'https://github.com/terenty-rezman/snake',
    )
    reg(
        'dingleberry82014',
        'qjs',
        ['--std', '--script', '/tools/exp82014a_dingleberry82014.js'],
        [
            (_DINGLE_CTRL1, 'Hello, World! Hello, Bob'),
            (_DINGLE_CTRL2, 'Hello Dave! Other func'),
            (_DINGLE_CTRL3, 'My fields, a: 10, b: 20;My fields, a: null, b: null;'),
            (emit_dingleberry('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'https://github.com/Caleb-o/dingleberry',
    )
