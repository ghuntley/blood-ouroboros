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


def emit_legible(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('legible-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'function main(): nothing\n'
        '  intent: emit payload table\n'
        '  print("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
        'end\n'
    )
    return _make_source(raw, prog, 'legible89046')


wrap = {
    'legible89046': emit_legible,
}


_LEGIBLE_CTRL_1 = """\
-- Hello world, mutable bindings, if/then/else, while/do, for/in/do
function classify(n: integer): text
  intent: classify sign of an integer
  if n < 0 then
    "neg"
  else if n == 0 then
    "zero"
  else
    "pos"
  end
end

function main(): nothing
  intent: print greeting and loop sums
  print("Hello, Legible!")
  let scores: a list of integer = [10, 20, 30]
  mutable total: integer = 0
  for s in scores do
    set total = total + s
  end
  mutable k: integer = 1
  mutable prod: integer = 1
  while k <= 4 do
    set prod = prod * k
    set k = k + 1
  end
  print(classify(-5))
  print(classify(0))
  print(classify(total))
  print(to_text(total) + ":" + to_text(prod))
end
"""

_LEGIBLE_CTRL_2 = """\
-- Contracts (requires / ensures / result) and decimal arithmetic
function withdraw(balance: decimal, amount: decimal): decimal
  intent: subtract amount from balance, rejecting invalid amounts
  requires: amount > 0.0, balance >= amount
  ensures: result == balance - amount
  balance - amount
end

function fib(n: integer): integer
  intent: compute nth Fibonacci number
  requires: n >= 0
  ensures: result >= 0
  if n < 2 then
    n
  else
    fib(n - 1) + fib(n - 2)
  end
end

function main(): nothing
  intent: run contract-verified computations
  let rem: decimal = withdraw(100.5, 25.5)
  print(to_text(rem))
  print(to_text(fib(8)))
end
"""

_LEGIBLE_CTRL_3 = """\
-- Records with immutable update, tagged unions, and exhaustive match
record User
  name: text
  age: integer
  email: an optional text
end

union Shape
  Circle { radius: decimal }
  Rectangle { width: decimal, height: decimal }
  Point
end

function area(s: Shape): decimal
  intent: compute geometric area of shape
  match s
    when Circle { radius } then 3.0 * radius * radius
    when Rectangle { width, height } then width * height
    when Point then 0.0
    otherwise 0.0
  end
end

function main(): nothing
  intent: exercise records, optionals, and unions
  let alice: User = User { name: "Alice", age: 30, email: none }
  let older: User = alice with { age: 31 }
  let c: Shape = Circle { radius: 2.0 }
  let r: Shape = Rectangle { width: 4.0, height: 5.0 }
  let p: Shape = Point
  print(older.name + ":" + to_text(older.age) + ":" + unwrap_or(older.email, "no-email"))
  print(to_text(area(c)))
  print(to_text(area(r)))
  print(to_text(area(p)))
end
"""

_LEGIBLE_CTRL_4 = """\
-- Lambdas, pipelines |>, mappings, and text/json stdlib
record Item
  name: text
  val: integer
end

function main(): nothing
  intent: filter, sort, map, and format records via pipelines
  let items: a list of Item = [
    Item { name: "zeta", val: 5 },
    Item { name: "alpha", val: 12 },
    Item { name: "beta", val: 9 }
  ]
  let names: a list of text = items
    |> filter(fn(x: Item): boolean => x.val >= 9)
    |> sort_by(fn(x: Item): text => x.name)
    |> map(fn(x: Item): text => uppercase(x.name))
  let counts: a mapping from text to integer = {"alpha": 12, "beta": 9}
  print(join(names, ","))
  print(to_text(get(counts, "beta")))
  print(json_encode(names))
end
"""


SPECS = {
    'legible89046': (
        'legible-lang',
        'Legible typed contract/pipeline language (function/end, intent/requires/ensures, let/mutable/set, record/with, union/match, fn lambdas, |>, print) / CPython WASI',
        'https://github.com/Gummygamer/legible-lang',
        [
            (_LEGIBLE_CTRL_1, 'Hello, Legible!\nneg\nzero\npos\n60:24\n'),
            (_LEGIBLE_CTRL_2, '75.0\n21\n'),
            (_LEGIBLE_CTRL_3, 'Alice:31:no-email\n12.0\n20.0\n0.0\n'),
            (_LEGIBLE_CTRL_4, 'ALPHA,BETA\n9\n["ALPHA","BETA"]\n'),
        ],
        [
            'function withdraw(b: decimal, a: decimal): decimal\n  requires: a > 0.0, b >= a\n  b - a\nend\nfunction main(): nothing\n  print(to_text(withdraw(10.0, 20.0)))\nend\n',
            'function main(): nothing\n  let x: integer = "hello"\n  print(to_text(x))\nend\n',
            'function main(): nothing\n  let x: integer = 1\n  set x = 2\n  print(to_text(x))\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89046a.py', k], tests, ref)
