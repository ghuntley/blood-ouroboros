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


def emit_zetscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ZetScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Console::outln("{0}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'zetscript84038')


def emit_uyghurscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'command "' + _escape_c_double(left) + D + _escape_c_double(right) + '" write\n'
    return _make_source(raw, prog, 'uyghurscript84038')


def emit_ramp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'fun main() {\n    io.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'ramp84038')


def emit_chenlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'chenlang84038')


def emit_lotus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Console.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lotuslang84038')


def emit_zoya(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'fn main() -> String {\n    "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n}\n'
    return _make_source(raw, prog, 'zoya84038')


def emit_sundalang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sundanase_Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'sundalang84038')


wrap = {
    'zetscript84038': emit_zetscript,
    'uyghurscript84038': emit_uyghurscript,
    'ramp84038': emit_ramp,
    'chenlang84038': emit_chenlang,
    'lotuslang84038': emit_lotus,
    'zoya84038': emit_zoya,
    'sundalang84038': emit_sundalang,
}


# --- Positive controls ---

_ZET_CTRL_1 = """\
var n_entity = 1;
class Entity {
    var __id__ = 0;
    const MAX_ENTITIES = 10;
    static isEntityDead(_entity) {
        return _entity.health == 0;
    }
    static _nequ(_e1, _e2) {
        return _e1.id != _e2.id;
    }
    constructor(_name = "unknown", _health = 0) {
        this.name = _name
        this.__id__ = n_entity++;
        this.setHealth(_health);
    }
    update() {
        Console::outln("From Entity")
    }
    id {
        _get() {
            return this.__id__;
        }
    }
}
function Entity::setHealth(_health) {
    this.health = _health;
}
class Player extends Entity {
    constructor() {
        super("Player", 10);
    }
    update() {
        super();
        Console::outln("From player")
    }
}
var p = new Player();
var e = new Entity();
Console::outln("max={0} id={1} name={2} dead={3}", Entity::MAX_ENTITIES, p.id, p.name, Entity::isEntityDead(p));
p.update();
if (p != e) {
    Console::outln("distinct");
}
"""

_ZET_CTRL_2 = """\
var sum = 0;
for (var j = 0; j < 5; j++) {
    switch (j) {
    case 0:
    case 1:
        sum += 1;
        break;
    case 2:
        sum += 10;
    default:
        sum += 2;
        break;
    }
}
var k = 1;
do {
    k *= 3;
} while (k < 20);
Console::outln("sum={0} k={1}", sum, k);
"""

_ZET_CTRL_3 = """\
var obj = { a: 4, b: 9, xs: [2, 3, 5] };
var prod = 1;
for (var v in obj.xs) {
    prod *= v;
}
function fib(n) {
    if (n <= 1) { return n; }
    return fib(n - 1) + fib(n - 2);
}
Console::outln("{0}:{1}:{2}", obj.a + obj.b, prod, fib(7));
"""

_ZET_CTRL_4 = """\
const LIMIT = 4;
var i = 0;
var out = "";
while (i < LIMIT) {
    if (i == 2) {
        i++;
        continue;
    }
    out += i;
    i++;
}
Console::outln(out);
"""

_UYG_CTRL_1 = """\
worker f variable x y content
    variable t value 0 made
    t = x + y
    result t returned
finish
worker f with 14 28 applied and r received
command r write
command "\\n" write
"""

_UYG_CTRL_2 = """\
worker make content
    variable r value 0 made
    worker inner variable a content
        r = r + a
        result r returned
    finish
    result inner returned
finish
worker make applied and fn1 received
worker fn1 with 11 applied and a1 received
worker fn1 with 11 applied and a2 received
command a1 write
command "," write
command a2 write
command "\\n" write
"""

