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


def _escape_single(s):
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


def _escape_double(s):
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
    return _escape_single(s)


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


def emit_goon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('goon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print '" + _escape_single(left) + D + _escape_single(right) + "'\n"
    return _make_source(raw, prog, 'goon86043')


def emit_naskets(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'main : IO {}\n'
        'main = putStr "' + _escape_double(left) + D + _escape_double(right) + '"\n'
    )
    return _make_source(raw, prog, 'naskets86043')


wrap = {
    'goon86043': emit_goon,
    'naskets86043': emit_naskets,
}


# --- Positive controls & negative checks ---

_GOON_CTRL_1 = """\
# Resumable generator blocks and `new` instance forking
Counter ->
  i = 0
  forever:
    return i++

a = new Counter
b = new Counter
print a()
print b()
c = new b
print c()
print b()
"""

_GOON_CTRL_2 = """\
# Class-like block with dot access, methods, if/elif/else, and postfix if
Car ->
  speed = 0
  accelerate ->
    speed++
  stopped ->
    return (speed == 0)

c = new Car()
print c.speed
print c.stopped()
print c.accelerate()
print c.stopped()

if c.speed == 0:
  print 'zero'
elif c.speed == 1:
  print 'moving'
else:
  print 'fast'

print 'ok' if c.speed == 1
"""

_GOON_CTRL_3 = """\
# For loops, postfix for, lists, extend inheritance, and break
Base (label) ->
  tag = label

Derived (label, count) ->
  extend new Base(label)
  items = []
  n = 0
  forever:
    if n == count:
      break
    items.append(tag + ':' + n)
    n++

d = new Derived('item', 3)
for item in d.items:
  print item
"""

_GOON_CTRL_4 = """\
# Promises (expr... / ...promise) and awaiting list of promises
Double (x) ->
  return x + x

ParallelDouble (xs) ->
  results = []
  for x in xs:
    p = Double(x)...
    results.append(p)
  return ...results

res = ParallelDouble([3, 7, 11])
print res
"""

_NASKETS_CTRL_1 = """\
-- Equirecursive types (Y combinator without roll/unroll) and >> pure eval
y : forall a :: *. (a -> a) -> a
y = /\\a. \\f.
  let w = \\x : mu (\\r :: *. r -> a). f (x x) in
  w w

>> 6 * 7
>> ("hello" ^ " ") ^ showInt 42
"""

_NASKETS_CTRL_2 = """\
-- System F-omega type lambdas, records with canonical field sorting, and IO bind
id : forall a :: *. a -> a
id = /\\a. \\x : a. x

swap : forall a :: *. forall b :: *. { first : a, second : b } -> { second : b, first : a }
swap = /\\a. /\\b. \\p. { second = p.second, first = p.first }

main : IO {}
main =
  let r = swap [Int] [String] { second = "world", first = 99 } in
  putStr (id [String] r.second) >>= (\\_. putStr (":" ^ showInt r.first ^ "\\n"))
"""

_NASKETS_CTRL_3 = """\
-- Variants, pattern matching, existential pack/unpack, and isorecursive mu' roll/unroll
CounterF : * -> *
CounterF = \\r :: *. { val : Int, next : {} -> r }

stepN : mu' CounterF -> Int -> Int
stepN = fix (\\self : mu' CounterF -> Int -> Int. \\c. \\n.
  (n == 0) ? <
      True _ |-> (unroll c).val
    | False _ |-> self ((unroll c).next {}) (n - 1)
  >)

mkCounter : Int -> mu' CounterF
mkCounter = fix (\\self : Int -> mu' CounterF. \\k.
  roll [mu' CounterF] { val = k, next = \\_. self (k + 1) })

box : exists a :: *. { state : a, get : a -> Int }
box = pack [Int] { state = 10, get = \\x : Int. x + 5 }

main : IO {}
main =
  let ans = unpack box as <t, obj> in obj.get obj.state in
  let cval = stepN (mkCounter 1) 4 in
  putStr ("ans=" ^ showInt ans ^ " c=" ^ showInt cval ^ "\\n")
"""

_NASKETS_CTRL_4 = """\
-- Floating-point built-ins, safe division (Maybe Double), trunc, length, and substring
fmtDiv : Double -> Double -> String
fmtDiv = \\x. \\y.
  (x /. y) ? <
      None _ |-> "div0"
    | Some q |-> showInt (trunc q)
  >

main : IO {}
main =
  let s = substring 2 4 "abcdefg" in
  let a = fmtDiv 15.0 3.0 in
  let b = fmtDiv 1.0 0.0 in
  putStr (s ^ ":" ^ showInt (length s) ^ ":" ^ a ^ ":" ^ b ^ "\\n")
"""


SPECS = {
    'goon86043': (
        'goon',
        'goon indentation-based generator/promise/OOP language (->, new fork, extend, if/elif/else/forever/for-in + postfix modifiers, .../..., print) / CPython WASI',
        'https://github.com/colinmarc/goon',
        [
            (_GOON_CTRL_1, '1\n1\n2\n2\n'),
            (_GOON_CTRL_2, '0\ntrue\n1\nfalse\nmoving\nok\n'),
            (_GOON_CTRL_3, 'item:0\nitem:1\nitem:2\n'),
            (_GOON_CTRL_4, '[6, 14, 22]\n'),
        ],
        [
            "print 'unterminated\n",
            'print unknown_var\n',
            'break\n',
        ],
    ),
    'naskets86043': (
        'naskets',
        'Naskets lazy purely-functional System F-omega language with equirecursive mu and isorecursive mu\' types, forall/exists, records, variants, fix, >> pure eval, and IO / CPython WASI',
        'https://github.com/Nezk/naskets',
        [
            (_NASKETS_CTRL_1, '42\n"hello 42"\n'),
            (_NASKETS_CTRL_2, 'world:99\n'),
            (_NASKETS_CTRL_3, 'ans=15 c=5\n'),
            (_NASKETS_CTRL_4, 'cdef:4:5:div0\n'),
        ],
        [
            'bad : Int\nbad = "not an int"\nmain : IO {}\nmain = putStr "x"\n',
            'bad : forall a :: *. a -> a\nbad = /\\a. \\x : a. ?missing_hole\n',
            'loop : Int\nloop = fix (\\x : Int. x)\n>> loop\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86043a.py', k], tests, ref)
