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


# --- Wrappers ---

def emit_filli(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Filli print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'filli84062')


def emit_squicelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SquiceLang print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'squicelang84062')


def emit_bridge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'bridge84062')


def emit_vect(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vect print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'vect84062')


def emit_statpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('StatPy println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'statpy84062')


def emit_scriptlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ScriptLang print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'scriptlang84062')


wrap = {
    'filli84062': emit_filli,
    'squicelang84062': emit_squicelang,
    'bridge84062': emit_bridge,
    'vect84062': emit_vect,
    'statpy84062': emit_statpy,
    'scriptlang84062': emit_scriptlang,
}


# --- Positive & Negative Controls ---

_FILLI_CTRL_1 = """\
func fwrap():
    let z = 6
    let f = lambda[z](): z -= 1; print(z) end
    f()
    f()
    return f
end

let f = fwrap()
f()
"""

_FILLI_CTRL_2 = """\
func gen():
    yield 3
    yield 1
    yield 4
    return 5
end

let rv = gen()
print(rv[0])
rv = rv[1]()
print(rv[0])
rv = rv[1]()
print(rv[0])
rv = rv[1]()
print(rv)
"""

_FILLI_CTRL_3 = """\
let a = [3, 1, 4]
a[2] += 3
let s = "Hello!"
s[0] = "h"
let d = {}
d["a"] = 59
print(a[2], s, d["a"], typeof(d), len(keys(d)))
"""

_FILLI_CTRL_4 = """\
let tot = 0
for i in 6:
    if i == 2:
        continue
    elif i == 5:
        break
    else:
        tot += i
    end
end
print(tot)
"""

_SQUICE_CTRL_1 = """\
let a, b = 3, 5;
let i = 0;
let sum = 0;
while (i < b) {
    i = i + 1;
    if (i == 4) break;
    sum = sum + i;
}
print(f"a=${a},sum=${sum}");
"""

_SQUICE_CTRL_2 = """\
fn fib(x) {
    if (x <= 1) return x;
    return fib(x - 1) + fib(x - 2);
}
let d = { name: "seq" };
d.fib = fib;
print(d.name, ":", d.fib(7));
"""

_SQUICE_CTRL_3 = """\
class Base {
    fn Base(v) {
        this.v = v;
    }
    fn get() {
        return this.v;
    }
}
class Sub : Base {
    fn Sub(v) {
        this.v = v * 2;
    }
}
let o = Sub(21);
print(o.get());
"""

_SQUICE_CTRL_4 = """\
let xs = [10, 20];
push(xs, 30);
try {
    throw "boom";
} catch {
    print(exception, ":", len(xs));
}
"""

_BRIDGE_CTRL_1 = """\
module example (
    main
);
import qualified prelude as P;
let main =
    "HELLO" "WORLD" concat println
;
main
"""

_BRIDGE_CTRL_2 = """\
"A" "B" [ "C" ] dip concat concat print
"""

_BRIDGE_CTRL_3 = """\
"3" "1" [ "2" ] cons take i concat concat print
"""

_BRIDGE_CTRL_4 = """\
"x" [ "y" ] cake swap zap i concat print
"""

_VECT_CTRL_1 = """\
var a = [1.0, 2.0, 3.0]
var b = [4.0, 5.0, 6.0]
print(dot(a, b))
print(cross(a, b))
"""

_VECT_CTRL_2 = """\
var A = [[1.0, 2.0], [3.0, 4.0]]
var B = [[5.0, 6.0], [7.0, 8.0]]
print(A @ B)
print(det(A))
"""

_VECT_CTRL_3 = """\
sym f(x) = x**2 + 3*x + 1
sym g(x) = x**2
var df = d/dx(f(x))
print(df)
print(eval(df, x=2.0))
print(integral(g(x), "x", 0.0, 3.0))
"""

_VECT_CTRL_4 = """\
fn fact(n: int) -> int {
    if n <= 1 { return 1 }
    return n * fact(n - 1)
}
var s = 0
for v in [1, 2, 3] {
    s = s + v
}
print(f"f5={fact(5)},s={s}")
"""

_STATPY_CTRL_1 = """\
fn square(x: int) -> int:
    return x * x

var num = 5
var result = 0
for int i = 0; i <= num; i++:
    if i > 0:
        result = result + square(i)

println("The sum of squares is %d", result)
if result % 2 == 0:
    println("even")
else:
    println("odd")
"""

_STATPY_CTRL_2 = """\
float acc = 1.5
int k = 0
while k < 3 and !(acc > 10.0):
    acc += 2.0
    k++
println("acc=%f,k=%d", acc, k)
"""

_STATPY_CTRL_3 = """\
fn fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

fn is_even(n: int) -> boolean:
    return n % 2 == 0

string tag = "fib7="
int v = fib(7)
println("%s%d:%s", tag, v, is_even(v))
"""

_STATPY_CTRL_4 = """\
VAR x = 10
int y
y += x * 2
println("%d", y)
"""

_SCRIPTLANG_CTRL_1 = """\
defun fib(n) {
    if n <= 1 {
        return 1;
    }
    return fib(n - 1) + fib(n - 2);
}

print fib(9);
"""

