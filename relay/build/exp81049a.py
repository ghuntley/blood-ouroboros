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


def _escape_double(s, extra=None, octal=False):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif extra and ch in extra:
            out.append(extra[ch])
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(('\\%03o' if octal else '\\x%02x') % o)
        else:
            out.append(ch)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
        elif ch == '"':
            out.append('\\x22')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(ch)
    return ''.join(out)


def _escape_py_single(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(ch)
    return ''.join(out)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    res = "std.out.puts('" + _escape_js_single(a) + D + _escape_js_single(b) + "')\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    return "print('" + _escape_py_single(a) + D + _escape_py_single(b) + "', end='')\n"


def emit_dawnlang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    esc = {'$': '\\$'}
    text = 'pub fn main() -> Unit !io = print("' + _escape_double(a, esc) + D + _escape_double(b, esc) + '")\n'
    return _make_source(raw, text, 'dawnlang81049')


def emit_abcllvm(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    text = (
        'extern fn printf(fmt: -> const char, ...): int;\n'
        'fn main(): int {\n'
        '    printf("%s", "' + _escape_double(a, octal=True) + D + _escape_double(b, octal=True) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, text, 'abcllvm81049')


def emit_eevo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    text = '(write "' + _escape_double(a) + D + _escape_double(b) + '")\n'
    return _make_source(raw, text, 'eevo81049')


def emit_gloa(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    text = (
        '!import "basic"\n'
        'local main :: () {\n'
        '\tprintf("%s", "' + _escape_double(a) + D + _escape_double(b) + '")\n'
        '}\n'
    )
    return _make_source(raw, text, 'gloa81049')


def emit_tin(raw):
    assert raw.count(D) == 1 and raw.isascii()
    esc = {'{': '\\{'}
    if raw.endswith('\n'):
        a, b = raw[:-1].split(D)
        text = 'echo "' + _escape_double(a, esc) + D + _escape_double(b, esc) + '"\n'
    else:
        a, b = raw.split(D)
        text = 'write("' + _escape_double(a, esc) + D + _escape_double(b, esc) + '")\n'
    return _make_source(raw, text, 'tin81049')


def emit_newt(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        a, b = raw[:-1].split(D)
        text = 'print("' + _escape_double(a) + D + _escape_double(b) + '")\n'
    else:
        a, b = raw.split(D)
        text = 'write("' + _escape_double(a) + D + _escape_double(b) + '")\n'
    return _make_source(raw, text, 'newt81049')


def emit_goldlang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    text = 'func main() {\n    print("' + _escape_double(a) + D + _escape_double(b) + '")\n}\n'
    return _make_source(raw, text, 'goldlang81049')


def emit_blombly(raw):
    assert raw.count(D) == 1 and raw.isascii()
    esc = {'!': '\\!'}
    if raw.endswith('\n'):
        a, b = raw[:-1].split(D)
        text = 'print("' + _escape_double(a, esc) + D + _escape_double(b, esc) + '");\n'
    else:
        a, b = raw.split(D)
        text = 'write("' + _escape_double(a, esc) + D + _escape_double(b, esc) + '");\n'
    return _make_source(raw, text, 'blombly81049')


def emit_yuami(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if raw.endswith('\n'):
        a, b = raw[:-1].split(D)
        text = 'say "' + _escape_double(a) + D + _escape_double(b) + '"\n'
    else:
        a, b = raw.split(D)
        text = 'write "' + _escape_double(a) + D + _escape_double(b) + '"\n'
    return _make_source(raw, text, 'yuami81049')


def emit_uinx(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    text = (
        'need std\n'
        'extern "C" func printf(fmt: ptr u8, ...) -> i32\n'
        'func main() -> i32:\n'
        '    printf("%s", "' + _escape_double(a) + D + _escape_double(b) + '")\n'
        '    return 0\n'
    )
    return _make_source(raw, text, 'uinx81049')


def emit_rcl(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('RCL witness wrapper requires trailing LF')
    a, b = raw[:-1].split(D)
    text = (
        'reality Emit {\n'
        '  facet out : Text = "' + _escape_double(a) + D + _escape_double(b) + '"\n'
        '  subject emitter {\n'
        '    warrant world.write on world\n'
        '  }\n'
        '  emergence emit {\n'
        '    cause emitter\n'
        '    needs world.write on world\n'
        '    witness out\n'
        '  }\n'
        '  realize emit\n'
        '}\n'
    )
    return _make_source(raw, text, 'rcl81049')


wrap = {
    'dawnlang81049': emit_dawnlang,
    'abcllvm81049': emit_abcllvm,
    'eevo81049': emit_eevo,
    'gloa81049': emit_gloa,
    'tin81049': emit_tin,
    'newt81049': emit_newt,
    'goldlang81049': emit_goldlang,
    'blombly81049': emit_blombly,
    'yuami81049': emit_yuami,
    'uinx81049': emit_uinx,
    'rcl81049': emit_rcl,
}


SPECS = {
    'dawnlang81049': (
        'dawn-lang',
        'Dawn functional language with ADTs, match, pipes, !io effect system / CPython WASI',
        'https://github.com/dawnlang-org/dawn-lang',
        [
            (
                'type Shape =\n'
                '  | Circle(r: Float)\n'
                '  | Rect(w: Float, h: Float)\n'
                'fn area(s: Shape) -> Float =\n'
                '  match s {\n'
                '    Circle(r) -> 3.0 * r * r\n'
                '    Rect(w, h) -> w * h\n'
                '  }\n'
                'pub fn main() -> Unit !io =\n'
                '  [Circle(2.0), Rect(3.0, 4.0)]\n'
                '    |> map(area)\n'
                '    |> fold(0.0, (a, x) => a + x)\n'
                '    |> t => println("total: ${t}")\n',
                'total: 24.0\n',
            ),
            (
                'fn fact(n: Int) -> Int = if n <= 1 1 else n * fact(n - 1)\n'
                'pub fn main() -> Unit !io = {\n'
                '  var sum = 0\n'
                '  for i in 1..6 {\n'
                '    sum = sum + i\n'
                '  }\n'
                '  println("${fact(5)}:${sum}")\n'
                '}\n',
                '120:15\n',
            ),
            (
                'type Expr = | Lit(n: Int) | Add(a: Expr, b: Expr)\n'
                'fn eval(e: Expr) -> Int =\n'
                '  match e {\n'
                '    Lit(n) -> n\n'
                '    Add(a, b) -> eval(a) + eval(b)\n'
                '  }\n'
                'pub fn main() -> Unit !io = println(eval(Add(Lit(19), Lit(23))))\n',
                '42\n',
            ),
            (
                emit_dawnlang('a$b"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a$b"c\\d\nZ\n',
            ),
        ],
        [
            'fn pure_bad() -> Unit = println("no io effect")\npub fn main() -> Unit !io = pure_bad()\n',
            'type Color = | Red | Blue\npub fn main() -> Unit !io = println(match Red { Red -> 1 })\n',
        ],
    ),
    'abcllvm81049': (
        'abc-llvm',
        'ABC (A Better C) systems language with left-to-right declarations, pointers, structs / CPython WASI',
        'https://github.com/michael-lehn/abc-llvm',
        [
            (
                'extern fn printf(fmt: -> const char, ...): int;\n'
                'fn gcd(a: int, b: int): int {\n'
                '    while (b != 0) {\n'
                '        local t := a % b;\n'
                '        a = b;\n'
                '        b = t;\n'
                '    }\n'
                '    return a;\n'
                '}\n'
                'fn main(): int {\n'
                '    printf("%d\\n", gcd(84, 30));\n'
                '    return 0;\n'
                '}\n',
                '6\n',
            ),
            (
                'extern fn printf(fmt: -> const char, ...): int;\n'
                'struct Point { x: int; y: int; };\n'
                'fn main(): int {\n'
                '    local p: Point = {10, 20};\n'
                '    local ptr: -> Point = &p;\n'
                '    ptr->x += 5;\n'
                '    local v: int = 1;\n'
                '    local pv: -> int = &v;\n'
                '    pv-> = 7;\n'
                '    printf("%d,%d\\n", p.x + p.y, v);\n'
                '    return 0;\n'
                '}\n',
                '35,7\n',
            ),
            (
                'extern fn printf(fmt: -> const char, ...): int;\n'
                'fn main(): int {\n'
                '    local arr: array[4] of int = {3, 6, 9, 12};\n'
                '    local sum: int = 0;\n'
                '    for (local i := 0; i < 4; i++) {\n'
                '        sum += arr[i];\n'
                '    }\n'
                '    local tag := sum > 20 then "big" else "small";\n'
                '    printf("%s:%d\\n", tag, sum);\n'
                '    return 0;\n'
                '}\n',
                'big:30\n',
            ),
            (
                emit_abcllvm('a\'b"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a\'b"c\\d\nZ\n',
            ),
        ],
        [
            'fn main(): int {\n    local c: readonly int = 5;\n    c = 6;\n    return 0;\n}\n',
            'fn main(): int {\n    assert(1 == 2);\n    return 0;\n}\n',
        ],
    ),
    'eevo81049': (
        'eevo',
        'eevo Lisp-family functional scripting language (formerly tisp) with indentation and f-strings / CPython WASI',
        'https://github.com/eevolang/eevo',
        [
            (
                'def (fib n)\n'
                '  "Fibonacci number of n"\n'
                '  if (< n 2)\n'
                '    n\n'
                '    + (fib (- n 1)) (fib (- n 2))\n'
                'fib 10\n',
                '55\n',
            ),
            (
                'def (factorial n)\n'
                '  if (= n 1)\n'
                '    1\n'
                '    * n factorial((- n 1))\n'
                '(factorial 5)\n',
                '120\n',
            ),
            (
                'def best-friend "Sisko"\n'
                'def (greet name) f"Hello, {name}!"\n'
                'map greet [best-friend "O\'Brien" \'Quark]\n',
                '["Hello, Sisko!" "Hello, O\'Brien!" "Hello, Quark!"]\n',
            ),
            (
                emit_eevo('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            '(+ 1 missing_sym)\n',
            '(/ 10 0)\n',
        ],
    ),
    'gloa81049': (
        'Gloa',
        'Glóa statically typed Lua-compiling language with structs, switch, !run comptime / CPython WASI',
        'https://github.com/ReFreezed/Gloa',
        [
            (
                '!import "basic"\n'
                'local Entity :: struct {\n'
                '    name = "none",\n'
                '    x: int = 0,\n'
                '    y: int = 0,\n'
                '}\n'
                'local main :: () {\n'
                '    local e: Entity = {x=5, y=7}\n'
                '    printf("%s:%d\\n", e.name, e.x + e.y)\n'
                '}\n',
                'none:12\n',
            ),
            (
                '!import "basic"\n'
                'local pair :: (a: int, b: int) -> int, int {\n'
                '    return a + b, a * b\n'
                '}\n'
                'local main :: () {\n'
                '    local s, p := pair(6, 7)\n'
                '    print(s, p)\n'
                '}\n',
                '13\t42\n',
            ),
            (
                '!import "basic"\n'
                'local COMPTIME_SUM :: !run (10 + 20 + 12)\n'
                'local main :: () {\n'
                '    local count = 2\n'
                '    if count == {\n'
                '        case 1: print("one")\n'
                '        case 2: !through\n'
                '        case 3: printf("two_or_three:%d\\n", COMPTIME_SUM)\n'
                '    }\n'
                '}\n',
                'two_or_three:42\n',
            ),
            (
                emit_gloa('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            '!import "basic"\nlocal C :: 5\nlocal main :: () { C = 6 }\n',
            'local main :: () { print("no basic import") }\n',
        ],
    ),
    'tin81049': (
        'tin',
        'tin expression-oriented systems language with where-pattern guards, structs, Result/try / CPython WASI',
        'https://github.com/Azer0s/tin',
        [
            (
                'fn fib(n u32) u32 =\n'
                '  where n <= 1: n\n'
                '  where _:      fib(n - 1) + fib(n - 2)\n'
                'echo fib(10)\n',
                '55\n',
            ),
            (
                'struct Person =\n'
                '  name string\n'
                '  age  u8\n'
                '  fn show(this Person) string = return "{this.name} is {this.age}"\n'
                'let pete = Person{name: "Pete", age: 20}\n'
                'echo pete.show()\n',
                'Pete is 20\n',
            ),
            (
                'use errors\n'
                'use strings\n'
                'fn parse_pair(s string) Result[(i64, i64), errors::Err] =\n'
                '  let parts = strings::split(s, ",")\n'
                '  if len(parts) != 2:\n'
                '    return Err(errors::new("bad"))\n'
                '  let a = try strings::parse_int(parts[0])\n'
                '  let b = try strings::parse_int(parts[1])\n'
                '  return Ok((a, b))\n'
                'fn main() Result[Unit, errors::Err] =\n'
                '  let (x, y) = try parse_pair("12,30")\n'
                '  echo "{x} + {y} = {x + y}"\n'
                '  return Ok(())\n',
                '12 + 30 = 42\n',
            ),
            (
                emit_tin('a{b}"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a{b}"c\\d\nZ\n',
            ),
        ],
        [
            'fn only_pos(n i64) i64 =\n  where n > 0: n\necho only_pos(-5)\n',
            'echo missing_ident\n',
        ],
    ),
    'newt81049': (
        'newt',
        'newt statically typed language with @type defaults, immutable records/with, sum types/match / CPython WASI',
        'https://github.com/cqcallaw/newt',
        [
            (
                '$target 1.0\n'
                'point { x:int, y:int = 10 }\n'
                'p1:point = @point with { x = 32 }\n'
                'print(p1.x + p1.y)\n',
                '42\n',
            ),
            (
                'result {\n'
                '    value:double\n'
                '    | error {\n'
                '        code:int,\n'
                '        message:string\n'
                '    }\n'
                '}\n'
                'res:result = @result.error with { code = 3, message = "disk" }\n'
                'match (res)\n'
                '    value {\n'
                '        print("val")\n'
                '    }\n'
                '    | error {\n'
                '        print("err:" + error.message)\n'
                '    }\n',
                'err:disk\n',
            ),
            (
                'apply := (a:int, b:(int) -> int) -> int {\n'
                '    return b(a)\n'
                '}\n'
                'sq := (d:int) -> int { return d * d }\n'
                'arr:int[]\n'
                'arr[2] = apply(5, sq)\n'
                'print(arr[2])\n',
                '25\n',
            ),
            (
                emit_newt('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'point { x:int, y:int }\np:point = @point\np.x = 50\n',
            '$target 99.0\nprint("bad")\n',
        ],
    ),
    'goldlang81049': (
        'GoldLang-Bootstrap',
        'GoldLang safety-checked language with own/lock/unlock/copy ownership and checked math / CPython WASI',
        'https://github.com/GoldLanguage/GoldLang-Bootstrap',
        [
            (
                'const BASE int32 = 10\n'
                'func add(a int32, b int32) int32 {\n'
                '    return a + b\n'
                '}\n'
                'func main() {\n'
                '    own x int32 = 5\n'
                '    unlock x\n'
                '    x = add(x, BASE)\n'
                '    own y int32 = copy(x)\n'
                '    println(x + y)\n'
                '}\n',
                '30\n',
            ),
            (
                'func give_2() (int32, int32) {\n'
                '    return 19, 23\n'
                '}\n'
                'func main() {\n'
                '    own a int32, b int32 = give_2()\n'
                '    own sum int32\n'
                '    for i in range(1, 5) {\n'
                '        sum = sum + i\n'
                '    }\n'
                '    own msg string = format("r={sum}")\n'
                '    println(a + b, msg)\n'
                '}\n',
                '42 r=10\n',
            ),
            (
                'func main() {\n'
                '    own arr []int32 = [2, 4, 6, 8]\n'
                '    own sl []int32 = arr[1:3]\n'
                '    own total int32\n'
                '    for v in sl {\n'
                '        total = total + v\n'
                '    }\n'
                '    println(total)\n'
                '}\n',
                '10\n',
            ),
            (
                emit_goldlang('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'func main() {\n    own x int32 = 1\n    x = 2\n}\n',
            'func main() {\n    own a int32 = 1\n    own b int32 = a\n    println(a)\n}\n',
        ],
    ),
    'blombly81049': (
        'Blombly',
        'Blombly dynamic block language with final/new structs, => closures, !{expr} interpolation / CPython WASI',
        'https://github.com/maniospas/Blombly',
        [
            (
                'final Point = {\n'
                '    str() => "(!{this.x}, !{this.y})";\n'
                '    add(other) => new {\n'
                '        Point:\n'
                '        x = this..x + other.x;\n'
                '        y = this..y + other.y;\n'
                '    }\n'
                '}\n'
                'a = new {Point: x=1; y=2};\n'
                'b = new {Point: x=3; y=4};\n'
                'c = a + b;\n'
                'print("!{a} + !{b} = !{c}");\n',
                '(1, 2) + (3, 4) = (4, 6)\n',
            ),
            (
                'n = 4;\n'
                'fmt(x) => x[".2f"];\n'
                'print(fmt(2.5 ^ n));\n',
                '39.06\n',
            ),
            (
                'sum = 0;\n'
                'i = 1;\n'
                'while(i <= 5) {\n'
                '    if(i % 2 == 1) sum = sum + i;\n'
                '    i = i + 1;\n'
                '}\n'
                'print(sum);\n',
                '9\n',
            ),
            (
                emit_blombly('a!{b}"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a!{b}"c\\d\nZ\n',
            ),
        ],
        [
            'final x = 10;\nx = 20;\n',
            'print(undefined_var);\n',
        ],
    ),
    'yuami81049': (
        'yuami',
        'Yuami functional scripting language with algebraic effects (act/catch continuations) and blocks / CPython WASI',
        'https://github.com/momota1029/yuami',
        [
            (
                'my twice x = x + x\n'
                'say twice 21\n',
                '42\n',
            ),
            (
                'act flip:\n'
                '    our coin: () -> bool\n'
                'pub all_paths(action) = catch action:\n'
                '    flip::coin(), k -> all_paths(k true) + all_paths(k false)\n'
                '    v -> [v]\n'
                'my paths = all_paths:\n'
                '    my a = if flip::coin(): 10 else: 0\n'
                '    my b = if flip::coin(): 1 else: 0\n'
                '    a + b\n'
                'say paths\n',
                '[11, 10, 1, 0]\n',
            ),
            (
                '{\n'
                '    my a = each 1..10\n'
                '    my b = each a..10\n'
                '    my c = each b..10\n'
                '    guard: a * a + b * b == c * c\n'
                '    (a, b, c)\n'
                '}.list.say\n',
                '[(3, 4, 5), (6, 8, 10)]\n',
            ),
            (
                emit_yuami('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'act boom:\n    our fail: () -> int\nsay boom::fail()\n',
            'say missing_binding\n',
        ],
    ),
    'uinx81049': (
        'Uinx',
        'Uinx Python-syntax AOT systems language with struct/extend, move/borrow mut/deref ownership / CPython WASI',
        'https://github.com/ViudiraTech/Uinx',
        [
            (
                'need std\n'
                'extern "C" func printf(fmt: ptr u8, ...) -> i32\n'
                'struct Counter:\n'
                '    value: i32\n'
                'extend Counter:\n'
                '    public func add(self: mutref Self, amount: i32) -> unit:\n'
                '        self.value += amount\n'
                '        return\n'
                'func main() -> i32:\n'
                '    var c = new Counter(value=40)\n'
                '    c.add(2)\n'
                '    printf("%d\\n", c.value)\n'
                '    return 0\n',
                '42\n',
            ),
            (
                'need std\n'
                'extern "C" func printf(fmt: ptr u8, ...) -> i32\n'
                'func gcd(a0: u64, b0: u64) -> u64:\n'
                '    var a = a0\n'
                '    var b = b0\n'
                '    while b != 0:\n'
                '        val next = a % b\n'
                '        a = b\n'
                '        b = next\n'
                '    return a\n'
                'func main() -> i32:\n'
                '    printf("%d\\n", gcd(105, 42))\n'
                '    return 0\n',
                '21\n',
            ),
            (
                'need std\n'
                'extern "C" func printf(fmt: ptr u8, ...) -> i32\n'
                'func main() -> i32:\n'
                '    var value = 10\n'
                '    val view = borrow mut value\n'
                '    deref view = 27\n'
                '    printf("%d\\n", value)\n'
                '    return 0\n',
                '27\n',
            ),
            (
                emit_uinx('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'func main() -> i32:\n    var value = 10\n    val view = borrow mut value\n    value = 20\n    return 0\n',
            'struct P:\n    id: i32\nfunc take(p: P) -> i32:\n    return p.id\nfunc main() -> i32:\n    val p = new P(id=1)\n    val q = move p\n    return take(p)\n',
        ],
    ),
    'rcl81049': (
        'RCL',
        'RCL Reality Compiler Language with facets, subjects, warrants, foresee/realize emergences / CPython WASI',
        'https://github.com/xingxuling/RCL',
        [
            (
                'reality FirstLight {\n'
                '  facet world.greeting : Text = "unformed"\n'
                '  subject founder {\n'
                '    facet awareness : Number = 0\n'
                '    warrant world.write on world\n'
                '  }\n'
                '  emergence hello {\n'
                '    cause founder\n'
                '    when world.greeting == "unformed"\n'
                '    needs world.write on world\n'
                '    alter world.greeting <- "Hello, reality."\n'
                '    alter founder.awareness <- founder.awareness + 1\n'
                '    preserve founder.awareness >= 0\n'
                '    witness world.greeting + ":" + founder.awareness\n'
                '  }\n'
                '  foresee hello\n'
                '  realize hello\n'
                '}\n',
                'Hello, reality.:1\n',
            ),
            (
                'reality Counter {\n'
                '  facet n : Number = 0\n'
                '  facet acc : Number = 0\n'
                '  subject actor {\n'
                '    warrant state.step on counter\n'
                '  }\n'
                '  emergence step {\n'
                '    cause actor\n'
                '    when n < 5\n'
                '    needs state.step on counter\n'
                '    alter n <- n + 1\n'
                '    alter acc <- acc + n\n'
                '    preserve acc >= 0\n'
                '  }\n'
                '  emergence report {\n'
                '    cause actor\n'
                '    needs state.step on counter\n'
                '    witness "sum=" + acc\n'
                '  }\n'
                '  while n < 5 {\n'
                '    realize step\n'
                '  }\n'
                '  realize report\n'
                '}\n',
                'sum=15\n',
            ),
            (
                'reality Projection {\n'
                '  facet balance : Number = 100\n'
                '  subject owner {\n'
                '    warrant ledger.debit on vault\n'
                '  }\n'
                '  emergence debit {\n'
                '    cause owner\n'
                '    needs ledger.debit on vault\n'
                '    alter balance <- balance - 35\n'
                '    preserve balance >= 0\n'
                '    witness balance\n'
                '  }\n'
                '  foresee debit\n'
                '  realize debit\n'
                '}\n',
                '65\n',
            ),
            (
                emit_rcl('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'reality BadWarrant {\n  facet x : Number = 0\n  subject s {}\n  emergence e {\n    cause s\n    needs world.write on world\n    alter x <- 1\n  }\n  realize e\n}\n',
            'reality BadInv {\n  facet x : Number = 1\n  subject s {\n    warrant w.x on w\n  }\n  emergence e {\n    cause s\n    needs w.x on w\n    alter x <- -5\n    preserve x >= 0\n  }\n  realize e\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81049a.py', k], tests, ref)
