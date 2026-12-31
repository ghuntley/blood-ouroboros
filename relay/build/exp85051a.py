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


def _escape_fayzul(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif ord(c) < 32 or ord(c) == 127:
            raise ValueError(f'Unsupported FayZul control byte 0x{ord(c):02x}')
        else:
            out.append(c)
    return ''.join(out)


def _escape_hex(s):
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


def emit_fayzul(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'difikhkhafa("' + _escape_fayzul(left) + D + _escape_fayzul(right) + '");\n'
    return _make_source(raw, prog, 'fayzul85051')


def emit_dahlia(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dahlia wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() {\n    println("' + _escape_hex(left) + D + _escape_hex(right) + '");\n}\n'
    return _make_source(raw, prog, 'dahlia85051')


def emit_toyrs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_hex(left) + D + _escape_hex(right) + '");\n'
    return _make_source(raw, prog, 'toyrs85051')


wrap = {
    'fayzul85051': emit_fayzul,
    'dahlia85051': emit_dahlia,
    'toyrs85051': emit_toyrs,
}


# --- Positive controls & negative checks ---

_FAYZUL_CTRL_1 = """\
// Variables, postfix assignment, conditionals, and bafas printing
rafkkhafo x 10 kefeBafarrafabafar;
rafkkhafo flag Safach kefeBafarrafabafar;
x (x + 1) * 2 kefeBafarrafabafar;
afagafar (x bafaraHafai 20 Afaur flag bafarrafabafarHafai Safach) {
    difikhkhafa("x=", x, ",flag=", flag, bafas);
} wafarnafa {
    difikhkhafa("nope", bafas);
}
"""

_FAYZUL_CTRL_2 = """\
// Loops with break (Rufukufo) and continue (chafalnayDafo)
rafkkhafo k 0 kefeBafarrafabafar;
rafkkhafo sum 0 kefeBafarrafabafar;
jafabTafak (k chofotafaHafai 7) {
    k k + 1 kefeBafarrafabafar;
    afagafar (k bafarrafabafarHafai 3 Yafa k bafarrafabafarHafai 5) {
        chafalnayDafo;
    }
    afagafar (k bafarrafabafarHafai 6) {
        Rufukufo;
    }
    sum sum + k kefeBafarrafabafar;
}
difikhkhafa("sum=", sum, ",null=", Khafalafi, bafas);
"""

_FAYZUL_CTRL_3 = """\
// Forward calls, recursion, and mutual recursion
difikhkhafa("fact=", fact(5), ",even=", is_even(6), ",odd=", is_even(5), bafas);

kafaam fact(n) {
    afagafar (n chofotafaYafaBafarrafabafarHafai 1) {
        Wafapafas 1;
    }
    Wafapafas n * fact(n - 1);
}

kafaam is_even(n) {
    afagafar (n bafarrafabafarHafai 0) {
        Wafapafas Safach;
    }
    Wafapafas is_odd(n - 1);
}

kafaam is_odd(n) {
    afagafar (n bafarrafabafarHafai 0) {
        Wafapafas Jhufoot;
    }
    Wafapafas is_even(n - 1);
}
"""

_FAYZUL_CTRL_4 = """\
// Void function, block shadowing, Nafain precedence, and inline output
rafkkhafo x 100 kefeBafarrafabafar;
afagafar (Nafain x bafaraHafai 200) {
    rafkkhafo x 7 kefeBafarrafabafar;
    difikhkhafa("inner=", x, " ");
}
kafaam greet(v, who) {
    difikhkhafa("outer=", v, ",hi=", who, bafas);
}
greet(x, "FayZul");
"""

_DAHLIA_CTRL_1 = """\
# Mutable references, range loops, break/continue, and shadowing
fn bump(mut v: int, delta: int) {
    v += delta;
}

fn main() {
    let mut total = 1_000;
    for i in 0..8 {
        if i == 2 { continue; }
        else if i == 6 { break; }
        bump(total, i);
    }
    let a = 10;
    for a in 4..=0.. -2 {
        total += a;
    }
    println("total=" + total + ",a=" + a);
}
"""

_DAHLIA_CTRL_2 = """\
# Vectors, @, in, ?, :>, ><, and indexing
fn is_odd(n: int) -> bool { return n % 2 != 0; }
fn sq(n: int) -> int { return n * n; }

fn main() {
    let mut nums : [int] = [1, 2, 3, 4, 5,];
    nums[1] = "10";
    let odds = nums ? is_odd;
    let mapped = odds :> sq;
    let common = [1, 1, 9, 25] >< mapped;
    println("len=" + @mapped + ",has10=" + (10 in nums) + ",common=" + common);
}
"""

_DAHLIA_CTRL_3 = """\
# Recursion, string arithmetic/comparison, and bool coercion
fn fib(n: int) -> int {
    if n <= 1 { return n; }
    return fib(n - 1) + fib(n - 2);
}

fn main() {
    let mut s = "ha" * 3;
    let ok = ("abc" < "abd") and !("" or 0);
    println(s + ":" + fib(7) + ":" + ok);
}
"""

_DAHLIA_CTRL_4 = """\
# Mixed numeric arithmetic, implicit conversion, and block scope
fn add(a: int, b: int) -> int { return a + b; }

fn main() {
    let a = add("12", "30");
    let f = 1.5 + 2;
    {
        let a = 99;
        println("inner=" + a);
    }
    println("a=" + a + ",f=" + f);
}
"""

_TOYRS_CTRL_1 = """\
// Variables, compound assignment, mixed int/float arithmetic, and print/println
let x = 10;
x += 5;
x -= 2;
x *= 2;
x /= 2;
let mixed = x + 2.5;
print("x=", x);
println(" mixed=", mixed);
"""

_TOYRS_CTRL_2 = """\
// Functions with implicit tail return, if/else expressions, and recursion
fn fact(n) {
    if n <= 1 {
        1
    } else {
        n * fact(n - 1)
    }
}

let res = fact(6);
let tag = if res > 100 {
    "big"
} else {
    "small"
};
println(tag, res);
"""

_TOYRS_CTRL_3 = """\
// While loop, logical precedence (&& before ||), and nested blocks
let i = 0;
let sum = 0;
while i < 6 {
    i += 1;
    if i == 2 || (i > 3 && i < 6) {
        sum += i;
    }
}
println("sum", sum, true && (false || true));
"""

_TOYRS_CTRL_4 = """\
// Unary negation, block expression value, and string comparison
let a = -10;
let b = -2.5;
let val = {
    let t = a * -3;
    t + 12
};
println(val, b, "abc" < "abd");
"""


SPECS = {
    'fayzul85051': (
        'FayZul',
        'Urdu F-ki-Boli imperative esolang (difikhkhafa/bafas, rafkkhafo/kefeBafarrafabafar, afagafar/wafarnafa, jafabTafak/Rufukufo/chafalnayDafo, kafaam/Wafapafas, 9 word ops) / CPython WASI',
        'https://github.com/mahadashan/FayZul',
        [
            (_FAYZUL_CTRL_1, 'x=22,flag=1\n'),
            (_FAYZUL_CTRL_2, 'sum=7,null=nullptr\n'),
            (_FAYZUL_CTRL_3, 'fact=120,even=1,odd=0\n'),
            (_FAYZUL_CTRL_4, 'inner=7 outer=100,hi=FayZul\n'),
        ],
        [
            'difikhkhafa(missing_var, bafas);\n',
            'rafkkhafo x 10 kefeBafarrafabafar;\nkafaam f() { Wafapafas x; }\ndifikhkhafa(f(), bafas);\n',
            'Rufukufo;\n',
        ],
    ),
    'dahlia85051': (
        'dahlia',
        'Statically/weakly-typed scripting language (let/mut, int/float/bool/str/vec, fn/mut-ref, if-else, while/for-range, @/in/?/:>/><, checked overflow/NaN, println) / CPython WASI',
        'https://github.com/mattigu/dahlia',
        [
            (_DAHLIA_CTRL_1, 'total=1019,a=10\n'),
            (_DAHLIA_CTRL_2, 'len=3,has10=true,common=[1, 9, 25]\n'),
            (_DAHLIA_CTRL_3, 'hahaha:13:true\n'),
            (_DAHLIA_CTRL_4, 'inner=99\na=42,f=3.5\n'),
        ],
        [
            'fn main() { let a = 1; a = 3; }\n',
            'fn main() { let a = 9223372036854775807; let b = a + 1; }\n',
            'fn main() { let a = []; }\n',
        ],
    ),
    'toyrs85051': (
        'toy-rs',
        'Rust-like educational scripting language (let, =/+=/−=/*=//=, int/float/bool/str, mixed arithmetic, &&/||/!, fn implicit tail return, if/else exprs, while, print/println) / CPython WASI',
        'https://github.com/fredyw/toy-rs',
        [
            (_TOYRS_CTRL_1, 'x= 13 mixed= 15.5\n'),
            (_TOYRS_CTRL_2, 'big 720\n'),
            (_TOYRS_CTRL_3, 'sum 11 true\n'),
            (_TOYRS_CTRL_4, '42 -2.5 true\n'),
        ],
        [
            'x = 5;\n',
            'let x = 1 / 0;\n',
            'if 123 { println("bad"); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85051a.py', k], tests, ref)
