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


def emit_nikium(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nikium wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'nikium82063')


def emit_panalang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pana wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'imprimir("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'panalang82063')


def emit_compilercourse(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'void main()\n'
        '{\n'
        '    print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '}\n'
    )
    return _make_source(raw, prog, 'compilercourse82063')


def emit_maar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Maar wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = (
        'fn main() {\n'
        '    print("' + el + D + er + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'maar82063')


def emit_vashlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vash wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'vashlang82063')


def emit_sahajcore(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SahajCore wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'sahajcore82063')


wrap = {
    'nikium82063': emit_nikium,
    'panalang82063': emit_panalang,
    'compilercourse82063': emit_compilercourse,
    'maar82063': emit_maar,
    'vashlang82063': emit_vashlang,
    'sahajcore82063': emit_sahajcore,
}


# --- Positive controls & negative checks ---

_NIKIUM_CTRL_1 = """\
struct Node {
    value: i64,
    tag: str
}

y:i64 = 20;
stack_obj = Node(12, "stk");
p* ptr = new Node(40, "heap");
ptr->value = ptr->value + y + stack_obj.value;

sum:i64 = 0;
for (i = 0; i < 4; i++) {
    sum += i;
}

hash = {"api": "v1", "turbo": true};
print ptr->value;
print stack_obj.tag;
print sum;
print hash["api"];
"""

_NIKIUM_CTRL_2 = """\
load "math.nik";
load "stringutils";
load "arrayutils";

xs = [3, 1, 4, 2];
print Upper("nikium");
print Repeat("ha", 3);
print Clamp(15, 0, 10);
print Pow(2, 5);
print Sum(xs);
print IndexOf(xs, 4);
print Reverse(xs);
"""

_NIKIUM_CTRL_3 = """\
fn fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

payload = json_stringify({"lang": "Nikium", "ver": 1});
obj = json_parse(payload);
bits = (3 << 3) >> 1;
ok = (1 < 2) && (5 > 2 || 0 == 1);
print fact(6);
print obj["lang"];
print bits;
print ok;
print ARGV;
"""

_PANA_CTRL_1 = """\
var a = 15 + 0b1111;
var h = 0xffff;
var o = 0o10;
var ok = verdad - 1;
si falso == 0 && ok == 0 {
    imprimir("ok:", cadena(a), " ", cadena(h), " ", cadena(o));
} sino {
    imprimir("no");
}
imprimir("hola" * 2);
imprimir([1, 2, 3] > [1, 2]);
"""

_PANA_CTRL_2 = """\
var a = [0, 1, 2];
var b = a;
b[1] = "hola mundo";
var d = {"juan": 20, "ana": 30};
d["ana"] = nulo;
var acc = 0;
para i en rango(6) {
    si i == 2 { continuar; }
    si i == 5 { romper; }
    acc += i;
}
imprimir(a[1]);
imprimir(longitud(d), " ", tipo(a), " ", cadena(acc));
"""

_PANA_CTRL_3 = """\
var sumar = fn(x, y) {
    var extra = 2;
    x + y + extra;
}

fn resta(x, y) {
    x - y;
}

var total = sumar(1, 2) * resta(8, 3);
var s = "  Pana  ";
imprimir(total);
imprimir(s.recortar().mayusculas().invertir());
"""

_CC_CTRL_1 = """\
int factorial(int n)
{
    int returnValue;
    if (n == 1)
    {
        returnValue = 1;
    }
    else
    {
        returnValue = n * factorial(n - 1);
    }
    return returnValue;
}

void main()
{
    print "The factorial of 9 is ";
    println factorial(9);
}
"""

_CC_CTRL_2 = """\
void main()
{
    int i = 1;
    int sum = 0;
    boolean flag = true;
    while (i <= 5 && flag)
    {
        sum = sum + i;
        i = i + 1;
    }
    if (sum == 15 || !flag)
    {
        print "sum=" + "15 ";
    }
    else
    {
        print "bad ";
    }
    println sum;
}
"""

_CC_CTRL_3 = """\
int gcd(int a, int b)
{
    while (b != 0)
    {
        int t = a % b;
        a = b;
        b = t;
    }
    return a;
}

void main()
{
    float x = 2.5;
    float y = 1.5;
    println gcd(84, 30);
    println x + y;
}
"""

