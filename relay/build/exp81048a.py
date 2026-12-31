D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_str(s, escape_braces=False):
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )
    if escape_braces:
        s = s.replace('{', '\\{').replace('}', '\\}')
    return s


def emit_viscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ViScript wrapper requires trailing LF')
    esc = _escape_c_str(raw[:-1], escape_braces=True)
    return _make_source(raw, f'print("{esc}")\n', 'viscript81048')


def emit_rak(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rak wrapper requires trailing LF')
    esc = _escape_c_str(raw[:-1], escape_braces=False)
    return _make_source(raw, f'print "{esc}"\n', 'rak81048')


def emit_gujju(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('The-Gujju-lang wrapper requires trailing LF')
    esc = _escape_c_str(raw[:-1], escape_braces=False)
    return _make_source(raw, f'batav("{esc}")\n', 'gujju81048')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'viscript81048': emit_viscript,
    'rak81048': emit_rak,
    'gujju81048': emit_gujju,
}


# -----------------------------------------------------------------------------
# Controls: ViScript
# -----------------------------------------------------------------------------

_VIS_REC_FIB = """\
fn fib(n: int) -> int:
    if n <= 1:
        n
    elif n == 2:
        1
    else:
        fib(n - 1) + fib(n - 2)

var acc = 0
for i in 1..=5:
    acc += i
let q = 7 // 2
let f = 7 / 2
print("fib={fib(10)} acc={acc} q={q} f={f}")
"""

_VIS_TYPES_MATCH = """\
type HocSinh:
    ten: str
    diem: int = 0

enum Hinh:
    Tron(r: int)
    Vuong(c: int)

fn area(h: Hinh) -> int:
    match h:
        Hinh.Tron(r): 3 * r * r
        Hinh.Vuong(c): c * c

let hs = HocSinh(ten: "An", diem: 8)
let hs2 = hs with diem: 9
print("{hs.ten}:{hs2.diem}", area(Hinh.Tron(3)), area(Hinh.Vuong(5)))
"""

_VIS_COLL_RES = """\
fn chia(a: int, b: int) -> Result[int, str]:
    if b == 0:
        return Err("zero")
    Ok(a // b)

fn main():
    let ds = [1, 2, 3, 4]
    let s = ds.map(x => x * 2).filter(x => x > 4).sum()
    let tap = set{10, 20, 20, 30}
    let fb = ds[9]? ?? -1
    assert s == 14
    print(s, tap.len(), tap.has(20), fb, chia(15, 3))
"""


# -----------------------------------------------------------------------------
# Controls: Rak
# -----------------------------------------------------------------------------

_RAK_HEX_CLOS = """\
let fib = fn(n) {
    if n < 2 { return n }
    return fib(n - 1) + fib(n - 2)
}
let a = 0x10
let b = 0x20
print fmt("fib={} sum={} hex={:#x}", fib(9), a + b, 255)
"""

_RAK_PIPE_STRUCT = """\
struct Point { x: int, y: int }
impl Display for Point {
    fn fmt(self) { return fmt("({}, {})", self.x, self.y) }
}
fn inc(n) { return n + 1 }
fn dbl(n) { return n * 2 }
let res = 5 |> inc |> dbl
dump Point { x: 3, y: res }
"""

_RAK_CONTRACT_MATCH = """\
fn safe_dbl(x) -> int {
    return x * 2
} requires x > 0 ensures result == x * 2

fn sniff(data: bytes) {
    match data {
        [0x89, 'P', 'N', 'G', ..] => { return "png" },
        _ => { return "other" },
    }
}

let mut acc = 0
for v in [1, 2, 3] {
    acc = acc + safe_dbl(v)
}
let mut caught = ""
try {
    raise "boom"
} catch e {
    caught = e
}
let png = b"\\x89PNG"
print f"{acc}:{sniff(png)}:{caught}"
"""


# -----------------------------------------------------------------------------
# Controls: The-Gujju-lang
# -----------------------------------------------------------------------------

_GUJ_FACT_CLOS = """\
kam factorial(n): {
    jo n <= 1: {
        pachhu_kar 1
    }
    pachhu_kar n * factorial(n - 1)
}
kam makeCounter(): {
    count = 0
    kam increment(): {
        count = count + 1
        pachhu_kar count
    }
    pachhu_kar increment
}
c = makeCounter()
a = c()
b = c()
batav(lakhan(factorial(6)) + ":" + lakhan(a) + ":" + lakhan(b) + ":" + prakar(b))
"""

_GUJ_LOOPS_SWITCH = """\
total = 0
ferthi i = 1; i <= 6; i++: {
    jo i % 2 == 0: chalurakho
    total += i
}
k = 1
jyasudhi k < 10: {
    jo k == 4: ubhore
    k++
}
pasand k: {
    kisso 3: batav("three")
    kisso 4: batav("four:" + lakhan(total))
    baki_to: batav("other")
}
"""

_GUJ_ARR_MATH = """\
arr = [10, 20]
push(arr, 30)
top = pop(arr)
sum = 0
darek x mathi arr: {
    sum += x
}
p = 2 ** 5
r = math_sqrt(81)
batav(lakhan(top) + ":" + lakhan(sum) + ":" + lakhan(lambai(arr)) + ":" + lakhan(p) + ":" + lakhan(ank(r)))
"""


SPECS = {
    'viscript81048': (
        'ViScript',
        'Python-like syntax with Rust-like types, let/var, match, Result/Option / CPython WASI',
        'https://github.com/vifast-oss/ViScript',
        [
            (_VIS_REC_FIB, 'fib=55 acc=15 q=3 f=3.5\n'),
            (_VIS_TYPES_MATCH, 'An:9 27 25\n'),
            (_VIS_COLL_RES, '14 3 true -1 Ok(5)\n'),
            (
                emit_viscript('a"b\\c{d}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c{d}\nZ\n',
            ),
        ],
        [
            'let x = 1\nx = 2\nprint(x)\n',
            'print("a" + 1)\n',
            'print("unterminated)\n',
            'print(10 // 0)\n',
        ],
    ),
    'rak81048': (
        'Rak',
        'Systems/OSINT language with Hex, closures, contracts, pipelines, match / CPython WASI',
        'https://github.com/Louiml/Rak',
        [
            (_RAK_HEX_CLOS, 'fib=34 sum=48 hex=0xff\n'),
            (_RAK_PIPE_STRUCT, '[DUMP] (3, 12)\n'),
            (_RAK_CONTRACT_MATCH, '12:png:boom\n'),
            (
                emit_rak('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'let x = 1\nx = 2\n',
            'fn f(x) { return x * 2 } requires x > 0\nprint f(-3)\n',
            'print 10 / 0\n',
            'raise "uncaught"\n',
        ],
    ),
    'gujju81048': (
        'The-Gujju-lang',
        'Gujarati-keyword dynamic language with kam/jo/ferthi/pasand/darek / CPython WASI',
        'https://github.com/Syntax-Surfer-1/The-Gujju-lang',
        [
            (_GUJ_FACT_CLOS, '720:1:2:int\n'),
            (_GUJ_LOOPS_SWITCH, 'four:9\n'),
            (_GUJ_ARR_MATH, '30:30:2:32:9\n'),
            (
                emit_gujju('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'batav(undefined_var)\n',
            'x = 10 / 0\n',
            'jo sachu: { batav("unclosed")\n',
            'x = "abc" - 5\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81048a.py', k], tests, ref)
