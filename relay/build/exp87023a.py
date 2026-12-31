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


def emit_attalambda(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '#lang attalambda\n'
        '(stdout "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'attalambda87023')


def emit_cylixin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '@write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cylixin87023')


def emit_parallaxold(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('parallax-old println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() -> Result<(), Error> = {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")?\n'
        '};\n'
    )
    return _make_source(raw, prog, 'parallaxold87023')


def emit_rizm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rizm print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'rizm87023')


wrap = {
    'attalambda87023': emit_attalambda,
    'cylixin87023': emit_cylixin,
    'parallaxold87023': emit_parallaxold,
    'rizm87023': emit_rizm,
}


# --- Positive controls & negative checks ---

_ATTA_CTRL_1 = """\
#lang attalambda
; Exact rationals, recursion, and list processing
(rec sum xs =
  (if (is-nil xs)
      0
      (add (head xs) (sum (tail xs)))))
(print (sum (list 1 2 3)))
(stdout " ")
(print (add -7/3 1/6))
(stdout "\\n")
"""

_ATTA_CTRL_2 = """\
#lang attalambda
; System F / F-omega polymorphism, Option, and partial application
(def at-seven =
  (type-lambda (b)
    (lambda ((: inject (-> Rat b))) (inject 7))))
(def singleton (: n Rat) = (list n))
(def present (: n Rat) = (some n))
(print ((type-apply at-seven (List Rat)) singleton))
(print ((type-apply at-seven (Option Rat)) present))
(stdout "\\n")
"""

_ATTA_CTRL_3 = """\
#lang attalambda
; Hygienic syntax-rules macros and quasiquotation
(define-syntax bind-one
  (syntax-rules () ((_ (x value) body) (let ((x value)) body))))
(def n = 2)
(print (let ((x 20)) (bind-one (x (add x 1)) (add x 2))))
(stdout " ")
(print `(1 ,n ,@(list 3 4)))
(stdout " ")
(print '(add 1 2))
(stdout "\\n")
"""

_ATTA_CTRL_4 = """\
#lang attalambda
; Curried lambdas, closures, and explicit exit(0)
(def make-adder = (lambda (a b) (add a b)))
(def add10 = (make-adder 10))
(print (add10 32))
(stdout "\\n")
(exit 0)
(stdout "unreachable\\n")
"""

_CYL_CTRL_1 = """\
// Functions, explicit block terminators, and @-prefixed calls
fun add(a: int, b: int): int then
    return a + b;
endfun

var result: int = @add(3, 7);
@writeln(result);

var total: int = 0;
for i from 0 to 5 then
    total += i;
endfor

if total > 12 then
    @writeln("big");
elif total > 5 then
    @writeln("Sum is big!");
else
    @writeln("small");
endif
"""

_CYL_CTRL_2 = """\
// Arrays, element assignment, while loop, break and continue
var nums: arr<int> = [10, 20, 30];
nums[1] = 99;
@writeln(nums[1]);

var k: int = 0;
var acc: int = 0;
while k < 10 then
    k += 1;
    if k == 3 then
        continue;
    endif
    if k == 6 then
        break;
    endif
    acc += k;
endwhile
@write("acc=", acc, "\\n");
"""

_CYL_CTRL_3 = """\
// Recursion and boolean expressions
fun fact(n: int): int then
    if n <= 1 then
        return 1;
    endif
    return n * @fact(n - 1);
endfun

var ok: bool = true && !false;
if ok && @fact(5) == 120 then
    @writeln("fact5=120");
endif
"""

_CYL_CTRL_4 = """\
/* Block comment, float arithmetic, and multi-arg @write */
var x: float = 1.5;
var y: float = 2.5;
@write("sum=");
@writeln(x + y);
"""

_PLX_CTRL_1 = """\
// Structs, impl methods, closures, and array map/filter
struct Point {
    x: f64,
    pub y: f64
}

impl Point {
    pub fn new(x: f64, y: f64) -> Self = {
        Point { x, y }
    };

    pub fn sum(self) -> f64 = self.x + self.y;
}

fn main() -> Result<(), Error> = {
    let p = Point::new(3, 4);
    let xs = [1, -2, 3, 4];
    let pos = xs.filter(|x| => x > 0).map(|x| => x * 2);
    println(format("sum={} pos={}", p.sum(), pos))?
};
"""

_PLX_CTRL_2 = """\
// Enums, pattern matching, ? propagation, and effect sequencing ->
fn divide(x: i32, y: i32) -> Result<i32, Error> = {
    if y == 0 then
        Err(Error::DivideByZero)
    else
        Ok(x / y)
};

fn compute() -> Result<i32, Error> = {
    let a = divide(20, 4)?;
    let b = divide(15, 3)?;
    Ok(a + b)
};

fn main() -> Result<(), Error> = {
    let res = match compute() {
        Ok(v) => v * 2,
        Err(_) => -1
    };
    println("first")? ->
    println(format("res={}", res))?
};
"""

