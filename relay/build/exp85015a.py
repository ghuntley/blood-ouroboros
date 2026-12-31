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


def emit_yeep(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yeep wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'yeep85015')


def emit_telugu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('TeluguProgLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'modallu\n'
        'raayi "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'mugimpu\n'
    )
    return _make_source(raw, prog, 'telugu85015')


def emit_trashcan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print(&"' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'trashcan85015')


wrap = {
    'yeep85015': emit_yeep,
    'telugu85015': emit_telugu,
    'trashcan85015': emit_trashcan,
}


# --- Positive controls & negative checks ---

_YEEP_CTRL_1 = """\
#!/usr/bin/env yeep
// Variables, string concatenation across types, and logical short-circuiting
let name = "Yeep";
let version = 1.0;
let active = true;
let flag = false;

print("Language: " + name);
print("Version: " + version);
print("Active: " + active);
print(false && "not printed");
print(true || "not evaluated");
print(!flag);
"""

_YEEP_CTRL_2 = """\
// Functions, recursion, and if/else control flow
fun fib(n) {
    if (n <= 1) {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

fun greet(who) {
    print("Hello, " + who + "!");
}

greet("World");
print("fib(7)=" + fib(7));
"""

_YEEP_CTRL_3 = """\
// While loop and short-circuit side-effect check
let x = 4;
let acc = 1;
while (x > 0) {
    acc = acc * x;
    x = x - 1;
}

fun side() {
    print("SHOULD_NOT_RUN");
    return true;
}

let ok = (false && side()) || (true || side());
print("fact4=" + acc + ",ok=" + ok);
"""

_YEEP_CTRL_4 = """\
// Nested lexical scopes and arithmetic
let a = 15;
let b = 4;
if (a > 10) {
    let inner = a % b;
    print("mod=" + inner);
}
print("div=" + (a / 3));
"""


_TELUGU_CTRL_1 = """\
// Transliterated Roman Telugu loop and function sample from spec
modallu
viluva x = 0;
viluva s = "Hello World";
viluva g = 0;
viluva p = 0;

raayi s;

kosam i = 1 to 5 lopala
    viluva g = g + i;
aapey
raayi "ForLoopValue " + g;

viluva m = 0;
loopu m <= 5 lopala
    viluva p = p + 1;
    m = m + 1;
aapey
raayi "WhileLoopValue " + p;

srushtinchu add(a, b) lopala
    viluva result = a + b;
    pampinchu result;
aapey

srushtinchu sub(a, b) lopala
    viluva d = a - b;
    pampinchu d;
aapey

viluva ans = add(10, 20);
viluva d = sub(23, 4);
raayi "Addition value " + ans;
raayi "Subtraction value " + d;
mugimpu
"""

_TELUGU_CTRL_2 = """\
// Recursive factorial and loop accumulation
modallu
srushtinchu fact(n) lopala
    viluva res = 1;
    loopu n > 1 lopala
        res = res * n;
        n = n - 1;
    aapey
    pampinchu res;
aapey

viluva total = 0;
kosam k = 1 to 4 lopala
    total = total + fact(k);
aapey
raayi "sum_fact=" + total;
mugimpu
"""

_TELUGU_CTRL_3 = """\
// Nested loops and arithmetic
modallu
viluva acc = 0;
kosam i = 1 to 3 lopala
    kosam j = 1 to 3 lopala
        acc = acc + i * j;
    aapey
aapey
raayi "grid=" + acc;
mugimpu
"""


_TRASHCAN_CTRL_1 = """\
// Example program from README
fun do_spooky_add(a: int, b: int): int {
  return a + b;
}

var strings = ["hello!\\n", "world!\\n"];
var numbers = [420, 69];
var sum = 0;
var k = 0;

while k != numbers.length {
  sum = do_spooky_add(sum, numbers[k]);
  var name = strings[k];
  print(&name);

  k = k + 1;
}

assert(sum == 489);
assert(k == 2);

print(&"cowabunga!\\n");
"""

_TRASHCAN_CTRL_2 = """\
// Structs passed by reference, if / else if / else, and recursion
struct Pair {
  x: int,
  y: int
}

fun bump(p: Pair, delta: int): void {
  p.x = p.x + delta;
  p.y = p.y * 2;
}

fun fib(n: int): int {
  if n <= 1 {
    return n;
  } else {
    return fib(n - 1) + fib(n - 2);
  }
}

var pair = Pair { x: 3, y: 5 };
bump(&pair, 4);
assert(pair.x == 7);
assert(pair.y == 10);

var f = fib(8);
if f < 10 {
  print(&"small\\n");
} else if f == 21 {
  print(&"fib8=21\\n");
} else {
  print(&"other\\n");
}
"""

_TRASHCAN_CTRL_3 = """\
// Array mutation, arithmetic, and boolean logic
var xs = [10, 20, 30, 40];
xs[2] = xs[0] + xs[1] * 2;
assert(xs[2] == 50);

var ok = (xs.length == 4) && !(xs[3] < 10);
if ok {
  print(&"array_ok\\n");
} else {
  print(&"array_bad\\n");
}
"""


SPECS = {
    'yeep85015': (
        'yeep-prolag',
        'Yeep dynamically-typed imperative language (let/fun/return/if-else/while/&&/||/!/+ string concat/print) / CPython WASI',
        'https://github.com/Syipmong/yeep-prolag',
        [
            (
                _YEEP_CTRL_1,
                'Language: Yeep\nVersion: 1\nActive: true\nfalse\ntrue\ntrue\n',
            ),
            (_YEEP_CTRL_2, 'Hello, World!\nfib(7)=13\n'),
            (_YEEP_CTRL_3, 'fact4=24,ok=true\n'),
            (_YEEP_CTRL_4, 'mod=3\ndiv=5\n'),
        ],
        [
            'print(missing_var);\n',
            'let x = "abc" - 1;\n',
            'let x = 1\n',
        ],
    ),
    'telugu85015': (
        'TeluguProgLang',
        'TeluguLang Roman-Telugu & Telugu-script imperative language (modallu/mugimpu/viluva/raayi/kosam/loopu/srushtinchu/pampinchu) / CPython WASI',
        'https://github.com/Tejoooo/TeluguProgLang',
        [
            (
                _TELUGU_CTRL_1,
                'Hello World\nForLoopValue 15\nWhileLoopValue 6\nAddition value 30\nSubtraction value 19\n',
            ),
            (_TELUGU_CTRL_2, 'sum_fact=33\n'),
            (_TELUGU_CTRL_3, 'grid=36\n'),
        ],
        [
            'raayi "missing modallu";\n',
            'modallu\nraayi undeclared;\nmugimpu\n',
            'modallu\npampinchu 5;\nmugimpu\n',
        ],
    ),
    'trashcan85015': (
        'trashcan',
        'trashcan statically-typed toy systems language (var/fun/struct/array/.length/if-else/while/assert/print(&...)) / CPython WASI',
        'https://github.com/helmutschneider/trashcan',
        [
            (_TRASHCAN_CTRL_1, 'hello!\nworld!\ncowabunga!\n'),
            (_TRASHCAN_CTRL_2, 'fib8=21\n'),
            (_TRASHCAN_CTRL_3, 'array_ok\n'),
        ],
        [
            'assert(1 == 2);\n',
            'var x: int = true;\n',
            'var a = [1, 2];\nvar z = a[5];\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85015a.py', k], tests, ref)
