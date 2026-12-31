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


def _escape_funtom(s):
    out = []
    n = len(s)
    for i, c in enumerate(s):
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
        elif c == '#' and i + 1 < n and s[i + 1] == '{':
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


def _emit_grsbpl_chunk(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o <= 126 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '" out')
                buf.clear()
            parts.append(f'{o} out')
    if buf:
        parts.append('"' + ''.join(buf) + '" out')
    return ' '.join(parts)


def emit_funtom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('funtom wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_funtom(left) + D + _escape_funtom(right) + '")\n'
    return _make_source(raw, prog, 'funtom85052')


def emit_grsbpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    segs = []
    if left:
        segs.append(_emit_grsbpl_chunk(left))
    segs.append('"' + D + '" out')
    if right:
        segs.append(_emit_grsbpl_chunk(right))
    prog = ' '.join(segs) + '\n'
    return _make_source(raw, prog, 'grsbpl85052')


def emit_yellow(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('yellow wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import "std:system";\n'
        'System.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'yellow85052')


def emit_zmm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('z-- wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main:\n'
        '    out ("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'end\n'
    )
    return _make_source(raw, prog, 'zmm85052')


def emit_cblang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cbLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'class Main()\n'
        '{\n'
        '    function Main()\n'
        '    {\n'
        '        print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cblang85052')


wrap = {
    'funtom85052': emit_funtom,
    'grsbpl85052': emit_grsbpl,
    'yellow85052': emit_yellow,
    'zmm85052': emit_zmm,
    'cblang85052': emit_cblang,
}


# --- Positive controls & negative checks ---

_FUNTOM_CTRL_1 = """\
/* Nested /* block */ comment */
def fact(n) = if (n < 2) 1 else n * fact(n - 1)
val r5 = fact(5)
val r6 = fact(6)
println("fact5=#{r5},fact6=#{r6}")
"""

_FUNTOM_CTRL_2 = """\
// Mutable variables, while-cleanup, and numeric suffixes
mutable i = 0
mutable acc = 1L
while (i < 4) {
    i = i + 1
    acc = acc * i
} cleanup {
    println("cleanup:#{i}:#{acc}")
}
"""

_FUNTOM_CTRL_3 = """\
// Lists, lambdas, map, foldLeft, and curried functions
val xs = [1 2 3 4]
val ys = map(xs){x => x * 10}
val total = foldLeft(ys)(0){a, b => a + b}
def add(x) = (y) => x + y
assertResult(100)(total)
println("head=#{head(ys)},size=#{size(ys)},add=#{add(15)(27)}")
"""

_FUNTOM_CTRL_4 = """\
// String/numeric builtins and maps
val m = %["A": 10 "B": 25]
val sub = substring("FUJITSU", 0, 3)
val ok = matches("199", "[0-9]+")
println("#{sub}:#{at("BAR", 2)}:#{ok}:#{m.B}:#{ceil(4.4)}")
"""

_GRSBPL_CTRL_1 = """\
# Loop printing 1..5 using variables, labels, and goto #
1 &i
:loop
@i 6 - not goto done
@i nout ' ' out
@i 1 + &i
1 goto loop
:done '\n' out 0
"""

_GRSBPL_CTRL_2 = """\
# Recursive factorial function and exit cleanup #
6 fact nout '\n' out 0
1 goto end

function fact 1
dup not goto base
&del dup 1 - fact * return
:base
pop 1 return

:end pop
"""

_GRSBPL_CTRL_3 = """\
# Hex, binary, octal literals, bitwise ops, and string out #
0x0A_0F 0x00_FF and &lo
0b1010_0101 o17 xor &bits
"lo=" out @lo nout ",bits=" out @bits nout '\n' out
"""

_GRSBPL_CTRL_4 = """\
# Stack manipulation (dup, swap, pop, not, bnot) #
10 20 swap - nout ',' out
0 not nout ',' out
5 dup + nout '\n' out
"""

_YELLOW_CTRL_1 = """\
import "std:system";
// Closures and recursion
fun fibonacci(n) {
    if (n <= 1) return n;
    return fibonacci(n - 1) + fibonacci(n - 2);
}
fun makeCounter() {
    var count = 0;
    fun counter() {
        count = count + 1;
        return count;
    }
    return counter;
}
var c = makeCounter();
System.println(fibonacci(7) + ":" + c() + ":" + c());
"""

_YELLOW_CTRL_2 = """\
import "std:system";
// Classes, inheritance, and super
class Animal {
    init(mammal) {
        this.mammal = mammal;
    }
    info() {
        System.println("mammal=" + this.mammal);
    }
}
class Cat < Animal {
    init(name) {
        super.init(true);
        this.name = name;
    }
    info() {
        System.println("name=" + this.name);
        super.info();
    }
}
var cat = Cat("Pepper");
System.println(cat);
cat.info();
"""

_YELLOW_CTRL_3 = """\
import "std:system";
import "std:list";
import "std:map";
var l = List();
l.append(10);
l.append("Hello");
l.set(1, "World");
var m = Map();
m.set("k", 42);
System.println(l.get(0) + ":" + l.get(1) + ":" + m.get("k") + ":" + m.get("missing"));
"""

_YELLOW_CTRL_4 = """\
import "std:system";
// Lexical block scoping and for-loop
var a = "outer";
{
    var a = "inner";
    System.println(a);
}
var sum = 0;
for (var i = 1; i <= 5; i = i + 1) {
    sum = sum + i;
}
System.println(a + ":" + sum);
"""

_ZMM_CTRL_1 = """\
# Functions, if/elif/else, and loops in z--
num mul(num a, num b):
    num res
    res = a * b
    ret (res)
end

main:
    num x
    num y
    x = 3
    y = 7
    if (x > y):
        out ("gt")
    end
    elif (x == y):
        out ("eq")
    end
    else:
        out (mul(x, y))
    end
end
"""

_ZMM_CTRL_2 = """\
# wh and for loops
main:
    num s
    s = 0
    num i
    for (i = 1, i < 6, i = i + 1):
        s = s + i
    end
    num k
    k = 0
    wh (k < 3):
        k = k + 1
    end
    out (s)
    out (k)
    out (s == 15)
end
"""

_ZMM_CTRL_3 = """\
# String concatenation and void function
void greet(str who):
    out ("hi " + who)
end

main:
    str name
    name = "zmm"
    greet(name)
    out (4 * 5)
end
"""

_ZMM_CTRL_4 = """\
# Recursive function in z--
num fact(num n):
    if (n <= 1):
        ret (1)
    end
    ret (n * fact(n - 1))
end

main:
    out (fact(5))
end
"""

_CBLANG_CTRL_1 = """\
// Multiple classes, Start constructor, method call, and native sys.exit
from native reference sys;

class Main()
{
    function Main()
    {
        Quit(false);
        instance = OtherClass();
        print(instance.Add(1, 2));
        Quit(true);
        print(instance.Add(2, 3));
    }
    function Quit(shouldQuit : bool)
    {
        if (shouldQuit == true)
        {
            print("Quitting");
            sys.exit();
        }
        else
        {
            print("Did not quit");
        }
    }
}

class OtherClass
{
    function Start()
    {
        print("Started");
    }
    function Add(a, b) is int
    {
        return a + b;
    }
}
"""

_CBLANG_CTRL_2 = """\
// Static methods and conditionals
class Main
{
    function Main()
    {
        Other.Test();
        print(Other.Square(9));
    }
}

class Other
{
    static function Test()
    {
        print("static-ok");
    }
    static function Square(n : int) is int
    {
        return n * n;
    }
}
"""

_CBLANG_CTRL_3 = """\
// Loops and recursion inside class method
class Main()
{
    function Main()
    {
        i = 1;
        sum = 0;
        while (i <= 5)
        {
            sum = sum + i;
            i = i + 1;
        }
        print(sum);
        print(Fact(6));
    }
    function Fact(n : int) is int
    {
        if (n <= 1)
        {
            return 1;
        }
        return n * Fact(n - 1);
    }
}
"""

_CBLANG_CTRL_4 = """\
// String concatenation and boolean logic
class Main()
{
    function Main()
    {
        flag = true;
        if (flag && !false)
        {
            print("ok:" + (100 - 42));
        }
    }
}
"""


SPECS = {
    'funtom85052': (
        'funtom',
        'Funtom functional/imperative language with Phantom Calls, HM-style lambdas, def, while-cleanup, lists/maps/sets / CPython WASI',
        'https://github.com/kmizu/funtom',
        [
            (_FUNTOM_CTRL_1, 'fact5=120,fact6=720\n'),
            (_FUNTOM_CTRL_2, 'cleanup:4:24\n'),
            (_FUNTOM_CTRL_3, 'head=10,size=4,add=42\n'),
            (_FUNTOM_CTRL_4, 'FUJ:R:true:25:5\n'),
        ],
        [
            'def myMap(xs) = ?implementLater(xs)\nmyMap([1 2 3])\n',
            'val x = 1\nx = 2\n',
            'println(missing_ident)\n',
        ],
    ),
    'grsbpl85052': (
        'GRSBPL',
        'GRSBPL stack-and-variable imperative esolang (&var/@var, out/nout, :label/goto, function/return, #...# comments) / CPython WASI',
        'https://github.com/Noratrieb/GRSBPL',
        [
            (_GRSBPL_CTRL_1, '1 2 3 4 5 \n'),
            (_GRSBPL_CTRL_2, '720\n'),
            (_GRSBPL_CTRL_3, 'lo=15,bits=170\n'),
            (_GRSBPL_CTRL_4, '10,1,10\n'),
        ],
        [
            '"unpaired_string"\n',
            '@missing_var nout\n',
            '1 goto nowhere\n',
        ],
    ),
    'yellow85052': (
        'yellow',
        'Yellow dynamically-typed Lox-style language with stdlib modules (import std:system/list/map, closures, class < super) / CPython WASI',
        'https://github.com/atishekk/yellow',
        [
            (_YELLOW_CTRL_1, '13:1:2\n'),
            (_YELLOW_CTRL_2, '<instance <class Cat>>\nname=Pepper\nmammal=true\n'),
            (_YELLOW_CTRL_3, '10:World:42:nil\n'),
            (_YELLOW_CTRL_4, 'inner\nouter:15\n'),
        ],
        [
            'System.println("missing import");\n',
            'import "std:system";\nSystem.println(unknown_var);\n',
            'import "std:system";\nfun f(a) { return a; }\nSystem.println(f());\n',
        ],
    ),
    'zmm85052': (
        'z--',
        'z-- indentation-insensitive Python-like imperative language (main:..end, num/str, out/ret, wh/for, if/elif/else/end) / CPython WASI',
        'https://github.com/AB7zz/z--',
        [
            (_ZMM_CTRL_1, '21\n'),
            (_ZMM_CTRL_2, '15\n3\ntrue\n'),
            (_ZMM_CTRL_3, 'hi zmm\n20\n'),
            (_ZMM_CTRL_4, '120\n'),
        ],
        [
            'out (1)\n',
            'main:\n    out (unknown_var)\nend\n',
            'main:\n    if (true):\n        out ("unclosed")\nend\n',
        ],
    ),
    'cblang85052': (
        'cbLang',
        'cbLang class-based imperative/OOP language (class/function/static/Start, is return type, native sys, print) / CPython WASI',
        'https://github.com/Ceebox/cbLang',
        [
            (_CBLANG_CTRL_1, 'Did not quit\nStarted\n3\nQuitting\n'),
            (_CBLANG_CTRL_2, 'static-ok\n81\n'),
            (_CBLANG_CTRL_3, '15\n720\n'),
            (_CBLANG_CTRL_4, 'ok:58\n'),
        ],
        [
            'class NotMain { function Foo() { print(1); } }\n',
            'class Main { function Main() { sys.exit(); } }\n',
            'class Main { function Main() { print(undef); } }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85052a.py', k], tests, ref)