_UYG_CTRL_3 = """\
assister X variable x content
    @-.x = x
finish
worker @X.test content
    command "X:" write
    command @-.x write
    command " " write
finish
creator Y variable y content
    creator X with "ax" applied
    @-.y = y
finish
worker @Y.test content
    worker @X.test applied
    command "Y:" write
    command @-.y write
    command "\\n" write
finish
creator Y with "ay" applied and r received
worker @r.test applied
if r ! X then
    command "ok\\n" write
finish
"""

_UYG_CTRL_4 = """\
variable x value empty made
examine
    x = 3 / 0
finish and e received
if "2" ? 2 then
    command "bad\\n" write
elif (10 ! num) & ("abc" ! "b") then
    command "ok:" write
    if e then
        command "err\\n" write
    finish
finish
"""

_RAMP_CTRL_1 = """\
enum color { RED GREEN BLUE }
type struct Point { Int32 x, Int32 y }
fun add(a: Int32, b: Int32) { a + b }
fun main() {
    p = Point.new(10, 20)
    c = color.RED
    if c == color.RED {
        io.write("sum=" + add(p.x, p.y) + "\\n")
    } else {
        io.write("no\\n")
    }
}
"""

_RAMP_CTRL_2 = """\
fun main() {
    nums = [1, 2, 3]
    nums2 = nums.push(4)
    last = nums2.pop()
    io.write(nums[0] + ":" + nums.length + ":" + last + "\\n")
}
"""

_RAMP_CTRL_3 = """\
fun fib(n: Int32) {
    if n <= 1 {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
}
fun main() {
    i: Int32 = 0
    acc: Int32 = 0
    while i < 6 {
        acc = acc + fib(i)
        i = i + 1
    }
    io.write("acc=" + acc + "\\n")
}
"""

_RAMP_CTRL_4 = """\
fun classify(x: Int32) {
    if x > 0 && x < 10 || x == 42 {
        "in"
    } else if not (x == 0) {
        "out"
    } else {
        "zero"
    }
}
fun main() {
    io.write(classify(42) + "," + classify(0) + "," + classify(-5) + "\\n")
}
"""

_CHEN_CTRL_1 = """\
let io = import("stdlib/io")
let a = 10
let tag = if a > 5 { "Greater" } else { "Smaller" }
def add(x, y) { x + y }
io.println(tag + ":" + add(17, 25))
"""

_CHEN_CTRL_2 = """\
def fib(n) {
    if n <= 1 { n } else { fib(n - 1) + fib(n - 2) }
}
println(fib(10))
"""

_CHEN_CTRL_3 = """\
let i = 1
let total = 0
for i <= 6 {
    i = i + 1
    if i == 3 { continue }
    if i > 5 { break }
    total = total + i
}
println(total)
"""

_CHEN_CTRL_4 = """\
let person = ${ name: "Alice", age: 25 }
person.age = 26
let key = "name"
println(person[key] + ":" + person.age)
"""

_LOTUS_CTRL_1 = """\
fn quicksort(arr) {
    if len(arr) <= 1 { return arr }
    let pivot = arr[0]
    mut less = []
    mut greater = []
    for i in range(1, len(arr)) {
        if arr[i] <= pivot {
            less = push(less, arr[i])
        } else {
            greater = push(greater, arr[i])
        }
    }
    mut result = quicksort(less)
    result = push(result, pivot)
    for item in quicksort(greater) {
        result = push(result, item)
    }
    return result
}
print("Sorted:", str(quicksort([38, 27, 43, 3, 9, 82, 10])))
"""

_LOTUS_CTRL_2 = """\
class Animal {
    fn init(self, name) {
        self.name = name
    }
    fn speak(self) {
        return self.name + " sound"
    }
}
class Dog extends Animal {
    fn speak(self) {
        return self.name + " barks"
    }
}
let d = Dog("Rex")
print(d.speak())
"""

_LOTUS_CTRL_3 = """\
fn make_counter() {
    mut count = 0
    return fn() {
        count = count + 1
        return count
    }
}
let c = make_counter()
print(c(), c(), c())
"""

