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


def emit_miniflow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('miniflow wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'miniflow91062')


wrap = {
    'miniflow91062': emit_miniflow,
}


_MINIFLOW_CTRL_1 = """\
def square(n): n * n

[1..10] |> map(square) |> sum |> print
[2,4..10] |> print
[5,4..1] |> print

[1..12]
  |> filter(even)
  |> map(lambda x: x ** 2)
  |> sum
  |> print

"hello world" |> str.upper |> str.split(" ") |> print

let text = "red blue red green blue red"
text.split(" ")
  |> sorted
  |> groupBy(id)
  |> map(lambda g: (head(g), length(g)))
  |> sortBy(lambda a b: compare(b[1], a[1]))
  |> map(lambda p: f"{p[0]}:{p[1]}")
  |> ",".join
  |> print
"""

_MINIFLOW_CTRL_2 = """\
def describe(n):
    match n:
        case 0: "zero"
        case 1: "one"
        case n if n < 0: "negative"
        case _: "other"

def head_and_tail(lst):
    match lst:
        case []: "empty"
        case [x]: f"single:{x}"
        case x:xs: f"head={x},rest={xs}"

def factorial(n):
    if n <= 1: 1
    else: n * factorial(n - 1)

let fib = \\n -> if n <= 1: n else: fib(n - 1) + fib(n - 2)

let fibs = iterate(lambda p: (p[1], p[0] + p[1]), (0, 1))
           |> map(lambda p: p[0])

print(describe(0), describe(-5), describe(9))
print(head_and_tail([]))
print(head_and_tail([7]))
print(head_and_tail([1, 2, 3]))
print(factorial(5), fib(10))
take(10, fibs) |> print
"""

_MINIFLOW_CTRL_3 = """\
record Point { x: Float, y: Float }

let p = Point { x: 3.0, y: 4.0 }
p.x = 10.0
let (a, b) = (p.x, p.y)
print(a + b)

let add1 = \\x -> x + 1
let dbl = \\x -> x * 2
let pipe_fn = str . dbl . add1
5 >> add1 >> dbl >> str >> print
print(pipe_fn(5))

let squares = [x * x for x in range(1, 7) if odd(x)]
let lookup_d = {k: k * 10 for k in [1..3]}
print(squares)
print(lookup_d[2])

let acc = 0
for i in range(1, 6):
    if i == 3:
        continue
    acc += i
print(acc)
"""

_MINIFLOW_CTRL_4 = """\
def greet(name, msg="Hello"):
    f"{msg}, {name}!"

def make_adder(base):
    def add(x):
        base + x
    add

let add7 = make_adder(7)
print(greet("MiniFlow"))
print(add7(8))

try:
    let bad = 10 / 0
    print(bad)
except ZeroDivisionError as e:
    print("caught-div0")
finally:
    print("cleanup")

let n = 10
let hits = 0
while n > 0:
    n -= 3
    if n < 0:
        break
    hits += 1
print(hits)
"""


SPECS = {
    'miniflow91062': (
        'miniflow',
        'MiniFlow Python+Haskell+Elixir hybrid language (let destructuring, def/lambda/\\x -> closures, |> pipe, . compose, >> bind, [a,b..c] ranges, match/case cons & guards, comprehensions, record structs, try/except/finally, f-strings, Python/Haskell builtins) / CPython WASI',
        'https://github.com/kapayashwanth/miniflow',
        [
            (
                _MINIFLOW_CTRL_1,
                '385\n[2,4,6,8,10]\n[5,4,3,2,1]\n364\n["HELLO","WORLD"]\nred:3,blue:2,green:1\n',
            ),
            (
                _MINIFLOW_CTRL_2,
                'zero negative other\nempty\nsingle:7\nhead=1,rest=[2,3]\n120 55\n[0,1,1,2,3,5,8,13,21,34]\n',
            ),
            (
                _MINIFLOW_CTRL_3,
                '14.0\n12\n12\n[1,9,25]\n20\n12\n',
            ),
            (
                _MINIFLOW_CTRL_4,
                'Hello, MiniFlow!\n15\ncaught-div0\ncleanup\n3\n',
            ),
        ],
        [
            'print(10 / 0)\n',
            'match 99:\n    case 0: print("zero")\n',
            'print(missing_identifier)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91062a.py', k], tests, ref)
