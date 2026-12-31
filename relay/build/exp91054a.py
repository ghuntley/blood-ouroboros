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


def emit_vipr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('vipr wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main() -> void:\n'
        '    print("'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
    )
    return _make_source(raw, prog, 'vipr91054')


def emit_double_u(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main!() -> int {\n'
        '    printf("%s", "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'doubleu91054')


wrap = {
    'vipr91054': emit_vipr,
    'doubleu91054': emit_double_u,
}


_VIPR_CTRL_1 = """\
const MAX_LIMIT: int = 100

def add(a: int, b: int) -> int:
    return a + b

def main() -> void:
    let x, y: int = 30, 85
    x, y = y, x
    let result: int = add(x, y)
    print("Result:", result)
    if result > MAX_LIMIT:
        print("Large")
    elif result == MAX_LIMIT:
        print("Exact")
    else:
        print("Small")
"""

_VIPR_CTRL_2 = """\
// loop and compound assignment test
/* multi-line
   comment */
def main() -> void:
    let sum: int = 0
    for i: int in range(1, 10, 2):
        sum += i
    print("sum=", sum)
    let c: int = 3
    while c > 0:
        print(c)
        c -= 1
    print(len("vipr"))
"""

_VIPR_CTRL_3 = """\
def main() -> void:
    let nums: int[] = [2, 4]
    append(nums, 6)
    nums[1] = 10
    print(len(nums), ":", nums[0] + nums[1] + nums[2])
    let ok: bool = (3 < 5) and not (false or (2 == 3))
    let tag: char = 'V'
    let half: float = 2.5
    print(ok, "|", tag, "|", half * 2.0)
"""

_VIPR_CTRL_4 = """\
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

def main() -> void:
    let z: int
    let msg: string = "fib="
    let f: int = fib(7)
    print(msg + "ok:", z, f)
"""

_DOUBLEU_CTRL_1 = """\
entity Vector {
    x!: float
    y!: float
    z!: float

    fn squared_magnitude() -> float {
        x * x + y * y + z * z
    }
    fn magnitude() -> float { sqrt(squared_magnitude()) }
    fn dot(other: Vector) -> float {
        self.x * other.x + self.y * other.y + self.z * other.z
    }
}

fn main!() -> int {
    const a = Vector(1.0, 0.0, 0.0)
    const b = Vector(0.0, 1.0, 0.0)
    const c = Vector(3.0, 4.0, 0.0)
    printf("%f\\n", a.dot(b))
    printf("%f\\n", c.magnitude())
    0
}
"""

_DOUBLEU_CTRL_2 = """\
entity Vec2 {
    x!: float
    y!: float
    fn add!(other: Vec2) -> Vec2 { Vec2(self.x + other.x, self.y + other.y) }
    fn mul!(scalar: float) -> Vec2 { Vec2(self.x * scalar, self.y * scalar) }
}

entity Point = Vec2

extend Vec2 {
    fn manhattan!() -> float {
        abs(self.x) + abs(self.y)
    }
}

fn main!() -> int {
    const p: Point = Vec2(1.0, 2.0)
    const v: Vec2 = Vec2(3.0, 4.0)
    const s = p + v
    const w = 2.0 * s
    printf("%.1f,%.1f,%.1f\\n", w.x, w.y, w.manhattan())
    0
}
"""

_DOUBLEU_CTRL_3 = """\
entity Counter {
    value: int
    mut fn increment!() -> int {
        self.value = self.value + 1
        self.value
    }
    fn get!() -> int { self.value }
}

entity Circle {
    radius!: float
}

entity Box {
    radius!: float
    height!: float
}

fn describe(thing: Circle) -> string {
    match thing {
        Circle(r) => "circle",
        _ => "other"
    }
}

fn kind_of(shape: Box) -> string {
    match shape {
        {radius: float, height: float} => "cylinder",
        {radius: float} => "circle",
        _ => "unknown"
    }
}

fn main!() -> int {
    let c = Counter(0)
    c.increment()
    c.increment()
    const maybe = null
    const fallback = maybe ?? 42
    const k = Circle(5.0)
    const b = Box(2.0, 8.0)
    printf("%d:%d:%s:%s\\n", c.get(), fallback, describe(k), kind_of(b))
    0
}
"""

_DOUBLEU_CTRL_4 = """\
exception DivisionByZero

capability Movable = { mut move(float, float) -> unit }

component Collider requires Movable {
    radius!: float
}

entity Player {
    col!: Collider
    pos!: float
    mut fn move!(dx: float, dy: float) -> unit {
        self.pos = self.pos + dx + dy
    }
}

fn divide!(a: float, b: float) -> float {
    if b == 0.0 { throw DivisionByZero }
    ^a / b
}

fn safe(a: float, b: float) -> float {
    try { divide(a, b) }
    catch DivisionByZero { 0.0 }
}

fn main!() -> int {
    let x = 0
    when x > 1 {
        println("x is {x}!")
    }
    x = 1
    x = 3
    x = 3
    x = 5
    let p = Player(Collider(1.0), 0.0)
    p.move(2.5, 1.5)
    printf("%.1f:%.1f\\n", safe(10.0, 0.0), p.pos)
    0
}
"""


SPECS = {
    'vipr91054': (
        'vipr',
        'Vipr statically-typed indentation-based imperative language (def/let/const, arrays, range for-loops, while, if/elif/else, print) / CPython WASI',
        'https://github.com/sa-nafi/vipr',
        [
            (_VIPR_CTRL_1, 'Result:115\nLarge\n'),
            (_VIPR_CTRL_2, 'sum=25\n3\n2\n1\n4\n'),
            (_VIPR_CTRL_3, '3:18\ntrue|V|5\n'),
            (_VIPR_CTRL_4, 'fib=ok:013\n'),
        ],
        [
            'const K: int = 5\ndef main() -> void:\n    K = 6\n',
            'def main() -> void:\n    let n: int = "bad"\n',
            'def main() -> void:\n    if true:\n        let inner: int = 1\n    print(inner)\n',
        ],
    ),
    'doubleu91054': (
        'double-u',
        'double-u entity/capability-oriented language (entity/component/capability/extend, operator desugaring, match, nullable ops, try/catch, when reactive events, printf/println) / CPython WASI',
        'https://github.com/Ggargur/double-u',
        [
            (_DOUBLEU_CTRL_1, '0.000000\n5.000000\n'),
            (_DOUBLEU_CTRL_2, '8.0,12.0,20.0\n'),
            (_DOUBLEU_CTRL_3, '2:42:circle:cylinder\n'),
            (_DOUBLEU_CTRL_4, 'x is 3!\nx is 5!\n0.0:4.0\n'),
        ],
        [
            'entity C {\n    v: int\n    mut fn inc!() -> int {\n        self.v = self.v + 1\n        0\n    }\n}\nfn main!() -> int {\n    const d = C(0)\n    d.inc()\n    0\n}\n',
            'fn main!() -> int {\n    const x = null\n    const y = x!!\n    0\n}\n',
            'capability Movable = { mut move(float) -> unit }\ncomponent Collider requires Movable { r: float }\nentity Rock { c: Collider }\nfn main!() -> int { 0 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91054a.py', k], tests, ref)