_PLX_CTRL_3 = """\
// Generic lambdas, Option matching, and tuples
fn first_or(opt: Option<i32>, fallback: i32) -> i32 = match opt {
    Some(x) => x * 3,
    None => fallback
};

fn main() -> Result<(), Error> = {
    let pair = (first_or(Some(7), 0), first_or(None, 9));
    let id = <T>|x: T| => x;
    println(format("{} {}", id(pair.0), pair.1))?
};
"""

_PLX_CTRL_4 = """\
// Raw strings and multi-line blocks
fn main() -> Result<(), Error> = {
    let s = r#"raw "text" \\here"#;
    println(s)?
};
"""

_RIZM_CTRL_1 = """\
# Arithmetic precedence and string delimiters
print('hello world');
print("hello world");
print(((50 - 5*6)/4)**2);
"""

_RIZM_CTRL_2 = """\
# Conditionals, while loop, and for range loops
int b = 1;
if(b) {
    print("b is non-zero!");
} else {
    print("b is zero!");
}

int a = 1;
int wsum = 0;
while(a < 5) {
    wsum += a;
    a += 1;
}
print(wsum);

int fsum = 0;
for x in (1:10:3) {
    fsum += x;
}
print(fsum);
"""

_RIZM_CTRL_3 = """\
# Recursive function, nested function, and anonymous lambda (: $1 ...)
def fact(n) {
    if(n < 2) { return 1; } else { return n * fact(n - 1); }
}

def hypot(a, b) {
    def square(x) {
        return x**2;
    }
    def int sqrt = (: $1 ** 0.5);
    return sqrt(square(a) + square(b));
}

print(fact(6));
print(hypot(3, 4));
"""

_RIZM_CTRL_4 = """\
# Break, continue, and compound assignment
int total = 0;
for i in (1:10) {
    if(i == 2) { continue; }
    if(i == 6) { break; }
    total += i;
}
print(total);
"""


SPECS = {
    'attalambda87023': (
        'attalambda',
        'AttaLambda pure curried lambda calculus Lisp with exact Rationals, List/Option, System F/F-omega, hygienic syntax-rules macros, quasiquote, stdout/print/exit / CPython WASI',
        'https://github.com/kserrec/attalambda',
        [
            (_ATTA_CTRL_1, '6 -13/6\n'),
            (_ATTA_CTRL_2, '[7]SOME(7)\n'),
            (_ATTA_CTRL_3, '23 [1, 2, 3, 4] [SYMBOL("add"), 1, 2]\n'),
            (_ATTA_CTRL_4, '42\n'),
        ],
        [
            '(stdout "missing #lang header\\n")\n',
            '#lang attalambda\n(print (head (list)))\n',
            '#lang attalambda\n(exit 2)\n',
        ],
    ),
    'cylixin87023': (
        'cylixin',
        'Cylixin explicit-terminator imperative language (fun/endfun, if/elif/else/endif, for-from-to/endfor, while/endwhile, @-prefixed calls, arrays, @write/@writeln) / CPython WASI',
        'https://github.com/cylixin/cylixin',
        [
            (_CYL_CTRL_1, '10\nSum is big!\n'),
            (_CYL_CTRL_2, '99\nacc=12\n'),
            (_CYL_CTRL_3, 'fact5=120\n'),
            (_CYL_CTRL_4, 'sum=4.0\n'),
        ],
        [
            'writeln("missing @ prefix");\n',
            'break;\n',
            'if true then\n    @writeln("missing endif");\n',
        ],
    ),
    'parallaxold87023': (
        'parallax-old',
        'Parallax-old functional/systems language (fn = expr, struct/enum/impl, pattern match, |x| => closures, -> sequencing, ? error propagation, format/println) / CPython WASI',
        'https://github.com/Var1377/parallax-old',
        [
            (_PLX_CTRL_1, 'sum=7 pos=[2, 6, 8]\n'),
            (_PLX_CTRL_2, 'first\nres=20\n'),
            (_PLX_CTRL_3, '21 9\n'),
            (_PLX_CTRL_4, 'raw "text" \\here\n'),
        ],
        [
            'fn helper() -> i32 = 1;\n',
            'fn main() -> Result<(), Error> = { println(unknown_var)? };\n',
            'fn main() -> Result<(), Error> = { let x = 1 / 0; Ok(()) };\n',
        ],
    ),
    'rizm87023': (
        'Rizm',
        'Rizm Python-inspired C-braced language (# comments, **, int/def, if/else, while, for in (start:stop[:step]), nested def, (: $1 ...) lambdas, print) / CPython WASI',
        'https://github.com/aalachi/Rizm',
        [
            (_RIZM_CTRL_1, 'hello world\nhello world\n25\n'),
            (_RIZM_CTRL_2, 'b is non-zero!\n10\n12\n'),
            (_RIZM_CTRL_3, '720\n5.0\n'),
            (_RIZM_CTRL_4, '13\n'),
        ],
        [
            'return 1;\n',
            'print(undefined_var);\n',
            'print(10 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87023a.py', k], tests, ref)
