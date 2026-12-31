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


def emit_acraga(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'void main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'acraga87045')


def emit_cyva(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cyva Print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cyva87045')


def emit_baf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'begin {\n    putl("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'baf87045')


def emit_hecate(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hecate print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'hecate87045')


wrap = {
    'acraga87045': emit_acraga,
    'cyva87045': emit_cyva,
    'baf87045': emit_baf,
    'hecate87045': emit_hecate,
}


# --- Positive controls & negative checks ---

_ACRAGA_CTRL_1 = """\
// Types, hex/scientific/char literals, arrays, and explicit casts
int arr[3] = {10, 20, 30};
void main() {
    int h = 0x0001 + 0x0A02;
    double d = 1.23e2;
    int ch = 'A';
    int n = (int)"42";
    bool b = (bool)"nonempty";
    println(h);
    println(d);
    println(ch + n);
    println(arr[1]);
    println((string)b);
}
"""

_ACRAGA_CTRL_2 = """\
/* Function overloading, implicit int->double conversion, and math builtins */
int foo(int a) {
    return a * 2;
}
double foo(double x, int y) {
    return x + y;
}
int main() {
    int a = 1;
    int b = -3;
    int c = max(a, abs(b));
    int d = min(++a, b);
    println(foo(5));
    println(foo(2.5, 4));
    println(c);
    println(d);
    return 0;
}
"""

_ACRAGA_CTRL_3 = """\
// Loops (for/while), break/continue, bitwise, compound assignments
void main() {
    int acc = 0;
    for (int i = 0; i < 8; i++) {
        if (i % 2 == 0) {
            continue;
        }
        if (i > 6) {
            break;
        }
        acc += i;
    }
    int mask = (1 << 4) | 3;
    mask ^= 1;
    string s = "ab" + "cd";
    print(s + ":" + (string)acc + ":" + (string)mask + "\\n");
}
"""

_ACRAGA_CTRL_4 = """\
// Global defaults, postfix inc/dec, and conditional branches
int g_def;
bool g_flag;
void main() {
    int k = 5;
    int post = k++;
    if (!g_flag && k == 6) {
        println("g=" + (string)g_def + " post=" + (string)post);
    } else {
        println("fail");
    }
}
"""


_CYVA_CTRL_1 = """\
// Classes, constructors, inheritance, virtual/override, and string interpolation
public class Animal {
    public string Name
    public Animal(string name) { this.Name = name }
    public virtual string Speak() { return "..." }
}

public class Dog : Animal {
    public string Breed
    public Dog(string name, string breed) : base(name) {
        this.Breed = breed
    }
    public override string Speak() { return "Woof" }
}

void Main() {
    var d = new Dog("Rex", "Lab")
    Print($"{d.Name} ({d.Breed}): {d.Speak()}")
}
"""

_CYVA_CTRL_2 = """\
// Struct value semantics, enums, switch, and ref parameters
struct Point {
    public int X
    public int Y
    public Point(int x, int y) { this.X = x; this.Y = y }
}

enum Dir { North, East, South, West }

void Bump(ref int x) {
    x += 3
}

int Double(int x) { return x * 2 }

void Main() {
    var a = new Point(1, 2)
    var b = a
    b.X = 99
    var n = 5
    Bump(ref n)
    switch (Dir.East) {
        case Dir.North: Print("N")
        case Dir.East:
        case Dir.South: Print($"E/S a={a.X} b={b.X} n={n.Double()}")
        default: Print("other")
    }
}
"""

_CYVA_CTRL_3 = """\
// Lists, dictionaries, tuples, foreach filtering, and bar-for loops
var nums = [3, 1, 4, 1, 5]
nums.Sort()
var ages = { "Ada": 36 }
ages["Grace"] = 45
var pair = (7 / 2, ages["Grace"])
var hits = []
foreach 1 in nums {
    hits.Add(index)
}
var s = 0
for (var i = 0 | i < 4 | i++) {
    s += i
}
Print($"sum={nums.Sum()} hits={hits} pair={pair.Item1}/{pair[1]} s={s}")
"""

_CYVA_CTRL_4 = """\
// try/catch/finally, throw, ?? null-coalescing, ternary, and bare/braced Print
try {
    string missing = null
    var label = missing ?? "fallback"
    Print{"label=", label, (4 > 2 ? "yes" : "no")}
    throw "boom"
} catch (Exception e) {
    Print $"caught: {e}"
} finally {
    Print "done"
}
"""


_BAF_CTRL_1 = """\
// Recursive factorial, inferred return type, and putsc
func -> factorial(n: int) : int {
    if (n <= 1) { return 1 }
    return n * factorial(n - 1)
}

func -> isPositive(n: int) {
    return n > 0
}

begin {
    putsc("6! = " + factorial(6) + ", pos=" + isPositive(3))
}
"""

_BAF_CTRL_2 = """\
/* elsif/elif, safe zero division/modulo, and for/continue/break */
func -> describe(n: int) : str {
    if (n < 0) {
        return "neg"
    } elsif (n == 0) {
        return "zero"
    } elif (n % 2 == 0) {
        return "even"
    } else {
        return "odd"
    }
}

begin {
    int total = 0
    for (int i = 1; i <= 10; i += 1) {
        if (i % 3 == 0) { continue }
        if (i > 8) { break }
        total += i
    }
    int safeDiv = 10 / 0
    int safeMod = 10 % 0
    putsc(describe(4), ":", total, ":", safeDiv, ":", safeMod)
}
"""

_BAF_CTRL_3 = """\
// Str.* and Math.* builtins, string == content comparison, putl
begin {
    str name = "BackAndForth"
    str sub = Str.Sub(name, 4, 3)
    if (sub == "And") {
        putl(sub, " len=", Str.Length(name), " abs=", Math.Abs(-9), " max=", Math.Max(3, 8), "\\n")
    }
}
"""

_BAF_CTRL_4 = """\
// Short-circuit logic and global variable
int g_base = 10

begin {
    int x = 0
    bool ok = (x != 0 && (10 / x) > 0) || (x == 0 && Math.Min(7, 4) == 4)
    if (ok && !false) {
        putsc(Str.Concat("base=", Str.FromInt(g_base)), " b=", Str.FromBool(ok))
    }
}
"""


_HECATE_CTRL_1 = """\
// Default uninitialized variables start at 42, plus basic arithmetic
var x;
var y = 8;
print x;
print x + y;
"""

_HECATE_CTRL_2 = """\
// Recursive function and conditionals
func fib(n) {
    if (n <= 2) {
        return 1;
    }
    return fib(n - 1) + fib(n - 2);
}

print "fib(7)=" + fib(7);
"""

_HECATE_CTRL_3 = """\
// Classes, self, and dynamic properties
class Dog {
    greet() {
        print "bark!";
    }
    printname() {
        print "My name is " + self.name + "!";
    }
}

Dog().greet();
var d = Dog();
d.name = "Hector";
d.printname();
"""

_HECATE_CTRL_4 = """\
// While loop, break/continue, closures, and logical operators
func make_adder(k) {
    func add(v) {
        return v + k;
    }
    return add;
}

var add10 = make_adder(10);
var i = 0;
var sum = 0;
while (i < 7) {
    i += 1;
    if (i == 3) {
        continue;
    }
    if (i > 5) {
        break;
    }
    sum += i;
}
print add10(sum);
"""


SPECS = {
    'acraga87045': (
        'Acraga',
        'Acraga strongly-typed C-like language (int/double/bool/string/void, arrays, hex/char/sci literals, casts, full precedence, overloading, main/globals, print/println, // and /* */) / CPython WASI',
        'https://github.com/LLipter/Acraga',
        [
            (_ACRAGA_CTRL_1, '2563\n123.0\n107\n20\ntrue\n'),
            (_ACRAGA_CTRL_2, '10\n6.5\n3\n-3\n'),
            (_ACRAGA_CTRL_3, 'abcd:9:18\n'),
            (_ACRAGA_CTRL_4, 'g=0 post=5\n'),
        ],
        [
            'void main() { int i = "aaa"; }\n',
            'int foo() { return 1; }\ndouble foo() { return 2.0; }\nvoid main() {}\n',
            'void main() { print(unknown_var); }\n',
            'void main() { int x = 1 / 0; }\n',
        ],
    ),
    'cyva87045': (
        'Cyva-Interpreter-Version',
        'Cyva C#/Java-like statically-typed language (var/int/float/bool/string/list/tuple/dict, $"" interpolation, if/while/do/for/foreach/switch/try-catch, ref/default/extension fns, classes/structs/enums, Print) / CPython WASI',
        'https://github.com/Mrmaeazadi/Cyva-Interpreter-Version',
        [
            (_CYVA_CTRL_1, 'Rex (Lab): Woof\n'),
            (_CYVA_CTRL_2, 'E/S a=1 b=99 n=16\n'),
            (_CYVA_CTRL_3, 'sum=14 hits=[0, 1] pair=3.5/45 s=6\n'),
            (_CYVA_CTRL_4, 'label= fallback yes\ncaught: boom\ndone\n'),
        ],
        [
            'if (1) { Print("bad") }\n',
            'var x = 10; var x = 20;\n',
            'Print(undeclared)\n',
            'abstract class A {} var a = new A()\n',
        ],
    ),
    'baf87045': (
        'BackAndForth',
        'BackAndForth LLVM-backed systems language (begin, func ->, int/str/bool/void, safe x/0=0 and x%0=0, str + auto-concat, if/elsif/elif/else, for/break/continue, putsc/putl, Str.*/Math.*, // and /* */) / CPython WASI',
        'https://github.com/danyscor13-netizen/BackAndForth',
        [
            (_BAF_CTRL_1, '6! = 720, pos=true\n'),
            (_BAF_CTRL_2, 'even:27:0:0\n'),
            (_BAF_CTRL_3, 'And len=12 abs=9 max=8\n'),
            (_BAF_CTRL_4, 'base=10 b=true\n'),
        ],
        [
            'func -> bad(x: int) : int { if (x > 0) { return 1 } }\nbegin { putsc(bad(1)) }\n',
            'begin { if (1) { putsc("not bool") } }\n',
            'int x = 1\n',
            'begin { int a = 1 } begin { int b = 2 }\n',
        ],
    ),
    'hecate87045': (
        'hecate',
        'Hecate dynamically-typed OOP language (// comments, uninitialized var=42, func closures/recursion, class methods with self and dynamic fields, if/else/while/break/continue, print) / CPython WASI',
        'https://github.com/Rohitp/hecate',
        [
            (_HECATE_CTRL_1, '42\n50\n'),
            (_HECATE_CTRL_2, 'fib(7)=13\n'),
            (_HECATE_CTRL_3, 'bark!\nMy name is Hector!\n'),
            (_HECATE_CTRL_4, '22\n'),
        ],
        [
            'print undeclared;\n',
            'var x = 10 / 0;\n',
            'var s = "unterminated;\n',
            'class A {} A(1);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87045a.py', k], tests, ref)
