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


def _escape_edit_lang_str(s):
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
        elif o == 27:
            out.append('\\e')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_fries_str(s):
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


def emit_edit_lang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'write_string("'
        + _escape_edit_lang_str(left)
        + D
        + _escape_edit_lang_str(right)
        + '")\n'
    )
    return _make_source(raw, prog, 'editlang93023')


def emit_fries(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'print("'
        + _escape_fries_str(left)
        + D
        + _escape_fries_str(right)
        + '")\n'
    )
    return _make_source(raw, prog, 'fries93023')


wrap = {
    'editlang93023': emit_edit_lang,
    'fries93023': emit_fries,
}


_EDIT_CTRL_1 = """\
# Multi-clause functions, arity overloading, closures, pipes, and list helpers
def fact(0) do: 1
def fact(n) when n > 0 do: n * fact(n - 1)

def reverse(xs) do: reverse(xs, [])
def reverse([], acc) do: acc
def reverse([head | tail], acc) do: reverse(tail, [head] |> list_concat(acc))

n = 3
add_n = func x -> x + n end
mapped = list_map([1, 2, 3, 4], add_n)
total = list_reduce(mapped, 0, func acc, v -> acc + v end)
5 |> fact |> print
print(add_n.(10))
print(total)
print_value(reverse([10, 20, 30]))
"""

_EDIT_CTRL_2 = """\
# 64-bit wrapping arithmetic, float ops, strings, atoms, case, cond, and maps
wrap_sum = 9223372036854775807 + 1
print(wrap_sum)
f = 3.5 +. 4.25
print_string(float_to_string(f, 2))
a = "ok"
b = "o" <> "k"
print(a == b)
print(string_equal(a, b))
print(:ready == :ready)
print_string("val=#{10 + 5} f=#{float_to_string(f, 1)}")
res = case [1, 2, 3] do
  [first | rest] -> first * 100 + list_length(rest)
  _ -> -1
end
print(res)
grade = cond do
  res < 50 -> :low
  true -> :high
end
print_value(grade)
mp = %{"x" => 7, :y => 9}
map_set(mp, "z", 11)
for k, v in mp do
  write_string("#{integer_to_string(v)} ")
end
print_string("")
"""

_EDIT_CTRL_3 = """\
# Modules, live AST alter/bake/versions/revert, once, while break/continue, try/rescue
defmodule Money do
  def total(x) do: x * 2
end
print(Money.total(6))

def price(x) do: x + 10
fee = 5
print(price(20))
alter price(x) do
  x + bake(fee)
end
print(price(20))
print(versions(:price))
revert(:price)
print(price(20))

i = 0
sum = 0
while i < 10 do
  i += 1
  if i % 2 == 0 do
    continue
  end
  if i > 7 do
    break
  end
  sum += i
end
print(sum)

hits = 0
k = 0
while k < 4 do
  once do
    hits += 100
  end
  hits += 1
  k += 1
end
print(hits)

try do
  raise("boom")
rescue msg
  print_string("caught:" <> msg)
end
"""

_EDIT_CTRL_4 = """\
# Binary destructuring, raw memory allocation/load/store, byte_swap, bits, and default-0 vars
if 0 do
  untouched = 99
end
print(untouched)

pkt = "\\x12\\x34\\x05hi"
<<magic::16, size, rest::binary>> = pkt
print_hex(magic)
print(size)
print_string(rest)

buf = allocate(8)
store_16(buf, 0xabcd)
print_hex(load_16(buf))
print_hex(byte_swap_16(load_16(buf)))
print(bits(0xabcd, 4, 8))
free(buf)
"""


_FRIES_CTRL_1 = """\
# Functions, closures, let/var, do blocks, and if-expressions
fn fib(n) {
  if n < 2 {
    n
  } else {
    fib(n - 1) + fib(n - 2)
  }
}

let make_adder = fn(x) {
  fn(y) { x + y }
}
let add5 = make_adder(5)

var score = 82
score += 3
let grade = if score >= 90 {
  "A"
} else if score >= 80 {
  "B"
} else {
  "C"
}

let combined = do {
  let a = fib(7)
  let b = add5(7)
  a + b
}

println(grade + ":" + str(combined))
"""

