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


def emit_bounded(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bounded-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'bounded91008')


def emit_marblesharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Marble-Sharp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PrintLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'marblesharp91008')


def emit_rover(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'fn main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'rover91008')


def emit_fener(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fener wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'fener91008')


wrap = {
    'bounded91008': emit_bounded,
    'marblesharp91008': emit_marblesharp,
    'rover91008': emit_rover,
    'fener91008': emit_fener,
}


_BOUNDED_CTRL_1 = """\
-- Variables, ADTs, and safe division
let greeting = "Hello, Bounded!"
println greeting

data Maybe a = Nothing | Just a

fn safeDiv (a : Int) (b : Int) : Maybe Int =
  if b == 0 then Nothing else Just (a / b)

fn showMaybe (m : Maybe Int) : String =
  match m with
  | Nothing => "none"
  | Just v => "val=" + str v

println (showMaybe (safeDiv 42 6))
println (showMaybe (safeDiv 42 0))
"""

_BOUNDED_CTRL_2 = """\
-- Structural recursion on lists + higher-order map
fn factorial (xs : [Int]) : Int =
  match xs with
  | [] => 1
  | n :: rest => n * factorial rest

let doubled = map (\\x => x * 2) [1, 2, 3, 4, 5]
println (factorial [1, 2, 3, 4, 5])
println doubled
"""

_BOUNDED_CTRL_3 = """\
-- Mutual structural recursion
fn isEven (xs : [Int]) : Bool =
  match xs with
  | [] => true
  | _ :: rest => isOdd rest
and isOdd (xs : [Int]) : Bool =
  match xs with
  | [] => false
  | _ :: rest => isEven rest

println (isEven [1, 2, 3, 4])
println (isOdd [1, 2, 3, 4])
println (isOdd [1, 2, 3])
"""

_BOUNDED_CTRL_4 = """\
-- Recursive binary tree ADT with structural termination
data Tree a = Leaf | Node (Tree a) a (Tree a)

fn treeSum (t : Tree Int) : Int =
  match t with
  | Leaf => 0
  | Node l v r => v + treeSum l + treeSum r

let sample = Node (Node Leaf 4 Leaf) 10 (Node Leaf 7 (Node Leaf 2 Leaf))
println (treeSum sample)
"""

_MARBLE_CTRL_1 = """\
# Classes, constructors, and methods #
class Human {
    public variable integer Age
    public variable string Gender
    public constructor(integer age, string gender) {
        Age = age
        Gender = gender
    }
    public function string Summary() => $"{Gender}:{Age}"
}

Human h = Human(29, "F")
Print(h.Summary())
h.Age += 1
PrintLine("next=" + (h.Age + ''))
"""

_MARBLE_CTRL_2 = """\
# Functions, lists, loops, and conditionals #
function integer SumEven(integer limit) {
    integer acc = 0
    for (i in limit) {
        if ((i % 2) == 0) {
            acc += i
        } elseif (i == 5) {
            continue
        } else {
            acc += 0
        }
    }
    return acc
}

list items = [10, 20]
items.append(30)
Print('items:', items)
PrintLine('sum_even:', SumEven(8))
"""

_MARBLE_CTRL_3 = """\
# Match, try/catch, and math operators #
integer x = 2 ^ 5 // 3
match (x) {
    case 10 {
        PrintLine("ten")
    }
    default {
        PrintLine("other")
    }
}

try {
    integer bad = 5 // 0
} catch (err) {
    PrintLine("caught")
}
"""

_MARBLE_CTRL_4 = """\
# While loop, break, and boolean operators #
integer n = 1
integer prod = 1
while (n < 10 and not (n > 6)) {
    if (n == 5) {
        break
    }
    prod *= n
    n += 1
}
PrintLine("prod=" + (prod + ''))
"""

_ROVER_CTRL_1 = """\
// Variables, pointers, and arithmetic
fn add(x: int, y: int) int {
    return x + y
}

fn main() {
    x: int = 100
    b: &int = &x
    ^b = add(^b, 23)
    print(x)
    print("\\n")
}
"""

_ROVER_CTRL_2 = """\
// Fixed arrays, dot indexing, and pointer-to-array
fn main() {
    xs: [5]int = [10, 20, 30, 40, 50]
    idx: int = 0
    sum: int = 0
    while idx < 5 {
        sum = sum + xs.idx
        idx = idx + 1
    }
    xptr: &int = &xs
    print("first=")
    print(^xptr)
    print(" sum=")
    print(sum)
    print("\\n")
}
"""

_ROVER_CTRL_3 = """\
// Structs and conditionals
struct Data {
    x: int,
    y: int,
    buffer: [5]byte,
}

fn get_buffer_idx(d: Data, idx: int) byte {
    return d.buffer.idx
}

fn main() {
    d: Data
    d.x = 7
    d.y = 8
    d.buffer.2 = 66
    if d.x < d.y {
        print("lt ")
    } else {
        print("ge ")
    }
    print(get_buffer_idx(d, 2))
    print("\\n")
}
"""

_ROVER_CTRL_4 = """\
// Value-passing semantics check for structs and arrays
struct Pair {
    a: int,
    b: int,
}

fn mutate_copy(p: Pair) int {
    p.a = 999
    return p.a + p.b
}

fn main() {
    p: Pair
    p.a = 3
    p.b = 4
    res: int = mutate_copy(p)
    print(res)
    print(",")
    print(p.a)
    print("\\n")
}
"""

_FENER_CTRL_1 = """\
;; FizzBuzz from fener specification
fn fizzbuzz(n)
    if n % 5 == 0 && n % 3 == 0 then
        print("FizzBuzz")
    elif n % 3 == 0 then
        print("Fizz")
    elif n % 5 == 0 then
        print("Buzz")
    else
        print(n)
    end
end

i = 1
while i <= 6 do
    fizzbuzz(i)
    i = i + 1
end
"""

_FENER_CTRL_2 = """\
;; Arithmetic, dynamic variables, and expression-based if
a = 1 + 2 * 6 / 7 - 1
print(a)
a = "something"
print(a)
res = if 10 > 3 then "yes" else "no" end
print(res)
"""

_FENER_CTRL_3 = """\
;; First-class closures and recursion
fn make_adder(k)
    fn(x)
        x + k
    end
end

fn fact(n)
    if n <= 1 then
        return 1
    end
    n * fact(n - 1)
end

add7 = make_adder(7)
print(add7(15))
print(fact(5))
"""

_FENER_CTRL_4 = """\
;; Logical short-circuit and equality semantics
print(true && !false)
print(false || (4 == 4))
print("ab" + "cd")
print(null)
"""


SPECS = {
    'bounded91008': (
        'bounded-lang',
        'Bounded statically-typed purely functional language (data ADTs, match pattern matching, structural recursion termination checker, lambdas, map, println) / CPython WASI',
        'https://github.com/imad151/bounded-lang',
        [
            (_BOUNDED_CTRL_1, 'Hello, Bounded!\nval=7\nnone\n'),
            (_BOUNDED_CTRL_2, '120\n[2, 4, 6, 8, 10]\n'),
            (_BOUNDED_CTRL_3, 'true\nfalse\ntrue\n'),
            (_BOUNDED_CTRL_4, '23\n'),
        ],
        [
            'fn countdown (n : Int) : Int =\n  match n with\n  | 0 => 0\n  | _ => countdown (n - 1)\nprintln (countdown 3)\n',
            'println (1 + "bad")\n',
            'println missing_var\n',
        ],
    ),
    'marblesharp91008': (
        'Marble-Sharp',
        'Marble-Sharp explicitly-typed prose-like imperative/OOP language (class/constructor, function/=>, for-in, while, if/elseif/else, match/case, try/catch, f-strings, Print/PrintLine) / CPython WASI',
        'https://github.com/GargoilXD/Marble-Sharp',
        [
            (_MARBLE_CTRL_1, 'F:29\nnext=30\n'),
            (_MARBLE_CTRL_2, "items: [10, 20, 30]\nsum_even: 12\n"),
            (_MARBLE_CTRL_3, 'ten\ncaught\n'),
            (_MARBLE_CTRL_4, 'prod=24\n'),
        ],
        [
            'constant integer K = 5\nK = 6\n',
            'PrintLine(unknown_ident)\n',
            'Assert(false)\n',
        ],
    ),
    'rover91008': (
        'Rover',
        'Rover procedural systems language (fn/struct, fixed [N]T arrays with dot indexing, &addr/^deref pointers, if/else, while, return, print) / CPython WASI',
        'https://github.com/Rwn-A/Rover',
        [
            (_ROVER_CTRL_1, '123\n'),
            (_ROVER_CTRL_2, 'first=10 sum=150\n'),
            (_ROVER_CTRL_3, 'lt 66\n'),
            (_ROVER_CTRL_4, '1003,3\n'),
        ],
        [
            'fn helper() int { return 1 }\n',
            'fn main() {\n    xs: [2]int = [1, 2]\n    print(xs.5)\n}\n',
            'fn main() {\n    print(missing_var)\n}\n',
        ],
    ),
    'fener91008': (
        'fener',
        'fener dynamically-typed expression-based Ruby/Lua-style language (;; comments, dynamic vars, fn closures, if/then/elif/else/end, while, print) / CPython WASI',
        'https://github.com/pspiagicw/fener',
        [
            (_FENER_CTRL_1, '1\n2\nFizz\n4\nBuzz\nFizz\n'),
            (_FENER_CTRL_2, '1\nsomething\nyes\n'),
            (_FENER_CTRL_3, '22\n120\n'),
            (_FENER_CTRL_4, 'true\ntrue\nabcd\nnull\n'),
        ],
        [
            'print(1 / 0)\n',
            'print(unknown_name)\n',
            'fn f(x) x end\nf(1, 2)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91008a.py', k], tests, ref)
