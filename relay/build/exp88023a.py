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


def emit_glide(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print["' + _escape_c_double(left) + D + _escape_c_double(right) + '"]\n'
    return _make_source(raw, prog, 'glide88023')


def emit_emsh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'display("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'emsh88023')


wrap = {
    'glide88023': emit_glide,
    'emsh88023': emit_emsh,
}


# --- Positive controls & negative checks ---

_GLIDE_CTRL_1 = """\
// Arrow injection, partial operators, curried functions, and chaining
mul3 = (*3)
add = (+)
add5 = 5 -> add
r1 = 4 -> *5 -> +2 -> +(5/2)
r2 = 5 -> add5
r3 = (10, 20) -> add -> +2 -> (saved =) -> [v] => { ret v * (3 + 2) }
print["r1=" r1 " r2=" r2 " saved=" saved " r3=" r3 " mul=" (4 -> mul3) "\\n"]
"""

_GLIDE_CTRL_2 = """\
// Closures, recursion, and bracket calls
outer = [] => {
  x = 12
  inner = [] => {
    ret x
  }
  ret inner
}

fib = [n] => {
  if [n == 0] => {
    ret 0
  }
  if [n <= 2] => {
    ret 1
  }
  ret fib[n-1] + fib[n-2]
}

f = outer[]
print["closure=" f[] " fib9=" fib[9] "\\n"]
"""

_GLIDE_CTRL_3 = """\
// Loops (for with index/item, while), if-blocks, lists, and objects
sum = 0
for [1..4 idx item] => {
  sum = sum + idx + item
}

w = 1
acc = 1
while [w <= 4] => {
  acc = acc * w
  w = w + 1
}

if => {
  sum < 10: {
    tag = "low"
  }
  sum > 10: {
    tag = "high"
  }
  default: {
    tag = "mid"
  }
}

xs = [ 10 20 30 ]
xs.[1] = 99
ys = xs + [ 40 ]

obj = @{
  first: "James"
  last: "Smith"
  get_name: [] => {
    ret first + " " + last
  }
}
merged = @{ name: "Irene" score: 12 } + @{ score: 29 grade: "B" }
print[sum " " acc " " tag " " ys.[1] " " ys.length " " obj.get_name[] " " merged.score merged.grade "\\n"]
"""

_GLIDE_CTRL_4 = """\
// Standard lib: map, filter, reduce, zip
doubled = 1..5 -> std.map[*2]
filtered = 1..8 -> std.filter[>3] -> std.filter[<7]
total = 1..5 -> std.reduce[+]
zipped = (1..4, 10..13) -> std.zip[+]
print[doubled " " filtered " sum=" total " zip=" zipped "\\n"]
"""

_EMSH_CTRL_1 = """\
// Functions (for-does, paren, short f, anonymous), recursion, and if/elif/else
function fact for n does:
    if n <= 1:
        return 1
    else:
        return n * fact(n - 1)

f classify(x):
    if x < 0:
        return "neg"
    elif (x == 0):
        return "zero"
    else if x < 10:
        return "small"
    else:
        return "big"

anon = function(a, b):
    return a * b + 1

display("fact6=" + fact(6) + " cls=" + classify(5) + " anon=" + anon(3, 4) + "\\n")
"""

_EMSH_CTRL_2 = """\
// Loops: do-x-times, for-step, for-in, for-of, while, do-while
total equals 0
do 4 times (k):
    total = total + k

sum_step = 0
for (j = 1, j <= 4, j++):
    sum_step = sum_step + j

arr = [10, 20, 30]
idx_sum = 0
for idx, val in arr:
    idx_sum = idx_sum + idx + val

val_sum = 0
for v of arr:
    val_sum = val_sum + v

cnt = 0
do:
    increment cnt
while (cnt < 3)

display total + "," + sum_step + "," + idx_sum + "," + val_sum + "," + cnt + "\\n"
"""

_EMSH_CTRL_3 = """\
// Modules, imports/aliases, exports, classes, objects, and arrays
module MathMod:
    public:
        function sq(x):
            return x * x
        base = 7
    private:
        secret = 3
    static:
        function bump(x):
            return x + secret

export MathMod

from MathMod import sq as square, bump

class Counter:
    public:
        function init(start):
            this.val = start
        function add(delta):
            this.val = this.val + delta
            return this.val

c = Counter(10)
obj = {
    key1: "hello",
    key2: [1, 2, 3]
}
display(square(4) + " " + bump(5) + " " + c.add(6) + " " + obj.key1 + ":" + obj.key2[2] + "\\n")
"""

_EMSH_CTRL_4 = """\
// Booleans, chars, doubles, decrement, and logical operators
ch = 'Z'
d = 2.5
n = 10
decrement n
n--
ok = (n == 8) && !(d < 2.0) || false
if ok and not false:
    display(ch + ":" + n + ":" + (d * 2) + "\\n")
"""


SPECS = {
    'glide88023': (
        'Glide--old',
        'Glide data-transformation language (-> injection, partial ops (*3)/(+), curried lambdas [a b] => { ret ... }, range 1..10, for/while, if/if-blocks, lists x.[i], objects @{...}, std.map/filter/reduce/zip, print[...], // comments) / CPython WASI',
        'https://github.com/dibsonthis/Glide--old',
        [
            (_GLIDE_CTRL_1, 'r1=24.5 r2=10 saved=32 r3=160 mul=12\n'),
            (_GLIDE_CTRL_2, 'closure=12 fib9=34\n'),
            (_GLIDE_CTRL_3, '16 24 high 99 4 James Smith 29B\n'),
            (_GLIDE_CTRL_4, '[2 4 6 8 10] [4 5 6] sum=15 zip=[11 13 15 17]\n'),
        ],
        [
            'print["unterminated\n',
            'print[missing_ident]\n',
            'x = 10 / 0\n',
            '10 -> 42\n',
        ],
    ),
    'emsh88023': (
        'emsh',
        'Emsh indentation-scoped multi-target language (module/class public/private/static, from-import/export, function/f/for-does, do-times/for/while/do-while, if/elif/else, return, display, equals/=, ++/--, arrays, objects, // comments) / CPython WASI',
        'https://github.com/MaksimSzaszkow/emsh',
        [
            (_EMSH_CTRL_1, 'fact6=720 cls=small anon=13\n'),
            (_EMSH_CTRL_2, '6,10,63,60,3\n'),
            (_EMSH_CTRL_3, '16 8 16 hello:3\n'),
            (_EMSH_CTRL_4, 'Z:8:5\n'),
        ],
        [
            'display("unterminated)\n',
            'if true:\ndisplay("bad indent")\n',
            'display(unknown_sym)\n',
            'return 123\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88023a.py', k], tests, ref)
