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


def emit_starbyte(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Console.Write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'starbyte85063')


wrap = {
    'starbyte85063': emit_starbyte,
}


# --- Positive controls & negative checks ---

_STARBYTE_CTRL_1 = """\
module System.Console;
module Math;

int factorial(int n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}

int main() {
    const int N = 6;
    Console.WriteLine(N, "! =", factorial(N));
    Console.WriteLine("pow=", Math.pow(2, 5), "abs=", Math.abs(-9));
    return 0;
}
"""

_STARBYTE_CTRL_2 = """\
// Lambdas, type-erased generics, and stackful coroutines
T identity<T>(T x) { return x; }

var inc = func(int x) => x + 1;
var sqr = func(int x) { return x * x; };
int apply(var fn, int x) { return fn(x); }

Console.WriteLine(identity(42), identity("hi"));
Console.WriteLine(apply(inc, 4), apply(sqr, 4));

var gen = func(var n) {
    for (int i = 0; i < n; i++) co_yield(i * i);
    return -1;
};
var co = co_create(gen, 5);
while (!co_done(co)) {
    var v = co_resume(co);
    if (co_done(co)) break;
    Console.Write(v, "");
}
Console.WriteLine("done");
"""

_STARBYTE_CTRL_3 = """\
/* Structs, enums, interfaces, classes with inheritance and virtual dispatch */
enum Color { RED = 1, GREEN, BLUE = 10 }

struct Point {
    int x;
    int y;
}

interface IGreet {
    string greet();
}

class Base : IGreet {
    string prefix = "hi";
    Base(string p) { this.prefix = p; }
    string greet() { return this.prefix; }
}

class Child : Base, IGreet {
    string target;
    Child(string p, string t) {
        super(p);
        this.target = t;
    }
    string greet() {
        return super.greet() + ":" + this.target;
    }
}

Point pt = Point{x = 3, y = 4};
pt.x += 2;
Console.WriteLine(pt, Color.RED, GREEN, Color.BLUE);
Base obj = new Child("hello", "world");
Console.WriteLine(obj.greet());
"""

_STARBYTE_CTRL_4 = """\
// Exceptions (try/catch/finally/throw) and manual/GC buffers
int safeDiv(int a, int b) {
    if (b == 0) throw "division by zero";
    return a / b;
}

try {
    Console.WriteLine(safeDiv(10, 0));
} catch (string e) {
    Console.WriteLine("caught:", e);
} finally {
    Console.WriteLine("cleanup");
}

int xs = alloc(4);
xs[0] = 40;
xs[0] += 2;
Console.WriteLine("buf:", xs[0], len(xs));
free(xs);

int ys = gc_alloc(2);
ys[0] = "ok";
ys[1] = true;
Console.WriteLine(ys[0], ys[1], Memory.length(ys));
Console.WriteLine("freed=", gc_collect());
"""

_STARBYTE_CTRL_5 = """\
// Loops (for with continue/break, while) and Strings helpers
int total = 0;
for (int i = 0; i < 8; i++) {
    if (i % 2 == 0) continue;
    if (i > 6) break;
    total += i;
}
int k = 3;
while (k > 0) {
    k--;
}
string s = Strings.concat("sum=", total);
Console.Write(s, "len=", Strings.length(s), "k=", k);
println("");
"""


SPECS = {
    'starbyte85063': (
        'StarByte',
        'C/C#-style general-purpose language (int/float/char/bool/string/var/const, lambdas, generics, struct/enum, class/interface, try/catch/finally, alloc/gc_alloc, coroutines, Console/Math/Strings) / CPython WASI',
        'https://github.com/DevStarByte/StarByte',
        [
            (_STARBYTE_CTRL_1, '6 ! = 720\npow= 32 abs= 9\n'),
            (_STARBYTE_CTRL_2, '42 hi\n5 16\n0 1 4 9 16 done\n'),
            (_STARBYTE_CTRL_3, 'Point{x=5, y=4} 1 2 10\nhello:world\n'),
            (_STARBYTE_CTRL_4, 'caught: division by zero\ncleanup\nbuf: 42 4\nok true 2\nfreed= 1\n'),
            (_STARBYTE_CTRL_5, 'sum=9 len= 5 k= 0\n'),
        ],
        [
            'throw "boom";\n',
            'const int X = 5; X = 6;\n',
            'interface I { void f(); } class C : I { } Console.WriteLine("x");\n',
            'Console.WriteLine(undefined_var);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85063a.py', k], tests, ref)
