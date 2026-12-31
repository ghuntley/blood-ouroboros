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


def _escape_yah_double(s):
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


def emit_yah(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('yah wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_yah_double(left) + D + _escape_yah_double(right) + '"\n'
    return _make_source(raw, prog, 'yah88042')


wrap = {
    'yah88042': emit_yah,
}


# --- Positive controls & negative checks ---

_YAH_CTRL_1 = """\
///
Multiline comment: declarations, constants, typed bindings,
string interpolation, repetition, and primitive literals.
///
x::int is 10
y is 2 * x - 3
swag label::string is "yah"
msg is "\\(label) \\{y} " + ("ok!" * 2).uppercase()
print msg

// Primitive values
flag is yah
empty is nil
missing is undefined
badnum is NaN
print "\\(flag),\\(not flag),\\(empty),\\(missing),\\(badnum)"
"""

_YAH_CTRL_2 = """\
// Conditionals, relational multi-arg keywords, ternary, and postfix if
classify is (a, b, c) ->
  if lt(a, b, c):
    spit "ascending"
  elif gt a, b, c:
    spit "descending"
  else if eq a, b, c:
    spit "equal"
  else:
    spit "mixed"

print classify(1, 5, 9)
print classify(9, 5, 1)
print classify(4, 4, 4)
print classify(2, 8, 3)

check is (n) ->
  spit "zero" if n == 0
  spit n % 2 == 0 ? "even" : "odd"

print check(0) + ":" + check(4) + ":" + check(7)
print ("yes" if geq(10, 5, 5) and !nah else "no")
"""

_YAH_CTRL_3 = """\
// Lists, tuples, dicts, ranges, comprehensions, slicing, for/times/while
nums is [1, 2, 3]
nums[0] be 9
nums.push(4)

tup is (7, 8, 9)
d is {k1: 11, k2: 22}
evens is 0 .. 6 by 2
inc is [x + 1 for x in 0 ... 9 by 3]
word is "potato"
slice is word[0 .. 3]

print "\\(nums)|\\(tup[1])|\\(d.k2)|\\(evens)|\\(inc)|\\(slice)"

acc is 0
for each v in nums:
  acc be acc + v

times 3 idx:
  acc be acc + idx

w is 1
while w < 5:
  w be w + 2

print "\\(acc),\\(w)"
"""

_YAH_CTRL_4 = """\
// Recursion, defaults, callbacks, LEGB scoping, ++, and Class/new
collatz is (n, count is 0) ->
  if eq n, 1:
    spit count
  else:
    next_n is (eq n % 2, 0 ? n / 2 : 3 * n + 1)
    count++
    spit collatz(next_n, count)

apply is (val, fn) -> spit fn(val)

g is 5
scoper is () ->
  local g is 7
  print g

mutator is () ->
  global g be 15

Banana is Class ->
  color is "yellow"
  describe is (tag) -> spit "\\(color):\\(tag)"

b is new Banana()
b.color be "gold"

print collatz(6)
print apply(9, (z) -> z * z)
scoper()
mutator()
print "\\(g)|\\(b.describe("ripe"))"
"""


SPECS = {
    'yah88042': (
        'yah',
        'yah statically-typed/type-inferred JS-compiled language (is/be/swag, :: types, local/global LEGB scoping, eq/neq/gt/lt/geq/leq, .. / ... ranges with by, comprehensions, if/elif/else/postfix if, ternary, while/for/times, -> functions with defaults & spit/return, Class -> / new, \\(...)/\\{...} string interpolation) / CPython WASI',
        'https://github.com/Tohoma/yah',
        [
            (_YAH_CTRL_1, 'yah 17 OK!OK!\ntrue,false,null,undefined,NaN\n'),
            (_YAH_CTRL_2, 'ascending\ndescending\nequal\nmixed\nzero:even:odd\nyes\n'),
            (_YAH_CTRL_3, '[9, 2, 3, 4]|8|22|[0, 2, 4]|[1, 4, 7, 10]|pot\n21,5\n'),
            (_YAH_CTRL_4, '8\n81\n7\n15|gold:ripe\n'),
        ],
        [
            'print "unterminated\n',
            'swag c is 5\nc be 6\n',
            't is (1, 2, 3)\nt[0] be 9\n',
            'n::int is 5\nn be "bad"\n',
            'print undefined_ident\n',
            'x = 1\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88042a.py', k], tests, ref)
