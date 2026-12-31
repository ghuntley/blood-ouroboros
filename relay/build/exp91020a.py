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


def emit_clape(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('clape wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'let print = use print\nlet _ = print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'clape91020')


def emit_romin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Romin wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'romin91020')


wrap = {
    'clape91020': emit_clape,
    'romin91020': emit_romin,
}


_CLAPE_CTRL_1 = """\
let print = use print

let add = (x: Int, y: Int) -> Int {
    x + y
}
let _ = print {add 10 20}

let add5 = add 5
let _ = print {add5 3}

let fib = (n: Int) -> Int {
    if n < 2 then n else {
        fib {n - 1} + fib {n - 2}
    }
}
let _ = print {fib 10}
"""

_CLAPE_CTRL_2 = """\
let print = use print

let Point2D = x(Float) & y(Float)
let Point3D = Point2D & z(Float)

let add = (p1: Point2D, p2: Point2D) -> Point2D {
    .x(p1.x + p2.x) & .y(p1.y + p2.y)
}

let get_x = (p: x(Float)) -> Float {
    p.x
}

let p1 = .x(2.3) & .y(3.4)
let p2 = p1 & .z(4.4)
let p3 = p2 & {add p1 p2}
let _ = print p3

let _ = print {get_x p1}
let _ = print {get_x p2}
let _ = print {get_x p3}
"""

_CLAPE_CTRL_3 = """\
let print = use print

let Option<T> = Some(T) | None
let Result<T, E> = Ok(T) | Err(E)

let get_first<T> = (list: [T]) -> Option<T> {
    match list {
        [] => .None;
        head :: tail => .Some(head)
    }
}

let div = (x: Int, y: Int) -> Result<Int, String> {
    if y != 0 then {
        .Ok(x / y)
    } else {
        .Err("Division by zero detected")
    }
}

let _ = print {get_first []}
let _ = print {get_first [1, 2]}
let _ = print {get_first ["hi", "there"]}
let _ = print {div 10 2}
let _ = print {div 10 0}
"""

_CLAPE_CTRL_4 = """\
let print = use print

let Map<K, V> = [key(K) & value(V)]
let StringMap<T> = Map<String, T>

let emplace<T> = (map: StringMap<T>, key: String, value: T) -> StringMap<T> {
    match map {
        [] => [.key(key) & .value(value)];
        head :: tail => {
            { .key(key) & .value(value) } :: tail
        } if head.key == key else {
            head :: {emplace tail key value}
        }
    }
}

let make_value<T> = (key: String, value: T) -> key(String) & value(T) {
    .key(key) & .value(value)
}

let map = [make_value "x" 10]
let _ = print map

let added = emplace map "y" 20
let _ = print added

let overwritten = emplace added "x" 30
let _ = print overwritten

let Vec2 = {
    let Type = x(Int) & y(Int)
    let add = (self: Type, other: Type) -> Type {
        .x(self.x + other.x) & .y(self.y + other.y)
    }
}
let _ = print {Vec2.add {.x(1) & .y(2)} {.x(3) & .y(4)}}
"""


_ROMIN_CTRL_1 = """\
// Conditionals, loops, ranges, and first-class functions
score = 75
if score >= 90
  print("Excellent")
else if score >= 70
  print("Good")
else
  print("Try again")

count = 0
while count < 3
  print(count)
  count++

total = 0
for i in 1..4
  total = total + i
print(total)

fn hello()
  print("Hello")

action = hello
action()
"""

_ROMIN_CTRL_2 = """\
// 1-indexed list tables and nested named tables
tab = [10, 20, 30]
print(tab[1])
print(tab[3])

user = [
  Name:"John",
  Address:[
    City:"London",
    Zip:12345
  ]
]
print(user.Address.City)
print(user.Address["Zip"])

for item in tab
  print(item)
"""

_ROMIN_CTRL_3 = """\
// Null-coalescing, ternary, interpolated strings, logic, decimals
user = [Name:"Mario", Age:25, Active:true]
missing = null
label = missing ?? "Unknown"
print(label)

msg = user.Age >= 18 ? "Adult" : "Under 18"
print(msg)

price = 12.34m
text = $"Hello {user.Name}, total={price}"
print(text)

if user.Age >= 18 and user.Active and !(false)
  print("Allowed")
"""

_ROMIN_CTRL_4 = """\
// Recursion, closures, and dynamic table assignment
fn fact(n)
  if n <= 1
    return 1
  return n * fact(n - 1)

fn make_adder(k)
  fn add_k(x)
    return x + k
  return add_k

print(fact(5))
add10 = make_adder(10)
print(add10(5))

scores = []
scores["a"] = 7
print(scores.a)
"""


SPECS = {
    'clape91020': (
        'clape',
        'SSA functional language built around composable algebraic shapes (use/let/if-then-else/match/and/or/not, curried functions, lists ::, structural products & overwrite, sum variants |, generics <T>, blocks, use print) / CPython WASI',
        'https://github.com/zweiler1/clape',
        [
            (_CLAPE_CTRL_1, '30\n8\n55\n'),
            (_CLAPE_CTRL_2, '.x(4.6) & .y(6.8) & .z(4.4)\n2.3\n2.3\n4.6\n'),
            (_CLAPE_CTRL_3, '.None\n.Some(1)\n.Some("hi")\n.Ok(5)\n.Err("Division by zero detected")\n'),
            (_CLAPE_CTRL_4, '[.key("x") & .value(10)]\n[.key("x") & .value(10), .key("y") & .value(20)]\n[.key("x") & .value(30), .key("y") & .value(20)]\n.x(4) & .y(6)\n'),
        ],
        [
            'let print = use print\nlet _ = print unknown_var\n',
            'let print = use print\nlet _ = print {10 / 0}\n',
            'let print = use print\nlet _ = print "unterminated\n',
            'let _ = 1 + "bad"\n',
        ],
    ),
    'romin91020': (
        'Romin',
        'Indentation-based scripting language with C#-like expressions, Lua-style 1-indexed list & named tables, fn closures, if/else if/else, while, for-in/ranges, ++/--, ??, ?:, $"..." interpolation, // comments, and print() / CPython WASI',
        'https://github.com/RomaBezpoyasko/Romin',
        [
            (_ROMIN_CTRL_1, 'Good\n0\n1\n2\n10\nHello\n'),
            (_ROMIN_CTRL_2, '10\n30\nLondon\n12345\n10\n20\n30\n'),
            (_ROMIN_CTRL_3, 'Unknown\nAdult\nHello Mario, total=12.34\nAllowed\n'),
            (_ROMIN_CTRL_4, '120\n15\n7\n'),
        ],
        [
            'print(unknown_var)\n',
            'print(10 / 0)\n',
            'print("unterminated)\n',
            'if true\nprint("bad indent")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91020a.py', k], tests, ref)
