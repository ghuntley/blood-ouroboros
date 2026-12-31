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


def _escape_nomen_str(s):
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
        elif c == '\0':
            out.append('\\0')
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


def emit_nomen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import System\n\npub func main = () {\n    Console.write("'
        + _escape_nomen_str(left)
        + D
        + _escape_nomen_str(right)
        + '")\n}\n'
    )
    return _make_source(raw, prog, 'nomen90004')


wrap = {
    'nomen90004': emit_nomen,
}


_NOMEN_CTRL_1 = """\
import System

func sum = (...int numbers, out int) {
    var total = 0
    for i of 0..numbers.length {
        total += numbers.at(i)
    }
    return total
}

func greet = (string name = "world", string greeting = "Hello", out string) {
    return "\\{greeting}, \\{name}!"
}

func classify = (int x, out string) {
    return switch {
        case x > 100 -> "big"
        case x > 10 -> "medium"
        case _ -> "small"
    }
}

pub func main = () {
    Console.write_line("\\{sum(1, 2, 3, 4)}")
    Console.write_line(greet())
    Console.write_line(greet(greeting = "Hi", name = "Ada"))
    Console.write_line("\\{classify(150)}|\\{classify(25)}|\\{classify(5)}")
}
"""

_NOMEN_CTRL_2 = """\
import System

pub struct Point: Equatable, Stringable {
    pub var int x
    pub var int y

    pub func translate = (ref self, int dx, int dy) {
        self.x = self.x + dx
        self.y = self.y + dy
    }

    func #op_add = (self, Point other, out Point) {
        return Point(self.x + other.x, self.y + other.y)
    }
}

extend struct Point {
    pub func manhattan = (self, out int) {
        return self.x + self.y
    }
}

pub enum Shape {
    case circle(int radius)
    case rect(int width, int height)
}

func describe = (Shape s, out string) {
    return match s {
        case .rect(w, h) && w == h -> "square:\\{w}"
        case .rect(w, h) -> "\\{w}x\\{h}"
        case .circle(r) -> match r {
            case 0..10 -> "small:\\{r}"
            else -> "large:\\{r}"
        }
    }
}

pub func main = () {
    var p = Point(1, 2)
    p.translate(2, 3)
    const q = p + Point(1, 1)
    Console.write_line("\\{q.to_string()} eq=\\{q == Point(4, 6)} m=\\{q.manhattan()}")
    Console.write_line(describe(Shape.rect(5, 5)))
    Console.write_line(describe(Shape.circle(7)))
    Console.write_line(describe(Shape.circle(12)))
}
"""

_NOMEN_CTRL_3 = """\
import System

struct Profile {
    var int score
}

func find = (int id, out Profile?) {
    if id == 1 {
        return Profile(7)
    }
    return null
}

func score_of = (int id, out int) {
    const p = find(id) ?? return -1
    return p.score
}

error FetchError {
    case notfound
}

func fetch = (string url, out int ! FetchError) {
    if url == "" {
        return .notfound
    }
    return 42
}

func reload = (string url, out int ! FetchError) {
    return fetch(url)! + 1
}

func apply = (func (int, out int) mapper, int value, out int) {
    return mapper(value)
}

pub func main = () {
    const base = 10
    var func (int, out int) add_base = (x) => x + base
    const a = find(2)?.score ?? 0
    const b = score_of(1)
    const c = score_of(9)
    const d = try fetch("") catch {
        case .notfound -> -2
    }
    const e = reload("ok") !! 0
    var acc = 0
    var y = 1
    while y <= 4; y += 1 {
        acc += y
    }
    Console.write("\\{a},\\{b},\\{c},\\{d},\\{e},\\{apply(add_base, 5)},\\{acc}\\n")
}
"""

_NOMEN_CTRL_4 = """\
import System

struct Counter {
    readonly count = 0

    func bump = (ref self, out: self.count += 1) {
        self.count = self.count + 1
    }
}

struct Layout {
    var grow = 0
    var shrink = 0
}

func get_person = (int id, out [string, int]) {
    return ["Andrew", id + 100]
}

pub func main = () {
    var c = Counter()
    c.bump()
    c.bump()
    const Layout big = [ .. Layout(), grow = 2, shrink = 3 ]
    var [pname, page] = get_person(12)
    var nums = [1, 2] * 2 + [5]
    nums.set(1, 99)
    const multiline =
        "L1
        "L2
    Console.write_line("c=\\{c.count} L=\\{big.grow}:\\{big.shrink} \\{pname}=\\{page} n=\\{nums.at(1)}:\\{nums.length}")
    Console.write_line(multiline)
}
"""


SPECS = {
    'nomen90004': (
        'nomen',
        'Nomen statically-typed ownership language (let/var/const, func/out/=>, struct/mv/trait/extend, enum/error/match, ?/??, !/!!, Console.write) / CPython WASI',
        'https://github.com/andrewjk/nomen',
        [
            (_NOMEN_CTRL_1, '10\nHello, world!\nHi, Ada!\nbig|medium|small\n'),
            (_NOMEN_CTRL_2, 'Point(x=4, y=6) eq=true m=10\nsquare:5\nsmall:7\nlarge:12\n'),
            (_NOMEN_CTRL_3, '0,7,-1,-2,43,15,10\n'),
            (_NOMEN_CTRL_4, 'c=2 L=2:3 Andrew=112 n=99:5\nL1\nL2\n'),
        ],
        [
            'import System\npub func main = () {\n    const x = 5\n    x = 6\n}\n',
            'import System\nfunc restricted = (int x: x > 5) {\n    Console.write("\\{x}")\n}\npub func main = () {\n    restricted(2)\n}\n',
            'import System\npub func main = () {\n    var int x = null\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90004a.py', k], tests, ref)
