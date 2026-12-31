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


def emit_thicket(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Thicket wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'console.log "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'thicket84016')


def emit_iozide(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('IOzide wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'output("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'iozide84016')


def emit_bread(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'numnums("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    else:
        left, right = raw.split(D)
        prog = 'numnums("' + _escape_c_double(left) + D + _escape_c_double(right) + '", end="")\n'
    return _make_source(raw, prog, 'bread84016')


def emit_fffff(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" println\n'
    else:
        left, right = raw.split(D)
        prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'fffff84016')


wrap = {
    'thicket84016': emit_thicket,
    'iozide84016': emit_iozide,
    'bread84016': emit_bread,
    'fffff84016': emit_fffff,
}


# --- Positive controls ---

_THICKET_CTRL_1 = """\
// Model and class evolution from Thicket README
model Person {
    firstname: string
    name: string
    age: number
}

class person this:Person {
    with Person
    tick: person
} {
    def firstname = this.firstname
    def name = this.name
    def age = this.age
    def tick = person new this with age=(this.age + 1)
}

def p1 = person (Person "John" "Doe" 42)
def p2 = p1.tick
console.log p2.age
console.log p2.firstname
"""

_THICKET_CTRL_2 = """\
model Person {
    firstname: string
    name: string
    age: number
}

typedef Population = list[Person]

class population this:Population {
    unbox: Population
    (<=): number -> population
    addNew: string -> string -> population
} {
    def unbox = this
    def (<=) age = population for p <- this if p <= age yield p
    def addNew f n = population $ this +: (Person f n 0)
}

def pop0 = population [Person "Ada" "Lovelace" 36, Person "Old" "Timer" 120]
def pop1 = (pop0.addNew "Grace" "Hopper") <= 100
console.log pop1.unbox.length
"""

_THICKET_CTRL_3 = """\
def adapter number2string : number -> string = number::toString

model Message {
    id: number
    text: string
}

def logMessage : Message -> string = m -> $"${m id} - ${m text} (${"a" + 1})"
console.log (logMessage (Message 7 "hello"))
"""

_THICKET_CTRL_4 = """\
def fact : number -> number = n -> if n <= 1 then 1 else n * (fact (n - 1))
def nums = [1, 2, 3, 4, 5]
def sqs = for x <- nums if x > 2 yield x * x
console.log (fact 6)
console.log sqs
"""

_IOZIDE_CTRL_1 = """\
~ Example from IOzide README
let number = num("12");

fn increment(x, amount) {
    x + amount;
}

output(increment(number, 5));
"""

_IOZIDE_CTRL_2 = """\
fn make_acc(start) {
    let total = start;
    fn step(delta) {
        total = total + delta;
        total;
    }
    return step;
}

let acc = make_acc(100);
let tag = "";
if (acc(5) == 105 && true) {
    tag = "ok";
} else {
    tag = "bad";
}
output(tag + ":" + str(acc(10)));
"""

_IOZIDE_CTRL_3 = """\
let arr = [10, 20, 30];
let sum = 0;
for (let i = 0; i < len(arr); i = i + 1) {
    sum = sum + arr[i];
}
let j = 0;
while (j < 5) {
    sum = sum + j;
    j = j + 1;
}
output(sum);
"""

_IOZIDE_CTRL_4 = """\
struct Point {
    x: 0,
    y: 0
}

let p = Point { x: 3, y: 4 };
p.x = p.x * 2;
output(p.x + p.y);
"""

_BREAD_CTRL_1 = """\
numnums("Hello World")

sandwhich classify(n):
    tasty n < 0:
        dingding "neg"
    tastier n == 0:
        dingding "zero"
    tastiest:
        dingding toast(n * 5)

numnums(classify(5))
"""

_BREAD_CTRL_2 = """\
total = 0
toppings i ingredientof slicesof(1, 6):
    tasty i == 3:
        sneakbread
    total = total + i

k = 0
eat bread:
    k = k + 1
    tasty k == 4:
        soggybread
    total = total + k

numnums(total)
"""

_BREAD_CTRL_3 = """\
burmger Bakery:
    sandwhich __init__(self, items):
        self.items = buns(items)

    sandwhich summary(self):
        fn = teleportbread x: x * 3
        vals = [fn(v) toppings v ingredientof self.items]
        dingding toast(longbread(vals)) + ":" + toast(bigbread(vals)) + ":" + toast(smolbread([1, 4]))

b = Bakery((1, 2, 3))
numnums(b.summary())
"""

_BREAD_CTRL_4 = """\
out = []
pokebread:
    facts (1 == 1 nom (2 == 3 mm anythingbut nobread)) nom (2 ingredientof [1, 2, 3])
    val = lackofbread
    tasty val inside lackofbread:
        x = milk("7")
        out.append(toast(x))
        raise nono("boom")
stalebread nono:
    out.append("caught")
stilledible:
    out.append("done")

numnums(":".join(out))
"""

_FFFFF_CTRL_1 = """\
# FizzBuzz up to 15 from fffff README
(
    n 3 % 0 = >three
    n 5 % 0 = >five
    ("fizz" print) three if
    ("buzz" print) five if
    (n print) three five or not if
    "" println
) >!print_num

1 >n
(print_num n 1 + >n) 15 repeat
"""

_FFFFF_CTRL_2 = """\
# OOP Point and Point3 from fffff README
({>class}. @.class.init) >!new
(@.class) >!_

{
    (.{ >x,y }.) >!init
    (.x) >!x
    (.y) >!y
    ({ >self >s
        <s <self.x * >self.x
        <s <self.y * >self.y
    }) >!scale
    (.{
        [<x <y]. println
    }) >!dump
}. >Point

{
    Point >super
    (.{ >z }. super.init) >!init
    (super.x) >!x
    (super.y) >!y
    (.z) >!z
    ({ >self >s
        <s <self super.scale
        <s <self.z * >self.z
    }) >!scale
    (.{
        [<x <y <z]. println
    }) >!dump
}. >Point3

2 3 Point new >p
p.x println
p _.x println
p _.dump
5 p _.scale
p Point.dump

2 3 4 Point3 new >q
q.x println
q _.x println
q _.dump
5 q _.scale
q Point3.dump
q Point.dump
"""

_FFFFF_CTRL_3 = """\
# Stack operations and quotations
(10 20 +) >q
<q call
3 4 swap over + +
+ 5 * 205 - println
"""

_FFFFF_CTRL_4 = """\
# String concatenation and array literals
"hi" [10 20]. + println
"""


SPECS = {
    'thicket84016': (
        'thicket',
        'Thicket lazy strong-typed functional MVC language (model/class/trait/typedef/def/adapter/new..with/for..<-..yield/$/+:/console.log) / CPython WASI',
        'https://github.com/thicket-lang/thicket',
        [
            (_THICKET_CTRL_1, '43\nJohn\n'),
            (_THICKET_CTRL_2, '2\n'),
            (_THICKET_CTRL_3, '7 - hello (a1)\n'),
            (_THICKET_CTRL_4, '720\n[9, 16, 25]\n'),
        ],
        [
            'console.log undefinedVar\n',
            'model Pair {\n    x: number\n    y: number\n}\nconsole.log (new (Pair 1 2) with missing=3).x\n',
            'model Broken {\n    x: number\n',
        ],
    ),
    'iozide84016': (
        'IOzide',
        'IOzide dynamically-typed scripting language (~ comments/let/fn implicit return & closures/if-else/while/for/structs/num/output) / CPython WASI',
        'https://github.com/bl4ckkdev/IOzide',
        [
            (_IOZIDE_CTRL_1, '17\n'),
            (_IOZIDE_CTRL_2, 'ok:115\n'),
            (_IOZIDE_CTRL_3, '70\n'),
            (_IOZIDE_CTRL_4, '10\n'),
        ],
        [
            'output(missing_var);\n',
            'fn add2(a, b) {\n    a + b;\n}\noutput(add2(1));\n',
            'let x = num("not_a_number");\n',
        ],
    ),
    'bread84016': (
        'bread',
        'Bread esoteric language (.brr) with 57 bread-themed keywords/builtins (numnums/burmger/sandwhich/tasty/toppings/eat/dingding/slicesof/longbread) / CPython WASI',
        'https://github.com/judev1/bread',
        [
            (_BREAD_CTRL_1, 'Hello World\n25\n'),
            (_BREAD_CTRL_2, '18\n'),
            (_BREAD_CTRL_3, '3:9:1\n'),
            (_BREAD_CTRL_4, '7:caught:done\n'),
        ],
        [
            'if True:\n    print("nope")\n',
            'numnums(len([1, 2, 3]))\n',
            'facts 1 == 2\n',
        ],
    ),
    'fffff84016': (
        'fffff',
        'fffff stack-based concatenative language (# comments/quotations/>!name/>var/<var/{...}./.{...}./[...]./@/super/if/repeat/print/println) / CPython WASI',
        'https://github.com/kaya3/fffff',
        [
            (_FFFFF_CTRL_1, '1\n2\nfizz\n4\nbuzz\nfizz\n7\n8\nfizz\nbuzz\n11\nfizz\n13\n14\nfizzbuzz\n'),
            (_FFFFF_CTRL_2, '2\n2\n[2, 3]\n[10, 15]\n2\n2\n[2, 3, 4]\n[10, 15, 20]\n[10, 15]\n'),
            (_FFFFF_CTRL_3, '0\n'),
            (_FFFFF_CTRL_4, 'hi[10, 20]\n'),
        ],
        [
            'println\n',
            '(1 2 +\n',
            'nonexistent_word println\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84016a.py', k], tests, ref)