_LOTUS_CTRL_4 = """\
mut nums = [10, 20, 30]
nums[0] = 99
let m = {"k": 7}
print(nums[-1], nums[0], m["k"], Math.sqrt(16.0))
"""

_ZOYA_CTRL_1 = """\
struct Point { x: Int, y: Int }
impl Point {
    fn new(x: Int, y: Int) -> Point {
        Point { x, y }
    }
    fn distance(self) -> Float {
        let squared = self.x * self.x + self.y * self.y;
        squared.to_float().sqrt()
    }
}
fn main() -> String {
    let p = Point::new(3, 4);
    $"dist={p.distance()}\n"
}
"""

_ZOYA_CTRL_2 = """\
enum Option { None, Some(Int) }
fn describe(opt: Option) -> String {
    match opt {
        Option::None => "nothing",
        Option::Some(0) => "zero",
        Option::Some(n) => n.to_string(),
    }
}
fn main() -> String {
    let a = describe(Option::None);
    let b = describe(Option::Some(0));
    let c = describe(Option::Some(42));
    $"{a},{b},{c}\n"
}
"""

_ZOYA_CTRL_3 = """\
fn main() -> String {
    let xs = [1, 2, 3];
    let ys = [0, ..xs, 4];
    let total = match ys {
        [first, .., last] => first + last,
        _ => 0,
    };
    let doubled = ys.map(|x| x * 2).filter(|x| x > 4);
    $"total={total} len={doubled.len()}\n"
}
"""

_ZOYA_CTRL_4 = """\
fn swap((a, b): (Int, Int)) -> (Int, Int) (b, a)
fn main() -> String {
    let (x, y) = swap((10, 25));
    let s = "  hello  ".trim().to_uppercase();
    $"{s}:{x}:{y}\n"
}
"""

_SUNDA_CTRL_1 = """\
a = 6
b = 2
PRINT (a + b) * b
PRINT a - b * b
PRINT a * b ^ b
PRINT a % (a / b)
"""

_SUNDA_CTRL_2 = """\
a = 6
y = "true"
n = "false"
UPAMI a == 6 TERAS PRINT y HENTEU PRINT n
UPAMI a != 6 TERAS PRINT y HENTEU PRINT n
"""

_SUNDA_CTRL_3 = """\
FUN loop() -> KAHATUR i = 0 KANGGO 4 TERAS PRINT i
loop()
"""

_SUNDA_CTRL_4 = """\
# Sundanase comparisons and functions
FUN greet() -> PRINT "Wilujeng"
greet()
PRINT 7 > 5
PRINT 5 >= 10
"""


