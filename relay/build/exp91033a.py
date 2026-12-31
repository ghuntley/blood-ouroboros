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


def _escape_bossa(s):
    out = []
    n = len(s)
    for idx, c in enumerate(s):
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
        elif c == '#' and idx + 1 < n and s[idx + 1] == '{':
            out.append('\\#')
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


def emit_bossa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bossa-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fun main() {\n    print("' + _escape_bossa(left) + D + _escape_bossa(right) + '");\n}\n'
    return _make_source(raw, prog, 'bossa91033')


def emit_bify(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main() -> i32 {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bify91033')


def emit_tylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tylang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tylang91033')


wrap = {
    'bossa91033': emit_bossa,
    'bify91033': emit_bify,
    'tylang91033': emit_tylang,
}


_BOSSA_CTRL_1 = """\
// Fibonacci with recursion, while loop, and string interpolation
fun fib(n) {
    if n <= 1 { return n; }
    return fib(n - 1) + fib(n - 2);
}

fun main() {
    let i = 0;
    while i <= 6 {
        print("fib(#{i}) = #{fib(i)}");
        i++;
    }
}
"""

_BOSSA_CTRL_2 = """\
// Structs + math module
import math

struct Vec3 { double x; double y; double z; }

fun length(v) {
    return math.sqrt(v.x*v.x + v.y*v.y + v.z*v.z);
}

fun main() {
    let v = new Vec3();
    v.x = 3.0; v.y = 4.0; v.z = 0.0;
    print("|v| = #{length(v)}");
}
"""

_BOSSA_CTRL_3 = """\
// VFS file I/O + JSON parsing + escaped quotes
import fslib
import mjson

fun main() {
    fslib.write("/tmp/data.json", "{\\"lang\\":\\"bossa\\",\\"v\\":1}");
    let raw = fslib.read("/tmp/data.json");
    let obj = mjson.parse(raw);
    print("#{obj.lang} v#{obj.v}");
    fslib.remove("/tmp/data.json");
}
"""

_BOSSA_CTRL_4 = """\
// Conditionals, arithmetic, and escaped hash-brace
fun clamp(x, lo, hi) {
    if x < lo { return lo; }
    if x > hi { return hi; }
    return x;
}

fun main() {
    let a = clamp(15, 0, 10);
    let b = clamp(-3, 0, 10);
    print("a=#{a} b=#{b} lit=\\#{ok}");
}
"""


_BIFY_CTRL_1 = """\
// Structs, abstract/final classes, arrays, and is/as casts
struct Vec2 {
    val x: i32;
    val y: i32;

    public func dot(other: Vec2) -> i32 {
        return this.x * other.x + this.y * other.y;
    }
}

abstract class Shape {
    public abstract func area() -> i32;
}

final class Square : Shape {
    public mut side: i32;

    public constructor(side: i32) {
        this.side = side;
    }

    public override func area() -> i32 {
        return this.side * this.side;
    }
}

func main() -> i32 {
    val a = new Vec2(x: 3, y: 4);
    val b = new Vec2(x: 2, y: 5);

    mut shapes: Shape[] = [new Square(4), new Square(6)];
    shapes.add(new Square(2));

    mut totalArea: i32 = 0;
    for (mut i: i32 = 0; i < shapes.len; i++) {
        val s: Shape = shapes[i];
        if (s is Square) {
            val sq = s as Square;
            totalArea += sq.area();
        }
    }

    printf("dot=%d area=%d\\n", a.dot(b), totalArea);
    return 0;
}
"""

_BIFY_CTRL_2 = """\
// ARC weak references and live object/block tracking
extern func gc_getLiveObjects() -> i64;
extern func gc_getLiveBlocks() -> i64;

class Node {
    public mut id: i32;
    public constructor(id: i32) {
        this.id = id;
    }
}

func main() -> i32 {
    weak mut w: Node = null;

    if (true) {
        val n = new Node(42);
        w = n;
        printf("value=%d\\n", w.id);
    }

    unsafe {
        printf("objects=%lld blocks=%lld\\n", gc_getLiveObjects(), gc_getLiveBlocks());
    }

    w = null;
    unsafe {
        printf("objects=%lld blocks=%lld\\n", gc_getLiveObjects(), gc_getLiveBlocks());
    }
    return 0;
}
"""

_BIFY_CTRL_3 = """\
// Virtual dispatch and inheritance
class Animal {
    public virtual func speak() -> i32 { return 1; }
}

class Dog : Animal {
    public override func speak() -> i32 { return 2; }
}

func main() -> i32 {
    val a: Animal = new Dog();
    weak val w: Animal = a;
    printf("speak=%d\\n", w.speak());
    return 0;
}
"""

_BIFY_CTRL_4 = """\
// Array insert/remove/slice and string %s formatting
func main() -> i32 {
    mut nums: i32[] = [10, 30, 40];
    nums.insert(1, 20);
    val removed = nums.remove(2);
    val sub = nums.slice(0, 2);
    printf("%s %d %d\\n", "arr", removed, sub[0] + sub[1] + nums[2]);
    return 0;
}
"""


_TYLANG_CTRL_1 = """\
// Functions, recursion, classes, and objects
fun factorial(n: Int): Int {
  if (n <= 1) { 1 } else { n * factorial(n - 1) }
}

class Point(x: Int, y: Int) {
  fun getX(): Int { x }
  fun move(dx: Int, dy: Int): Point {
    Point(x + dx, y + dy)
  }
}

object MathLib {
  fun gcd(a: Int, b: Int): Int {
    if (b == 0) { a } else { gcd(b, a % b) }
  }
}

val p = Point(3, 4).move(2, -1)
println("fact=" + factorial(5) + ",gcd=" + MathLib.gcd(48, 18) + ",x=" + p.getX())
"""

_TYLANG_CTRL_2 = """\
// Higher-order functions, lambdas, trailing lambdas, and extensions
extension Int {
  fun isEven(): Boolean { this % 2 == 0 }
  fun square(): Int { this * this }
  fun times(action: () => Unit): Unit {
    var i = 0
    while (i < this) {
      action()
      i = i + 1
    }
  }
}

fun twice(f: Int => Int, x: Int): Int {
  f(f(x))
}

val nums = [1, 2, 3, 4]
val doubled = nums.map{x => x * 2}
println(doubled)
println(twice{x => x + 3}(10))
var ticks = 0
3.times {
  ticks = ticks + 1
}
println("even=" + 4.isEven() + ",sq=" + 5.square() + ",ticks=" + ticks)
"""

_TYLANG_CTRL_3 = """\
// List cons ::, maps, and interpolated strings
val xs = 1 :: 2 :: [3, 4]
val ages = ["Alice": 25, "Bob": 30]
val label = "TyLang"
println(s"lang=$label head=${xs.head} bob=${ages.get("Bob")}")
"""

_TYLANG_CTRL_4 = """\
// Mutable state in classes, while loop, and string methods
class BankAccount(initialBalance: Int) {
  var balance = initialBalance
  fun deposit(amount: Int): Unit {
    balance = balance + amount
  }
  fun withdraw(amount: Int): Boolean {
    if (amount <= balance) {
      balance = balance - amount
      true
    } else {
      false
    }
  }
  fun getBalance(): Int { balance }
}

val acc = BankAccount(100)
acc.deposit(50)
val ok = acc.withdraw(40)
val greeting = "Hello, World!"
println("ok=" + ok + ",bal=" + acc.getBalance() + ",up=" + greeting.substring(0, 5).toUpperCase())
"""


SPECS = {
    'bossa91033': (
        'bossa-lang',
        'Bossa statically-typed bytecode VM language (fun main, let, if/else, while, struct/new, import math/fslib/mjson, #{expr} string interpolation, \\" escapes, print) / CPython WASI',
        'https://github.com/LoveboundGames/bossa-lang',
        [
            (_BOSSA_CTRL_1, 'fib(0) = 0\nfib(1) = 1\nfib(2) = 1\nfib(3) = 2\nfib(4) = 3\nfib(5) = 5\nfib(6) = 8\n'),
            (_BOSSA_CTRL_2, '|v| = 5\n'),
            (_BOSSA_CTRL_3, 'bossa v1\n'),
            (_BOSSA_CTRL_4, 'a=10 b=0 lit=#{ok}\n'),
        ],
        [
            'fun helper() { print("no main"); }\n',
            'fun main() { let x = 10 / 0; print(x); }\n',
            'fun main() { print(undefined_var); }\n',
        ],
    ),
    'bify91033': (
        'bify-lang',
        'BifyLang statically-typed ARC/LLVM language (func main, struct/class/abstract/final/virtual/override, val/mut/weak, arrays, is/as, for/if/unsafe, extern gc_getLive*, printf) / CPython WASI',
        'https://github.com/Misterbooom/bify-lang',
        [
            (_BIFY_CTRL_1, 'dot=26 area=56\n'),
            (_BIFY_CTRL_2, 'value=42\nobjects=0 blocks=1\nobjects=0 blocks=0\n'),
            (_BIFY_CTRL_3, 'speak=2\n'),
            (_BIFY_CTRL_4, 'arr 30 70\n'),
        ],
        [
            'func helper() -> i32 { return 1; }\n',
            'class Box { public mut v: i32; }\nfunc main() -> i32 { val b: Box = null; printf("%d\\n", b.v); return 0; }\n',
            'func main() -> i32 { printf("%d\\n", 5 / 0); return 0; }\n',
        ],
    ),
    'tylang91033': (
        'tylang',
        'TyLang statically-typed JVM language (val/var, fun, class/object/trait/extension, lambdas & trailing lambdas, lists ::, maps, if/else, while, s"..." interpolation, println) / CPython WASI',
        'https://github.com/kmizu/tylang',
        [
            (_TYLANG_CTRL_1, 'fact=120,gcd=6,x=5\n'),
            (_TYLANG_CTRL_2, '[2, 4, 6, 8]\n16\neven=true,sq=25,ticks=3\n'),
            (_TYLANG_CTRL_3, 'lang=TyLang head=1 bob=30\n'),
            (_TYLANG_CTRL_4, 'ok=true,bal=110,up=HELLO\n'),
        ],
        [
            'val x = 10\nx = 20\n',
            'println(missing_name)\n',
            'println(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91033a.py', k], tests, ref)
