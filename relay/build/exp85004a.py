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


def emit_safelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'program W;\n'
        'import io;\n'
        'io:print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'safelang85004')


def emit_lzlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "pr '" + _escape_py_str(left) + D + _escape_py_str(right) + "' rp\n"
    return _make_source(raw, prog, 'lzlang85004')


def emit_dhakal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dhakal-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'dhakal85004')


def emit_kritter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kritter-Code wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'kritter85004')


wrap = {
    'safelang85004': emit_safelang,
    'lzlang85004': emit_lzlang,
    'dhakal85004': emit_dhakal,
    'kritter85004': emit_kritter,
}


# --- Positive controls & negative checks ---

_SAFELANG_CTRL_1 = """\
program fibonacci;
import io;
import std;

int fib(int n) {
    int a = 0;
    int b = 1;
    int result = 0;
    for i in std:range(n) {
        result = a;
        int temp = a + b;
        a = b;
        b = temp;
    }
    return result;
}

for i in std:range(8) {
    io:println(fib(i));
}
"""

_SAFELANG_CTRL_2 = """\
program shapes;
import io;

enum Shape {
    Circle(float),
    Rect(float, float),
    Dot
}

string describe(Shape s) {
    return case s of {
        Circle(r):  `circle r=${r}`;
        Rect(w, h): `rectangle ${w}x${h}`;
        Dot:        "a dot";
    };
}

io:println(describe(Circle(2.5)));
io:println(describe(Rect(3.0, 4.0)));
io:println(describe(Dot));
"""

_SAFELANG_CTRL_3 = """\
program contracts;
import io;

int gcd(int a, int b)
requires a >= 0 && b >= 0
decreases(b) {
    return if (b == 0) then a else gcd(b, a % b);
}

int power(int base, int exp)
requires exp >= 0
decreases(exp) {
    return if (exp <= 0) then 1 else base * power(base, exp - 1);
}

assert gcd(48, 18) == 6;
io:println(`gcd=${gcd(48, 18)},pow=${power(2, 10)}`);
"""

_SAFELANG_CTRL_4 = """\
program bounded_hof;
import io;
import std;

list<int> xs = std:range(1, 7);
list<int> evens = std:filter(fn(x) -> x % 2 == 0, xs);
list<int> sqs = std:map(fn(x) -> x * x, evens);
int i = 0;
int total = 0;
while (i < std:len(sqs)) bound (10) {
    total = total + sqs[i];
    i = i + 1;
}
io:print(`total=${total}\n`);
"""

_LZLANG_CTRL_1 = """\
\\ Arithmetic, printing, nl, and phonetic lz-numbers
pr '1 + 1 is' 1+1 rp
nl
pr `tiohfoohfinitositi rp
nl
pr `3.14159263 ' + ' `1.000000 ' equals ' `tidoohfoohfinitositi + `ohdowawawawawawa rp
nl
"""

_LZLANG_CTRL_2 = """\
\\ Typed declarations and if / el branching
a = in 1
f = fl 2.5
s = st 'ok'
if[a < 1]
    pr 'bad' rp
fi
el
    pr s a f rp
le
nl
"""

_LZLANG_CTRL_3 = """\
\\ While loop with list push, pop, and pa
count = in 1
asterisks = []
wh[count < 7]
    pu asterisks count up
    count = count + 1
hw
pr 'top=' top(asterisks) 'len=' length(asterisks) rp
nl
po asterisks
pa asterisks
"""

_LZLANG_CTRL_4 = """\
\\ Nested conditionals, indexing, and empty checks
items = ['alpha', 'beta']
idx = in 1
if[!isEmpty(items) && idx == 1]
    pr items[idx] (10 % 3) rp
fi
nl
"""

_DHAKAL_CTRL_1 = """\
// Recursive Fibonacci from README
val n = 10

func fib(n) {
    if (n == 0) {
        return 0;
    }
    if (n == 1) {
        return 1;
    }
    return fib(n - 1) + fib(n - 2);
}

val value = fib(n);
print(value)
"""

_DHAKAL_CTRL_2 = """\
// For loop and multi-argument print
for (val i = 0; i < 4; val i = i + 1) {
    print("Hello: ", i);
}
"""

_DHAKAL_CTRL_3 = """\
// Arrays, push/pop/len, and indexing
val arr = [10, 20];
push(arr, 30);
val last = pop(arr);
print("len=", len(arr), ",first=", arr[0], ",last=", last);
"""

_DHAKAL_CTRL_4 = """\
// While loop, else-if, and boolean logic
val k = 1;
val acc = 0;
while (k <= 5) {
    if (k % 2 == 0) {
        acc = acc + k * 10;
    } else if (k == 3 || k == 5) {
        acc = acc + k;
    } else {
        acc = acc + 1;
    }
    k = k + 1;
}
print("acc=", acc);
"""