SPECS = {
    'zetscript84038': (
        'zetscript',
        'ZetScript JS-like OOP scripting language (var/const/class/extends/super/static/metamethods/switch/for-in/Console::outln) / CPython WASI',
        'https://github.com/jespa007/zetscript',
        [
            (_ZET_CTRL_1, 'max=10 id=1 name=Player dead=false\nFrom Entity\nFrom player\ndistinct\n'),
            (_ZET_CTRL_2, 'sum=18 k=27\n'),
            (_ZET_CTRL_3, '13:30:13\n'),
            (_ZET_CTRL_4, '013\n'),
        ],
        [
            'const X = 1;\nX = 2;\n',
            'Console::outln(missing_var);\n',
            'var s = "unterminated;\n',
        ],
    ),
    'uyghurscript84038': (
        'UyghurScript',
        'UyghurScript English-grammar structured scripting language (variable-value-made/if-elif-else/while/speaded/worker/appeal/lambda/examine/assister/creator) / CPython WASI',
        'https://github.com/Atypicalim/UyghurScript',
        [
            (_UYG_CTRL_1, '42\n'),
            (_UYG_CTRL_2, '11,22\n'),
            (_UYG_CTRL_3, 'X:ax Y:ay\nok\n'),
            (_UYG_CTRL_4, 'ok:err\n'),
        ],
        [
            'variable n value num made\nn = "bad"\n',
            'command unknown_var write\n',
            'if right then\ncommand "no_finish"\n',
        ],
    ),
    'ramp84038': (
        'Ramp',
        'StingrayPL conditionally statically typed BEAM-style language (fun/type struct/enum/if-else/while/arrays/push-pop/io.write) / CPython WASI',
        'https://github.com/Volatur/Ramp',
        [
            (_RAMP_CTRL_1, 'sum=30\n'),
            (_RAMP_CTRL_2, '1:3:4\n'),
            (_RAMP_CTRL_3, 'acc=12\n'),
            (_RAMP_CTRL_4, 'in,zero,out\n'),
        ],
        [
            'fun main() {\n    x: Int32 = "wrong"\n}\n',
            'fun helper() { io.write("no main") }\n',
            'fun main() {\n    io.write(missing)\n}\n',
        ],
    ),
    'chenlang84038': (
        'chen_lang',
        'chen_lang expression-oriented dynamic language (let/def/if-else exprs/for/break-continue/object literals ${}/print-println/import) / CPython WASI',
        'https://github.com/zuisong/chen_lang',
        [
            (_CHEN_CTRL_1, 'Greater:42\n'),
            (_CHEN_CTRL_2, '55\n'),
            (_CHEN_CTRL_3, '11\n'),
            (_CHEN_CTRL_4, 'Alice:26\n'),
        ],
        [
            'x = 10\nprintln(x)\n',
            'def f(a, b) { a + b }\nprintln(f(1))\n',
            'println(10 / 0)\n',
        ],
    ),
    'lotuslang84038': (
        'lotus-lang',
        'Lotus expression-oriented language (let-mut/fn-closures/class-extends/if-else/while/for-in/arrays-maps/Math-Console/print) / CPython WASI',
        'https://github.com/HilthonTT/lotus-lang',
        [
            (_LOTUS_CTRL_1, 'Sorted: [3, 9, 10, 27, 38, 43, 82]\n'),
            (_LOTUS_CTRL_2, 'Rex barks\n'),
            (_LOTUS_CTRL_3, '1 2 3\n'),
            (_LOTUS_CTRL_4, '30 99 7 4.0\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'let xs = [1, 2]\nxs[0] = 9\n',
            'print(unknown_name)\n',
        ],
    ),
    'zoya84038': (
        'zoya',
        'Zoya strongly-typed functional language (fn/struct/enum/impl/match/lambdas/spread/$"" interpolation/++ concat/naming rules) / CPython WASI',
        'https://github.com/tchak/zoya',
        [
            (_ZOYA_CTRL_1, 'dist=5.0\n'),
            (_ZOYA_CTRL_2, 'nothing,zero,42\n'),
            (_ZOYA_CTRL_3, 'total=4 len=2\n'),
            (_ZOYA_CTRL_4, 'HELLO:25:10\n'),
        ],
        [
            'fn badName() -> Int { 1 }\nfn main() -> Int { badName() }\n',
            'fn main() -> Int { 1 + "oops" }\n',
            'fn main() -> Int { "not_an_int" }\n',
        ],
    ),
    'sundalang84038': (
        'Sundanase_Language',
        'Sundanase_Language Sundanese-keyword imperative language (UPAMI-TERAS-HENTEU/KAHATUR-KANGGO-TERAS/FUN->/PRINT/^) / CPython WASI',
        'https://github.com/manabil/Sundanase_Language',
        [
            (_SUNDA_CTRL_1, '16\n2\n24\n0\n'),
            (_SUNDA_CTRL_2, 'true\nfalse\n'),
            (_SUNDA_CTRL_3, '0\n1\n2\n3\n'),
            (_SUNDA_CTRL_4, 'Wilujeng\ntrue\nfalse\n'),
        ],
        [
            'PRINT 1 + "bad"\n',
            'PRINT missing_var\n',
            'KAHATUR i = "a" KANGGO 3 TERAS PRINT i\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84038a.py', k], tests, ref)
