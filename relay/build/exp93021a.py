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


def _escape_gt_dq(s):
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
        elif c == '$':
            out.append('\\$')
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


def _encode_gt_str_expr(s):
    if not s:
        return ''
    parts = s.split('$')
    exprs = []
    for idx, part in enumerate(parts):
        if part:
            exprs.append('"' + _escape_gt_dq(part) + '"')
        if idx + 1 < len(parts):
            exprs.append('r"$"')
    return ' + '.join(exprs)


def emit_gtlangv2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    chunks = []
    le = _encode_gt_str_expr(left)
    if le:
        chunks.append(le)
    chunks.append('r"' + D + '"')
    re_ = _encode_gt_str_expr(right)
    if re_:
        chunks.append(re_)
    expr = ' + '.join(chunks)
    prog = 'fn main() -> i64 {\n    print(' + expr + ')\n    return 0\n}\n'
    return _make_source(raw, prog, 'gtlangv293021')


wrap = {
    'gtlangv293021': emit_gtlangv2,
}


_GT_CTRL_1 = """\
// Functions, recursion, numeric promotions, literals, ternary, and implicit return
const BASE: i64 = 1_000

fn fib(n: i64) -> i64 {
    if n <= 1 {
        n
    } else {
        fib(n - 1) + fib(n - 2)
    }
}

fn classify(x: i64) -> str {
    "big" if x > 10 else "small"
}

fn main() -> i64 {
    let hex_v = 0x10_FF
    let bin_v = 0b1010_0101
    let oct_v = 0o77
    acc := BASE + hex_v - bin_v + oct_v
    acc += 5
    let pre = acc++
    let f_res: f64 = 7.5 // 2.0 + f32(1.25)
    let bits = (0xF0 & 0x3C) | (1 << 3)
    put("$pre:$acc:${fib(7)}:${classify(12)}:$f_res:$bits")
    return 0
}
"""

_GT_CTRL_2 = """\
// Structs (defaults, mutation, value copy), enums, match patterns/guards, if let / while let
struct Point {
    x: i64
    y: i64
    label: str
}

enum Msg {
    Quit
    Move(i64, i64)
    Text(str)
}

fn describe_num(n: i64) -> str {
    match n {
        0 => "zero",
        1..5 => "low",
        6 | 7 => "mid",
        x if x > 10 => "high",
        _ => "other",
    }
}

fn main() -> i64 {
    let mut p1 = Point { x: 10, label: "origin" }
    let mut p2 = p1
    p2.x = 99
    p2.y = 4
    put(p1)
    put(p2)

    let m1 = Msg::Move(3, 7)
    let m2 = Msg::Quit
    let m3 = Msg::Move(0, 0)
    put(m1)
    put(m1 == m3)
    put(m1 == m2)

    if let Msg::Move(dx, dy) = m1 {
        put("dx=$dx,dy=$dy")
    } else {
        put("nope")
    }

    let mut cur = Msg::Text("hi")
    let mut seen = false
    while let Msg::Text(t) = cur {
        put("got:$t")
        seen = true
        cur = Msg::Quit
    }
    put("${describe_num(0)}|${describe_num(3)}|${describe_num(7)}|${describe_num(15)}|${describe_num(9)}|$seen")
    return 0
}
"""

_GT_CTRL_3 = """\
// Control flow: for..in..else, labeled break/continue, while, do..while, loop N, short-circuit
fn side_check(flag: bool) -> bool {
    put("eval_rhs")
    flag
}

fn main() -> i64 {
    let mut sum = 0
    for i in 1..6 {
        sum += i
    } else {
        put("normal:$sum")
    }

    for i in 0..10 {
        if i == 4 {
            break
        }
    } else {
        put("should_not_run")
    }

    let mut hits = 0
    outer: for r in 0..4 {
        for c in 0..4 {
            if c == 1 {
                continue outer
            }
            if r == 2 {
                break outer
            }
            hits++
        }
    }

    let mut d = 0
    do {
        d += 2
    } while d < 5

    let mut lcnt = 0
    loop 4 {
        lcnt++
    }

    let sc1 = false && side_check(true)
    let sc2 = true || side_check(false)
    put("hits=$hits,d=$d,lcnt=$lcnt,sc=$sc1,$sc2")
    return 0
}
"""

_GT_CTRL_4 = """\
// Strings: raw strings, escapes, interpolation, len, indexing, slicing, conversions, print vs put
fn main() -> i64 {
    let raw_s = r"a\\nb\\t$x"
    let esc_s = "line1\\nline2\\t\\$ok"
    let s = "abcdef"
    let head = s[..2]
    let mid = s[1..4]
    let tail = s[4..]
    let last = s[-1]
    let n_i = int("42px")
    let n_f = f64("3.5")
    let b1 = bool("nonempty")
    let b0 = bool("")
    print("RAW:")
    put(raw_s)
    put("ESC:${len(esc_s)}")
    put("$head|$mid|$tail|$last|${len(s)}")
    put("$n_i|$n_f|$b1|$b0|${str(123)}")
    return 0
}
"""


SPECS = {
    'gtlangv293021': (
        'GTlangV2',
        'GTlangV2 statically-typed compiled expression-oriented language (fn/const/struct/enum, i64/f64/f32/bool/str, match/if let/while let, for..else/labeled loops, raw r"..." & interpolated strings, put/print stdout) / CPython WASI',
        'https://github.com/GotHCL458/GTlangV2',
        [
            (_GT_CTRL_1, '5254:5255:13:big:4.25:56\n'),
            (
                _GT_CTRL_2,
                'Point { x: 10, y: 0, label: origin }\n'
                'Point { x: 99, y: 4, label: origin }\n'
                'Msg::Move(3, 7)\n'
                'true\n'
                'false\n'
                'dx=3,dy=7\n'
                'got:hi\n'
                'zero|low|mid|high|other|true\n',
            ),
            (
                _GT_CTRL_3,
                'normal:15\n'
                'hits=2,d=6,lcnt=4,sc=false,true\n',
            ),
            (
                _GT_CTRL_4,
                'RAW:a\\nb\\t$x\n'
                'ESC:15\n'
                'ab|bcd|ef|f|6\n'
                '42|3.5|true|false|123\n',
            ),
        ],
        [
            'fn main() -> i64 {\n    let x = 10\n    x = 20\n    return 0\n}\n',
            'enum Color { Red, Green, Blue }\nfn main() -> i64 {\n    let c = Color::Red\n    put(match c { Color::Red => 1, Color::Green => 2 })\n    return 0\n}\n',
            'fn main() -> i64 {\n    break\n    return 0\n}\n',
            'fn main() -> i64 {\n    put(missing_var)\n    return 0\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'gtlangv293021': ['/tools/exp93021a.py', '/tools/lang_gtlangv2.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93021a.py', k], tests, ref)
