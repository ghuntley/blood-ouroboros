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


def emit_funcgo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'package main\nimport "fmt"\nfunc main(){fmt.Println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")}\n'
    else:
        left, right = raw.split(D)
        prog = 'package main\nimport "fmt"\nfunc main(){fmt.Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")}\n'
    return _make_source(raw, prog, 'funcgo88003')


def emit_eytion(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('eytion wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'eytion88003')


def emit_yan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'yan88003')


def emit_merc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('merc wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'merc88003')


def emit_nife(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'using std;\npublic void Main(){Console.WriteLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '");}\n'
    else:
        left, right = raw.split(D)
        prog = 'using std;\npublic void Main(){Console.Write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");}\n'
    return _make_source(raw, prog, 'nife88003')


wrap = {
    'funcgo88003': emit_funcgo,
    'eytion88003': emit_eytion,
    'yan88003': emit_yan,
    'merc88003': emit_merc,
    'nife88003': emit_nife,
}


# --- Positive controls & negative checks ---

_FUNCGO_CTRL_1 = """\
package example
import (
    "fmt"
    "clojure/string"
)

func main() {
    firstName, lastName, age := "John", "Doe", 42
    fmt.Println(str(lastName, ", ", firstName, " - age: ", age))
    fmt.Println(string.isBlank(""), string.capitalize("funcgo language"))
    fmt.Println(string.replace("Who\\t\\nput  all this\\fwhitespace?", /\\s+/, " "))
}
"""

_FUNCGO_CTRL_2 = """\
package main
import "fmt"

func main() {
    me := {FIRST_NAME: "Eamonn", FAVORITE_LANGUAGE: "Funcgo"}
    fmt.Println(str("My name is ", me(FIRST_NAME), " and I like ", me(FAVORITE_LANGUAGE)))
    {
        scaled := func{10 * $1}  map  [1, 2, 3, 4]
        joined := str  apply  ("-"  interpose  scaled)
        fmt.Println(joined)
        fmt.Println(str(...(","  interpose  ([]  into  range(1, 5)))))
    }
}
"""

_FUNCGO_CTRL_3 = """\
package main
import (
    "fmt"
    "math"
)

func pow(x, n, lim float64) float64 {
    if v := math.Pow(x, n); v < lim {
        v
    } else {
        lim
    }
}

func newton(n int, x, z float64) float64 {
    if n == 0 {
        z
    } else {
        newton(n-1, x, z-(z*z-x)/(2*z))
    }
}

func Sqrt(x float64) float64 {
    return newton(15, x, x/2)
}

func main() {
    fmt.Println(pow(3, 2, 10), pow(3, 3, 20))
    fmt.Println(math.Floor(Sqrt(100)))
}
"""

_FUNCGO_CTRL_4 = """\
package main
import "fmt"

type Vertex struct {
    X int
    Y int
}

func isYelling(utterance String) {
    isEvery(
        func(ch Character) { !Character::isLetter(ch) || Character::isUpperCase(ch) },
        utterance
    )
}

func main() {
    fmt.Println(Vertex{1, 2})
    fmt.Println(isYelling("HELLO!"), isYelling("Hello"))
}
"""

_EYTION_CTRL_1 = """\
var <string> s = "eytion";
var <int> n1 = 2;
var <deci> n2 = 1.5;
out s;
s = "updated";
const <deci> total = n1 + n2;
out total;
out s;
"""

_EYTION_CTRL_2 = """\
var <int> i = 0;
var <int> acc = 0;
while i < 6:{
    if i % 2 == 0:{
        acc = acc + i;
    }else:{
        acc = acc + 10;
    }
    i = i + 1;
}
out acc;
"""

_EYTION_CTRL_3 = """\
array<[5]string> sl = ["hel", "lo", "wo", "rl", "d"];
sl[4] = "d!";
var <int> i = 0;
var <string> joined = "";
while i < 5:{
    joined = joined + sl[i];
    i = i + 1;
}
out joined;
"""

_EYTION_CTRL_4 = """\
var <int> a = (3 + 4) * 5;
var <bool> ok = !(a < 30) && (a % 5 == 0);
if ok:{
    out "ok";
}else:{
    out "bad";
}
delete a;
out ok;
"""

_YAN_CTRL_1 = """\
// Strongly-typed variables and casting
var a:int = 3;
var b = 4.5;
var s = "Yan";
var c:char = 'Z';
print(s);
print(a + (int)b);
print(c);
"""

_YAN_CTRL_2 = """\
// Recursive function with explicit signature
func fib(n: int) -> int {
    if(n == 1 || n == 2) {
        return 1;
    }
    return fib(n - 1) + fib(n - 2);
}
print(fib(10));
"""

_YAN_CTRL_3 = """\
// While loop with compound assignment, continue, and break
var a = 10;
var sum = 0;
while(a > 0) {
    a -= 1;
    if(a == 4) {
        continue;
    }
    if(a == 1) {
        break;
    }
    sum += a;
}
print(sum);
"""

_YAN_CTRL_4 = """\
// Integer truthiness in if and boolean comparisons
var x = 7;
if(x - 7) {
    print("nonzero");
} else {
    print("zero");
}
if(x >= 7 && x != 0) {
    print("positive");
}
"""

_MERC_CTRL_1 = """\
let greeting = "Hello, " + "world!";
print(greeting);
let sum = 1 + 2 * 3;
let ok = true && !false;
print(sum);
print(ok);
"""

_MERC_CTRL_2 = """\
func fact(n) {
    if n <= 1 {
        return 1;
    } else {
        return n * fact(n - 1);
    }
}
print(fact(6));
"""

_MERC_CTRL_3 = """\
let x = 5;
let acc = 0;
while x > 0 {
    acc = acc + x * x;
    x = x - 1;
}
if acc > 50 {
    print("big");
} else {
    print("small");
}
print(acc);
"""

_MERC_CTRL_4 = """\
func makeAdder(base) {
    func inner(delta) {
        return base + delta;
    }
    return inner;
}
let add10 = makeAdder(10);
print(add10(32));
"""

_NIFE_CTRL_1 = """\
using std;

public void Main() {
    Console.WriteLine("Hello from Nife");
    f64 pi = 3.9;
    i32 n = pi as i32;
    Console.WriteLine(n);
}
"""

_NIFE_CTRL_2 = """\
using std;

struct Vec2 {
    i32 x;
    i32 y;

    public i32 Dot(i32 ox, i32 oy) {
        return x * ox + y * oy;
    }
}

public void Main() {
    Vec2 v = Vec2 { x: 3, y: 4 };
    Console.WriteLine(v.Dot(5, 6));
}
"""

_NIFE_CTRL_3 = """\
using std;

enum Option<T> {
    None,
    Some(T),
}

i32 UnwrapOr(Option<i32> opt, i32 fallback) {
    return match opt {
        None => fallback,
        Some(val) => val,
    };
}

public void Main() {
    Option<i32> a = Option<i32>.Some(42);
    Option<i32> b = Option<i32>.None;
    Console.WriteLine(UnwrapOr(a, 0) + UnwrapOr(b, 7));
}
"""

_NIFE_CTRL_4 = """\
using std;

public void Main() {
    buffer buf = Buffer.FromStr("nife");
    Console.WriteLine(Buffer.Length(in buf));
    Buffer.Set(ref buf, 0, 78);
    Console.WriteLine(Buffer.Get(in buf, 0));
}
"""


SPECS = {
    'funcgo88003': (
        'funcgo',
        'Funcgo functional Go-to-Clojure language (:= immutable locals, double-space infix calls, func{} lambdas, keyword dicts, structs, regexes, str/fmt.Println) / CPython WASI',
        'https://github.com/eobrain/funcgo',
        [
            (_FUNCGO_CTRL_1, 'Doe, John - age: 42\ntrue Funcgo language\nWho put all this whitespace?\n'),
            (_FUNCGO_CTRL_2, 'My name is Eamonn and I like Funcgo\n10-20-30-40\n1,2,3,4\n'),
            (_FUNCGO_CTRL_3, '9.0 20\n10.0\n'),
            (_FUNCGO_CTRL_4, '{1 2}\ntrue false\n'),
        ],
        [
            'package main\nimport "fmt"\nfunc main() {\n    x := 1\n    x = 2\n    fmt.Println(x)\n}\n',
            'package main\nimport "fmt"\nfunc main() {\n    fmt.Println("a" + "b")\n}\n',
            'package main\nimport "fmt"\nfunc main() {\n    fmt.Println(1)\n    y := 2\n    fmt.Println(y)\n}\n',
        ],
    ),
    'eytion88003': (
        'EytionProgrammingLanguage',
        'Eytion lightweight imperative language (var/const <type>, int/deci/string/bool, fixed array<[N]type>, delete, if/while cond:{...}, out stmt;) / CPython WASI',
        'https://github.com/PowerAngelXD/EytionProgrammingLanguage',
        [
            (_EYTION_CTRL_1, 'eytion\n3.5\nupdated\n'),
            (_EYTION_CTRL_2, '36\n'),
            (_EYTION_CTRL_3, 'helloworld!\n'),
            (_EYTION_CTRL_4, 'ok\ntrue\n'),
        ],
        [
            'const <int> x = 1;\nx = 2;\nout x;\n',
            'if 1 < 2 {\n    out "missing colon";\n}\n',
            'var <int> a = 5;\ndelete a;\nout a;\n',
        ],
    ),
    'yan88003': (
        'Yan',
        'Yan strongly-typed teaching language (// comments, var x[:type]=expr, int/float/string/char/bool, C casts, if/else, while break/continue, func->ret, print) / CPython WASI',
        'https://github.com/Zeqiang-Lai/Yan',
        [
            (_YAN_CTRL_1, 'Yan\n7\nZ\n'),
            (_YAN_CTRL_2, '55\n'),
            (_YAN_CTRL_3, '40\n'),
            (_YAN_CTRL_4, 'zero\npositive\n'),
        ],
        [
            'var x:int = "wrong";\nprint(x);\n',
            'if 1 > 0 {\n    print("missing parens");\n}\n',
            'print("missing semicolon")\n',
        ],
    ),
    'merc88003': (
        'merc',
        'Merc dynamically-typed interpreted language (let, reassignment, func with return & recursion, if/else, while, arithmetic, string + concat, &&/||, print) / CPython WASI',
        'https://github.com/rrronit/merc',
        [
            (_MERC_CTRL_1, 'Hello, world!\n7\ntrue\n'),
            (_MERC_CTRL_2, '720\n'),
            (_MERC_CTRL_3, 'big\n55\n'),
            (_MERC_CTRL_4, '42\n'),
        ],
        [
            'x = 10;\nprint(x);\n',
            'print("no semicolon")\n',
            'let x = 1;\nif x > 0\n    print(x);\n',
        ],
    ),
    'nife88003': (
        'nife',
        'Nife statically-typed systems language (using std;, public void Main(), as casts, buffer move/in/ref ownership, structs with methods, generic payload enums & exhaustive match, Console.WriteLine) / CPython WASI',
        'https://github.com/DauphinDM/nife',
        [
            (_NIFE_CTRL_1, 'Hello from Nife\n3\n'),
            (_NIFE_CTRL_2, '39\n'),
            (_NIFE_CTRL_3, '49\n'),
            (_NIFE_CTRL_4, '4\n78\n'),
        ],
        [
            'using std;\nvoid Helper() {\n    Console.WriteLine("no Main");\n}\n',
            'using std;\npublic void Main() {\n    buffer a = Buffer.FromStr("x");\n    buffer b = a;\n    Console.WriteLine(Buffer.Length(in a));\n}\n',
            'using std;\nenum Flag { On, Off, }\npublic void Main() {\n    Flag f = Flag.On;\n    i32 x = match f { On => 1 };\n    Console.WriteLine(x);\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88003a.py', k], tests, ref)
