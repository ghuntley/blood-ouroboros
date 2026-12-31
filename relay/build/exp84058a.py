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


def emit_jackal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jackal84058')


def emit_rg(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rg wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rg84058')


wrap = {
    'jackal84058': emit_jackal,
    'rg84058': emit_rg,
}


_JACKAL_CTRL_1 = """\
// Functions, pipe operator, destructuring, and string/int output
func f(x : Int, y : Int) -> Boolean = (2 * x) + 1 == y
func square(n : Int) -> Int = n * n

1 |> f(3) |> println()
square(12) |> println()

let [a, b] = [10, 20]
println("sum=", a + b, " s=", (a + b).toString())
"""

_JACKAL_CTRL_2 = """\
// Struct, class inheritance, singleton object, match, and with
struct Point(x, y)

class Person {
    init(name) {
        this.name = name;
    }
}

class Jack : Person {
    func greet() {
        println("Hello " + this.name)
    }
}

object Counter(val) {
    func inc() {
        this.val = this.val + 1
        return this.val
    }
}

let p = Point(3, 4)
println(p.x + p.y)
let jack = Jack("Jack")
jack.greet()
Counter.val = 5
println(Counter.inc())

let user = {"name": "Jackal", "version": 1}
with (user) {
    if (version == 1) {
        println(name)
    }
}

match ([1, 2]) {
    [1, 2] => println("matched")
    any => println("other")
}
"""

_JACKAL_CTRL_3 = """\
// Loops (C-style, range, step, array), break/continue, arrays
let total = 0
for (let i = 0; i < 6; i++) {
    if (i == 3) {
        continue
    }
    total += i
}
println(total)

let acc = 0
for (k in 1 to 9 step 2) {
    if (k > 7) {
        break
    }
    acc += k
}
println(acc)

let items = [10, 20]
push(items, 30)
set(items, 1, 25)
remove(items, 0)
for (x in items) {
    print(x, " ")
}
println("len=", length(items))
"""

_JACKAL_CTRL_4 = """\
// Memoize, namespace/using, try/catch/throw, @main
namespace Math {
    func add(f, x) -> Int = f + x
}

using Math

@memoize
func fib(n : Int) -> Int {
    if (n < 2) {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

@main
func main() {
    println(add(1, 2))
    println(fib(10))
    try {
        throw "boom"
    } catch (e) {
        println("caught:" + e)
    }
}
"""


_RG_CTRL_1 = """\
i = 1
@for $i <= 15; i = $i + 1
    state = ""
    @if $i % 3 == 0 && $i % 5 == 0
        print("FizzBuzz")
        state = "yes"
    @fi
    @if $i % 3 == 0 && !$state
        print("Fizz")
        state = "yes"
    @fi
    @if $i % 5 == 0 && !$state
        print("Buzz")
        state = "yes"
    @fi
    @if !$state
        print($i)
    @fi
@rof
"""

_RG_CTRL_2 = """\
a = 6
b = 7
prod = $a * $b
sum = $a + $b
diff = $prod - $sum
print($prod)
print($diff)
@if $prod > 40 && $diff != 0
    print("ok:" + $diff)
@fi
"""

_RG_CTRL_3 = """\
n = 1
acc = 0
@for $n <= 10; n = $n + 1
    @if $n % 2 == 0
        acc = $acc + $n
    @fi
@rof
print($acc)
"""

_RG_CTRL_4 = """\
x = 17
y = 5
rem = $x % $y
flag = false
@if !$flag || $rem == 2
    print("rem=" + $rem)
@fi
@if $x >= 17 && $y <= 5 && !($x == $y)
    print("cmp-pass")
@fi
"""


SPECS = {
    'jackal84058': (
        'Jackal-Projects',
        'Jackal expression-first scripting language (let/destructuring/types, func/=>/@main/@memoize, |> pipe, struct/class/object/namespace, for/while/if/match/with/try-catch, print/println) / CPython WASI',
        'https://github.com/alegarsio/Jackal-Projects',
        [
            (_JACKAL_CTRL_1, 'true\n144\nsum=30 s=30\n'),
            (_JACKAL_CTRL_2, '7\nHello Jack\n6\nJackal\nmatched\n'),
            (_JACKAL_CTRL_3, '12\n16\n25 30 len=2\n'),
            (_JACKAL_CTRL_4, '3\n55\ncaught:boom\n'),
        ],
        [
            'let x: Int = "not_an_int"\n',
            'class Secret {\n    private func hidden() { println("no") }\n}\nlet s = Secret()\ns.hidden()\n',
            'println(missing_var)\n',
        ],
    ),
    'rg84058': (
        'rg',
        'rg JS-compiled scripting language (var = expr, $var reads, @for cond; step ... @rof, @if cond ... @fi without else/nesting, arithmetic/comparison/logical ops, print) / CPython WASI',
        'https://github.com/RaniGiterman/rg',
        [
            (_RG_CTRL_1, '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n'),
            (_RG_CTRL_2, '42\n29\nok:29\n'),
            (_RG_CTRL_3, '30\n'),
            (_RG_CTRL_4, 'rem=2\ncmp-pass\n'),
        ],
        [
            '@if true\n    @if false\n        print("nested")\n    @fi\n@fi\n',
            'x = 5\nprint(x)\n',
            'print($undefined_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84058a.py', k], tests, ref)