_FRIES_CTRL_2 = """\
# Integer vs float division, while/for loops, ranges, and list comprehensions
var acc = 0
var i = 0
while i < 5 {
  i += 1
  acc += i
}
for x in [1..4] {
  print(str(x) + ",")
}
println("")
println(10 / 3)
println(1.0 / 2)
let seq = [0, 3, ..., 12]
let easy = [4, ..., 1]
let evens = [x * x for x in [1..6] if x % 2 == 0]
println(seq)
println(easy)
println(evens)
println(acc)
"""

_FRIES_CTRL_3 = """\
# Algebraic data types, pattern matching, and list/conversion builtins
type Shape = Circle(r) | Rect(w, h) | Dot

fn describe(s) {
  match s {
    Circle(r) => "C:" + str(r * r),
    Rect(w, h) => "R:" + str(w * h),
    Dot => "D"
  }
}

let xs = [10, 20]
push(xs, 30)
let last = pop(xs)
let msg = match xs {
  [a, b] => str(a + b)
}
println(describe(Circle(4)) + "|" + describe(Rect(3, 5)) + "|" + describe(Dot))
println(str(last) + "|" + msg + "|" + str(head(xs)) + "|" + str(len(tail(xs))))
println(typeof(Dot) + "|" + str(int("42") + abs(-8)) + "|" + str(min(9, 4)) + "|" + str(max(9, 4)))
"""

_FRIES_CTRL_4 = """\
# String builtins, boolean ops, range(), and nested match literal patterns
let words = ["fries", "are", "crispy"]
for i in range(0, len(words)) {
  let w = words[i]
  let tag = match i {
    0 => "first",
    1 => "mid",
    _ => "end"
  }
  if !(i == 1 && false) || false {
    println(tag + "=" + w + "(" + str(len(w)) + ")")
  }
}
"""


SPECS = {
    'editlang93023': (
        'edit_lang',
        'Edit_lang self-rewriting raw 64-bit word language (Elixir-like def/defmodule/multi-clause matching, +. float ops, interned :atoms, \\xNN/#{} strings, func-> closures, alter/bake/revert, raw memory/bits, write_string stdout) / CPython WASI',
        'https://github.com/ZianElijahSmith/edit_lang',
        [
            (_EDIT_CTRL_1, '120\n13\n22\n[30, 20, 10]\n'),
            (_EDIT_CTRL_2, '-9223372036854775808\n7.75\n0\n1\n1\nval=15 f=7.8\n102\n:high\n7 9 11 \n'),
            (_EDIT_CTRL_3, '12\n30\n25\n2\n30\n16\n104\ncaught:boom\n'),
            (_EDIT_CTRL_4, '0\n0x1234\n5\nhi\n0xabcd\n0xcdab\n188\n'),
        ],
        [
            'print(1.5 + 2)\n',
            'print(str_len("abc"))\n',
            'p = allocate(4)\nfree(p)\nfree(p)\n',
            'print_string("bad\\q")\n',
        ],
    ),
    'fries93023': (
        'fries',
        'Fries dynamically-typed functional/imperative language (let/var, fn closures, ranges [a..b]/[a,b,...,c], list comprehensions, ADTs type T = A|B, match destructuring, do blocks, print/println stdout) / CPython WASI',
        'https://github.com/whogotpwned/fries',
        [
            (_FRIES_CTRL_1, 'B:25\n'),
            (_FRIES_CTRL_2, '1,2,3,4,\n3\n0.5\n[0, 3, 6, 9, 12]\n[4, 3, 2, 1]\n[4, 16, 36]\n15\n'),
            (_FRIES_CTRL_3, 'C:16|R:15|D\n30|30|10|1\nShape|50|4|9\n'),
            (_FRIES_CTRL_4, 'first=fries(5)\nmid=are(3)\nend=crispy(6)\n'),
        ],
        [
            'let x = 5\nx = 6\n',
            'println(10 / 0)\n',
            'match 5 {\n  0 => println("zero")\n}\n',
            'println(undefined_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {
    'editlang93023': ['/tools/exp93023a.py', '/tools/lang_edit_lang.py'],
    'fries93023': ['/tools/exp93023a.py', '/tools/lang_fries.py'],
}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93023a.py', k], tests, ref)
