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


def emit_caescript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('caescript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'caescript84059')


def emit_slimsharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'p("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'slimsharp84059')


def emit_p4hcl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('P4-HCL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'p4hcl84059')


def emit_ivymini(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ivy-mini wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ivymini84059')


wrap = {
    'caescript84059': emit_caescript,
    'slimsharp84059': emit_slimsharp,
    'p4hcl84059': emit_p4hcl,
    'ivymini84059': emit_ivymini,
}


_CAE_CTRL_1 = """\
// Recursion, named fn, and closures
fn fibonacci(x) {
    if (x == 0) {
        return 0;
    } else {
        if (x == 1) {
            return 1;
        } else {
            return fibonacci(x - 1) + fibonacci(x - 2);
        }
    }
};

let makeAdder = fn(base) {
    return fn(n) { base + n };
};

let add5 = makeAdder(5);
puts(fibonacci(10), add5(12));
"""

_CAE_CTRL_2 = """\
// For loop with break/continue, += / -=, unary +, %, && / ||
let sum = 0;
let i = 7;
for (i > 0) {
    if (i == 5) {
        i -= 1;
        continue;
    }
    if (i == 2) {
        break;
    }
    sum += i;
    i -= 1;
}
puts(sum, +10 - 3, 17 % 5, (true && !false) || false);
"""

_CAE_CTRL_3 = """\
// Arrays, built-ins (len, first, last, rest, push), hashes, floats
let arr = [10, 20, 30];
let arr2 = push(arr, 40);
puts(len(arr2), first(arr2), last(arr2), len(rest(arr2)));

let h = {
    "name": "cae",
    99: 1.5 + 2.25,
    true: "yes"
};
puts(h["na" + "me"], h[100 - 1], h[true]);
"""

_CAE_CTRL_4 = """\
// Higher-order functions and implicit block return
let applyTwice = fn(x, f) { f(f(x)) };
let addThree = fn(x) { x + 3 };
puts(applyTwice(4, addThree));
puts(len("caescript"));
"""


_SLIM_CTRL_1 = """\
// Type aliases, string helpers (.R, .S, .I, .l, .U, .T, .Pad, .L), interpolation
S raw = "  Hello SlimSharp!  ";
S trimmed = raw.T().R("SlimSharp", "World");
P($"{trimmed.U()}|{trimmed.l()}|{trimmed.S(6, 5)}|{trimmed.I("World")}");
p($"[{trimmed.Pad(14)}][{trimmed.Pad(-14)}]|len={trimmed.L()}\n");
"""

_SLIM_CTRL_2 = """\
// IP/DP/TP, IMx/IMn, DateTime subtraction formatting, .s() formatting
I a = IP("42");
D b = DP("3.5");
T dt1 = TP("2020-01-10");
T dt2 = TP("2020-01-05");
P($"{a + 8}:{b * 2}:{IMx()}:{IMn()}");
P($"{dt1 - dt2:ddd\\:hh\\:mm\\:ss}");
P($"{a.s("D4")}|{b.s("F2")}|{dt1.s("yyyy-MM-dd")}");
"""

_SLIM_CTRL_3 = """\
// Loops, foreach, lambdas, arrays, L()
I[] nums = new I[] { 3, 1, 4, 1, 5 };
I total = 0;
foreach (I x in nums) {
    if (x == 1) continue;
    total += x;
}
P($"sum={total},count={L(nums)},arrL={nums.L()}");

O sq = n => n * n;
for (I i = 1; i <= 4; i++) {
    p($"{sq(i)} ");
}
P("");
"""

_SLIM_CTRL_4 = """\
// Local functions, recursion, ternary, verbatim string
I Fact(I n) {
    return n <= 1 ? 1 : n * Fact(n - 1);
}
S verb = @"a""b\\c";
P($"fact={Fact(6)}|{verb}");
"""


_HCL_CTRL_1 = """\
// Left-to-right infix arithmetic, parentheses, equals, print
(1 + 5 * 10 equals 60) print
(1 + (5 * 10) equals 51) print
"Hello " + "HCL" print
"""

_HCL_CTRL_2 = """\
// Typed declarations, var inference, implicit {value} lambdas, map/filter/to/each
num year = 2018
txt label = "list:"
[2, 4, 6, 8] map { value * 2 } filter { value greaterThan 10 } toText print
var sum = 0
1 to 5 each {
    sum = sum + value
}
label + (sum toText) print
"""

_HCL_CTRL_3 = """\
// Recursive fib with then/else chaining and map
var fib = (num n) : num {
    var val = 0
    (n lessThanEqual 2) then {
        val = 1
    } else {
        val = ((n - 1) fib) + ((n - 2) fib)
    }
    return val
}
1 to 6 map { value fib } print
"""

_HCL_CTRL_4 = """\
// Zero-arity function auto-call, custom operator name, tuple, multi-arg function
func [none] greet = () : none { "hi-hcl" print }
greet
var +- = (num a, num b) : tuple[num, num] {
    return (a + b, a - b)
}
(10 +- 3) print
var repeatPrint = (txt s, num n, txt tail) : none {
    1 to n each {
        s print
    }
    tail print
}
"go" repeatPrint 2 "done"
"""


_IVY_CTRL_1 = """\
// Structs, construct, self, obj, static variables and methods
struct Person {
    function construct(name, surname, age) {
        self.name = name;
        self.surname = surname;
        self.age = age;
    }
    function full_name() {
        return self.name + " " + self.surname;
    }
    static function anyname(name, surname) {
        return name + " " + surname;
    }
    self.fullname = self.full_name();
}

person = new Person("Altun", "Hasanli", 17);
print(person.type);
print(person.fullname);
print(person.full_name());
print(Person.anyname(person.name, person.surname));
"""

_IVY_CTRL_2 = """\
// Static counter across instances using obj.count
struct InstanceCounter {
    static count = 0;
    static function _new() {
        return new InstanceCounter();
    }
    function construct() {
        obj.count += 1;
    }
}

i = 0;
while (i < 10) {
    InstanceCounter._new();
    i += 1;
}
print(InstanceCounter.count);
"""

_IVY_CTRL_3 = """\
// Closures with outer keyword and recursion
function accumulator(start) {
    number = start;
    function adder(amount) {
        outer number;
        number += amount;
        return number;
    }
    return adder;
}

adder = accumulator(20);
adder(40);
adder(50);
print(adder(100));

function fibonacci(n) {
    if (n <= 1) return 1;
    return fibonacci(n - 1) + fibonacci(n - 2);
}
print(fibonacci(10));
"""

_IVY_CTRL_4 = """\
// Arrays, length(), while/break, conditionals
function findMax(arr) {
    max = arr[0];
    a = 1;
    while (a < length(arr)) {
        if (arr[a] > max) {
            max = arr[a];
        }
        a += 1;
    }
    return max;
}

arr = [1, 2, 50, 4, 5];
print(findMax(arr));

counter = 0;
while (true) {
    if (counter == 4) {
        break;
    }
    print(counter);
    counter += 1;
}
"""


SPECS = {
    'caescript84059': (
        'caescript',
        'caescript Monkey-derived dynamically-typed language (let, fn/closures, for/break/continue, +=/-=/%, &&/||, arrays, hashes, puts/len/first/last/rest/push) / CPython WASI',
        'https://github.com/caelansar/caescript',
        [
            (_CAE_CTRL_1, '55\n17\n'),
            (_CAE_CTRL_2, '20\n7\n2\ntrue\n'),
            (_CAE_CTRL_3, '4\n10\n40\n3\ncae\n3.75\nyes\n'),
            (_CAE_CTRL_4, '10\n9\n'),
        ],
        [
            'let x = ;\n',
            'puts(missing_ident);\n',
            'puts(10 / 0);\n',
        ],
    ),
    'slimsharp84059': (
        'SlimSharp',
        'SlimSharp C# 9 esoteric code-golf language (P/p, S/I/U/D/T/O aliases, .R/.S/.I/.l/.U/.T/.Pad/.L, IP/DP/TP/IMx/IMn/L/s, $\"...\") / CPython WASI',
        'https://github.com/jcoehoorn/SlimSharp',
        [
            (_SLIM_CTRL_1, 'HELLO WORLD!|hello world!|World|6\n[Hello World!  ][  Hello World!]|len=12\n'),
            (_SLIM_CTRL_2, '50:7.0:2147483647:-2147483648\n005:00:00:00\n0042|3.50|2020-01-10\n'),
            (_SLIM_CTRL_3, 'sum=12,count=5,arrL=5\n1 4 9 16 \n'),
            (_SLIM_CTRL_4, 'fact=720|a"b\\c\n'),
        ],
        [
            'P(missingVar);\n',
            'P("unterminated);\n',
            'break;\n',
        ],
    ),
    'p4hcl84059': (
        'P4-HCL',
        'P4-HCL left-to-right infix functional-imperative language (num/txt/bool/list/tuple/func/var/none, {value} lambdas, to/each/map/filter/then/else/toText/equals/print) / CPython WASI',
        'https://github.com/HotCL/P4-HCL',
        [
            (_HCL_CTRL_1, 'true\ntrue\nHello HCL\n'),
            (_HCL_CTRL_2, '[12, 16]\nlist:15\n'),
            (_HCL_CTRL_3, '[1, 1, 2, 3, 5, 8]\n'),
            (_HCL_CTRL_4, 'hi-hcl\n(13, 7)\ngo\ngo\ndone\n'),
        ],
        [
            'num x = "wrong_type"\n',
            'unknownVar print\n',
            '10 / 0 print\n',
        ],
    ),
    'ivymini84059': (
        'ivy-mini',
        'ivy-mini dynamic attribute-based OO language (struct/construct/static/self/obj/.type, new, function/outer closures, arrays/length, while/break, print) / CPython WASI',
        'https://github.com/aureat/ivy-mini',
        [
            (_IVY_CTRL_1, 'Person\nAltun Hasanli\nAltun Hasanli\nAltun Hasanli\n'),
            (_IVY_CTRL_2, '10\n'),
            (_IVY_CTRL_3, '210\n89\n'),
            (_IVY_CTRL_4, '50\n0\n1\n2\n3\n'),
        ],
        [
            'print(undefined_var);\n',
            'x = new NoSuchStruct();\n',
            'break;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84059a.py', k], tests, ref)
