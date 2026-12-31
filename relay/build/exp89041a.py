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


def _escape_kolay_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
        elif c == '}':
            out.append('\\}')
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


def _escape_single(s):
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
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_novika(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('novika wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "'" + _escape_single(left) + D + _escape_single(right) + "' echo\n"
    return _make_source(raw, prog, 'novika89041')


def emit_kolay(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kolay wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_kolay_double(left) + D + _escape_kolay_double(right) + '")\n'
    return _make_source(raw, prog, 'kolay89041')


def emit_lamo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LamoLanguage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'lamo89041')


wrap = {
    'novika89041': emit_novika,
    'kolay89041': emit_kolay,
    'lamo89041': emit_lamo,
}


_NOVIKA_CTRL_1 = """\
'Hello World' echo
(5 to: 1) product echo
1 to: 15 each: [
  [ [ 15 /? ] 'FizzBuzz'
    [  5 /? ] 'Buzz'
    [  3 /? ] 'Fizz'
  ] choose echo
]
"""

_NOVIKA_CTRL_2 = """\
[ <| swap |> swap ] @: rot
1 2 3 rot echo 2echo
[ 1 2 3 4 | 5 6 7 8 ] |~> [ dup + ] echo
[ 10 20 ] [ + echo ] hydrate
4 [ dup + ] open echo
1 2 [ stack echo ] do
"""

_NOVIKA_CTRL_3 = """\
100 $: x
200 $: y
x y + echo
[ ${ x y } this ] @: newPoint
300 $: x
400 $: y
newPoint $: B
B.x B.y 2echo
2 to: 20 ||-> [ $: n (stack without: [ n /? ]) asStack n ] each: echo
"""


_KOLAY_CTRL_1 = """\
struct Student { name: str, grades: List<int> = [] }

let students = [Student(name: "Ada", grades: [90, 85, 100]), Student(name: "Bob", grades: [40, 55])]

for s in students {
    let average = s.grades.average()
    let result = if average >= 60.0 { "passed" } else { "failed" }
    print("{s.name} {result} with {average.round(1)}")
}
"""

_KOLAY_CTRL_2 = """\
struct User { name: str, age: int = 18 }

let users = [User(name: "Ada", age: 36), User(name: "Lin"), User(name: "Kai", age: 21)]
let adults = users.filter(u => u.age >= 20).map(u => u.name)
print(adults)
print((1..=4).map(n => n * 1_000).parallel_map(n => (0..n).sum()).sum())
"""

_KOLAY_CTRL_3 = """\
let acc = 0
for i in 1..=6 {
    acc = acc + i * i
}
let tag = if acc > 50 { "high" } else { "low" }
print("sum={acc},tag={tag}")
"""


_LAMO_CTRL_1 = """\
struct Player {
    name: string,
    hp: int
}

impl Player {
    fn damage(amount: int) {
        self.hp -= amount
    }
}

trait Shape {
    fn area() -> float
    fn name() -> string
}

struct Circle { r: float }

impl Shape for Circle {
    fn area() -> float { return 3.0 * self.r * self.r }
    fn name() -> string { return "circle" }
}

fn describe<T: Shape>(s: T) -> float {
    return 1.0
}

let hero = Player { name: "Arthur", hp: 100 }
hero.damage(25)
print(hero.hp)
let c = Circle { r: 2.0 }
print(c.area())
print(describe(c))
"""

_LAMO_CTRL_2 = """\
fn pick<T>(a: T, b: T) -> T {
    if (1 < 2) { return a }
    return b
}

struct Stack<T> {
    items: array<T>,
    top: int
}

impl<T> Stack<T> {
    fn push(x: T) {
        self.items.push(x)
        self.top += 1
    }
}

let s: Stack<int> = Stack<int> { items: [], top: 0 }
s.push(10)
s.push(25)
print(s.items[-1])
print(s.top)
print(pick("left", "right"))
print(true)
"""

_LAMO_CTRL_3 = """\
enum Option<T> {
    Some(T),
    None
}

fn classify(o: Option<int>) -> string {
    return match o {
        Some(x) when x > 10 => "big",
        Some(x) => "small",
        None => "none"
    }
}

fn main() {
    let i = 1
    let sum = 0
    while (i <= 5) {
        sum += i
        i += 1
    }
    print(sum)
    print(classify(Some(42)))
    print(classify(Some(3)))
    print(classify(Option::None))
}
"""


SPECS = {
    'novika89041': (
        'novika',
        'Novika free-form moldable block/stack/cursor language ($:/@:/=:, |slice/|~>/<|/|>, obj/--, to:/each:/choose, hydrate/open/do, echo/2echo) / CPython WASI',
        'https://github.com/novika-lang/novika',
        [
            (
                _NOVIKA_CTRL_1,
                'Hello World\n120\n1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (
                _NOVIKA_CTRL_2,
                '1\n2\n3\n[ 1 2 3 4 | 10 12 14 16 ]\n30\n8\n[ ]\n',
            ),
            (
                _NOVIKA_CTRL_3,
                '300\n300\n400\n2\n3\n5\n7\n11\n13\n17\n19\n',
            ),
        ],
        [
            "'unterminated string\n",
            'undefined_novika_word echo\n',
            '[ 1 2\n',
        ],
    ),
    'kolay89041': (
        'kolaylang',
        'Kolay language (struct with defaults, let, lists, .. and ..= ranges, for..in, expression if/else, lambdas =>, .average/.round/.map/.sum, "{expr}" interpolation, print) / CPython WASI',
        'https://github.com/ademcck/kolaylang',
        [
            (_KOLAY_CTRL_1, 'Ada passed with 91.7\nBob failed with 47.5\n'),
            (_KOLAY_CTRL_2, '["Ada", "Kai"]\n14995000\n'),
            (_KOLAY_CTRL_3, 'sum=91,tag=high\n'),
        ],
        [
            'print(missing_kolay_var)\n',
            'print(10 / 0)\n',
            'struct P { x: int }\nlet p = P()\n',
        ],
    ),
    'lamo89041': (
        'LamoLanguage',
        'Lamo language (fn/main, generics <T>, trait/impl constraints, struct/impl with self, enum/match with when guards, negative array indexing, if/while, print) / CPython WASI',
        'https://github.com/LamoLanguage/LamoLanguage',
        [
            (_LAMO_CTRL_1, '75\n12.0\n1.0\n'),
            (_LAMO_CTRL_2, '25\n2\nleft\ntrue\n'),
            (_LAMO_CTRL_3, '15\nbig\nsmall\nnone\n'),
        ],
        [
            'trait Shape { fn area() -> float }\nstruct Square { side: float }\nfn describe<T: Shape>(s: T) -> float { return 1.0 }\ndescribe(Square { side: 3.0 })\n',
            'print(undeclared_lamo_var)\n',
            'fn main() {\n    print(10 / 0)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89041a.py', k], tests, ref)
