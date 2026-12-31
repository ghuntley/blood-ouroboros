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


def emit_horizon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HorizonLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'horizon84036')


def emit_aluminum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Aluminum wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'aluminum84036')


def emit_unholyc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'fn main() {\n    fputs(0, "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'unholyc84036')


def emit_yellowstone(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yellowstone wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'yellowstone84036')


def emit_mudgel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mudgel wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'mudgel84036')


wrap = {
    'horizon84036': emit_horizon,
    'aluminum84036': emit_aluminum,
    'unholyc84036': emit_unholyc,
    'yellowstone84036': emit_yellowstone,
    'mudgel84036': emit_mudgel,
}


# --- Positive controls & negative checks ---

_HORIZON_CTRL_1 = """\
// Functions, recursion, and string conversion
fx multiply(int a, int b) {
    int mul = a * b;
    return mul;
}

fx fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

int res = multiply(6, 7);
print("mul=" + STR(res) + " fact=" + STR(fact(5)));
"""

_HORIZON_CTRL_2 = """\
// Loops, elseif, and logical operators
int total = 0;
int i = 1;
while (i <= 10) {
    if (i % 3 == 0 and i > 3) {
        total = total + i * 2;
    } elseif (i == 2 or i == 5) {
        total = total + 10;
    } else {
        total = total + 1;
    }
    i = i + 1;
}
print(STR(total));
"""

_HORIZON_CTRL_3 = """\
// Lists, try/catch, and INT parsing
list xs = [10, 20, 30];
xs.append(INT("40"));
int sum = 0;
for (int idx = 0; idx < xs.size(); idx = idx + 1) {
    sum = sum + xs[idx];
}
try {
    int bad = 10 / 0;
    print(STR(bad));
} catch (err) {
    print("sum=" + STR(sum) + " caught");
}
"""

_HORIZON_CTRL_4 = """\
// HorizonTest suite with forward-declared helper
test "Addition works" {
    assertEqual(add(2, 3), 5);
    assertTrue(5 > 2 and not false);
    assertFalse(5 < 2);
}

fx add(int left, int right) {
    return left + right;
}
"""

_ALUMINUM_CTRL_1 = """\
# Function declaration and while loop (README sample pattern)
def print_hello() do
    print("hello")
end

i = 0
while(i < 3) do
    print_hello()
    i = i + 1
end
print("done")
"""

_ALUMINUM_CTRL_2 = """\
# Method chaining with .append()
word = "a".append("p").append("p").append("end")
print(word)
"""

_ALUMINUM_CTRL_3 = """\
# Recursive function, conditionals, and arithmetic
def fib(n) do
    if (n <= 1) do
        return n
    else
        return fib(n - 1) + fib(n - 2)
    end
end

k = 0
sum = 0
while (k < 7) do
    sum = sum + fib(k)
    k = k + 1
end
print(sum)
"""

_ALUMINUM_CTRL_4 = """\
# Conditionals, elsif, and boolean logic
def classify(x) do
    if (x < 0) do
        return "neg"
    elsif (x == 0) do
        return "zero"
    else
        return "pos"
    end
end

print(classify(-5).append(":").append(classify(0)).append(":").append(classify(9)))
"""

_UNHOLYC_CTRL_1 = """\
/* Globals, constants, function calls, and signed arithmetic */
let _acc;
const BASE = 10;

fn poly(x) {
    return add(add(mul(x, x), x), BASE);
}

fn main() {
    let v;
    _acc = poly(5);
    v = div(_acc, 2);
    fputd(0, _acc);
    fputc(0, ',');
    fputd(0, v);
    fputc(0, '\\n');
    return 0;
}
"""

_UNHOLYC_CTRL_2 = """\
/* For loop, while loop, if-elif-else, and switch jump table */
fn main() {
    let i, c;
    for c = 'A' to 'D' {
        fputc(0, c);
    }
    fputc(0, ':');
    for i = 0 to 3 {
        switch i [
            { fputs(0, "Z"); },
            { fputs(0, "O"); } ->
            { fputs(0, "T"); },
            { fputs(0, "X"); }
        ]
    }
    fputc(0, '\\n');
}
"""

_UNHOLYC_CTRL_3 = """\
/* Float arithmetic, hex output, and character classification */
const FACTOR = 2.5;

fn main() {
    let a, b, s;
    a = itf(4);
    b = mulf(a, FACTOR);
    s = fti(b);
    fputd(0, s);
    fputc(0, ' ');
    fputxe(0, 255, 4);
    fputc(0, ' ');
    fputd(0, isupper('K'));
    fputd(0, isdigit('7'));
    fputc(0, '\\n');
}
"""

_UNHOLYC_CTRL_4 = """\
/* Simulated RAM read/write and do-while with break/continue */
fn main() {
    let ptr, i;
    ptr = 0x10000100;
    w8(ptr, 'H');
    w8(add(ptr, 1), 'i');
    w8(add(ptr, 2), 0);
    fputs(0, ptr);
    i = 0;
    do {
        i = add(i, 1);
        if eq(i, 2) { continue; }
        if gt(i, 4) { break; }
        fputd(0, i);
    } while lt(i, 10);
    fputc(0, '\\n');
}
"""

_YELLOWSTONE_CTRL_1 = """\
// Variable shadowing, lexical blocks, and assert_eq
var foo = "first";
{
    var foo = "second";
    assert_eq(foo, "second");
}
assert_eq(foo, "first");
print foo;
"""

_YELLOWSTONE_CTRL_2 = """\
// While loop, arithmetic, and if/else if/else
var n = 1;
var sum = 0;
while (n <= 5) {
    sum = sum + n;
    n = n + 1;
}
if (sum == 14) {
    print("bad");
} else if (sum == 15 and true) {
    print sum;
} else {
    print("other");
}
"""

