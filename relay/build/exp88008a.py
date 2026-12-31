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


def _escape_she_double(s):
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
        elif c == '{':
            out.append('{{')
        elif c == '}':
            out.append('}}')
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


def emit_veb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'veb88008')


def emit_coblin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'open std::stream\n\n'
        'main {\n'
        '    stream::write(stream::out, "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'coblin88008')


def emit_she(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SHE wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_she_double(left) + D + _escape_she_double(right) + '"\n'
    return _make_source(raw, prog, 'she88008')


wrap = {
    'veb88008': emit_veb,
    'coblin88008': emit_coblin,
    'she88008': emit_she,
}


# --- Positive controls ---

_VEB_CTRL_1 = """\
# Recursive fibonacci with match or-pattern and pipe
def fib(n: Num)
  return match n
    case 0 | 1 => n
    case _ => fib(n - 1) + fib(n - 2)
  end
end
fib(10) |> println
"""

_VEB_CTRL_2 = """\
# Algebraic data types, generics, pattern matching, and do..end blocks
type Tree{a} =
  | Node(val:a, left:Tree{a}, right:Tree{a})
  | Empty

def display{a}(tree: Tree{a})
  match tree
    case Node(val, lhs, rhs) => do
      println("Node:", val)
      print("Left: ")
      display(lhs)
      print("Right: ")
      display(rhs)
    end
    case Empty => println("Empty")
  end
end

let tree = Node(
  1,
  Node(2, Empty, Empty),
  Empty
) as Tree{Num}
display(tree)
"""

_VEB_CTRL_3 = """\
# Higher-order functions, list pattern destructuring, and assert
def reduce(l: List{Num}, func: fn(Num, Num):Num, init: Num)
  return match l
    case [] => init
    case [h, ..t] => func(reduce(t, func, init), h)
  end
end

const x = [1, 2, 3, 4, 5, 6, 7]
const add = def (a: Num, b: Num) => a + b
const result = reduce(x, add, 0)
result |> println
result == 28 |> assert(*, 'should be 28')
"""

_VEB_CTRL_4 = """\
# Exhaustive single-constructor ADT match and string concat
type Legion = Legion(Str, Num, Str, Bool)
let j = Legion('a', 1, 'first', True)
match j
  case Legion('a', 1, 'first', True) => println('you rock!')
  case _ => println('fallback')
end
"""

_COBLIN_CTRL_1 = """\
// Hello world via std::stream
open std::stream

main {
    stream::answerLine("Hello, world!")
}
"""

_COBLIN_CTRL_2 = """\
// Copy & View memory model with mutable & immutable views
open std::stream

fn inc(x: int) => ++x

fn change(x: &string) => {
    x = "Lorem, ipsum!"
    exit
}

main {
    let i = 1
    var x = "Hello, world!"
    let &y = x
    var &z = y
    change(z)
    let t = inc(i)
    stream::out << x << "|" << y << "|" << t << '\\n'
}
"""

_COBLIN_CTRL_3 = """\
// Loops, arrays, lambdas, and pipe operator
open std::stream
open std::array

fn sum_loop(xs: array<int>) => {
    var r = 0
    for i : xs {
        r += i
    }
    r
}

fn sum_pipe(xs: array<int>) =>
    xs |> array::reduce((x, y) => x + y)

main {
    let data = [1, 2, 3, 4, 5]
    stream::out << sum_loop(data) << "," << sum_pipe(data) << '\\n'
}
"""

_COBLIN_CTRL_4 = """\
// Dynamic type variable, macro cpp, and use const
open std::stream

use const banner = "Coblin"

macro cpp {
    ($s:expr $xs:rep{<< $x}) => {
        $xs {
            stream::write($s, $x)
        }
    }
}

main {
    var dyn: type = 0
    dyn = "ok"
    stream::out << banner << ":" << dyn << '\\n'
}
"""

_SHE_CTRL_1 = """\
# Pipelines, lambdas, interpolation, and literal braces
let name = "SHE"
say "Hello, {name}! {{braces}}"

let numbers = [4, 8, 15, 16, 23, 42]
say numbers
  |> filter(fun(n) -> n % 2 is 0)
  |> map(fun(n) -> n / 2)
  |> sum()
"""

_SHE_CTRL_2 = """\
# Type definitions, methods, defaults, and throw/try/catch/finally
type Account has owner: text, balance: number = 0
  fun deposit(self, amount)
    if amount <= 0 then throw "a deposit has to be positive"
    self.balance += amount
    return self.balance
  end
end

let account = Account("Ada")
say account.deposit(50)

try
  account.deposit(-5)
catch e
  say "caught:{e.kind}"
finally
  say "done"
end
"""

_SHE_CTRL_3 = """\
# Pattern matching with or-patterns, guards, lists, maps, and types
type Point has x: number, y: number
end

fun describe(v)
  return match v
    case 0 -> "nothing"
    case 1 | 2 | 3 -> "a few"
    case [first, ...rest] -> "list:{first}"
    case {name: n} -> "called {n}"
    case Point(x, y) -> "at {x},{y}"
    case n if n < 0 -> "below zero"
    case _ -> "other"
  end
end

say describe(2)
say describe(-4)
say describe([9, 10])
say describe({name: "Ada"})
say describe(Point(3, 4))
"""

_SHE_CTRL_4 = """\
# Loops (for each range by, repeat until, while), inline if, and capability sandbox
import fs

var total = 0
for each n in 1..10 by 2
  total += n
end

var tries = 0
repeat
  tries += 1
until tries >= 3

let price = if true then 20 else 40
say "total={total} tries={tries} price={price}"

try
  let secret = fs.read("secret.txt")
  say secret
catch e: PermissionError
  say "sandbox:blocked"
end
"""


SPECS = {
    'veb88008': (
        'veb',
        'veb statically-typed Zig-VM language (type ADTs/generics, def/lambdas, let/const, match/case with exhaustiveness, [h, ..t], |> / *, print/println/assert, # comments) / CPython WASI',
        'https://github.com/ziord/veb',
        [
            (_VEB_CTRL_1, '55\n'),
            (_VEB_CTRL_2, 'Node: 1\nLeft: Node: 2\nLeft: Empty\nRight: Empty\nRight: Empty\n'),
            (_VEB_CTRL_3, '28\n'),
            (_VEB_CTRL_4, 'you rock!\n'),
        ],
        [
            'type Legion = Legion(Str, Num, Str, Bool)\nlet j = Legion("a", 1, "first", True)\nmatch j\n  case Legion("a", 1, "first", True) => println("ok")\nend\n',
            'const x = 1\nx = 2\n',
            'println(missing_ident)\n',
        ],
    ),
    'coblin88008': (
        'Coblin',
        'Coblin Copy-&-View multi-paradigm language (open std::stream/std::array, main {}, let/var/& views, fn/lambdas/exit, for i : xs, array::reduce, |>, stream::answerLine/write/out<<, // comments) / CPython WASI',
        'https://github.com/ElijahP12/Coblin',
        [
            (_COBLIN_CTRL_1, 'Hello, world!\n'),
            (_COBLIN_CTRL_2, 'Lorem, ipsum!|Lorem, ipsum!|2\n'),
            (_COBLIN_CTRL_3, '15,15\n'),
            (_COBLIN_CTRL_4, 'Coblin:ok\n'),
        ],
        [
            'open std::stream\nmain {\n    let i = 1\n    var &j = i\n}\n',
            'open std::stream\nmain {\n    let i = 1\n    i = 2\n}\n',
            'main {\n    stream::answerLine(unknown_sym)\n}\n',
        ],
    ),
    'she88008': (
        'SHE',
        'SHE capability-sandboxed English-like language (let/var, fun/lambdas/rest args, type..has..end, if/else, while/repeat..until/for each..by, match/guards/destructuring, try/catch/finally, |>/is/??, "{x}"/{{}}, say, # comments) / CPython WASI',
        'https://github.com/ni-sh-a-char/SHE',
        [
            (_SHE_CTRL_1, 'Hello, SHE! {braces}\n35\n'),
            (_SHE_CTRL_2, '50\ncaught:RuntimeError\ndone\n'),
            (_SHE_CTRL_3, 'a few\nbelow zero\nlist:9\ncalled Ada\nat 3,4\n'),
            (_SHE_CTRL_4, 'total=25 tries=3 price=20\nsandbox:blocked\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'say totl\n',
            'import fs\nsay fs.read("/etc/passwd")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88008a.py', k], tests, ref)
