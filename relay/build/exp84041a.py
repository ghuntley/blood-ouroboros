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


def _escape_rae_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def emit_dry(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'dry84041')


def emit_saas(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SaaScript leverage requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'leverage "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'saas84041')


def emit_winc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        body = '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    else:
        left, right = raw.split(D)
        body = '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    prog = (
        'import "std.io";\n'
        'import "std.status";\n'
        'int main() {\n'
        + body
        + '    return SUCCESS;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'winc84041')


def emit_rae(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rae log requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main() {\n'
        '  log("' + _escape_rae_double(left) + D + _escape_rae_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rae84041')


def emit_dinglebob(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DingleBob print requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'dinglebob84041')


def emit_mistix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mistix print requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'mistix84041')


def emit_clipl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '!import std.clipl\n'
        'entry fn main() -> void {\n'
        '    printString("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'clipl84041')


wrap = {
    'dry84041': emit_dry,
    'saas84041': emit_saas,
    'winc84041': emit_winc,
    'rae84041': emit_rae,
    'dinglebob84041': emit_dinglebob,
    'mistix84041': emit_mistix,
    'clipl84041': emit_clipl,
}


# --- Positive controls & negative checks ---

_DRY_CTRL_1 = """\
// Functions, partial application, and multi-line lambdas
def sum(x, y) {
    return x + y;
}
let one_plus = sum(1, _);
let sq = lambda(n) {
    let t = n * n;
    return t;
};
println(one_plus(5), one_plus(6), sum(11, sq(2)));
"""

_DRY_CTRL_2 = """\
class Duck {
    def init(sound) {
        self.sound = sound;
    }
    def speak() {
        println(self.sound);
    }
}
let d = Duck("quack!");
d.speak();
d.sound = "QUACK";
d.speak();
"""

_DRY_CTRL_3 = """\
let xs = [10, 20, 30, 40];
del xs[1];
let t = (1, 2, 3);
let d = {"a": xs[1], "b": t[2]};
println(len(xs), d["a"] + d["b"]);
"""

_DRY_CTRL_4 = """\
let acc = 0;
for (let i = 1; i <= 5; i = i + 1) {
    acc = acc + i;
}
try {
    throw "boom";
} catch (err : Exception) {
    println(err, acc);
}
"""

_SAAS_CTRL_1 = """\
# Buzzword arrays and methods
bootstrap arr = [5, 10, 15];
arr[0] = 20;
leverage arr[0];
leverage arr.arr;
arr.fund(25);
leverage arr;
bootstrap popped = arr.churn();
leverage popped;
leverage arr;
"""

_SAAS_CTRL_2 = """\
mvp fib(n) {
    disrupt (n <= 1) {
        saas n;
    }
    saas fib(n - 1) + fib(n - 2);
}
leverage fib(7);
"""

_SAAS_CTRL_3 = """\
bootstrap total = 0;
agentic (bootstrap i = 1; i <= 5; i = i + 1) {
    disrupt (i % 2 == 0 scale i == 5) {
        total = total + i;
    } pivot {
        total = total + 1;
    }
}
leverage total;
"""

_SAAS_CTRL_4 = """\
bootstrap ok = unicorn synergy !burnout;
bootstrap n = blockchain;
disrupt (ok) {
    leverage n;
}
bootstrap k = 3;
b2b (k > 0) {
    leverage k;
    k = k - 1;
}
"""

_WINC_CTRL_1 = """\
import "std.io";
import "std.status";

[[inline]]
pub u8 wrap_add(u8 a, u8 b) {
    return a + b;
}

int main() {
    u8 x = wrap_add(250, 10);
    s8 y = (s8)255;
    bool ok = x == 4 && y == -1;
    println("x=", x, "y=", y, "ok=", ok);
    return SUCCESS;
}
"""

_WINC_CTRL_2 = """\
import "std.io";
import "std.status";

struct Pair {
    u32 a;
    u32 b;
};

int main() {
    struct Pair p;
    p.a = 18;
    p.b = 24;
    printf("sum=%d\\n", p.a + p.b);
    return SUCCESS;
}
"""

_WINC_CTRL_3 = """\
import "std.io";
import "std.status";

int main() {
    u32 arr[5] = {2, 4, 6, 8, 10};
    u32 total = 0;
    for (u32 i = 0; i < 5; i++) {
        if (i == 2) continue;
        total += arr[i];
    }
    println(total);
    return SUCCESS;
}
"""

_WINC_CTRL_4 = """\
import "std.io";
import "std.status";

s32 gcd(s32 a, s32 b) {
    while (b != 0) {
        s32 t = a % b;
        a = b;
        b = t;
    }
    return a;
}

int main() {
    println(gcd(48, 18));
    return SUCCESS;
}
"""

_RAE_CTRL_1 = """\
type Track {
  title: String
  seconds: Int
  rating: Int
}

func formatDuration(seconds: view Int) ret String {
  ret "{seconds / 60}m {seconds % 60}s"
}

func rate(track: mod Track, stars: view Int) {
  track.rating = stars
}

func main() {
  var tracks: List(Track) = List.create(Track, cap: 2)
  tracks.add(value: Track { title: "Intro", seconds: 95, rating: 0 })
  tracks.add(value: Track { title: "Outro", seconds: 143, rating: 0 })
  if let first: mod Track = tracks.modAt(index: 0) {
    first.rate(stars: 5)
  }
  loop let t: view Track in tracks {
    log("{t.title}:{t.rating}:{formatDuration(seconds: t.seconds)}")
  }
}
"""

_RAE_CTRL_2 = """\
type Box {
  value: Int
}

func process(x: view Box) ret Box {
  var y: Box = x
  y.value = 42
  ret x
}

func mutate(x: mod Box) ret Box {
  let y: mod Box = x
  y.value = 99
  ret x
}

func main() {
  var b: Box = { value: 10 }
  let kept: Box = process(x: b)
  let changed: Box = mutate(x: b)
  log("{kept.value},{b.value},{changed.value}")
}
"""

_RAE_CTRL_3 = """\
type Node {
  label: String
}

func inspect(n: opt view Node) ret String {
  if let item: view Node = n {
    ret item.label
  } else {
    ret "empty"
  }
}

func main() {
  let a: Node = { label: "alpha" }
  let moved: Node = own a
  let empty: opt view Node = none
  log("{moved.label}|{inspect(n: empty)}")
}
"""

_RAE_CTRL_4 = """\
const limit: Int = 5

func main() {
  var sum: Int = 0
  loop var i: Int = 1, i <= limit, ++i {
    sum = sum + i
  }
  log("sum={sum}")
}
"""

_DBOB_CTRL_1 = """\
define quick_sort(xs) {
    if len(xs) <= 1 {
        return xs;
    }
    let pivot = xs[0];
    let less = [];
    let equal = [];
    let greater = [];
    for (let i = 0; i < len(xs); i = i + 1) {
        let val = xs[i];
        if val < pivot {
            append(less, val);
        } else {
            if val == pivot {
                append(equal, val);
            } else {
                append(greater, val);
            }
        }
    }
    return concat(concat(quick_sort(less), equal), quick_sort(greater));
}
let unsorted = [10, -1, 2, 5, 0, 9, 3];
print quick_sort(copy(unsorted));
"""

_DBOB_CTRL_2 = """\
struct Point {
    x,
    y
}
let p = Point(10, 20);
p.y = 30;
print p.x + p.y;
"""

_DBOB_CTRL_3 = """\
let Y = lambda(f) {
    let g = lambda(x) {
        return f(lambda(v) {
            return x(x)(v);
        });
    };
    return g(g);
};
let factorial_gen = lambda(rec) {
    return lambda(n) {
        if n == 0 { return 1; }
        return n * rec(n - 1);
    };
};
let fact = Y(factorial_gen);
print fact(5);
"""

_DBOB_CTRL_4 = """\
let a = 1;
{
    let b = 41;
    a = a + b;
}
while a > 40 {
    print a;
    a = a - 5;
}
"""

_MISTIX_CTRL_1 = """\
@ Closures and optional semicolons
fn counter[] {
    var i = 0;
    fn count[] {
        i = i + 1
        ret i
    }
    ret count
}
var c = counter();
print(c()); print(c());
"""

_MISTIX_CTRL_2 = """\
cls Dog {
    construct[name, breed] {
        sel -> name = name
        sel -> breed = breed
    }
    details[] {
        print('Breed: ' + sel -> breed + ', Name: ' + sel -> name)
    }
}
cls GermanShepherd < Dog {
    construct[name] {
        sup -> construct(name, 'German Shepherd')
    }
}
var dex = GermanShepherd('Dexter')
dex -> details()
"""

_MISTIX_CTRL_3 = """\
print(10 - *nul)
print(**10)
var x = 10
var y = 20
print(x == y - 10 and x *= y)
"""

_MISTIX_CTRL_4 = """\
var sum = 0
exp var i = 1; i <= 5; i = i + 1; {
    sum = sum + i
}
var k = 2
dur k > 0 {
    sum = sum + 10
    k = k - 1
}
if sum == 35 {
    print(sum)
} el print(0)
"""

_CLIPL_CTRL_1 = """\
!import std.clipl

entry fn main() -> void {
    int num = 5 * (10 / 2);
    printInt(num);
    printString(", ");
    string str1 = "Hello ";
    string str2 = "World";
    string msg = str1 + str2 + "!";
    printString(msg);
    int array[10] = [0, 1, 2, 2, 4, 5] + [6, 7, 8, 9];
    if (array[3] != 3) {
        array[3] = 3;
    }
    int counter1 = 0;
    int counter2 = 0;
    for (int i : array) {
        counter1 += i;
    }
    for (int j : range(0, 10)) {
        counter2 += j;
    }
    printString(", ");
    if (counter1 == counter2) {
        printString("Success!\\n");
    } else {
        printString("Failure!\\n");
    }
}
"""

_CLIPL_CTRL_2 = """\
fn fib(int n) -> int {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

entry fn main() -> void {
    printInt(fib(8));
    printString("\\n");
}
"""

_CLIPL_CTRL_3 = """\
entry fn main() -> void {
    int c = 0;
    int acc = 1;
    while (c < 4) {
        c += 1;
        acc = acc * c;
    }
    printInt(acc);
}
"""

_CLIPL_CTRL_4 = """\
fn add_pair(int a, int b) -> int {
    return a + b;
}

entry fn main() -> void {
    bool flag = true;
    if (flag && !false) {
        printInt(add_pair(19, 23));
    }
}
"""


SPECS = {
    'dry84041': (
        'dry',
        'Dry dynamically/strongly-typed brace language (class/def/let/lambda/_/lists/tuples/dicts/try-catch/print) / CPython WASI',
        'https://github.com/melvic-ybanez/dry',
        [
            (_DRY_CTRL_1, '6 7 15\n'),
            (_DRY_CTRL_2, 'quack!\nQUACK\n'),
            (_DRY_CTRL_3, '3 33\n'),
            (_DRY_CTRL_4, 'boom 15\n'),
        ],
        [
            'println(missing_var);\n',
            'let x = 1\n',
            'def f(a) { return a; }\nprintln(f(1, 2));\n',
        ],
    ),
    'saas84041': (
        'SaaScript',
        'SaaScript buzzword-keyword interpreted language (bootstrap/mvp/saas/disrupt/pivot/b2b/agentic/leverage/arrays) / CPython WASI',
        'https://github.com/Blynkosaur/SaaScript',
        [
            (_SAAS_CTRL_1, '20\n3\n[20, 10, 15, 25]\n25\n[20, 10, 15]\n'),
            (_SAAS_CTRL_2, '13\n'),
            (_SAAS_CTRL_3, '13\n'),
            (_SAAS_CTRL_4, 'blockchain\n3\n2\n1\n'),
        ],
        [
            'leverage unknown_var;\n',
            'bootstrap arr = [];\narr.churn();\n',
            'mvp f(a) { saas a; }\nleverage f(1, 2);\n',
        ],
    ),
    'winc84041': (
        'winc',
        'Winc C-based compiled language (import std.io-std.status/pub/u8..u64-s8..s64-bool/[[attr]]/println/SUCCESS) / CPython WASI',
        'https://github.com/wither16x/winc',
        [
            (_WINC_CTRL_1, 'x= 4 y= -1 ok= true\n'),
            (_WINC_CTRL_2, 'sum=42\n'),
            (_WINC_CTRL_3, '24\n'),
            (_WINC_CTRL_4, '6\n'),
        ],
        [
            'int main() { println("no import"); return 0; }\n',
            'import "std.io";\nint main() { return SUCCESS; }\n',
            'import "std.io";\nint helper() { return 1; }\n',
        ],
    ),
    'rae84041': (
        'rae',
        'Rae explicit-ownership/no-inference language (type/func/view-mod-copy-own modes/named args/opt T/if let/loop/log) / CPython WASI',
        'https://github.com/jonasmyoha/rae',
        [
            (_RAE_CTRL_1, 'Intro:5:1m 35s\nOutro:0:2m 23s\n'),
            (_RAE_CTRL_2, '10,99,99\n'),
            (_RAE_CTRL_3, 'alpha|empty\n'),
            (_RAE_CTRL_4, 'sum=15\n'),
        ],
        [
            'func main() {\n  let x = 5\n  log("{x}")\n}\n',
            'func bad(x: Int) {\n  log("{x}")\n}\nfunc main() {\n  bad(x: 1)\n}\n',
            'type S { v: Int }\nfunc main() {\n  let a: S = { v: 1 }\n  let v: view S = a\n  v.v = 2\n}\n',
            'type S { v: Int }\nfunc main() {\n  let a: S = { v: 1 }\n  let b: S = own a\n  log("{a.v}")\n}\n',
        ],
    ),
    'dinglebob84041': (
        'DingleBob',
        'DingleBob applicative-order language (define/let/lambda/struct/{...}/if-else/while/for/lists/print) / CPython WASI',
        'https://github.com/poytaytoy/DingleBob',
        [
            (_DBOB_CTRL_1, '[-1, 0, 2, 3, 5, 9, 10]\n'),
            (_DBOB_CTRL_2, '40\n'),
            (_DBOB_CTRL_3, '120\n'),
            (_DBOB_CTRL_4, '42\n'),
        ],
        [
            'print missing;\n',
            'struct P { x, y }\nlet p = P(1, 2);\nprint p.z;\n',
            'let xs = [1, 2];\nprint xs[5];\n',
        ],
    ),
    'mistix84041': (
        'mistix-lang',
        'Mistix Lang OOP language (var/fn[...]/ret/if-el/dur/exp/cls-construct-sel-sup-</->/tru-fal-nul/*=/print) / CPython WASI',
        'https://github.com/singul4ri7y/mistix-lang',
        [
            (_MISTIX_CTRL_1, '1\n2\n'),
            (_MISTIX_CTRL_2, 'Breed: German Shepherd, Name: Dexter\n'),
            (_MISTIX_CTRL_3, '9\ntru\ntru\n'),
            (_MISTIX_CTRL_4, '35\n'),
        ],
        [
            'cls A {}\nvar a = A()\nprint(a -> missing)\n',
            'var x = 1 var y = 2\n',
            'print(10 / 0)\n',
        ],
    ),
    'clipl84041': (
        'CLIPL',
        'CLIPL C-like imperative language (entry fn/fn ->/int-string-bool-void/arrays+concat/for-in-range/printInt/printString) / CPython WASI',
        'https://github.com/robertbnolting/CLIPL',
        [
            (_CLIPL_CTRL_1, '25, Hello World!, Success!\n'),
            (_CLIPL_CTRL_2, '21\n'),
            (_CLIPL_CTRL_3, '24'),
            (_CLIPL_CTRL_4, '42'),
        ],
        [
            'fn main() -> void { printInt(1); }\n',
            'entry fn main() -> void { int x = "bad"; }\n',
            'entry fn main() -> void { int a[2] = [1, 2, 3]; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84041a.py', k], tests, ref)