_MAAR_CTRL_1 = """\
fn parse_port(text: Text) -> Int or Text {
    let port = text.to_int() else {
        fail "`{text}` is not a number"
    }
    if port < 1 or port > 65_535 {
        fail "{port} is not a valid port"
    }
    return port
}

fn main() {
    let p1 = parse_port("eighty") else 8080
    let p2 = parse_port("443") else 80
    print("Using port {p1} and {p2}")
}
"""

_MAAR_CTRL_2 = """\
enum Shape {
    circle(radius: Float)
    rectangle(width: Float, height: Float)
}

interface Priced {
    fn price(self) -> Int
}

struct Book is Priced {
    title: Text
    cost: Int

    fn price(self) -> Int {
        return self.cost
    }
}

fn area(shape: Shape) -> Int {
    match shape {
        circle(radius) => return 3 * radius * radius
        rectangle(width, height) => return width * height
    }
}

fn total<T is Priced>(items: List<T>) -> Int {
    var sum = 0
    for item in items {
        sum += item.price()
    }
    return sum
}

fn main() {
    print(area(Shape.rectangle(width: 3, height: 4)))
    print(total([Book(title: "Dune", cost: 9), Book(title: "Emma", cost: 7)]))
}
"""

_MAAR_CTRL_3 = """\
fn sum(numbers: List<Int>) -> Int {
    var total = 0
    for n in numbers {
        total += n
    }
    return total
}

fn bump(edit val: Int, delta: Int) {
    val += delta
}

fn consume(take msg: Text) -> Text {
    return msg
}

fn main() {
    let january = [12, 30, 18]
    let february = [25, 9, 31]
    together {
        let first = sum(january)
        let second = sum(february)
    }
    var score = 10
    bump(edit score, 5)
    let label = "Total"
    let moved = consume(take label)
    print("{moved}: {first + second} score={score}")
}
"""

_VASH_CTRL_1 = """\
type Product {
    name: text
    price: float
    stock: int = 0

    fn value() -> float {
        return price * float(stock)
    }
}

fn parse_price(t: text) -> float fails {
    var p = float(t, else: -1.0)
    if p < 0.0 {
        fail "not a price: {t}"
    }
    return p
}

fn save(report: text) -> bool {
    use files
    return write_file("report.txt", report)
}

var products = [Product(name: "apple", price: 4.5, stock: 30), Product(name: "pear", price: 6.0, stock: 12)]
products.add(Product(name: "banana", price: try parse_price("9.75"), stock: 25))
products.sort(by: fn(a, b) => a.value() > b.value())
print("top:", products[1].name)
print("saved:", save("ok"))
"""

_VASH_CTRL_2 = """\
var total = 0
parallel repeat i from 1 to 10 {
    total = total + i % 4
}
var x = float("nope", else: 42.5)
arena {
    if total is 15 and x > 40.0 {
        print("sum={total} x={x}")
    } else {
        print("bad")
    }
}
"""

_VASH_CTRL_3 = """\
fn fact(n: int) -> int {
    if n <= 1 {
        return 1
    }
    return n * fact(n - 1)
}

fn roundtrip(k: text, v: text) -> text {
    use files
    write_file(k, v)
    return read_file(k)
}

print(fact(5), roundtrip("memo.txt", "vash-ok"))
"""

_SAHAJ_CTRL_1 = """\
fn fib(n) {
    if n < 2 { return n }
    return fib(n - 1) + fib(n - 2)
}

let i = 0
while i < 7 {
    print("fib(" + str(i) + ") = " + str(fib(i)))
    i = i + 1
}
"""

_SAHAJ_CTRL_2 = """\
fn makeAdder(k) {
    return fn(x) { return x + k }
}

let add5 = makeAdder(5)
let xs = [10, 20]
push(xs, add5(25))
let cfg = {"mode": "fast", "count": len(xs)}
cfg["count"] = cfg["count"] + 1
print(xs)
print(cfg["mode"], cfg["count"], keys(cfg))
"""

_SAHAJ_CTRL_3 = """\
let n = 0
let sum = 0
while n < 10 {
    n = n + 1
    if n == 3 { continue }
    if n == 8 { break }
    sum = sum + n
}
if sum == 25 && type(sum) == "number" {
    print("ok", sum)
} else {
    print("fail")
}
"""


