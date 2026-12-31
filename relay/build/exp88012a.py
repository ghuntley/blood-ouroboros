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


_ZEXI_TRANS = {i: f'\\x{i:02x}' for i in list(range(32)) + [127]}
_ZEXI_TRANS[ord('\\')] = '\\\\'
_ZEXI_TRANS[ord('"')] = '\\"'
_ZEXI_TRANS[ord('\n')] = '\\n'
_ZEXI_TRANS[ord('\r')] = '\\r'
_ZEXI_TRANS[ord('\t')] = '\\t'
_ZEXI_TRANS[ord('\0')] = '\\0'
_ZEXI_TABLE = str.maketrans(_ZEXI_TRANS)


def _escape_zexi_str(s):
    return s.translate(_ZEXI_TABLE)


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


def emit_zexi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() -> i32 {\n'
        '    print("' + _escape_zexi_str(left) + D + _escape_zexi_str(right) + '")\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zexi88012')


wrap = {
    'zexi88012': emit_zexi,
}


# --- Positive controls & negative checks ---

_ZEXI_CTRL_1 = """\
# Recursion, default & named args, const, type alias, f-strings, if/elif/else
type Num = i64
const BASE: Num = 10

fn area(w: i64, h: i64 = 10) -> i64 {
    w * h
}

fn fib(n: i64) -> i64 {
    if n < 2 {
        n
    } elif n == 2 {
        1
    } else {
        fib(n - 1) + fib(n - 2)
    }
}

// Entry point
fn main() -> i32 {
    let a1 = area(3)
    let a2 = area(h = 4, w = 2)
    let f = fib(10)
    let tag = if f > 50 { "hi" } else { "lo" }
    println(f"a1={a1} a2={a2} fib={f + BASE - 10} tag={tag}")
    0
}
"""

_ZEXI_CTRL_2 = """\
#[copy]
struct Point {
    x: i64,
    y: i64,
}

impl Point {
    fn new(x: i64, y: i64) -> Point {
        Point { x: x, y: y }
    }
    fn shift(&mut self, dx: i64, dy: i64) {
        self.x += dx
        self.y += dy
    }
}

enum Op {
    Add(i64, i64),
    Neg(i64),
    Zero,
}

fn safe_div(a: i64, b: i64) -> Result<i64, str> {
    if b == 0 {
        return Err("div0")
    }
    Ok(a / b)
}

fn calc(a: i64, b: i64) -> Result<i64, str> {
    let q = safe_div(a, b)?
    Ok(q + 1)
}

fn classify(n: i64) -> str {
    match n {
        0 => "zero",
        1..=9 => "digit",
        10 | 20 => "tenish",
        _ => "other",
    }
}

fn main() -> i32 {
    let mut p = Point::new(2, 5)
    p.shift(3, -1)
    let op = Op::Add(p.x, p.y)
    let v = match op {
        Op::Add(a, b) => a * b,
        Op::Neg(x) => -x,
        Op::Zero => 0,
    }
    let r1 = calc(12, 3).unwrap_or(-1)
    let r2 = calc(12, 0).is_err()
    if let Some(z) = Some(42) {
        println(f"v={v} r1={r1} err={r2} c={classify(7)}/{classify(20)} z={z}")
    }
    0
}
"""

_ZEXI_CTRL_3 = """\
fn trace_defer(buf: &mut String) {
    defer buf.push_str("3")
    defer buf.push_str("2")
    buf.push_str("1")
}

fn main() -> i32 {
    let mut s = String::from("ord:")
    trace_defer(&mut s)

    let mut i = 0
    let mut sum = 0
    while i < 5 {
        i += 1
        if i == 3 {
            continue
        }
        sum += i
    }

    let mut u = 1
    until u >= 8 {
        u *= 2
    }

    let mut k = 0
    let lv = loop {
        k += 1
        if k == 4 {
            break k * 10
        }
    }

    let mut fsum = 0
    for x in 1..5 {
        fsum += x
    }

    let nums = [1, 2, 3, 4, 5, 6]
    let evens = nums.count(|x| x % 2 == 0)
    let total = nums.fold(0, |acc, x| acc + x)
    println(f"{s} sum={sum} u={u} lv={lv} f={fsum} ev={evens} tot={total}")
    0
}
"""

_ZEXI_CTRL_4 = """\
mod math {
    fn hidden(x: i64) -> i64 { x + 99 }
    pub fn maxi(a: i64, b: i64) -> i64 {
        if a > b { a } else { b }
    }
}

fn main() -> i32 {
    let mut msg = "n = " + 7
    msg += "!"
    let arr = [10, 20, 30, 40, 50]
    let sub = arr[1..4]
    let b = (257 as u8)
    let bits = (0x0f & 0x3a) | (1 << 4)
    print(f"m={math::maxi(3, 9)} msg=[{msg}] sub={len(sub)}:{sub[1]} b={b} bits={bits}\\n")
    0
}
"""


SPECS = {
    'zexi88012': (
        'zexi',
        'Zexi Rust-inspired systems language (fn/default & named args, let/mut/const/type, struct/impl/enum/match, Option/Result/?, closures, if/elif/else/while/until/loop/for..in, defer, mod/pub, f-strings, print/println/len/panic, # and // comments) / CPython WASI',
        'https://github.com/Baba01hacker666/zexi',
        [
            (_ZEXI_CTRL_1, 'a1=30 a2=8 fib=55 tag=hi\n'),
            (_ZEXI_CTRL_2, 'v=20 r1=5 err=true c=digit/tenish z=42\n'),
            (_ZEXI_CTRL_3, 'ord:123 sum=12 u=8 lv=40 f=10 ev=3 tot=21\n'),
            (_ZEXI_CTRL_4, 'm=9 msg=[n = 7!] sub=3:30 b=1 bits=26\n'),
        ],
        [
            'fn helper() -> i64 { 1 }\n',
            'mod m { fn secret() -> i64 { 1 } }\nfn main() -> i32 { m::secret(); 0 }\n',
            'fn main() -> i32 { panic("boom"); 0 }\n',
            'fn main() -> i32 { print("unterminated\n); 0 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88012a.py', k], tests, ref)