_SCRIPTLANG_CTRL_2 = """\
let i = 0;
let total = 0;
while i < 8 {
    i = i + 1;
    if i == 3 {
        continue;
    }
    if i == 7 {
        break;
    }
    total = total + i;
}
print total;
"""

_SCRIPTLANG_CTRL_3 = """\
let x = 2 ** 5;
let ok = (x == 32) and not false;
if ok or nil {
    print "pow=" + "32";
}
"""

_SCRIPTLANG_CTRL_4 = """\
let g = 100;
defun add_g(v) {
    let local = v + 1;
    return g + local;
}
{
    let g = 5;
    print g;
}
print add_g(9);
"""


SPECS = {
    'filli84062': (
        'filli',
        'Filli micro scripting language (func/let/lambda[caps]/yield generators/if-elif-else/for-in/while/mutable strings-arrays-dicts/print) / CPython WASI',
        'https://github.com/wareya/filli',
        [
            (_FILLI_CTRL_1, '5\n4\n3\n'),
            (_FILLI_CTRL_2, '3\n1\n4\n5\n'),
            (_FILLI_CTRL_3, '7 hello! 59 dict 1\n'),
            (_FILLI_CTRL_4, '8\n'),
        ],
        [
            'let x = 1 + "a"\n',
            'print(missing_var)\n',
            'let s = "hi"\ns[0] = "ab"\n',
        ],
    ),
    'squicelang84062': (
        'SquiceLang',
        'SquiceLang dynamically-typed scripting language (let multi-assign/fn/class inheritance/f-strings/try-catch-throw/lists-dicts/print) / CPython WASI',
        'https://github.com/Timu5/SquiceLang',
        [
            (_SQUICE_CTRL_1, 'a=3,sum=6\n'),
            (_SQUICE_CTRL_2, 'seq:13\n'),
            (_SQUICE_CTRL_3, '42\n'),
            (_SQUICE_CTRL_4, 'boom:3\n'),
        ],
        [
            'print(unknown_ident);\n',
            'let x = 1 + "nope";\n',
            'throw "uncaught";\n',
        ],
    ),
    'bridge84062': (
        'bridge',
        'Bridge Joy-inspired concatenative stack language (module/import/let/quotations/dip-sip-cake-cons-take combinators/concat/print) / CPython WASI',
        'https://github.com/owainlewis/bridge',
        [
            (_BRIDGE_CTRL_1, 'HELLOWORLD\n'),
            (_BRIDGE_CTRL_2, 'ACB'),
            (_BRIDGE_CTRL_3, '123'),
            (_BRIDGE_CTRL_4, 'yx'),
        ],
        [
            'unknown_word',
            '10 i',
            'print',
        ],
    ),
    'vect84062': (
        'Vect',
        'Vect scientific computing language (native vectors-matrices/@/dot/cross/det/sym/d/dx/integral/eval/fn/for-in/f-strings/print) / CPython WASI',
        'https://github.com/Eddiegah/Vect',
        [
            (_VECT_CTRL_1, '32.0\n[-3.0, 6.0, -3.0]\n'),
            (_VECT_CTRL_2, '[[19.0, 22.0], [43.0, 50.0]]\n-2.0\n'),
            (_VECT_CTRL_3, '2*x + 3\n7.0\n9.0\n'),
            (_VECT_CTRL_4, 'f5=120,s=6\n'),
        ],
        [
            'print(missing_sym)\n',
            'var A = [[1.0, 2.0], [2.0, 4.0]]\nprint(inv(A))\n',
            'print(1 + "bad")\n',
        ],
    ),
    'statpy84062': (
        'StatPy',
        'StatPy statically-typed indentation language (int-float-boolean-string/var-VAR/fn->type/for-while-if-else/++ --/println) / CPython WASI',
        'https://github.com/RicardoRibeiroRodrigues/StatPy',
        [
            (_STATPY_CTRL_1, 'The sum of squares is 55\nodd\n'),
            (_STATPY_CTRL_2, 'acc=7.5,k=3\n'),
            (_STATPY_CTRL_3, 'fib7=13:false\n'),
            (_STATPY_CTRL_4, '20\n'),
        ],
        [
            'int x = "bad"\n',
            'println(unknown_var)\n',
            'fn f(x: int) -> int:\n    return "nope"\nprintln(f(1))\n',
        ],
    ),
    'scriptlang84062': (
        'ScriptLang',
        'ScriptLang imperative scripting language (let/defun/if-else/while-break-continue/return/**/and-or-not/print) / CPython WASI',
        'https://github.com/Rax-x/ScriptLang',
        [
            (_SCRIPTLANG_CTRL_1, '55\n'),
            (_SCRIPTLANG_CTRL_2, '18\n'),
            (_SCRIPTLANG_CTRL_3, 'pow=32\n'),
            (_SCRIPTLANG_CTRL_4, '5\n110\n'),
        ],
        [
            'print missing_var;\n',
            'print 1 + "bad";\n',
            'defun outer() { let x = 1; defun inner() { return x; } return inner(); }\nprint outer();\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84062a.py', k], tests, ref)
