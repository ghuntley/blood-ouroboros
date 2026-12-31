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


def emit_iii(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('iii wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'iii85026')


def emit_osklang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('osklang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'osklang85026')


def emit_calico(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Calico wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'calico85026')


def emit_tes(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'tes85026')


def emit_uwupp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('UwUpp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'nuzzels("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'uwupp85026')


wrap = {
    'iii85026': emit_iii,
    'osklang85026': emit_osklang,
    'calico85026': emit_calico,
    'tes85026': emit_tes,
    'uwupp85026': emit_uwupp,
}


# --- Positive controls & negative checks ---

_III_CTRL_1 = """\
// Float arithmetic and global/local var redeclaration
var x = 4.4;
var y = 7.3;
print(x + y);
print(y - x);
print(x * y);
var z = 4;
var z = 3;
{
    z = 5;
}
print(z);
"""

_III_CTRL_2 = """\
// Recursive functions, conditionals, and while loops
fn fib(n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}
var i = 0;
while (i < 6) {
    print(i, ":", fib(i));
    i = i + 1;
}
"""

_III_CTRL_3 = """\
// For loop accumulation
var total = 0;
for (var x = 1; x <= 5; x = x + 1) {
    total = total + x * x;
}
print("sumsq=", total);
"""

_III_CTRL_4 = """\
// OOP classes, inheritance (-), super, and bound methods
class Person {
    init(first, last) {
        this.first = first;
        this.last = last;
        this.full = this.first + " " + this.last;
    }
    printName() {
        print(this.full);
    }
}
class Student - Person {
    init(grade, first, last) {
        this.grade = grade;
        super.init(first, last);
    }
    printGrade() {
        print("Class of ", super.full, " is ", this.grade);
    }
}
var s = Student(3, "Michael", "Raven");
s.printGrade();
var m = s.printName;
m();
"""

_OSKLANG_CTRL_1 = """\
-- Chained assignment, string repeat, arithmetic, += and -=
x = y = 'Foo'
print(x, y * 3, 9 / 2, 7 % 2)
n = 10
n += 5
n -= 3
print(n)
"""

_OSKLANG_CTRL_2 = """\
-- Lists, if/elif/else, and nil falsiness
xs = [10, 20, 30]
for i = 0, 3 do
  if xs[i] == 10 do
    print('ten')
  elif xs[i] <= 20 do
    print('twenty')
  else
    print('other')
  end
end
if nil do
  print('bad')
else
  print('nil-falsy')
end
"""

_OSKLANG_CTRL_3 = """\
-- Stepped positive and negative for loops
acc = 0
for x = 0, 10, 2 do
  acc += x
end
down = ''
for k = 4, 0, -1 do
  down = down + 'x'
end
print(acc, down)
"""

_OSKLANG_CTRL_4 = """\
-- Expression-arrow and block functions
add = function(a, b) => a + b
canPass = function(age) do
  if age >= 18 do
    return 'You can pass.'
  else
    return 'You are underage.'
  end
end
print(add(15, 8), canPass(20), canPass(12))
"""

_CALICO_CTRL_1 = """\
# Semicolon-delimited statements and if/else blocks
a = 1;
b = 2;
if {
  a > b
} {
  print("a is more than b")
} else {
  print("b is more than a")
}
"""

_CALICO_CTRL_2 = """\
# While loop, elif branching, and tuples
a = 0;
sum = 0;
while { a < 5 } {
  if { a == 0 } {
    sum = sum + 10
  } elif { a < 3 } {
    sum = sum + a
  } else {
    sum = sum + a * 2
  };
  a = a + 1
};
t = (sum, a);
print(t)
"""

_CALICO_CTRL_3 = """\
# Recursive method definition and invocation
method fact(n) {
  if { n <= 1 } {
    return 1
  } else {
    return n * fact(n - 1)
  }
}
print(fact(6))
"""

_CALICO_CTRL_4 = """\
# Decimal precision builtins and int() conversion
set_prec(6);
print(get_prec());
x = int("42");
print(x + 8, 1.0 / 3)
"""

_TES_CTRL_1 = """\
// print vs println, modulo, and unary operators
var a = 17;
var b = 5;
print a / b;
print ":";
println a % b;
println !(a == b);
"""

_TES_CTRL_2 = """\
// For loop with continue and break
var sum = 0;
for (var i = 0; i < 10; i = i + 1) {
    if (i % 2 == 0) continue;
    if (i > 7) break;
    sum = sum + i;
}
println sum;
"""

_TES_CTRL_3 = """\
// Lexical closures and while loop
fun makeAdder(k) {
    fun add(x) {
        return x + k;
    }
    return add;
}
var add10 = makeAdder(10);
var n = 1;
while (n <= 3) {
    print add10(n);
    n = n + 1;
}
println "";
"""

_TES_CTRL_4 = """\
// Logical and/or, nil equality, and string concatenation
var x = nil;
if (x == nil and (false or true)) {
    println "val=" + (6 * 7);
}
"""

_UWUPP_CTRL_1 = """\
UwU? Hello World and arithmetic
nuzzels("Hewwo World")
x iws 6 twimes 7 minwus 2
nuzzels(x)
"""

_UWUPP_CTRL_2 = """\
UwU finds the first Fibonacci number above 100
a iws 1
b iws 1
c iws 0
OwO *notices 100 gweatew twan b *
    c iws b
    b iws b pwus a
    a iws c
stawp
nuzzels(b)
"""

_UWUPP_CTRL_3 = """\
UwU prime sieve array under 30
wimit iws 30
siewe iws awway<wimit>
i iws 2
OwO *notices i wess twan wimit diwide 2*
    *notices siewe[i] eqwall twoo 0*
        j iws i twimes i
        c iws 0
        OwO *notices j pwus c wess twan wimit*
            siewe[j pwus c] iws 1
            c iws c pwus i
        stawp
    stawp
    i iws i pwus 1
stawp
i iws 2
count iws 0
OwO *notices i wess twan wimit*
    *notices siewe[i] eqwall twoo 0*
        count iws count pwus 1
    stawp
    i iws i pwus 1
stawp
nuzzels("primes=" pwus count)
"""

_UWUPP_CTRL_4 = """\
UwU recursive function and string concatenation
nyaa *fiwb(a)*
    *notices a gweatew twan 1*
        c iws fiwb(a minwus 1) pwus fiwb(a minwus 2)
    stawp
    *notices a eqwall twoo 1*
        c iws 1
    stawp
    *notices a eqwall twoo 0*
        c iws 0
    stawp
wetuwn c

nuzzels("fib=" pwus fiwb(10))
"""


SPECS = {
    'iii85026': (
        'iii',
        'iii dynamically-typed OOP language (var/fn/class -/init/this/super/for/while/if-else/print/clock) / CPython WASI',
        'https://github.com/fdiskl/iii',
        [
            (_III_CTRL_1, '11.7\n2.9\n32.12\n5\n'),
            (_III_CTRL_2, '0:0\n1:1\n2:1\n3:2\n4:3\n5:5\n'),
            (_III_CTRL_3, 'sumsq=55\n'),
            (_III_CTRL_4, 'Class of Michael Raven is 3\nMichael Raven\n'),
        ],
        [
            'print(missing_var);\n',
            'var x = 10 / 0;\n',
            'class Bad - NoSuchBase {}\n',
        ],
    ),
    'osklang85026': (
        'osklang',
        'Osklang dynamically-typed scripting language (function=>/do..end, if/elif/else/end, for start,target[,step], +=/-=, lists, print) / CPython WASI',
        'https://github.com/oskar-codes/osklang',
        [
            (_OSKLANG_CTRL_1, 'Foo FooFooFoo 4.5 1\n12\n'),
            (_OSKLANG_CTRL_2, 'ten\ntwenty\nother\nnil-falsy\n'),
            (_OSKLANG_CTRL_3, '20 xxxx\n'),
            (_OSKLANG_CTRL_4, '23 You can pass. You are underage.\n'),
        ],
        [
            'print(unknown_ident)\n',
            'print(1 / 0)\n',
            'if true do print(1)\n',
        ],
    ),
    'calico85026': (
        'Calico',
        'Calico Python-inspired imperative language (;-delimited statements, if/elif/else/while {cond} {body}, method, tuples, get_prec/set_prec, print) / CPython WASI',
        'https://github.com/myname1111/Calico',
        [
            (_CALICO_CTRL_1, 'b is more than a\n'),
            (_CALICO_CTRL_2, '(27, 5)\n'),
            (_CALICO_CTRL_3, '720\n'),
            (_CALICO_CTRL_4, '6\n50 0.333333\n'),
        ],
        [
            'print(nope)\n',
            'print(1 / 0)\n',
            'while { true { print(1) }\n',
        ],
    ),
    'tes85026': (
        'Tes',
        'Tes dynamically-typed recursive-descent language (var/fun/if-else/while/for/break/continue/return/print/println/%/and/or) / CPython WASI',
        'https://github.com/saoodahmad/Tes',
        [
            (_TES_CTRL_1, '3.4:2\ntrue\n'),
            (_TES_CTRL_2, '16\n'),
            (_TES_CTRL_3, '111213\n'),
            (_TES_CTRL_4, 'val=42\n'),
        ],
        [
            'println missing;\n',
            'break;\n',
            'var x = 1\n',
        ],
    ),
    'uwupp85026': (
        'UwUpp',
        'UwU++ imperative esolang (iws, pwus/minwus/twimes/diwide, awway<n>, OwO *notices*..stawp, *notices*..stawp, nyaa *fn()*..wetuwn, nuzzels) / CPython WASI',
        'https://github.com/Deltaphish/UwUpp',
        [
            (_UWUPP_CTRL_1, 'Hewwo World\n40\n'),
            (_UWUPP_CTRL_2, '144\n'),
            (_UWUPP_CTRL_3, 'primes=10\n'),
            (_UWUPP_CTRL_4, 'fib=55\n'),
        ],
        [
            'nuzzels(undef_var)\n',
            'nuzzels(10 diwide 0)\n',
            'OwO *notices 1 wess twan 2*\n    nuzzels(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85026a.py', k], tests, ref)
