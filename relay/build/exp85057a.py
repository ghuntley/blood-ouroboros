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


def _escape_mapple(s):
    # Mapple scans for raw '"' without unescaping '\"', while passing Python escapes through.
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\x5c')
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


def emit_mapple(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mapple wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_mapple(left) + D + _escape_mapple(right) + '");\n'
    return _make_source(raw, prog, 'mapple85057')


def emit_lilc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'lilc85057')


def emit_nsscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'nsscript85057')


def emit_lecture(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lecture wrapper requires trailing LF')
    body = raw[:-1]
    if ', unquote' in body:
        raise ValueError('lecture string literal cannot contain ", unquote"')
    left, right = body.split(D)
    prog = (
        'okay, hear me out.\n'
        '    then we have quote, ' + left + D + right + ', unquote.\n'
        'i rest my case.\n'
    )
    return _make_source(raw, prog, 'lecture85057')


def emit_husky(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '").\n'
    return _make_source(raw, prog, 'husky85057')


wrap = {
    'mapple85057': emit_mapple,
    'lilc85057': emit_lilc,
    'nsscript85057': emit_nsscript,
    'lecture85057': emit_lecture,
    'husky85057': emit_husky,
}


# --- Positive controls & negative checks ---

_MAPPLE_CTRL_1 = """\
// Basic declarations, explicit .str conversions, and concatenation
let str name = "Mapple";
let str version = "v0.1.8";
print("Current " + name.str + " version is " + version.str);
let int age;
age = 21;
print("Age=" + age.str + ", char=");
print('M');
"""

_MAPPLE_CTRL_2 = """\
// Java-style int division/modulo truncation toward zero and float conversions
let int a = -7;
let int b = 2;
let int c = 3;
print((a / b).str + "," + (a % c).str + "," + (7 % -3).str);
let num w = 2.5 * 4.num;
print((w.int + (-2.7).int).str);
"""

_MAPPLE_CTRL_3 = """\
// Booleans, comparisons, and short-circuit logical operators (symbol and word forms)
let int x = 20;
let bool ticket = true;
let bool ok = x >= 18 && ticket;
let bool skip = !ticket or (x < 13 && (1 / 0 == 0));
print(ok);
print("skip=" + skip.str + ",parse=" + "true".bool.str);
"""

_MAPPLE_CTRL_4 = """\
// Precedence, unary minus, and reassignment
let int p = 10;
let int q = 3;
p = p - q - 2;
print((p + q * 2).str + ":" + (-p + q).str);
"""

_LILC_CTRL_1 = """\
// Variables, CONST VAR, forward PROC call, IF/ELSE, WHILE
VAR a;
CONST VAR b = 5;
VAR c = 5 + 5 + 5;

PRINT "Program ";
PRINTLN "Start";
myFunc;
PRINTLN a;
PRINTLN b;
PRINTLN c;

IF (a + b == 5) {
    PRINTLN "=5";
}
ELSE {
    PRINTLN "Not 5";
}

WHILE (a < 4) {
    a = a + 1;
}
PRINTLN a;

PROC myFunc {
    PRINTLN "worked!";
}
"""

_LILC_CTRL_2 = """\
/* Arrays, lexical block scoping, and CONST immutability */
VAR arr[5];
VAR i = 0;
WHILE (i < 5) {
    arr[i] = i * 3;
    i = i + 1;
}
CONST VAR k = 99;
k = 1;
VAR x = 1;
IF (x == 1) {
    VAR x = 10;
    PRINT x;
    PRINT ":";
}
PRINTLN x + arr[4] + k;
"""

_LILC_CTRL_3 = """\
// Procedures with RETURN and HALT
PROC step {
    PRINT "A";
    IF (1 == 1) {
        RETURN;
    }
    PRINT "B";
}
step;
PRINT "C";
HALT;
PRINT "D";
"""

_LILC_CTRL_4 = """\
// Built-in math functions
VAR r = fac(5) + abs(-7) + ncr(5, 2) + floor(3.9);
PRINTLN r;
"""

_NSSCRIPT_CTRL_1 = """\
# Countdown loop and conditional
set value1 to 0
set value2 to 4

while value2 > value1
  increment value1
  print value1
  if value1 == 2
    print "*"

println ""
"""

_NSSCRIPT_CTRL_2 = """\
# Repeat blocks and arithmetic calculation
repeat 3
  print "X"
println ""

set number1 to 6
set number2 to 2
calculate number1/number2 -> number3
if 2.01 > number3
  println "yes"
if number3 > 2.01
  println "no"
"""

_NSSCRIPT_CTRL_3 = """\
# Nested repeat and calculate expressions
set sum to 0
set k to 1
repeat 4
  calculate sum + k * 2 -> sum
  increment k
println sum
"""

_NSSCRIPT_CTRL_4 = """\
# String literal with escaped quotes and comparison
set msg to "hi \\"ns\\""
if msg == "hi \\"ns\\""
  println msg
"""

_LECTURE_CTRL_1 = """\
by the way, hello world with variable and number arithmetic.
okay, hear me out.
    let's say helloWorld is quote, Hello, World!, unquote.
    then we have helloWorld.
    let's say seven is literally 7.
    let's say five is literally 5.
    let's say two is seven minus five.
    then we have two.
i rest my case.
"""

_LECTURE_CTRL_2 = """\
we can use a process known as FindingTheNthFibonacciNumber, which needs a number called n, to produce a number.
it proceeds as follows.
    let's say theNthFibonacciNumber is literally 0.
    if n is literally 0, here's what we need to do.
        now let's say theNthFibonacciNumber is literally 0.
    otherwise, if n is literally 1, here's what we need to do.
        now let's say theNthFibonacciNumber is literally 1.
    otherwise, here's what we need to do.
        let's say a is the result of FindingTheNthFibonacciNumber, using n minus literally 1.
        let's say b is the result of FindingTheNthFibonacciNumber, using n minus literally 2.
        now let's say theNthFibonacciNumber is a plus b.
    now that we've done that, we can move on.
    finally, we get theNthFibonacciNumber.

okay, hear me out.
    let's say fib8 is the result of FindingTheNthFibonacciNumber, using literally 8.
    then we have fib8.
i rest my case.
"""

_LECTURE_CTRL_3 = """\
we can use a process known as AddingTwoNumbers, which needs a number called a and a number called b, to produce a number.
it proceeds as follows.
    finally, we get a plus b.

okay, hear me out.
    let's say sum is the result of AddingTwoNumbers, using literally 10 and literally 32.
    if sum is literally 40, here's what we need to do.
        then we have quote, forty, unquote.
    otherwise, if sum is literally 42, here's what we need to do.
        then we have quote, answer, unquote.
    otherwise, here's what we need to do.
        then we have quote, other, unquote.
    now that we've done that, we can move on.
i rest my case.
"""

_LECTURE_CTRL_4 = """\
okay, hear me out.
    let's say x is literally 10.
    now let's say x is x plus literally 5 minus literally 3.
    then we have x.
i rest my case.
"""

_HUSKY_CTRL_1 = """\
% Lazy infinite lists, currying, and higher-order prelude functions
inc := +(1).
writeln(take(5, map(inc, filter(even, from(1))))).
writeln("hello" // " " // "world").
"""

_HUSKY_CTRL_2 = """\
% Pattern-matched recursive functions, where clauses, and list comprehensions
fact(0) := 1;
fact(n) := n * fact(n - 1).
writeln(fact(6)).
writeln([ x^2 | x <- 1..6; even(x) ]).
"""

_HUSKY_CTRL_3 = """\
% Algebraic data types, lambdas, case, and foldl
Day :: type.
Mon :: Day.
Tue :: Day.
Fri :: Day.
isWork(Mon) := true;
isWork(Tue) := true;
isWork(_) := false.
writeln((isWork(Mon), isWork(Fri))).
writeln(foldl((+), 0, [10, 20, 30])).
"""

_HUSKY_CTRL_4 = """\
% Structural macro definitions, let-in, and fix combinator
pairEq(x, x) == "same".
pairEq(x, y) == "diff".
writeln((pairEq(3, 3), pairEq(3, 1 + 2))).
writeln((let f := ff -> n -> if n = 0 then 1 else n * ff(n - 1) in fix(f):5)).
"""


SPECS = {
    'mapple85057': (
        'Mapple',
        'Mapple (MPPL) strictly-typed Python-transpiled language (let, int/num/str/bool/char, .int/.num/.str/.bool/.char, Java int div/mod) / CPython WASI',
        'https://github.com/MO-Munyai/Mapple',
        [
            (_MAPPLE_CTRL_1, 'Current Mapple version is v0.1.8\nAge=21, char=\nM\n'),
            (_MAPPLE_CTRL_2, '-3,-1,1\n8\n'),
            (_MAPPLE_CTRL_3, 'true\nskip=false,parse=true\n'),
            (_MAPPLE_CTRL_4, '11:-2\n'),
        ],
        [
            'let num w = 5;\n',
            'let int x;\nprint(x);\n',
            'print("Age: " + 21);\n',
        ],
    ),
    'lilc85057': (
        'LILC',
        'LILC C-style interpreted language (VAR, CONST VAR, arrays, PROC/RETURN, IF/ELSE, WHILE, {} scopes, PRINT/PRINTLN, HALT, math) / CPython WASI',
        'https://github.com/Valeriy-Lednikov/LILC',
        [
            (_LILC_CTRL_1, 'Program Start\nworked!\n0\n5\n15\n=5\n4\n'),
            (_LILC_CTRL_2, '10:112\n'),
            (_LILC_CTRL_3, 'AC'),
            (_LILC_CTRL_4, '140\n'),
        ],
        [
            'VAR a[2]; PRINTLN a[5];\n',
            'PRINTLN missing_var;\n',
            'VAR x = 1\n',
        ],
    ),
    'nsscript85057': (
        'ns-script',
        'ns double-space-indented imperative language (set..to, while, if, repeat, increment, calculate..->, prompt..->, print/println) / CPython WASI',
        'https://github.com/gfi-sh/ns-script',
        [
            (_NSSCRIPT_CTRL_1, '12*34\n'),
            (_NSSCRIPT_CTRL_2, 'XXX\nno\n'),
            (_NSSCRIPT_CTRL_3, '20\n'),
            (_NSSCRIPT_CTRL_4, 'hi "ns"\n'),
        ],
        [
            'if 1 == 1\n   println "bad_indent"\n',
            'println unknown_var\n',
            'calculate 1 / 0 -> z\n',
        ],
    ),
    'lecture85057': (
        'lecture',
        'Lecture natural-speech esolang (okay hear me out/i rest my case, let\'s say, literally, quote..unquote, then we have, plus/minus, if/otherwise, functions) / CPython WASI',
        'https://github.com/paulwrubel/lecture',
        [
            (_LECTURE_CTRL_1, 'Hello, World!\n2\n'),
            (_LECTURE_CTRL_2, '21\n'),
            (_LECTURE_CTRL_3, 'answer\n'),
            (_LECTURE_CTRL_4, '12\n'),
        ],
        [
            "let's say x is literally 5.\n",
            "okay, hear me out.\n    let's say a is literally 5 plus quote, hi, unquote.\ni rest my case.\n",
            "okay, hear me out.\n    then we have missing.\ni rest my case.\n",
        ],
    ),
    'husky85057': (
        'Husky',
        'Husky lazy functional language (currying, := pattern matching, lambdas, where, let-in, list comprehensions, lazy lists, ADTs, macros ==, write/writeln) / CPython WASI',
        'https://github.com/Genivia/Husky',
        [
            (_HUSKY_CTRL_1, '[3, 5, 7, 9, 11]\nhello world\n'),
            (_HUSKY_CTRL_2, '720\n[4, 16, 36]\n'),
            (_HUSKY_CTRL_3, '(true, false)\n60\n'),
            (_HUSKY_CTRL_4, '("same", "diff")\n120\n'),
        ],
        [
            'writeln(1 + "bad").\n',
            'writeln(undefined_sym).\n',
            'f(0) := 1.\nwriteln(f(2)).\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85057a.py', k], tests, ref)
