"""Builder module for Wave 790 Lane 23 (exp79023): fakelua, grimoire, SiS, sabr, Easyfuck."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _escape_dq_str(s):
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
        + "'))\n"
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


def _pick_long_eq(s):
    k = 7
    while (']' + '=' * k + ']') in s:
        k += 1
    return '=' * k


def emit_fakelua(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    eq = _pick_long_eq(raw)
    prog = (
        'package "main"\n'
        'function init()\n'
        f'    io.write("{_escape_dq_str(left)}", [{eq}[{D}]{eq}], "{_escape_dq_str(right)}")\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_grimoire(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'event app {\n'
        f'    "{_escape_dq_str(left)}{D}{_escape_dq_str(right)}".print;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_sis(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = f'print("{_escape_dq_str(left)}{D}{_escape_dq_str(right[:-1])}");\n'
    else:
        prog = (
            'include "io";\n'
            f'io.write("{_escape_dq_str(left)}{D}{_escape_dq_str(right)}");\n'
        )
    res = Source(prog)
    res.raw = raw
    return res


def emit_sabr(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'"{_escape_dq_str(left)}{D}{_escape_dq_str(right)}" puts\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_easyfuck(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    nul_cnt = raw.count('\x00')
    prog = '[.>]' + '.[.>]' * nul_cnt + '@' + raw
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'fakelua79023': [
        'fakelua',
        'Embeddable Lua-subset scripting language with package decls, strict arity, no implicit globals/coercion, // floor div, and arena lifecycle (init/fini) / QuickJS WASI',
    ],
    'grimoire79023': [
        'grimoire',
        'Typed concurrent scripting language with event/func blocks, lambdas (self), list casts (as<...>), negative indexing, and .print / QuickJS WASI',
    ],
    'sis79023': [
        'SiS',
        'C-like OOP scripting language with include (math/string/io), class/extends, pin fields, fn methods, this->/super->, and print / QuickJS WASI',
    ],
    'sabr79023': [
        'sabr',
        'Stack-oriented concatenative language with $id vars, allot/fetch/store, structs, switch/for/loop, defer funcs, macros, and puts / QuickJS WASI',
    ],
    'easyfuck79023': [
        'Easyfuck',
        'Extended Brainfuck derivative with explored cells, storage cell ($/!/S), bi-cell 16-bit arithmetic, bitwise ops, f(...) funcs, overflow skip (`), and @ initializer data / QuickJS WASI',
    ],
}

wrap = {
    'fakelua79023': emit_fakelua,
    'grimoire79023': emit_grimoire,
    'sis79023': emit_sis,
    'sabr79023': emit_sabr,
    'easyfuck79023': emit_easyfuck,
}

tests = {
    'fakelua79023': [
        (
            'package "main"\n'
            'local function fib(n)\n'
            '    if n <= 1 then return n end\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            'end\n'
            'function init()\n'
            '    print(fib(10), 17 // 5)\n'
            'end\n',
            '55\t3\n',
        ),
        (
            'package "main"\n'
            'local function make_acc(start)\n'
            '    local s = start\n'
            '    return function(d)\n'
            '        s = s + d\n'
            '        return s\n'
            '    end\n'
            'end\n'
            'function init()\n'
            '    local a = make_acc(10)\n'
            '    local t = { x = a(5), y = a(7) }\n'
            '    io.write(string.upper("ok:"), tostring(t.x), ",", tostring(t.y), "\\n")\n'
            'end\n',
            'OK:15,22\n',
        ),
        (
            'package "main"\n'
            'function init()\n'
            '    local parts = string.split("a,b,c", ",")\n'
            '    local out = {}\n'
            '    for i, v in ipairs(parts) do\n'
            '        table.insert(out, tostring(i) .. "=" .. v)\n'
            '    end\n'
            '    print(table.concat(out, ";"))\n'
            'end\n',
            '1=a;2=b;3=c\n',
        ),
    ],
    'grimoire79023': [
        (
            'event app {\n'
            '    "Hello World!".print;\n'
            '}\n',
            'Hello World!',
        ),
        (
            'event app {\n'
            '    assert("Hello World !".invert == "! dlroW olleH");\n'
            '    "Hello World !".invert.println;\n'
            '}\n'
            'func invert(str: string) (string) {\n'
            '    let result = str as<list<string>>;\n'
            '    loop(i, result.size / 2)\n'
            '        result[i], result[-(i + 1)] = result[-(i + 1)], result[i];\n'
            '    return result as<string>;\n'
            '}\n',
            '! dlroW olleH\n',
        ),
        (
            'event fib {\n'
            '    let v = function(n: int) (int) {\n'
            '        if(n < 2) return n;\n'
            '        return self(n - 1) + self(n - 2);\n'
            '    }(10);\n'
            '    assert(v == 55);\n'
            '    v.print;\n'
            '}\n',
            '55',
        ),
    ],
    'sis79023': [
        (
            'include "math";\n'
            'include "string" as str;\n'
            'class Shape {\n'
            '    pin name = "shape";\n'
            '    fn constructor(name) { this->name = name; }\n'
            '    fn describe() { return str.format("I am a {}", this->name); }\n'
            '}\n'
            'class Circle extends Shape {\n'
            '    pin radius = 0;\n'
            '    fn constructor(r) { super->constructor("circle"); this->radius = r; }\n'
            '    fn area() { return math.PI * math.pow(this->radius, 2); }\n'
            '}\n'
            'pin c = new Circle(5);\n'
            'print(c.describe());\n'
            'print(math.round(c.area()));\n',
            'I am a circle\n79\n',
        ),
        (
            'include "math";\n'
            'fn sum_to(n) {\n'
            '    pin acc = 0;\n'
            '    for (pin i = 1; i <= n; i += 1) { acc += i; }\n'
            '    return acc;\n'
            '}\n'
            'print(sum_to(10), math.sqrt(144));\n',
            '55 12\n',
        ),
        (
            'include "io";\n'
            'include "string" as s;\n'
            'io.write(s.format("{}+{}={}", 3, 4, 7));\n',
            '3+4=7',
        ),
    ],
    'sabr79023': [
        (
            '"Hello, world!" puts cr\n'
            '2 3 + 5 * puti cr\n'
            '2.5 3.14 f* putf cr\n',
            'Hello, world!\n25\n7.850000\n',
        ),
        (
            '$draw func\n'
            '    $count set\n'
            '    $i for count to\n'
            '        $j for i ++ to\n'
            "            '*' putc\n"
            '        end\n'
            '        cr\n'
            '    end\n'
            'end\n'
            '4 draw\n',
            '*\n**\n***\n****\n',
        ),
        (
            '$Pos struct\n'
            '    $x member\n'
            '    $y member\n'
            'end\n'
            'Pos cells allot $p1 set\n'
            '50 p1 Pos.x store\n'
            '12 p1 Pos.y store\n'
            'p1 Pos.x fetch p1 Pos.y fetch + puti\n',
            '62',
        ),
    ],
    'easyfuck79023': [
        (
            '[.>]@Hello World!',
            'Hello World!',
        ),
        (
            'a(<+`X>)b(=`a)l(<<)r(>>)\n'
            'f(r$l!>$l!>rr$l!>$l!>rll<$rr=`X>ll$rrbOr.lllf)\n'
            '[.>]1----.0>O2.0r+O2.0+r+O2.0+r2lllf\n'
            '@Fibonacci:',
            'Fibonacci:\x0c0 1 1 2 3 5 8 13 21 34 55 89 144 233 377 610 987 1597 2584 4181 6765 10946 17711 28657 46368 ',
        ),
        (
            "4+$='>`+'>0`+'3S^'",
            '13010113',
        ),
    ],
}

bad = {
    'fakelua79023': 'print("top-level call forbidden")\n',
    'grimoire79023': 'event app { assert(1 == 2); }\n',
    'sis79023': 'pin x = undefined_var + 1;\n',
    'sabr79023': '10 0 /\n',
    'easyfuck79023': '[++\n',
}


def register(reg):
    reg(
        'fakelua79023',
        'qjs',
        ['--std', '--script', '/tools/exp79023a_fakelua79023.js'],
        tests['fakelua79023'],
        'https://github.com/esrrhs/fakelua',
    )
    reg(
        'grimoire79023',
        'qjs',
        ['--std', '--script', '/tools/exp79023a_grimoire79023.js'],
        tests['grimoire79023'],
        'https://github.com/Enalye/grimoire',
    )
    reg(
        'sis79023',
        'qjs',
        ['--std', '--script', '/tools/exp79023a_sis79023.js'],
        tests['sis79023'],
        'https://github.com/Julius-IX/SiS',
    )
    reg(
        'sabr79023',
        'qjs',
        ['--std', '--script', '/tools/exp79023a_sabr79023.js'],
        tests['sabr79023'],
        'https://github.com/sabrlang/sabr',
    )
    reg(
        'easyfuck79023',
        'qjs',
        ['--std', '--script', '/tools/exp79023a_easyfuck79023.js'],
        tests['easyfuck79023'],
        'https://esolangs.org/wiki/Easyfuck',
    )
