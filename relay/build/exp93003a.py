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


def emit_gul(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GUL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'mn:\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'gul93003')


def emit_xia(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = (
            'fn main() -> int:\n'
            '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
            '    return 0\n'
        )
    else:
        left, right = raw.split(D)
        prog = (
            'extern fn printf(fmt: str, ...) -> int\n\n'
            'fn main() -> int:\n'
            '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
            '    return 0\n'
        )
    return _make_source(raw, prog, 'xia93003')


wrap = {
    'gul93003': emit_gul,
    'xia93003': emit_xia,
}


_GUL_CTRL_1 = """\
@imp std.io

@fn greet(name: str)(res):
    res = "Hello, " + name

@fn add(a: int, b: int)(res):
    res = a + b

mn:
    @const message = greet("World")
    print(message)
    print("sum:", add(17, 25))
"""

_GUL_CTRL_2 = """\
struct User:
    name: str
    email: str
    age: int

    fn greet(self) -> str:
        return "Hello, " + self.name

mn:
    const user = User{
        name: "Alice",
        email: "alice@example.com",
        age: 25,
    }
    const bag = @dict{name: "Bob", age: 30}
    const nums = @list[1, 2, 3, 4]
    const msg = f"User: {bag['name']}/{user.age}"
    print(user.greet())
    print(msg, len(nums))
"""

_GUL_CTRL_3 = """\
// C-style comment
# Hash comment
@const dbl = (x) => x * 2

mn:
    var total = 0
    for i in 0..5:
        if i == 0:
            total += 1
        elif i == 3:
            total += dbl(i)
        else:
            total += i
    match total:
        10 => print("ten")
        14 => print("fourteen")
        code => print(f"other:{code}")
"""

_GUL_CTRL_4 = """\
@imp std{io, json}

@fn fact(n: int)(out):
    if n <= 1:
        out = 1
    else:
        out = n * fact(n - 1)

mn:
    const pair = (3, 4)
    var k = 0
    var acc = 0
    while k < 10:
        k += 1
        if k % 2 == 0:
            continue
        if k > 7:
            break
        acc += k
    print(f"{fact(5)}|{acc}|{pair[0] ** pair[1]}")
"""


_XIA_CTRL_1 = """\
# Strings, arrays, recursion, and C FFI printf
extern fn printf(fmt: str, ...) -> int

fn greet(name: str) -> str:
    return "hello, " + name + "!"

fn fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

fn main() -> int:
    print(greet("world"))
    for i in range(6):
        printf("fib(%lld) = %lld\\n", i, fib(i))
    let langs = ["xia", "c"]
    push(langs, "rust")
    for name in langs:
        print(name)
    return 0
"""

_XIA_CTRL_2 = """\
# Structs, receiver methods, enums, and exhaustive match
struct Point:
    x: int
    y: int

fn (p: Point) area() -> int:
    return p.x * p.y

enum Shape:
    Circle(int)
    Rect(int, int)
    Nothing

fn eval_shape(s: Shape) -> int:
    match s:
        Circle(r): return r * r * 3
        Rect(w, h): return w * h
        Nothing: return 0

fn main() -> int:
    let p = Point(4, 7)
    p.x = 5
    print(p.area())
    print(eval_shape(Circle(3)))
    print(eval_shape(Rect(6, 7)))
    print(eval_shape(Nothing))
    return 0
"""

_XIA_CTRL_3 = """\
# Generic functions, nested arrays, and while loop
fn first[T](xs: [T]) -> T:
    return xs[0]

fn pick_second[T, U](a: T, b: U) -> U:
    return b

fn main() -> int:
    let empty: [int] = []
    push(empty, 11)
    push(empty, 22)
    let grid: [[int]] = [[1, 2], [3, 4]]
    grid[1][0] = 99
    let idx = 0
    let sum = 0
    while idx < len(empty):
        sum = sum + empty[idx]
        idx = idx + 1
    print(first(empty))
    print(pick_second(sum, "ok"))
    print(grid[1][0])
    print(sum)
    return 0
"""

_XIA_CTRL_4 = """\
# Range(start, end), continue/break, bool short-circuit, string equality
fn main() -> int:
    let acc = 0
    for i in range(2, 10):
        if i == 4:
            continue
        if i == 8:
            break
        acc = acc + i
    let s1 = "ab" + "cd"
    let s2 = "abcd"
    let ok = (s1 == s2) and (s1 != "xyz") and not false
    if ok:
        print(acc)
        print(len(s1))
    else:
        print(0)
    return 0
"""


SPECS = {
    'gul93003': (
        'gul',
        'GUL v3.2 multi-paradigm language (mn: entry, const/var/@fn output-param, => lambdas, struct+methods, @list/@dict, f-strings, match/for..in/ranges, print) / CPython WASI',
        'https://github.com/calamity10110/gul',
        [
            (_GUL_CTRL_1, 'Hello, World\nsum: 42\n'),
            (_GUL_CTRL_2, 'Hello, Alice\nUser: Bob/25 4\n'),
            (_GUL_CTRL_3, 'fourteen\n'),
            (_GUL_CTRL_4, '120|16|81\n'),
        ],
        [
            'mn:\n    const x = 1\n    x = 2\n',
            '@fn f(x: int)(r):\n    r = x + 1\n',
            'mn:\n    print(undefined_var)\n',
        ],
    ),
    'xia93003': (
        'xia',
        'Xia Pythonic-syntax ARC-managed compiled language (fn main() -> int:, struct/methods, enum/match, generic fn[T], [T] arrays, range/while, print, extern fn printf) / CPython WASI',
        'https://github.com/shreyas-challa/xia',
        [
            (
                _XIA_CTRL_1,
                'hello, world!\n'
                'fib(0) = 0\n'
                'fib(1) = 1\n'
                'fib(2) = 1\n'
                'fib(3) = 2\n'
                'fib(4) = 3\n'
                'fib(5) = 5\n'
                'xia\n'
                'c\n'
                'rust\n',
            ),
            (_XIA_CTRL_2, '35\n27\n42\n0\n'),
            (_XIA_CTRL_3, '11\nok\n99\n33\n'),
            (_XIA_CTRL_4, '23\n4\n'),
        ],
        [
            'fn same[T](a: T, b: T) -> T:\n    return a\nfn main() -> int:\n    print(same(1, "x"))\n    return 0\n',
            'enum E:\n    A\n    B\nfn main() -> int:\n    let x = A\n    match x:\n        A: print(1)\n    return 0\n',
            'fn main() -> int:\n    let xs = []\n    return 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93003a.py', k], tests, ref)
