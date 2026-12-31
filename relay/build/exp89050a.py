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


def emit_cutlet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cutlet wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cutlet89050')


def emit_nyxc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() -> i32 {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'nyxc89050')


def emit_pyro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pyro wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'pyro89050')


wrap = {
    'cutlet89050': emit_cutlet,
    'nyxc89050': emit_nyxc,
    'pyro89050': emit_pyro,
}


_CUTLET_CTRL_1 = """\
# Vectorized math and array operations
my cities  = ["Tokyo", "Paris", "New York", "London", "Sydney"]
my temps-c = [28, 22, 31, 18, 15]

my temps-f = temps-c @* 1.8 @+ 32
say(cities @: temps-f)

say("Pack light for: " ++ str(cities[temps-f @> 75]))
say("Average: " ++ str((@+ temps-c) / len(temps-c)) ++ " C")

fn max(a, b) is
  if a > b then a else b end
end

say("Hottest: " ++ str(@max temps-c) ++ " C")
say("Floors: " ++ str(temps-c @max [20, 20, 20, 20, 20]))
"""

_CUTLET_CTRL_2 = """\
fn fib(n) is
  if n < 2 then
    n
  else
    fib(n - 1) + fib(n - 2)
  end
end

my k = 0
my out = []
while k < 7 do
  say(fib(k))
  k = k + 1
end
"""

_CUTLET_CTRL_3 = """\
my xs = [3, 6, 9, 12]
my ys = [1, 2, 3, 4]
my zs = xs @+ ys
my prod = @* ys
my tbl = {alpha: zs[0], beta: zs[3], prod: prod}
say(tbl["alpha"])
say(tbl["beta"])
say(tbl["prod"])
"""

_CUTLET_CTRL_4 = """\
fn classify(x) is
  if x < 0 then
    return "neg"
  elif x == 0 then
    return "zero"
  else
    return "pos"
  end
end

fn add-sq(acc, x) is
  acc + x * x
end

my nums = [1, 2, 3, 4]
say(classify(-5))
say(classify(0))
say(classify(9))
say(@add-sq nums)
"""

_NYXC_CTRL_1 = """\
import "nyx/sys"

fn main() -> i32 {
    sys::write(1, "Hello from NyxC!\\n", str_len("Hello from NyxC!\\n"))
    return 0
}
"""

_NYXC_CTRL_2 = """\
fn main() -> i32 {
    let mut total = 0
    for (let mut i = 1; i <= 5; i = i + 1) {
        total = total + i
    }

    print("Sum: ")
    println(itoa(total))
    return 0
}
"""

_NYXC_CTRL_3 = """\
fn fact(n: i32) -> i32 {
    if (n <= 1) {
        return 1
    }
    return n * fact(n - 1)
}

fn main() -> i32 {
    let f: i32 = fact(6)
    let mask: u32 = (0x1f & 0x0d) | (1 << 4)
    println(itoa(f))
    println(itoa(mask))
    return 0
}
"""

_NYXC_CTRL_4 = """\
fn is_even(n: i32) -> bool {
    return (n % 2) == 0
}

fn main() -> i32 {
    let mut acc: i32 = 10
    let p: *i32 = &acc
    *p = *p + 15
    let mut k: i32 = 0
    while (k < 4) {
        if (is_even(k)) {
            *p = *p + k
        }
        k = k + 1
    }
    println(itoa(acc))
    return 0
}
"""

_PYRO_CTRL_1 = """\
print("Hello from Pyro!")
name = "World"
print("Hello, {name}!")

[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    |> filter(|x| x % 2 == 0)
    |> map(|x| x * x)
    |> print
"""

_PYRO_CTRL_2 = """\
fn double(x) = x * 2
fn fib(n) {
    if n < 2 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

xs = [double(x) for x in 0..6 if x % 2 == 1]
fallback = nil ?? 42
print(xs)
print(fib(7))
print(fallback)
"""

_PYRO_CTRL_3 = """\
struct Point {
    x,
    y
}

enum Color {
    Red,
    Green,
    Blue
}

fn describe(c) {
    return match c {
        Color.Red -> "red"
        Color.Green -> "green"
        _ -> "other"
    }
}

p = Point(3, 4)
print(p.x + p.y)
print(describe(Color.Red))
print(describe(Color.Blue))
"""

_PYRO_CTRL_4 = """\
mut total = 0
for i in 1..5 {
    total += i
}

try {
    if total == 10 {
        throw "ten"
    }
} catch e {
    print("caught:" + e)
} finally {
    print("done:" + str(total))
}
"""

SPECS = {
    'cutlet89050': (
        'cutlet',
        'Cutlet dynamic array/vector-oriented language (my, kebab-case idents, @*/@+/@>/@:/@fn vectorized ops and folds, mask indexing, ++, fn..is..end, if..then..else..end, say) / CPython WASI',
        'https://github.com/s3thi/cutlet',
        [
            (
                _CUTLET_CTRL_1,
                '{Tokyo: 82.4, Paris: 71.6, New York: 87.8, London: 64.4, Sydney: 59}\n'
                'Pack light for: [Tokyo, New York]\n'
                'Average: 22.8 C\n'
                'Hottest: 31 C\n'
                'Floors: [28, 22, 31, 20, 20]\n',
            ),
            (_CUTLET_CTRL_2, '0\n1\n1\n2\n3\n5\n8\n'),
            (_CUTLET_CTRL_3, '4\n16\n24\n'),
            (_CUTLET_CTRL_4, 'neg\nzero\npos\n30\n'),
        ],
        [
            'say(missing_var)\n',
            'say([1, 2] @+ [1, 2, 3])\n',
            'say(1 / 0)\n',
        ],
    ),
    'nyxc89050': (
        'NyxC',
        'NyxC statically-typed systems language (i8/i16/i32/u8/u16/u32/bool/*T/void, let/let mut, fn->ret, for/while/if/else, pointers &/*, sys::write, str_len, itoa, print, println) / CPython WASI',
        'https://github.com/Ye-Shaiyoe/NyxC',
        [
            (_NYXC_CTRL_1, 'Hello from NyxC!\n'),
            (_NYXC_CTRL_2, 'Sum: 15\n'),
            (_NYXC_CTRL_3, '720\n29\n'),
            (_NYXC_CTRL_4, '27\n'),
        ],
        [
            'fn main() -> i32 {\n    let x: i32 = 1\n    x = 2\n    return 0\n}\n',
            'fn main() -> i32 {\n    let x: i32 = true\n    return 0\n}\n',
            'fn main() -> i32 {\n    println(itoa(missing))\n    return 0\n}\n',
        ],
    ),
    'pyro89050': (
        'pyro',
        'Pyro compiled scripting language (immutable-by-default/mut, fn one-liners/blocks, |x| lambdas, |> pipes, 0..10 ranges, comprehensions, ?? coalescing, match->, struct/enum, try/catch, string interp, print) / CPython WASI',
        'https://github.com/krish9219/pyro',
        [
            (_PYRO_CTRL_1, 'Hello from Pyro!\nHello, World!\n[4, 16, 36, 64, 100]\n'),
            (_PYRO_CTRL_2, '[2, 6, 10]\n13\n42\n'),
            (_PYRO_CTRL_3, '7\nred\nother\n'),
            (_PYRO_CTRL_4, 'caught:ten\ndone:10\n'),
        ],
        [
            'x = 5\nx = 6\nprint(x)\n',
            'print(missing_name)\n',
            'print(1 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89050a.py', k], tests, ref)
