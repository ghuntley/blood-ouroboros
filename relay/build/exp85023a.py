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


def emit_rei(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('REI wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'rei85023')


def emit_kaitscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('KaitScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'kaitscript85023')


def emit_gocalc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('gocalc wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'gocalc85023')


wrap = {
    'rei85023': emit_rei,
    'kaitscript85023': emit_kaitscript,
    'gocalc85023': emit_gocalc,
}


# --- Positive controls & negative checks ---

_REI_CTRL_1 = """\
// Classes, inheritance, static method, and constructor chaining
class Person {
    init(name, age) {
        this.name = name;
        this.age = age;
    }

    greet() {
        println "Hello, I'm " + this.name;
    }
}

class Student < Person {
    init(name, age, school) {
        base.init(name, age);
        this.school = school;
    }

    study() {
        println this.name + " is studying at " + this.school;
    }

    static create(name, school) {
        return Student(name, 20, school);
    }
}

let student = Student.create("Alice", "University");
student.greet();
student.study();
"""

_REI_CTRL_2 = """\
/* Closures, recursion, and std/math module */
use std/math as Math;

fn make_adder(base_v) {
    fn add_fn(x) {
        return base_v + x;
    }
    return add_fn;
}

fn fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

let add5 = make_adder(5);
println "add5=" + add5(7) + ",fact5=" + fact(5) + ",pow=" + Math.pow(2, 10);
"""

_REI_CTRL_3 = """\
// Loops (while, for, loop/break) and arrays
let sum = 0;
for (let i = 1; i <= 5; i = i + 1) {
    sum = sum + i;
}

let k = 1;
let prod = 1;
while (k <= 4) {
    prod = prod * k;
    k = k + 1;
}

let arr = [10, 20];
arr.push(30);
let idx = 0;
loop {
    if (idx >= arr.len()) {
        break;
    }
    sum = sum + arr[idx];
    idx = idx + 1;
}
println "sum=" + sum + ",prod=" + prod;
"""

_REI_CTRL_4 = """\
// Error handling with do/fail and logical expressions
let ok = true;
let x = 12;
do {
    if (ok && x > 10) {
        let bad = x / 0;
        println bad;
    }
} fail {
    println "recovered:" + (x * 3 - 4);
}
"""

_KAIT_CTRL_1 = """\
# Typed variables, conditionals (if/elif/else), and string equality
num a = 1
num b = 2
num c = 0
if a > b {
    c = a
} elif a == b {
    c = a + b
} else {
    c = b * 10
}

text tag = "alice"
text res = ""
if tag != "bob" {
    res = "ok"
}
print(res + ":" + str(c))
"""

_KAIT_CTRL_2 = """\
# Definite loop (from..to) and indefinite loop with break
num sum = 0
loop i from 1 to 5 {
    sum = sum + i
}

num acc = 0
loop k {
    acc = acc + k
    if acc > 20 {
        break
    }
}
print("sum=" + str(sum) + ",acc=" + str(acc))
"""

_KAIT_CTRL_3 = """\
# Typed functions, arrays, and type conversions
function triple(num n) num {
    return n * 3
}

function createNames() text[] {
    text names[] = ["bob", "alice"]
    return names
}

text list[] = createNames()
num total = triple(int("7")) + len(list)
print(list[1] + ":" + str(total))
"""

_KAIT_CTRL_4 = """\
# Recursive function and array element mutation
function fib(num n) num {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

num nums[] = [1, 2, 3]
nums[1] = fib(7)
print(str(nums[0] + nums[1] + nums[2]))
"""

_GOCALC_CTRL_1 = """\
; Basic arithmetic, variadic print, and variables
(set x (+ 3 2 10))
(set y (- (* x 4) (/ 25 5)))
(print "Hello world" "!" " y=" y " rem=" (% 29 6))
"""

_GOCALC_CTRL_2 = """\
; Recursive factorial and fibonacci via define and if
(define (fact n)
  (if (<= n 1)
    1
    (* n (fact (- n 1)))))

(define (fib n)
  (if (< n 2)
    n
    (+ (fib (- n 1)) (fib (- n 2)))))

(print "fact6=" (fact 6) " fib8=" (fib 8))
"""

_GOCALC_CTRL_3 = """\
; Logical operators, comparisons, and switch-case branching
(define (classify n)
  (switch-case n
    (1 "one")
    (2 "two")
    (else "other")))

(set a 15)
(set b 10)
(if (and (> a b) (<> a 0))
  (print (classify 2) ":" (classify 9))
  (print "nope"))
"""

_GOCALC_CTRL_4 = """\
; Blank-line print and nested arithmetic expressions
(print)
(print "sum=" (+ 1 2 3 4 5))
"""


SPECS = {
    'rei85023': (
        'REI',
        'REI dynamically-typed scripting language (let/fn/class/inheritance/if/while/for/loop/do-fail/std-math/println) / CPython WASI',
        'https://github.com/zyneaa/REI',
        [
            (_REI_CTRL_1, "Hello, I'm Alice\nAlice is studying at University\n"),
            (_REI_CTRL_2, 'add5=12,fact5=120,pow=1024\n'),
            (_REI_CTRL_3, 'sum=75,prod=24\n'),
            (_REI_CTRL_4, 'recovered:32\n'),
        ],
        [
            'println missing_var;\n',
            'let x = 10\n',
            'println 10 / 0;\n',
        ],
    ),
    'kaitscript85023': (
        'KaitScript',
        'KaitScript statically-typed brace-scoped language (num/text/arrays/if-elif-else/loop/function/print/int/str) / CPython WASI',
        'https://github.com/sewelljohnathan/KaitScript',
        [
            (_KAIT_CTRL_1, 'ok:20\n'),
            (_KAIT_CTRL_2, 'sum=15,acc=21\n'),
            (_KAIT_CTRL_3, 'alice:23\n'),
            (_KAIT_CTRL_4, '17\n'),
        ],
        [
            'num x = "not_a_num"\n',
            'print(missing_var)\n',
            'if 1 < 2 {\n    print("unclosed")\n',
        ],
    ),
    'gocalc85023': (
        'gocalc',
        'Calc Lisp-like S-expression language (+ - * / %, and/or, = <> < <= > >=, set, if, switch-case, define, print) / CPython WASI',
        'https://github.com/rthornton128/gocalc',
        [
            (_GOCALC_CTRL_1, 'Hello world! y=55 rem=5\n'),
            (_GOCALC_CTRL_2, 'fact6=720 fib8=21\n'),
            (_GOCALC_CTRL_3, 'two:other\n'),
            (_GOCALC_CTRL_4, '\nsum=15\n'),
        ],
        [
            '(+ 1 2\n',
            '(set x)\n',
            '(/ 10 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85023a.py', k], tests, ref)
