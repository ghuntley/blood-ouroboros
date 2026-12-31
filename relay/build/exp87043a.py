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


def _escape_mita_str(s):
    out = []
    for c in s:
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
        elif c == '\0':
            out.append('\\0')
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


def _mita_chunks(s):
    """Split s into printable/escapable string segments and exotic ctrl chars."""
    out = []
    cur = []
    for c in s:
        o = ord(c)
        if o < 32 or o == 127:
            if c in ('\n', '\t', '\r', '\0'):
                cur.append(c)
            else:
                if cur:
                    out.append(('str', ''.join(cur)))
                    cur = []
                out.append(('chr', o))
        else:
            cur.append(c)
    if cur or not out:
        out.append(('str', ''.join(cur)))
    return out


def emit_mita(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_chunks = _mita_chunks(left)
    r_chunks = _mita_chunks(right)
    if len(l_chunks) == 1 and l_chunks[0][0] == 'str' and len(r_chunks) == 1 and r_chunks[0][0] == 'str':
        prog = '(display "' + _escape_mita_str(left) + D + _escape_mita_str(right) + '")\n'
        return _make_source(raw, prog, 'mita87043')
    forms = []
    for kind, val in l_chunks[:-1]:
        if kind == 'str':
            if val:
                forms.append('(display "' + _escape_mita_str(val) + '")')
        else:
            forms.append('(display #\\x%02x)' % val)
    l_tail = l_chunks[-1][1] if l_chunks[-1][0] == 'str' else ''
    if l_chunks[-1][0] == 'chr':
        forms.append('(display #\\x%02x)' % l_chunks[-1][1])
    r_head = r_chunks[0][1] if r_chunks[0][0] == 'str' else ''
    forms.append('(display "' + _escape_mita_str(l_tail) + D + _escape_mita_str(r_head) + '")')
    if r_chunks[0][0] == 'chr':
        forms.append('(display #\\x%02x)' % r_chunks[0][1])
    for kind, val in r_chunks[1:]:
        if kind == 'str':
            if val:
                forms.append('(display "' + _escape_mita_str(val) + '")')
        else:
            forms.append('(display #\\x%02x)' % val)
    prog = '(in ' + ' '.join(forms) + ')\n'
    return _make_source(raw, prog, 'mita87043')


def emit_easyjs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('easyjs wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print!('" + _escape_js_single(left) + D + _escape_js_single(right) + "')\n"
    return _make_source(raw, prog, 'easyjs87043')


def emit_uad(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('UAD wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'uad87043')


def emit_garbio(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'display("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'garbio87043')


wrap = {
    'mita87043': emit_mita,
    'easyjs87043': emit_easyjs,
    'uad87043': emit_uad,
    'garbio87043': emit_garbio,
}


# --- Positive controls & negative checks ---

_MITA_CTRL_1 = """\
; Pairs, CADR-derived lalalakukucha, rationals, bignums, and format
#| nested #| block |# comment |#
(movo p (upa 'olah 'odomu))
(movo x (lalalakukucha '((1 2) (3 4) ((5 6)) (7 8))))
(movo r (celi (ratio 1 2) (ratio 1 3)))
(movo big (celi (bigint "99999999999999999999") 1))
(display (format "~s ~a ~a ~a~%" p x (number->string r) big))
"""

_MITA_CTRL_2 = """\
; Recursive zidokuzi, named zido, domusi loop, and dalasi case dispatch
(zidokuzi ((fact (muhe (n)
                   (ka (shato n 0) 1 (kuzi n (fact (lata n 1)))))))
  (movo f5 (fact 5))
  (movo acc (zido loop ((i 5) (sum 0))
               (ka (shato i 0) sum (loop (lata i 1) (celi sum i)))))
  (movo tag (dalasi 2
              ((1) 'one)
              ((2 3) 'two-or-three)
              (else 'other)))
  (display (format "~a ~a ~a~%" f5 acc tag)))
"""

_MITA_CTRL_3 = """\
; Pattern matching (tigadala), variadic/keyword muhe, and multiple values
(movo m (tigadala '(1 (2 3))
          ((1 (? inner)) inner)
          (else 'other)))
(movo kw-res ((muhe (a &sama b c) (vector a b c)) 1 &b 2 &c 3))
(zidotiga (((a b) (muhe () (values 4 5))))
  (display (format "~s ~s ~a~%" m kw-res (celi a b))))
"""

_MITA_CTRL_4 = """\
; Hash tables (mitotiga), structs, string ports, and platasi/upano
(movo h (mitotiga))
(mitotigamovo h 'answer 42)
(movo pt (make-struct 'point 1 2))
(struct-set! pt 1 9)
(movo sp (open-output-string))
(write-to sp 1 "x")
(display-to sp "y")
(write-string sp "!")
(movo caught (platasi (err (format "err=~a" err))
               (upano "boom")))
(display (format "~a ~a ~a ~a~%"
           (mitotigamito h 'answer)
           (struct-ref pt 1)
           (get-output-string sp)
           caught))
"""

_EASYJS_CTRL_1 = """\
// Typed recursive fibonacci with implicit return and print!
fn fibonacci(n: int): int {
    if n == 0 {
        0
    } elif n == 1 {
        1
    } else {
        fibonacci(n - 1) + fibonacci(n - 2)
    }
}

native {
    pub fn add(n1: int, n2: int): int {
        n1 + n2
    }
}

const! base = 10
res = add(base, fibonacci(7))
print!(res)
"""

_EASYJS_CTRL_2 = """\
/// Structs with mixins, methods, static methods, and interpolation
struct GreetMixin {
    fn say_hi(self) {
        console.log("Hello, my name is ${self.name}")
    }
}

struct Person[name: string, age: int] with GreetMixin {
    has_job = true

    fn set_name(self, new_name) {
        self.name = new_name
    }

    fn get_name(self) {
        return self.name
    }

    fn static_method() {
        console.log("static ok")
    }
}

p = Person("Jordan", 24)
p.set_name("Julia")
p.say_hi()
Person.static_method()
"""

_EASYJS_CTRL_3 = """\
// Classes with multiple inheritance, pub/private methods, and loops
class A {
    fn __new__(self) {
        @print('A')
    }
    pub fn foo(self) {
        @print('Foo in A')
    }
    fn secret(self) {
        @print('Secret A')
    }
    pub fn call_priv(self) {
        self.secret()
    }
}

class B {
    fn __new__(self) {
        @print('B')
    }
}

class C : [A, B] {
    fn __new__(self) {
        @print('C')
    }
}

c = C()
c.call_priv()
"""

_EASYJS_CTRL_4 = """\
// Anonymous fn, arrays, while/for loops, and compound assignment
mul = fn(x, y): int { x * y }
items = [1, 2, 3]
items.push(4)
total = 0
for v in items {
    total += mul(v, 2)
}
i = 0
while i < 2 {
    total += 1
    i += 1
}
print!(total)
"""

_UAD_CTRL_1 = """\
// Functions, implicit return, structs, and loops
struct Point {
    x: Int,
    y: Int,
}

fn factorial(n: Int): Int {
    if n <= 1 {
        1
    } else {
        n * factorial(n - 1)
    }
}

fn main() {
    let p = Point { x: 10, y: 20 };
    let sum = 0;
    for item in [1, 2, 3, 4] {
        sum = sum + item;
    }
    println(p.x + p.y, factorial(5), sum);
}
"""

_UAD_CTRL_2 = """\
// Enums, match expressions, and conditional expressions
enum Result {
    Ok(Int),
    Err(String),
}

fn handle(result: Result): String {
    match result {
        Result::Ok(value) => if value > 10 { "big" } else { "small" },
        Result::Err(msg) => msg,
    }
}

fn main() {
    println(handle(Result::Ok(42)));
    println(handle(Result::Ok(5)));
    println(handle(Result::Err("bad")));
}
"""

_UAD_CTRL_3 = """\
// Entanglement, string-theory resonance, and musical score DSL
string ThreatField {
    modes {
        severity: Float,
    }
}

score CyberOps {
    tempo: 120,
    track attacker {
        bars 1..4 {
            emit Event { kind: "probe", intensity: 5 };
        }
    }
}

fn main() {
    let sensor_a: Int = 10;
    let sensor_b: Int = 20;
    entangle sensor_a, sensor_b;
    sensor_a = 99;
    println(sensor_a, sensor_b);
}
"""

_UAD_CTRL_4 = """\
// Stdlib string, math, and JSON operations
fn main() {
    let parts = split("a,b,c", ",");
    let joined = join(parts, "-");
    let data = json_parse('{"name": "UAD", "version": 1}');
    println(trim("  ok  "), joined, abs(-7), data["name"]);
}
"""

_GARBIO_CTRL_1 = """\
# Variables, arithmetic, display, and displayln
var a = 10;
var b = 5;
var add = a + b;
var sub = a - b;
var mult = a * b;
var div = a / b;
display("ops=");
display(add);
display(",");
display(sub);
display(",");
display(mult);
display(",");
displayln(div);
"""

_GARBIO_CTRL_2 = """\
# Functions with return type, recursion/calls, and comments
function int add(x, y) {
    return x + y;
};

function greet(name) {
    display("Hello ");
    displayln(name);
};

greet("Alice");
var ans = add(3, 5);
ans = add(ans, 34);
displayln(ans);
"""

_GARBIO_CTRL_3 = """\
# if / elseif / else and logical operators
var x = 15;
var ok = true;
if (not ok or x < 10) {
    displayln("branch1");
} elseif (ok and x >= 15 && (x != 20 || false)) {
    displayln("branch2");
} else {
    displayln("branch3");
}
"""

_GARBIO_CTRL_4 = """\
# while loop and accumulator
var count = 1;
var total = 0;
while (count < 5) {
    display(count);
    total = total + count;
    count = count + 1;
}
display(":");
displayln(total);
"""


SPECS = {
    'mita87043': (
        'mita',
        'MITA Hilichurlian S-expression programming language (plata/ka/dala/in/zido/zidokuzi/domusi/zidodomu/dalasi/tigadala/movo/muhe/sada/platasi/upano/vector/bytes/mitotiga/make-struct/values/display/format/ports) / CPython WASI',
        'https://github.com/mitalang/mita',
        [
            (_MITA_CTRL_1, '(olah . odomu) 5 5/6 100000000000000000000\n'),
            (_MITA_CTRL_2, '120 15 two-or-three\n'),
            (_MITA_CTRL_3, '(2 3) #(1 2 3) 9\n'),
            (_MITA_CTRL_4, '42 9 1 "x"y! err=boom\n'),
        ],
        [
            '(display "unterminated)\n',
            '(celi 1 "not-a-num")\n',
            '(display unknown_var)\n',
            '#| unclosed comment\n(display "bad")\n',
        ],
    ),
    'easyjs87043': (
        'easyjs',
        'EasyJS optionally-typed scripting language (fn, implicit return, if/elif/else, struct..with mixins, class..:[parents], macro/print!/@print/const!, console.log, native{}, ${} interpolation) / CPython WASI',
        'https://github.com/jordan-castro/easyjs',
        [
            (_EASYJS_CTRL_1, '23\n'),
            (_EASYJS_CTRL_2, 'Hello, my name is Julia\nstatic ok\n'),
            (_EASYJS_CTRL_3, 'A\nB\nC\nSecret A\n'),
            (_EASYJS_CTRL_4, '22\n'),
        ],
        [
            'const! x = 1\nx = 2\n',
            'class Secret { fn priv(self) { @print(1) } }\ns = Secret()\ns.priv()\n',
            'print!(undefined_var)\n',
            '/* unterminated comment\nprint!("bad")\n',
        ],
    ),
    'uad87043': (
        'UAD_LANG',
        'UAD statically-typed expression-based language & DSL (fn main, let, struct, enum, match, if/else, while, for..in, entangle, score/track/bars/emit, string/resonance, println, stdlib) / CPython WASI',
        'https://github.com/dennislee928/UAD_LANG',
        [
            (_UAD_CTRL_1, '30 120 10\n'),
            (_UAD_CTRL_2, 'big\nsmall\nbad\n'),
            (_UAD_CTRL_3, '99 99\n'),
            (_UAD_CTRL_4, 'ok a-b-c 7 UAD\n'),
        ],
        [
            'fn helper() { println("no main"); }\n',
            'fn main() { let x = 1 / 0; }\n',
            'fn main() { println(missing_ident); }\n',
            '/* unclosed\nfn main() { println("x"); }\n',
        ],
    ),
    'garbio87043': (
        'Garbio-Programming-Language',
        'Garbio imperative/structured language (var, function [type], return, if/elseif/else, while, display/displayln, arithmetic, comparisons, and/or/not/&&/||, # comments) / CPython WASI',
        'https://github.com/AhmadAzeez999/Garbio-Programming-Language',
        [
            (_GARBIO_CTRL_1, 'ops=15,5,50,2\n'),
            (_GARBIO_CTRL_2, 'Hello Alice\n42\n'),
            (_GARBIO_CTRL_3, 'branch2\n'),
            (_GARBIO_CTRL_4, '1234:10\n'),
        ],
        [
            'display(undeclared_var);\n',
            'var x = 10 + "bad";\n',
            'if (123) { displayln("not bool"); }\n',
            'display("unterminated);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87043a.py', k], tests, ref)
