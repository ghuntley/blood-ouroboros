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


def _escape_vole_str(s):
    return _escape_c_double(s).replace('{', '{{').replace('}', '}}')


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


# --- Wrappers ---

def emit_scriban(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '{{ "' + _escape_c_double(left) + D + _escape_c_double(right) + '" }}'
    return _make_source(raw, prog, 'scriban84000')


def emit_cfl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'main = "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'cfl84000')


def emit_jupiter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "'" + left.replace("'", "''") + D + right.replace("'", "''") + "' print\n"
    return _make_source(raw, prog, 'jupiter84000')


def emit_hql(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" | target(stdout, Text)\n'
    return _make_source(raw, prog, 'hql84000')


def emit_snuk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Snuk print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'snuk84000')


def emit_vole(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vole println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'func main() {\n    println("' + _escape_vole_str(left) + D + _escape_vole_str(right) + '")\n}\n'
    return _make_source(raw, prog, 'vole84000')


def emit_notar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '__out("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'notar84000')


wrap = {
    'scriban84000': emit_scriban,
    'cfl84000': emit_cfl,
    'jupiter84000': emit_jupiter,
    'hql84000': emit_hql,
    'snuk84000': emit_snuk,
    'vole84000': emit_vole,
    'notar84000': emit_notar,
}


# --- Positive & Negative Controls ---

_SCRIBAN_CTRL_1 = """\
{{
products = [
  {name: "tea", price: 4, desc: "green loose leaf tea"},
  {name: "mug", price: 12, desc: "ceramic travel mug"}
]
-}}
<ul>{{ for p in products }}[{{ p.name | string.capitalize }}:{{ p.price }}:{{ p.desc | string.truncate 10 }}]{{ end }}</ul>"""

_SCRIBAN_CTRL_2 = """\
{{
func fib(n)
  if n <= 1
    ret n
  end
  ret fib(n - 1) + fib(n - 2)
end
xs = [1, 2, 3, 4]
-}}
{{ fib(7) }}|{{ xs | array.size }}|{{ "hello" | string.upcase }}"""

_SCRIBAN_CTRL_3 = """\
{{
total = 0
i = 1
while i <= 5
  if i == 3
    i = i + 1
    continue
  end
  total = total + i
  i = i + 1
end
obj = {a: 10, b: null}
-}}
{{ total }}:{{ obj.b ?? 99 }}:{{ obj?.missing ?? "ok" }}"""

_SCRIBAN_CTRL_4 = """\
{{
func tag(s)
  ret "<" + s + ">"
end
wrap tag
  "core"
end
-}}"""

_CFL_CTRL_1 = """\
split x xs l r = case xs of
      []       -> (l, r)
    | (y : ys) -> let (l', r') = split x ys l r in if y <= x
        then (y : l', r')
        else (l', y : r');

quicksort x = case x of
      []       -> []
    | (y : ys) -> let (l, r) = split y ys [] []
        in quicksort l ++ y : quicksort r;

main = quicksort [5, 1, 4, 2, 3]"""

_CFL_CTRL_2 = """\
g a = if a then 5 else 4;
f b = b == 5;
main = f . g $ true"""

_CFL_CTRL_3 = """\
letrec_add x y = let f a b = if a == 0 then b else f (a - 1) (b + 1) in f x y;
main = 'a' : "bc" ++ (if letrec_add 3 4 == 7 then "!" else "?")"""

_CFL_CTRL_4 = """\
pair_sum (x, y) = x + y;
main = let (a, b) = (19, 23) in pair_sum (a, b)"""

_JUPITER_CTRL_1 = """\
"Map block over dynamic array"
numbers := {1, 2, 3}.
doubled := numbers map: [ :number | number * 2 ].
(doubled == {2, 4, 6}) ifTrue: [ 'ok' print ] ifFalse: [ 'bad' print ]."""

_JUPITER_CTRL_2 = """\
"Decimal arithmetic avoiding 0.30000000000000004 and Point @ addition"
a := 0.1 + 0.2.
p := (1 @ 2) + (3 @ 4).
((a == 0.3) & (p x == 4) & (p y == 6)) ifTrue: [ p asString print ]."""

_JUPITER_CTRL_3 = """\
"Fold / inject:into: over array"
sum := {10, 20, 30, 40} inject: 0 into: [ :acc :n | acc + n ].
sum print."""

_JUPITER_CTRL_4 = """\
"Prototype cloning and immutable update"
base := Object clone with: 'x' value: 7.
ext := base with: 'y' value: 9.
((ext at: 'x') + (ext at: 'y')) print."""

_HQL_CTRL_1 = """\
type Book { title : String, year : Int, rating : Int }

books = [
    Book(title = "Dune", year = 1965, rating = 5),
    Book(title = "Emma", year = 1815, rating = 3),
    Book(title = "Beloved", year = 1987, rating = 4)
]

books
| filter(b => b.rating >= 4)
| sort(b => b.title)
| map(b => b.title)"""

_HQL_CTRL_2 = """\
type Circle { radius : Float }
type Rect { width : Float, height : Float }

trait Shape {
    fn area(self) : Float
    fn describe(self) : String = fmt("area {}", self.area())
}

impl Shape for Circle {
    fn area(self) : Float = 3.0f * self.radius * self.radius
}

impl Shape for Rect {
    fn area(self) : Float = self.width * self.height
}

fn total<T : Shape>(shapes: List<T>) : Float = shapes | map(s => s.area()) | sum

[Circle(radius = 1.0f).describe(), str(total([Rect(width = 2.0f, height = 3.0f)]))]"""

_HQL_CTRL_3 = """\
fn parse(text: String) : Result<Int, String> = match text.to_int() {
    some(n) => ok(n),
    none => err(fmt("not a number: {}", text))
}

results = ["4", "x", "15"] | map(parse)
{
    total: results | oks() | sum,
    rejected: results | errs(),
    fallback: parse("x").unwrap_or(0)
}"""

_HQL_CTRL_4 = """\
type Book { title : String, author : String, pages : Int }
type Author { id : String, name : String }
type Row { author : String, pages : Int }

books = [
    Book(title = "Dune", author = "herbert", pages = 412),
    Book(title = "Emma", author = "austen", pages = 474),
    Book(title = "Persuasion", author = "austen", pages = 249)
]
authors = [
    Author(id = "herbert", name = "Frank Herbert"),
    Author(id = "austen", name = "Jane Austen")
]

books
| join(authors, left = b => b.author, right = a => a.id,
       into = (b, a) => Row(author = a.name, pages = b.pages))
| group(by = r => r.author)
| map(g => {author: g.key, books: g.items | size, pages: g.items | map(r => r.pages) | sum})"""

_SNUK_CTRL_1 = """\
fn make_adder(n) { fn(x) { x + n } }
var add5 = make_adder(5)
print add5(3)
"""

_SNUK_CTRL_2 = """\
type Point {
    var x: float = 0.0
    var y: float = 0.0
    fn to_string() { "(" + x + ", " + y + ")" }
    fn set_x(x) { self.x = x }
}
var p = type Point { x: 3.0; y: 4.0 }
p.set_x(10.0)
print p.to_string()
"""

_SNUK_CTRL_3 = """\
extend int {
    fn is_even() { self % 2 == 0 }
}
var x = 10
var early = {
    if x > 5 { break x * 2 }
    x + 1
}
print early, 10.is_even(), "hello".get(start=1, len=3)
"""

_SNUK_CTRL_4 = """\
var sum = 0
for var i = 1; i <= 5; i += 1 {
    sum += i
}
var fv = 0
var res = for {
    fv += 1
    if fv >= 4 { break fv * 10 }
}
print sum, res
"""

_VOLE_CTRL_1 = """\
interface Scorable {
    func score() -> i64
    func label() -> string
}

class Player {
    name: string,
    wins: i64,
    losses: i64,
}

extend Player with Scorable {
    func score() -> i64    { return self.wins * 3 - self.losses }
    func label() -> string { return "{self.name}: {self.score()} pts" }
}

func leaderboard<T: Scorable>(players: [T]) -> [string] {
    return players
        .filter(p => p.score() > 0)
        .map(p => p.label())
        .collect()
}

func main() {
    let squad = [
        Player { name: "Alice", wins: 10, losses: 2 },
        Player { name: "Bob",   wins: 4,  losses: 8 },
        Player { name: "Carol", wins: 7,  losses: 1 },
    ]
    for line in leaderboard(squad) {
        println(line)
    }
}
"""

_VOLE_CTRL_2 = """\
func fib(n: i64) -> i64 {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

func main() {
    println("fib7={fib(7)}")
}
"""

_VOLE_CTRL_3 = """\
class Counter {
    val: i64,
}

extend Counter {
    func step(d: i64) -> i64 {
        return self.val + d
    }
}

func main() {
    let c = Counter { val: 35 }
    println("sum={c.step(7)}")
}
"""

_VOLE_CTRL_4 = """\
func main() {
    let nums = [2, 5, 8, 11]
    let out = nums.filter(n => n > 4).map(n => n * 2).collect()
    for v in out {
        println("v={v}")
    }
}
"""

_NOTAR_CTRL_1 = """\
func print(text){
    __out(text, "\\n");
}
var x = 10;
x += 5;
x *= 2;
print(x);
"""

_NOTAR_CTRL_2 = """\
var value = 10;
func addTo(x, delta){
    x += delta;
}
addTo(&value, 32);
__out(value);
"""

_NOTAR_CTRL_3 = """\
var player = {
    name: "Alice",
    scores: [10, 20, 30]
};
player.scores[1] = 25;
var i = 0;
var total = 0;
while(i < 3){
    total += player.scores[i];
    i += 1;
}
__out(player.name, ":", total);
"""

_NOTAR_CTRL_4 = """\
var pi: fix = 3;
var n = __cast(0, "25");
var s = __cast("", pi + n);
__out("res=", s);
"""


SPECS = {
    'scriban84000': (
        'scriban',
        'Scriban scripting & templating language ({{...}}/func/if-else-end/for-in-end/while-end/pipes/objects/arrays) / CPython WASI',
        'https://github.com/scriban/scriban',
        [
            (_SCRIBAN_CTRL_1, '<ul>[Tea:4:green l...][Mug:12:ceramic...]</ul>'),
            (_SCRIBAN_CTRL_2, '13|4|HELLO'),
            (_SCRIBAN_CTRL_3, '12:99:ok'),
            (_SCRIBAN_CTRL_4, '<core>'),
        ],
        [
            '{{ x = 1 + }}',
            '{{ if true }}missing end',
            '{{ unknown_ident }}',
        ],
    ),
    'cfl84000': (
        'cfl',
        'cfl statically-typed functional language (HM type inference/function->/let/case-of/tuples/lists/strings/$/.) / CPython WASI',
        'https://github.com/burz/cfl',
        [
            (_CFL_CTRL_1, '[1, 2, 3, 4, 5]'),
            (_CFL_CTRL_2, 'true'),
            (_CFL_CTRL_3, 'abc!'),
            (_CFL_CTRL_4, '42'),
        ],
        [
            'main = 1 + true',
            'helper x = x + 1',
            'main = missing_var',
        ],
    ),
    'jupiter84000': (
        'Jupiter',
        'Jupiter Smalltalk/Self-inspired dynamic OO prototype language (Decimal/arrays/blocks/:= immutable locals/messages/print) / CPython WASI',
        'https://github.com/davidarias/Jupiter',
        [
            (_JUPITER_CTRL_1, 'ok'),
            (_JUPITER_CTRL_2, '4@6'),
            (_JUPITER_CTRL_3, '100'),
            (_JUPITER_CTRL_4, '16'),
        ],
        [
            'a := 1. a := 2.',
            'unknownVar print.',
            "'unterminated",
        ],
    ),
    'hql84000': (
        'hql',
        'HQL strongly-typed expression & query pipeline language (type/DataContract/trait/impl/fn/match/Option/Result/| pipes) / CPython WASI',
        'https://github.com/ewiger/hql',
        [
            (_HQL_CTRL_1, '["Beloved", "Dune"]'),
            (_HQL_CTRL_2, '["area 3.0", "6.0"]'),
            (_HQL_CTRL_3, '{total: 19, rejected: ["not a number: x"], fallback: 0}'),
            (_HQL_CTRL_4, '[{author: "Frank Herbert", books: 1, pages: 412}, {author: "Jane Austen", books: 2, pages: 723}]'),
        ],
        [
            'fn bad(x: Int) : String = x\nbad(1)',
            '42 + "nope"',
            'type User : DataContract = { name: String, require name != "" }\n[{name: ""}] | User',
        ],
    ),
    'snuk84000': (
        'Snuk',
        'Snuk gradually-typed scripting language (var/const/type/interface/extend/fn/expression blocks/break-val/loops/print) / CPython WASI',
        'https://github.com/kshku/Snuk',
        [
            (_SNUK_CTRL_1, '8\n'),
            (_SNUK_CTRL_2, '(10.0, 4.0)\n'),
            (_SNUK_CTRL_3, '20 true ell\n'),
            (_SNUK_CTRL_4, '15 40\n'),
        ],
        [
            'var b: int = 10\nb = "hello"\nprint b',
            'const M = 10\nM = 20\nprint M',
            'print undefined_var',
        ],
    ),
    'vole84000': (
        'vole',
        'Vole statically-typed language (interface/class/extend-with/generics/func/let/=> lambdas/.filter-.map-.collect/println) / CPython WASI',
        'https://github.com/pprice/vole',
        [
            (_VOLE_CTRL_1, 'Alice: 28 pts\nBob: 4 pts\nCarol: 20 pts\n'),
            (_VOLE_CTRL_2, 'fib7=13\n'),
            (_VOLE_CTRL_3, 'sum=42\n'),
            (_VOLE_CTRL_4, 'v=10\nv=16\nv=22\n'),
        ],
        [
            'interface I { func m() -> i64 }\nclass C { x: i64 }\nextend C with I {}\nfunc main() {}',
            'func main() { let x: i64 = "bad" }',
            'func helper() {}',
        ],
    ),
    'notar84000': (
        'Notar',
        'Notar (NTR) dynamically-typed imperative language (var/: fix/: pure/func/& pass-by-ref/arrays/objects/if/while/__out/__cast) / CPython WASI',
        'https://github.com/Doctor-Syntax/Notar',
        [
            (_NOTAR_CTRL_1, '30\n'),
            (_NOTAR_CTRL_2, '42'),
            (_NOTAR_CTRL_3, 'Alice:65'),
            (_NOTAR_CTRL_4, 'res=28'),
        ],
        [
            'var pi: fix = 3;\npi = 4;',
            'var score: pure = 10;\nscore = "high";',
            '__out(missing_var);',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84000a.py', k], tests, ref)