_KRITTER_CTRL_1 = """\
// Critter definition, teach, tell, and if/else from README
critter Bibo:
    energy = 20

    teach BeGrateful:
        say "NYA~!!"

    teach shout:
        say "HUNGRY!!!"

tell Bibo:
    energy = 18 - 12

if Bibo.energy > 6:
    ask Bibo to BeGrateful
else:
    ask Bibo to shout
"""

_KRITTER_CTRL_2 = """\
// Arithmetic expressions and string concatenation
food = 5 + 10 * 2 - 3
rem = food % 7
quot = food / 4
say "food=" + food + ",quot=" + quot + ",rem=" + rem
"""

_KRITTER_CTRL_3 = """\
// Multiple critters, property mutation, and elif
critter Coco:
    energy = 15

tell Coco:
    energy = energy + 5

if Coco.energy < 10:
    say "tired"
elif Coco.energy == 20:
    say "ready:" + Coco.energy
else:
    say "other"
"""

_KRITTER_CTRL_4 = """\
// Global teach method and boolean conditions
critter Mimi:
    mood = 8
    hungry = false

teach status:
    if mood >= 5 and not hungry:
        say "happy:" + mood
    else:
        say "grumpy"

ask Mimi to status
"""


SPECS = {
    'safelang85004': (
        'safelang',
        'SAFE (Simple Atomic Finite Expressions) guaranteed-terminating language (requires/ensures/decreases/bounded while/enums/case/lambdas/io:print) / CPython WASI',
        'https://github.com/gtnicol/safelang',
        [
            (_SAFELANG_CTRL_1, '0\n0\n1\n1\n2\n3\n5\n8\n'),
            (_SAFELANG_CTRL_2, 'circle r=2.5\nrectangle 3.0x4.0\na dot\n'),
            (_SAFELANG_CTRL_3, 'gcd=6,pow=1024\n'),
            (_SAFELANG_CTRL_4, 'total=56\n'),
        ],
        [
            'program Bad; import io; while (true) { io:println("loop"); }\n',
            'program Bad; int f(int n) decreases(n) { return f(n); } f(3);\n',
            'program Bad; int g(int x) requires x > 0 { return x; } g(0);\n',
        ],
    ),
    'lzlang85004': (
        'lz-language',
        'LZ two-letter-keyword imperative language (pr..rp/nl/if..fi/el..le/wh..hw/in-fl-st/pu..up/pa/backtick phonetic lz-numbers) / CPython WASI',
        'https://github.com/cidazc/lz-language',
        [
            (_LZLANG_CTRL_1, '1 + 1 is 2\n314159263\ntidoohfoohfinitositi  +  ohdowawawawawawa  equals  4.14159263\n'),
            (_LZLANG_CTRL_2, 'ok 1 2.5\n'),
            (_LZLANG_CTRL_3, 'top= 6 len= 6\n[1, 2, 3, 4, 5]\n'),
            (_LZLANG_CTRL_4, 'beta 1\n'),
        ],
        [
            'pr `badword rp\n',
            'x = in "not_an_int"\n',
            'if[1 == 1] pr "unclosed" rp\n',
        ],
    ),
    'dhakal85004': (
        'dhakal-lang',
        'Dhakal Lang hobbyist interpreted language (val/func/return/if-else/for/while/arrays/print) / CPython WASI',
        'https://github.com/animeshdhakal/dhakal-lang',
        [
            (_DHAKAL_CTRL_1, '55\n'),
            (_DHAKAL_CTRL_2, 'Hello: 0\nHello: 1\nHello: 2\nHello: 3\n'),
            (_DHAKAL_CTRL_3, 'len=2,first=10,last=30\n'),
            (_DHAKAL_CTRL_4, 'acc=69\n'),
        ],
        [
            'print(missing_var);\n',
            'func bad(a) { return a / 0; } print(bad(5));\n',
            'val x = 1\nif (x == 1) { print(x)\n',
        ],
    ),
    'kritter85004': (
        'Kritter-Code',
        'KritterCode behavior-driven beginner language (critter/teach/tell/ask..to/say/if-elif-else/arithmetic) / CPython WASI',
        'https://github.com/KHAOS-04/Kritter-Code',
        [
            (_KRITTER_CTRL_1, 'HUNGRY!!!\n'),
            (_KRITTER_CTRL_2, 'food=22,quot=5,rem=1\n'),
            (_KRITTER_CTRL_3, 'ready:20\n'),
            (_KRITTER_CTRL_4, 'happy:8\n'),
        ],
        [
            'ask Ghost to dance\n',
            'say undefined_name\n',
            'if 1 == 1:\n  say "a"\n   say "bad indent"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85004a.py', k], tests, ref)
