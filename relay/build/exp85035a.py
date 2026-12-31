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


def emit_sylvani(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sylvani wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    prog = ''.join('print "' + _escape_c_double(ln) + '";\n' for ln in lines)
    return _make_source(raw, prog, 'sylvani85035')


def emit_karolascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('KarolaScript wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    prog = ''.join('console "' + _escape_c_double(ln) + '";\n' for ln in lines)
    return _make_source(raw, prog, 'karolascript85035')


wrap = {
    'sylvani85035': emit_sylvani,
    'karolascript85035': emit_karolascript,
}


# --- Positive controls ---

_SYLVANI_CTRL_1 = """\
# Use first, define later + complex numbers + group statements
Num F = k * q1 * q2 / { r ** 2 };
Num k = 100;
Num q1 = 3;
Num q2 = 4;
Num r = 2;
Num c = { 2 + 5i } * { 2 + 5i };
print F;
print c;
print 0cPI > 3 && 0i == 0;
"""

_SYLVANI_CTRL_2 = """\
# Forward-declared functions, while loop, string slicing, formatted string
while isTooBig(leng(carrot)) { carrot = chop(carrot); };
print f"rem={carrot}";

Str carrot = "<===============o*";
Fn chop = (Str vege):Str vege[ leng(vege) / 2 : ];
Fn isTooBig = (Num size):Bool size > 4;

Str cat = "meow";
cat *= 2;
print cat / 4;
"""

_SYLVANI_CTRL_3 = """\
# Sets, named-index maps, out-of-bounds Void check, until list collection
Str[] BoardMembers = ["Fiona", "Cindy"];
Str[] Directors = ["Ada", "Thomas", "Fiona"];
Str[] Teachers = ["Jenny", "Ada", "Tracy", "Thomas"];
Str[] Staff = Teachers uni Directors;
print "Cindy" in Staff;
print "Ada" in { Directors int Teachers };
print { BoardMembers int Directors } hsn "Thomas";

Num[Str] prices = [ "banana": 2.5, "orange": 4.99 ];
print prices["orange"];
print prices["missing"] is Void;

Num i = 0;
Num[] evens = { i += 2 } until i == 10;
print evens;
"""

_SYLVANI_CTRL_4 = """\
# Classes, left-to-right -> assignment, return from nested group, try/catch, vector ops
class Song {
  init = (Str name, Num price) {
    this.name = name;
    this.price = price;
  };
  label = (): Str {
    return this.name + ":" + str(this.price);
  };
};

Song s = Song("Ouroboros", 42);
print s.label();

Num[] v1, v2;
{
  zeros 3 -> v1;
  v1 + 2 -> v2;
  v2 * 3;
} -> Num[] v3;
print v3;

Num picked = {
  Num x = 7;
  {
    return x * 6;
  };
};
print picked;

try {
  throw "bad_url";
} catch (err) {
  print f"caught:{err}";
};
"""

_KAROLA_CTRL_1 = """\
// Classes, inheritance, super, class methods, Math stdlib
clazz Base {
    init(x) {
        this.x = x;
    }
    describe() {
        return "Base:" + toUpper("ok");
    }
}

clazz Child < Base {
    class doublePwr(v) {
        return Math.pwr(v) + Math.sqrr00t(16);
    }
    init(x, y) {
        super.init(x);
        this.y = y;
    }
    describe() {
        console super.describe();
        return this.x + this.y;
    }
}

let c = Child(10, 25);
console c.describe();
console Child.doublePwr(5);
"""

_KAROLA_CTRL_2 = """\
/* Recursive functions, for loop, if/else, and break */
funct fib(n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

let sum = 0;
for (let i = 0; i < 10; i = i + 1) {
    let f = fib(i);
    if (f > 15) break;
    sum = sum + f;
}
console sum;
"""

_KAROLA_CTRL_3 = """\
// Anonymous funct closures, ternary ?:, comma operator, logical or/and, toLower
funct makeAdder(base) {
    return funct(delta) {
        return base + delta;
    };
}

let add10 = makeAdder(10);
let res = (add10(3), add10(7));
let msg = (res == 17 and !false) ? toLower("PASS") : "fail";
let alt = false or "fallback";
console msg;
console res;
console alt;
"""

_KAROLA_CTRL_4 = """\
// Block scoping, while loop, unary operators
let a = 1;
{
    let a = 9;
    let b = -3;
    while (a > 5) {
        a = a + b;
    }
    console a;
}
console a;
console !(1 == 2);
"""


SPECS = {
    'sylvani85035': (
        'sylvani',
        'Sylvani symbolic/imperative language (Num/Str/Bool/Fn/Void, complex, sets, -> assign, {} groups, until/while/if, Fn/class, try/catch, print) / CPython WASI',
        'https://github.com/sylvani/sylvani',
        [
            (_SYLVANI_CTRL_1, '300\n-21+20i\ntrue\n'),
            (_SYLVANI_CTRL_2, 'rem==o*\n[me, ow, me, ow]\n'),
            (_SYLVANI_CTRL_3, 'false\ntrue\ntrue\n4.99\ntrue\n[2, 4, 6, 8, 10]\n'),
            (_SYLVANI_CTRL_4, 'Ouroboros:42\n[6, 6, 6]\n42\ncaught:bad_url\n'),
        ],
        [
            'print undefined_symbol;\n',
            'assert false;\n',
            'throw "uncaught_error";\n',
        ],
    ),
    'karolascript85035': (
        'KarolaScript',
        'KarolaScript dynamically-typed OOP/imperative language (clazz/class/super, funct/anon funct, let, if/else, while/for/break, ?:, console, Math) / CPython WASI',
        'https://github.com/bbugdigger/KarolaScript',
        [
            (_KAROLA_CTRL_1, 'Base:OK\n35\n29\n'),
            (_KAROLA_CTRL_2, '33\n'),
            (_KAROLA_CTRL_3, 'pass\n17\nfallback\n'),
            (_KAROLA_CTRL_4, '3\n1\ntrue\n'),
        ],
        [
            'console + 1;\n',
            'console unknown_var;\n',
            'console 1 + "two";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85035a.py', k], tests, ref)