_YELLOWSTONE_CTRL_3 = """\
// String concatenation, float division, and booleans
var msg = "Hello " + "Yellowstone";
var ratio = 6 / 4;
var check = (10 > 3) or false;
print msg;
print ratio;
print check;
"""

_YELLOWSTONE_CTRL_4 = """\
// Unary negation, nil, and boolean inequality
var a = -5 + 8;
var b = nil;
var ok = !(a != 3) and (b == nil);
assert_eq(ok, true);
print a;
"""

_MUDGEL_CTRL_1 = """\
let i = 1;
let sum = 0;
while (i < 16) {
    if (0 = i % 15) {
        print("FizzBuzz")
    } else {
        if (0 = i % 5) {
            print("Buzz")
        } else {
            if (0 = i % 3) {
                print("Fizz")
            } else {
                print(i)
            }
        }
    };
    let sum = sum + i;
    let i = i + 1
};
print(sum)
"""

_MUDGEL_CTRL_2 = """\
(do
  (let i 1)
  (while (< i 7)
         (do
           (if (= 0 (% i 3))
               (print "Fizz")
               (if (= 0 (% i 2))
                   (print "Even")
                   (print i)))
           (let i (inc i)))))
"""

_MUDGEL_CTRL_3 = """\
firstly, let i be 1 followed by while something known as i is less than 6,
firstly, if 0 is equal to the remainder after dividing something known as i and 2
then print "E" otherwise print something known as i
followed by let i be one more than something known as i
"""

_MUDGEL_CTRL_4 = """\
let x = 3 * 4 + 2;
let y = x / 2 - 1;
if (y > 5) {
    print("gt5");
    print(y)
} else {
    print("le5")
}
"""


SPECS = {
    'horizon84036': (
        'HorizonLang',
        'HorizonLang statically-typed language (fx/int/float/string/bool/list, if/elseif/else/while/for/try-catch, test/assertEqual) / CPython WASI',
        'https://github.com/atpritam/HorizonLang',
        [
            (_HORIZON_CTRL_1, 'mul=42 fact=120\n'),
            (_HORIZON_CTRL_2, '56\n'),
            (_HORIZON_CTRL_3, 'sum=100 caught\n'),
            (_HORIZON_CTRL_4, "PASS #1 'Addition works' (line 2)\nTotal: 1, Passed: 1, Failed: 0\n"),
        ],
        [
            'int x = "oops";\nprint(STR(x));\n',
            'test "bad" {\n    assertEqual(2 + 2, 5);\n}\n',
            'print(STR(10 / 0));\n',
        ],
    ),
    'aluminum84036': (
        'aluminum',
        'Aluminum Ruby/Java-inspired language (def..do..end, while..do..end, if/elsif/else, string .append() chaining, print) / CPython WASI',
        'https://github.com/eliotfowler/aluminum',
        [
            (_ALUMINUM_CTRL_1, 'hello\nhello\nhello\ndone\n'),
            (_ALUMINUM_CTRL_2, 'append\n'),
            (_ALUMINUM_CTRL_3, '20\n'),
            (_ALUMINUM_CTRL_4, 'neg:zero:pos\n'),
        ],
        [
            'print("a" + 1)\n',
            'print(unknown_var)\n',
            'def f(a) do\n    print(a)\nend\nf(1, 2)\n',
        ],
    ),
    'unholyc84036': (
        'unholy-c',
        'Unholy C embedded 32-bit untyped scripting language (let/const/fn, call-only exprs, RAM/math/bit/char builtins, fputs/fputd/switch) / CPython WASI',
        'https://github.com/anton-tchekov/unholy-c',
        [
            (_UNHOLYC_CTRL_1, '40,20\n'),
            (_UNHOLYC_CTRL_2, 'ABCD:ZOTTX\n'),
            (_UNHOLYC_CTRL_3, '10 00FF 11\n'),
            (_UNHOLYC_CTRL_4, 'Hi134\n'),
        ],
        [
            'fn main() { let x; x = 1 + 2; }\n',
            'fn main() { let a; a = 1; let b; }\n',
            'fn helper() { return 1; }\n',
        ],
    ),
    'yellowstone84036': (
        'yellowstone',
        'Yellowstone Lox-inspired dynamically-typed language (var, 32-bit float/bool/string/nil, lexical shadowing, if/else if/else, while, print, assert_eq) / CPython WASI',
        'https://github.com/Gearhartlove/yellowstone',
        [
            (_YELLOWSTONE_CTRL_1, 'first\n'),
            (_YELLOWSTONE_CTRL_2, '15\n'),
            (_YELLOWSTONE_CTRL_3, 'Hello Yellowstone\n1.5\ntrue\n'),
            (_YELLOWSTONE_CTRL_4, '3\n'),
        ],
        [
            'print "a" + 1;\n',
            'assert_eq(false, 3 == 3);\n',
            'print undeclared_var;\n',
        ],
    ),
    'mudgel84036': (
        'mudgel',
        'Mudgel multi-grammar language (C-like, S-expression, and English-prose grammars with let/while/if/else/print) / CPython WASI',
        'https://github.com/mudge/mudgel',
        [
            (_MUDGEL_CTRL_1, '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n120\n'),
            (_MUDGEL_CTRL_2, '1\nEven\nFizz\nEven\n5\nFizz\n'),
            (_MUDGEL_CTRL_3, '1\nE\n3\nE\n5\n'),
            (_MUDGEL_CTRL_4, 'gt5\n6\n'),
        ],
        [
            'print(missing_var)\n',
            'print(10 / 0)\n',
            'let x = 1 + "a"; print(x)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84036a.py', k], tests, ref)
