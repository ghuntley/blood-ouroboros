"""Build contract for Wave 880 Lane 47 (work/exp880/a47): dAImond-lang."""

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


_DAIMOND_TRANS = {i: f'\\x{i:02x}' for i in list(range(32)) + [127]}
_DAIMOND_TRANS[ord('\\')] = '\\\\'
_DAIMOND_TRANS[ord('"')] = '\\"'
_DAIMOND_TRANS[ord('\n')] = '\\n'
_DAIMOND_TRANS[ord('\r')] = '\\r'
_DAIMOND_TRANS[ord('\t')] = '\\t'
_DAIMOND_TRANS[ord('\0')] = '\\0'
_DAIMOND_TABLE = str.maketrans(_DAIMOND_TRANS)


def _escape_daimond_str(s):
    return s.translate(_DAIMOND_TABLE)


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


def emit_daimond(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern fn printf(fmt: string, ...) -> i32\n'
        'fn main() {\n'
        '    unsafe { printf("%s", "' + _escape_daimond_str(left) + D + _escape_daimond_str(right) + '") }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'daimond88047')


wrap = {
    'daimond88047': emit_daimond,
}


# --- Positive controls & negative checks ---

_DAIMOND_CTRL_1 = """\
-- Module, bindings, numeric bases, generic fn, single-expr fn, f-strings
module hello

fn double(x: int) -> int = x * 2

fn max_of[T](a: T, b: T) -> T {
    if a > b { return a }
    return b
}

fn main() {
    let x = 0xff
    let y: int = 0b1010
    let mut counter = 1_000
    counter += double(y)
    let m = max_of(x, counter)
    let truncated = (260 as u8)
    println(f"x={x} c={counter} max={m} u8={truncated}")
}
"""

_DAIMOND_CTRL_2 = """\
-- Structs, impl, operator overloading, traits, dyn dispatch, region, async/await
struct Point {
    x: int,
    y: int,
}

impl Point {
    fn manhattan(self) -> int {
        return self.x + self.y
    }
    fn translate(self: Point, dx: int, dy: int) -> Point {
        return Point { x: self.x + dx, y: self.y + dy }
    }
    fn add(self, other: Point) -> Point {
        return Point { x: self.x + other.x, y: self.y + other.y }
    }
}

trait Display {
    fn show(self: &Self) -> string
}

impl Display for Point {
    fn show(self: &Self) -> string {
        return f"({self.x}, {self.y})"
    }
}

async fn compute(a: int, b: int) -> int {
    return a + b
}

fn main() {
    let p1 = Point { x: 3, y: 4 }
    let p2 = p1.translate(7, 16)
    let p3 = p1 + p2
    let d: dyn Display = p3
    let sum = await compute(p1.manhattan(), 5)
    region scratch {
        let label = f"dyn={d.show()} sum={sum}"
        println(label)
    }
}
"""

_DAIMOND_CTRL_3 = """\
-- Enums, pattern matching, Option/Result/?, closures, pipeline |>, bitwise
enum Shape {
    Circle(int),
    Rect(int, int),
    Dot,
}

fn describe(s: Shape) -> string {
    match s {
        Shape.Circle(r) => { return f"C:{r}" }
        Shape.Rect(w, h) => { return f"R:{w}x{h}" }
        Shape.Dot => { return "Dot" }
    }
    return ""
}

fn first_even(numbers: List[int]) -> Option[int] {
    for n in numbers {
        if n % 2 == 0 { return Some(n) }
    }
    return None
}

fn read_pos(text: string) -> Result[int, string] {
    if len(text) == 0 {
        return Err("empty")
    }
    return Ok(parse_int(text))
}

fn add_one(text: string) -> Result[int, string] {
    let v = read_pos(text)?
    return Ok(v + 1)
}

fn inc(x: int) -> int = x + 1
fn mul_by(x: int, k: int) -> int = x * k

fn main() {
    let s1 = describe(Shape.Rect(3, 5))
    let s2 = describe(Shape.Dot)
    let ev = if let Some(n) = first_even([1, 7, 8, 9]) {
        int_to_string(n)
    } else {
        "none"
    }
    let r1 = match add_one("41") {
        Ok(v) => int_to_string(v),
        Err(m) => m,
    }
    let r2 = match add_one("") {
        Ok(v) => int_to_string(v),
        Err(m) => m,
    }
    let base = 10
    let add_base = |n: int| -> int base + n
    let piped = 4 |> inc |> mul_by(3)
    let bits = (0x0f & 0x3a) | (1 << 4)
    println(f"{s1},{s2} ev={ev} r={r1}/{r2} cl={add_base(5)} pipe={piped} bits={bits}")
}
"""

_DAIMOND_CTRL_4 = """\
-- std.math, effects, string methods, comptime, extern fn & unsafe, assert_eq
import std.math

extern fn abs(n: i32) -> i32
extern fn printf(fmt: string, ...) -> i32

const SCALE: int = 3

fn pure_add(a: int, b: int) -> int with [] {
    return a + b
}

fn main() with [Console] {
    let raw = "  alpha,beta,gamma  "
    let cleaned = raw.trim().to_upper().replace("BETA", "B")
    let parts = cleaned.split(",")
    let has_b = cleaned.contains("B")
    let total = comptime pure_add(4, 5) * SCALE
    let root = sqrt(81.0) as int
    assert_eq(total, 27)
    unsafe {
        let a = abs(-7) as int
        printf("parts=%d has=%s root=%d abs=%d\\n", len(parts), has_b, root, a)
    }
}
"""


SPECS = {
    'daimond88047': (
        'dAImond-lang',
        'dAImond self-compiling systems language (-- comments, module/import std.*, let/let mut/const, fn/async/await/with effects/lambdas, struct/impl/enum/trait/dyn/match, Option/Result/?, region, comptime, f-strings, extern fn/unsafe) / CPython WASI',
        'https://github.com/honeycomb-Technologies/dAImond-lang',
        [
            (_DAIMOND_CTRL_1, 'x=255 c=1020 max=1020 u8=4\n'),
            (_DAIMOND_CTRL_2, 'dyn=(13, 24) sum=12\n'),
            (_DAIMOND_CTRL_3, 'R:3x5,Dot ev=8 r=42/empty cl=15 pipe=15 bits=26\n'),
            (_DAIMOND_CTRL_4, 'parts=3 has=true root=9 abs=7\n'),
        ],
        [
            'fn main() {\n    let x = 10\n    x = 20\n}\n',
            'extern fn puts(s: string) -> i32\nfn main() {\n    puts("no unsafe")\n}\n',
            'enum Color { Red, Blue }\nfn main() {\n    let c = Color.Red\n    match c { Color.Red => println("r") }\n}\n',
            'fn main() {\n    let mut s = ""\n    region r { let t = "leak"\n    s = t }\n}\n',
            'fn main() {\n    let x: int = "wrong"\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88047a.py', k], tests, ref)
