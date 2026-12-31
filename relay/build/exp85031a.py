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


def emit_vmjit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('vmjit wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'vmjit85031')


def emit_hinglang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hinglang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'likho "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'hinglang85031')


wrap = {
    'vmjit85031': emit_vmjit,
    'hinglang85031': emit_hinglang,
}


_VMJIT_CTRL_1 = """\
// Structs, methods, recursion, maps, and print
struct Vec { x, y }

fn Vec.dot(self, other) {
  return self.x * other.x + self.y * other.y;
}

fn fib(n) {
  if (n < 2) { return n; }
  return fib(n - 1) + fib(n - 2);
}

let v = Vec(3, 4);
let counts = {"a": 1};
counts["b"] = 2;
print(v.dot(Vec(1, 2)), fib(20), len(counts));
"""

_VMJIT_CTRL_2 = """\
// Closures, arrays, push/pop, while, if/else if/else
fn make_adder(base) {
  return fn(x) {
    return base + x;
  };
}

let add10 = make_adder(10);
let xs = [1, 2];
push(xs, add10(5));
let last = pop(xs);
push(xs, last * 2);

let i = 0;
let total = 0;
while (i < len(xs)) {
  if (xs[i] == 1) {
    total = total + 100;
  } else if (xs[i] == 2) {
    total = total + 20;
  } else {
    total = total + xs[i];
  }
  i = i + 1;
}
print(total, len(xs));
"""

_VMJIT_CTRL_3 = """\
// Builtins: math, strings, maps, types, assert
let m = {"k1": 10, "k2": 20};
assert(has(m, "k1") && !has(m, "k3"), "map check");
let removed = remove(m, "k1");
let ks = keys(m);
let s = substr("vmjit-lang", 2, 3);
print(removed, ks[0], s, chr(ord("A") + 2));
print(floor(3.9), sqrt(49), abs(-12), min(8, 3, 5), max(8, 3, 5));
print(type(nil), type(true), type(num("42")), str(123) + "!");
"""

_VMJIT_CTRL_4 = """\
/* Block comment: for-loops, break/continue, logic */
let acc = 0;
for (let i = 0; i < 10; i = i + 1) {
  if (i % 2 == 0) {
    continue;
  }
  if (i > 7) {
    break;
  }
  acc = acc + i;
}
let ok = (acc == 16) && (false || true);
print(acc, ok);
"""


_HING_CTRL_1 = """\
// Variables, math, likho, and agar/warna
set x = 10
set naam = "Salman"
set a = 5 + 3
set b = a * 2
likho b
likho naam

set age = 20
agar (age >= 18) {
  likho "Adult"
} warna {
  likho "Bachcha"
}
"""

_HING_CTRL_2 = """\
// Loops: jabtak and repeat
set i = 1
set sum = 0
jabtak (i <= 5) {
  set sum = sum + i
  set i = i + 1
}
likho sum

repeat 3 {
  likho "Hello"
}
"""

_HING_CTRL_3 = """\
// Functions (karya/wapis) and logic/comparison operators
karya add(a, b) {
  wapis a + b
}

karya greet(who) {
  likho "Namaste " + who
}

likho add(10, 20)
greet("Duniya")

set p = 7
set q = 3
agar ((p > q && !(p == q)) || false) {
  likho p % q
}
"""

_HING_CTRL_4 = """\
// Objects and koshish/pakdo error handling
set insaan = {
  naam: "Salman",
  age: 21
}
likho insaan.naam
set insaan.age = insaan.age + 1
likho insaan.age

koshish {
  feko "Error aa gaya"
} pakdo (err) {
  likho "caught"
}
"""


SPECS = {
    'vmjit85031': (
        'bytecode-vm-with-jit-compiler',
        'vmjit dynamically typed register-VM scripting language (struct, fn/methods/closures, let, if/else, while/for, arrays, maps, print & 20 builtins) / CPython WASI',
        'https://github.com/adwitiyashukla/bytecode-vm-with-jit-compiler',
        [
            (_VMJIT_CTRL_1, '11 6765 2\n'),
            (_VMJIT_CTRL_2, '150 3\n'),
            (_VMJIT_CTRL_3, '10 k2 jit C\n3 7 12 3 8\nnil boolean number 123!\n'),
            (_VMJIT_CTRL_4, '16 true\n'),
        ],
        [
            'print(missing_var);\n',
            'assert(1 == 2, "nope");\n',
            'print("unterminated);\n',
        ],
    ),
    'hinglang85031': (
        'hinglang',
        'HingLang Hinglish scripting language (set, likho, agar/warna, jabtak, repeat, karya/wapis, feko, koshish/pakdo, objects, math/logic) / CPython WASI',
        'https://github.com/divineDev-dotcom/hinglang',
        [
            (_HING_CTRL_1, '16\nSalman\nAdult\n'),
            (_HING_CTRL_2, '15\nHello\nHello\nHello\n'),
            (_HING_CTRL_3, '30\nNamaste Duniya\n1\n'),
            (_HING_CTRL_4, 'Salman\n22\ncaught\n'),
        ],
        [
            'feko "uncaught error"\n',
            'likho missing_var\n',
            'repeat -1 { likho "bad" }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85031a.py', k], tests, ref)