SPECS = {
    'nikium82063': (
        'Nikium',
        'Nikium Pratt-parsed scripting/systems language (obj.prop vs ptr->prop/new/type annotations/for-loopEnv/json/stdlib/print) / CPython WASI',
        'https://github.com/NKS01X/Nikium',
        [
            (_NIKIUM_CTRL_1, '72\nstk\n6\nv1\n'),
            (_NIKIUM_CTRL_2, 'NIKIUM\nhahaha\n10\n32\n10\n2\n[2, 4, 1, 3]\n'),
            (_NIKIUM_CTRL_3, '720\nNikium\n12\ntrue\n[]\n'),
        ],
        [
            'struct Box { x: i64 }\nb = Box(5);\nprint b->x;\n',
            'y:i64 = "not_an_int";\nprint y;\n',
        ],
    ),
    'panalang82063': (
        'pana-lang',
        'Pana Spanish-keyword interpreted language (var/si/sino/mientras/para en rango/fn/verdad/falso/nulo/ref lists & dicts/imprimir) / CPython WASI',
        'https://github.com/Stolkerve/pana-lang',
        [
            (_PANA_CTRL_1, 'ok:30 65535 8\nholahola\nverdad\n'),
            (_PANA_CTRL_2, 'hola mundo\n2 lista 8\n'),
            (_PANA_CTRL_3, '25\nANAP\n'),
        ],
        [
            'x = 42;\nimprimir(x);\n',
            'romper;\n',
        ],
    ),
    'compilercourse82063': (
        'compiler-course',
        'Statically-typed C-like educational language with string type (int/boolean/float/char/void main/if-else/while/recursion/print/println) / CPython WASI',
        'https://github.com/phucnm/compiler-course',
        [
            (_CC_CTRL_1, 'The factorial of 9 is 362880\n'),
            (_CC_CTRL_2, 'sum=15 15\n'),
            (_CC_CTRL_3, '6\n4.0\n'),
        ],
        [
            'void main() {\n    int x;\n    x = "bad";\n}\n',
            'int helper(int a) {\n    return a + 1;\n}\n',
        ],
    ),
    'maar82063': (
        'maar',
        'Maar ownership/borrowing systems language (let/var/show/edit/take/enum/match exhaustiveness/struct/interface/generics/fail-else/together/print) / CPython WASI',
        'https://github.com/YouLikeJazzzzzz/maar',
        [
            (_MAAR_CTRL_1, 'Using port 8080 and 443\n'),
            (_MAAR_CTRL_2, '12\n16\n'),
            (_MAAR_CTRL_3, 'Total: 125 score=15\n'),
        ],
        [
            'fn sink(take s: Text) -> Text {\n    return s\n}\nfn main() {\n    let a = "hi"\n    sink(take a)\n    print(a)\n}\n',
            'enum Color { red blue }\nfn main() {\n    let c = Color.red()\n    match c {\n        red => print("r")\n    }\n}\n',
        ],
    ),
    'vashlang82063': (
        'vash-lang',
        'Vash compiled language (type/fn fails/try/else:/parallel repeat/use files permission checking/is/list sort lambda/interpolation/print) / CPython WASI',
        'https://github.com/alihaktanaras-collab/vash-lang',
        [
            (_VASH_CTRL_1, 'top: apple\nsaved: true\n'),
            (_VASH_CTRL_2, 'sum=15 x=42.5\n'),
            (_VASH_CTRL_3, '120 vash-ok\n'),
        ],
        [
            'fn save_bad(t: text) -> bool {\n    return write_file("x.txt", t)\n}\nprint(save_bad("hi"))\n',
            'fn parse_num(t: text) -> float fails {\n    fail "bad"\n}\nprint(try parse_num("abc"))\n',
        ],
    ),
    'sahajcore82063': (
        'SahajCore',
        'SahajCore minimalist self-hosting dynamic language (let/fn/closures/recursion/if-else/while/lists/dicts/str/print) / CPython WASI',
        'https://github.com/sayan9168/SahajCore',
        [
            (_SAHAJ_CTRL_1, 'fib(0) = 0\nfib(1) = 1\nfib(2) = 1\nfib(3) = 2\nfib(4) = 3\nfib(5) = 5\nfib(6) = 8\n'),
            (_SAHAJ_CTRL_2, '[10, 20, 30]\nfast 4 [mode, count]\n'),
            (_SAHAJ_CTRL_3, 'ok 25\n'),
        ],
        [
            'x = 10\nprint(x)\n',
            'let n = 5\nprint(n(1))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82063a.py', k], tests, ref)
