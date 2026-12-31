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


def _escape_sake_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '#':
            out.append('\\#')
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
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_atlas77(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = (
        'import "std/io";\n'
        'fun main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, text, 'atlas7781030')


def emit_fastpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('FastPy log() emits a trailing newline; raw must end with LF')
    left, right = raw[:-1].split(D)
    text = 'log("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, text, 'fastpy81030')


def emit_mux(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mux print() emits a trailing newline; raw must end with LF')
    left, right = raw[:-1].split(D)
    text = (
        'func main() returns void {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, text, 'mux81030')


def emit_gage(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GAGE println() emits a trailing newline; raw must end with LF')
    left, right = raw[:-1].split(D)
    text = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, text, 'gage81030')


def emit_smol(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Smol core:Out.println! emits a trailing newline; raw must end with LF')
    left, right = raw[:-1].split(D)
    text = (
        'package main;\n'
        'import core;\n'
        'class Main {\n'
        '    static main!() Unit {\n'
        '        do core:Out.println!("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, text, 'smol81030')


def emit_pear(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pear print emits a trailing newline; raw must end with LF')
    left, right = raw[:-1].split(D)
    text = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, text, 'pear81030')


def emit_sake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sake puts() emits a trailing newline; raw must end with LF')
    left, right = raw[:-1].split(D)
    text = 'puts("' + _escape_sake_double(left) + D + _escape_sake_double(right) + '")\n'
    return _make_source(raw, text, 'sake81030')


wrap = {
    'atlas7781030': emit_atlas77,
    'fastpy81030': emit_fastpy,
    'mux81030': emit_mux,
    'gage81030': emit_gage,
    'smol81030': emit_smol,
    'pear81030': emit_pear,
    'sake81030': emit_sake,
}

SPECS = {
    'atlas7781030': (
        'atlas77',
        'Statically typed systems language with fun/struct/intrinsics and print / QuickJS WASI',
        'https://github.com/atlas77-lang/atlas77',
        [
            (
                'import "std/io";\n'
                'fun fib(n: int64) -> int64 {\n'
                '    if n <= 1 {\n'
                '        return n;\n'
                '    }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'fun main() {\n'
                '    let n: int64 = 10;\n'
                '    print(fib(n));\n'
                '}\n',
                '55',
            ),
            (
                'import "std/io";\n'
                'struct Vec { x: int64; y: int64; }\n'
                'fun main() {\n'
                '    let v = Vec { x: 0x0a, y: 0b101_0 };\n'
                '    let arr = [1, 2, 3, 4];\n'
                '    let sum = v.x + v.y;\n'
                '    for item in arr { sum = sum + item; }\n'
                '    println(sum);\n'
                '}\n',
                '30\n',
            ),
            (
                'import "std/io";\n'
                'fun main() {\n'
                '    println(sizeof<int64>() + alignof<int32>());\n'
                '}\n',
                '12\n',
            ),
            (
                emit_atlas77('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'import "std/io";\nfun helper() { println(1); }\n',
            'import "std/io";\nfun main() { println(10 / 0); }\n',
            'import "std/io";\nfun main() { println(undefined_var); }\n',
        ],
    ),
    'fastpy81030': (
        'FastPy',
        'Statically typed Pythonic language with classes, interfaces, match and log / QuickJS WASI',
        'https://github.com/CrazyProger1/FastPy',
        [
            (
                'interface Car:\n'
                '    public:\n'
                '        fun __init__(name: str, weight: int): ...\n'
                '        @property\n'
                '        fun name() -> str: ...\n'
                '        @property\n'
                '        fun weight() -> int: ...\n'
                '\n'
                'class Tesla(Car):\n'
                '    private:\n'
                '        __name: str\n'
                '        __weight: int\n'
                '    public:\n'
                '        fun __init__(name: str, weight: int):\n'
                '            __name = name\n'
                '            __weight = weight\n'
                '        @property\n'
                '        fun name() -> str:\n'
                '            return __name\n'
                '        @property\n'
                '        fun weight() -> int:\n'
                '            return __weight\n'
                '\n'
                'fun car_factory(car_brand: str, name: str, weight: int) -> Car:\n'
                '    match car_brand:\n'
                '        case "Tesla":\n'
                '            return Tesla(name, weight)\n'
                '        default:\n'
                '            return null\n'
                '\n'
                'some_car: Car = car_factory("Tesla", "Model X", 2301)\n'
                'log(some_car.name)\n'
                'log(some_car.weight)\n',
                'Model X\n2301\n',
            ),
            (
                'fun fact(n: int) -> int:\n'
                '    if n <= 1:\n'
                '        return 1\n'
                '    return n * fact(n - 1)\n'
                '\n'
                'log(fact(6))\n',
                '720\n',
            ),
            (
                'total: int = 0\n'
                'for x in [3, 5, 7, 9]:\n'
                '    total = total + x\n'
                'log(total)\n',
                '24\n',
            ),
            (
                emit_fastpy('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fun bad():\nlog(1)\n',
            'log(10 / 0)\n',
            'log(missing_name)\n',
        ],
    ),
    'mux81030': (
        'mux-compiler',
        'Statically typed Go/Rust-inspired language with result<T,E> and print / QuickJS WASI',
        'https://github.com/muxlang/mux-compiler',
        [
            (
                'func divide(int a, int b) returns result<int, string> {\n'
                '    if b == 0 {\n'
                '        return err("division by zero")\n'
                '    }\n'
                '    return ok(a / b)\n'
                '}\n'
                'func main() returns void {\n'
                '    auto r1 = divide(10, 2)\n'
                '    if r1.is_ok() {\n'
                '        auto v = r1.value()\n'
                '        print("Result: " + v.to_string())\n'
                '    } else {\n'
                '        print("Error: " + r1.error())\n'
                '    }\n'
                '    auto r2 = divide(10, 0)\n'
                '    if r2.is_err() {\n'
                '        print("Error: " + r2.error())\n'
                '    }\n'
                '    return\n'
                '}\n',
                'Result: 5\nError: division by zero\n',
            ),
            (
                'func fib(int n) returns int {\n'
                '    if n <= 1 { return n }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'func main() returns void {\n'
                '    print(fib(9).to_string())\n'
                '}\n',
                '34\n',
            ),
            (
                'func main() returns void {\n'
                '    int i = 1\n'
                '    int acc = 0\n'
                '    while i <= 5 {\n'
                '        acc = acc + i * i\n'
                '        i = i + 1\n'
                '    }\n'
                '    print(acc.to_string())\n'
                '}\n',
                '55\n',
            ),
            (
                emit_mux('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'func helper() returns void { print("no main") }\n',
            'func main() returns void { print("x" + 5) }\n',
            'func main() returns void {\n    auto r = err("fail")\n    print(r.value().to_string())\n}\n',
        ],
    ),
    'gage81030': (
        'GAGE',
        'Native/VM vector and simulation language with vec2/vec3/mat4, classes and println / QuickJS WASI',
        'https://github.com/LossRun/GAGE',
        [
            (
                'let a = vec3(1.0, 2.0, 3.0);\n'
                'let b = vec3(4.0, 5.0, 6.0);\n'
                'let sum = a + b;\n'
                'let d = dot(a, b);\n'
                'let len = length(vec2(3.0, 4.0));\n'
                'println(sum);\n'
                'println(d);\n'
                'println(len);\n',
                'vec3(5, 7, 9)\n32\n5\n',
            ),
            (
                'class Player {\n'
                '    health;\n'
                '    speed;\n'
                '    fn setup(hp, movement_speed) {\n'
                '        this.health = hp;\n'
                '        this.speed = movement_speed;\n'
                '    }\n'
                '    fn damage(amount) {\n'
                '        this.health = this.health - amount;\n'
                '    }\n'
                '}\n'
                'let player = new Player();\n'
                'player.setup(100, 5);\n'
                'player.damage(25);\n'
                'println(player.health);\n',
                '75\n',
            ),
            (
                'let scores = [100, 250, 500, 1000];\n'
                'let total = 0;\n'
                'for score in scores {\n'
                '    total = total + score;\n'
                '}\n'
                'println(total);\n',
                '1850\n',
            ),
            (
                emit_gage('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '',
            'println(10 / 0);\n',
            'let v = vec2(1, 2) + vec3(1, 2, 3);\nprintln(v);\n',
        ],
    ),
    'smol81030': (
        'smol-builder',
        'Pure statically typed Smol language with package, classes, assertions and core:Out / QuickJS WASI',
        'https://github.com/CurtisFenner/smol-builder',
        [
            (
                'package hello;\n'
                'import core;\n'
                'class HelloWorld {\n'
                '    static main!() Unit {\n'
                '        do core:Out.println!("Hello world!");\n'
                '        assert (1 + 2) == 3;\n'
                '    }\n'
                '}\n',
                'Hello world!\n',
            ),
            (
                'package math;\n'
                'import core;\n'
                'class Fib {\n'
                '    static fib(n Int) Int {\n'
                '        if (n <= 1) { return n; }\n'
                '        return fib(n - 1) + fib(n - 2);\n'
                '    }\n'
                '    static main!() Unit {\n'
                '        Int res = fib(8);\n'
                '        assert res == 21;\n'
                '        do core:Out.println!(res);\n'
                '    }\n'
                '}\n',
                '21\n',
            ),
            (
                'package loop;\n'
                'import core;\n'
                'class Sum {\n'
                '    static main!() Unit {\n'
                '        Int i = 1;\n'
                '        Int acc = 0;\n'
                '        while (i <= 10) {\n'
                '            acc = acc + i;\n'
                '            i = i + 1;\n'
                '        }\n'
                '        do core:Out.println!(acc);\n'
                '    }\n'
                '}\n',
                '55\n',
            ),
            (
                emit_smol('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'class NoPkg { static main!() Unit { } }\n',
            'package p; import core; class Bad { static main!() Unit { assert 1 == 2; } }\n',
            'package p; import core; class Bad2 { static main!() Unit { do core:Out.println(1); } }\n',
        ],
    ),
    'pear81030': (
        'pear',
        'Typed functional and pattern-matching language with match, fun, >> and print / QuickJS WASI',
        'https://github.com/nilq/pear',
        [
            (
                'fib: match n -> number {\n'
                '  0 => 0\n'
                '  1 => 1\n'
                '  n => (fib n - 1) + (fib n - 2)\n'
                '}\n'
                'print (fib 8)\n',
                '21\n',
            ),
            (
                'puts: fun (a: number) -> number {\n'
                '  print a\n'
                '  0\n'
                '}\n'
                'fizz: fun (a: number) -> number {\n'
                '  match a % 3 {\n'
                '    0 => puts "fizzz"\n'
                '    _ => a\n'
                '  }\n'
                '}\n'
                'buzz: fun (a: number) -> number {\n'
                '  match a % 5 {\n'
                '    0 => puts "buzz"\n'
                '    _ => a\n'
                '  }\n'
                '}\n'
                'fizzbuzz := print >> fizz >> buzz\n'
                'fizzbuzz 5\n',
                '5\nbuzz\n',
            ),
            (
                'foo: number = 100 + 100\n'
                'bar: number = foo * 2 - 58\n'
                'print bar\n',
                '342\n',
            ),
            (
                emit_pear('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'foo: number = 10\nfoo *=\n',
            'print unknown_var\n',
            'print (10 / 0)\n',
        ],
    ),
    'sake81030': (
        'sake-lang',
        'Ruby-syntax language with explicit type-on-operation dispatch (String.upcase, Hash, Array) / QuickJS WASI',
        'https://github.com/ko1/sake-lang',
        [
            (
                'class Point\n'
                '  attr_reader x, y\n'
                '  def norm2(p) = @x * @x + @y * @y\n'
                'end\n'
                'words = String.split("the cat and the hat", " ")\n'
                'counts = Hash.new(0)\n'
                'Array.each(words) { |w| counts[w] += 1 }\n'
                'p(counts)\n'
                'puts(Point.norm2(Point.new(3, 4)))\n',
                '{"the" => 2, "cat" => 1, "and" => 1, "hat" => 1}\n25\n',
            ),
            (
                'name = "sake"\n'
                'puts(String.upcase(name))\n'
                'puts(Integer.to_s(6 * 7))\n',
                'SAKE\n42\n',
            ),
            (
                'def fact(n)\n'
                '  if n <= 1\n'
                '    1\n'
                '  else\n'
                '    n * fact(n - 1)\n'
                '  end\n'
                'end\n'
                'puts(fact(5))\n',
                '120\n',
            ),
            (
                emit_sake('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'name = "sake"\nputs(name.upcase)\n',
            'name = "sake"\nputs(String.upcse(name))\n',
            'puts(String.upcase(123))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp81030a_{k}.js'], tests, ref)
