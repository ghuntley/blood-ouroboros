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


def _escape_c_double(s, escape_dollar=False):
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
        elif escape_dollar and c == '$':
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


def emit_para(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ParaScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left, escape_dollar=True) + D + _escape_c_double(right, escape_dollar=True) + '")\n'
    return _make_source(raw, prog, 'para85059')


def _zenpp_pieces(s):
    pieces = []
    buf = []
    for c in s:
        o = ord(c)
        if c in ('"', '\\') or o < 32 or o == 127:
            if buf:
                pieces.append('"' + ''.join(buf) + '"')
                buf.clear()
            pieces.append(f'chr({o})')
        else:
            buf.append(c)
    if buf:
        pieces.append('"' + ''.join(buf) + '"')
    return pieces


def emit_zenpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    pieces = _zenpp_pieces(left) + [f'"{D}"'] + _zenpp_pieces(right)
    prog = 'print(' + '+'.join(pieces) + ')\n'
    return _make_source(raw, prog, 'zenpp85059')


def emit_epseudo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'scrie("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'epseudo85059')


def emit_sheeppig(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SheepPig wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fun main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'sheeppig85059')


def _escape_marvellous(s):
    out = []
    for c in s:
        if c == ':':
            out.append('::')
        elif c == '"':
            out.append(':"')
        elif c == '\n':
            out.append(':)')
        elif c == '\t':
            out.append(':(')
        elif c == '\a':
            out.append(':o')
        else:
            if ord(c) < 32 or ord(c) == 127:
                raise ValueError(f'Unsupported control char {ord(c)} in Marvellous string')
            out.append(c)
    return ''.join(out)


def emit_marvellous(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'AVENGERS ASSEMBLE\n'
        'LETS VANISH "' + _escape_marvellous(left) + D + _escape_marvellous(right) + '" !\n'
        'ENDGAME\n'
    )
    return _make_source(raw, prog, 'marvellous85059')


wrap = {
    'para85059': emit_para,
    'zenpp85059': emit_zenpp,
    'epseudo85059': emit_epseudo,
    'sheeppig85059': emit_sheeppig,
    'marvellous85059': emit_marvellous,
}


# --- Positive controls ---

_PARA_CTRL_1 = """\
# Basic assignment, interpolation, path join, and println
import para.path
log_dir = "/var/log"
file_path = log_dir / "nginx" / "access.log"
parent = file_path /..
println("path=${file_path}|parent=${parent}")
"""

_PARA_CTRL_2 = """\
# Functions, match expressions, and para parallel loop
codec_ext(codec) -> {
    codec = codec.lower()
    ret match {
        codec == "aac" || codec == "alac": "m4a"
        codec == "mp3": "mp3"
        ...: "mka"
    }
}
files = ["aac", " mp3 ", "wav"]
results = para 4 for f in files {
    continue codec_ext(f.trim())
}
for i in 0..3 {
    println("${i}:${results[i]}")
}
"""

_PARA_CTRL_3 = """\
# Objects, methods, lambdas, and or error handling
counter = obj {
    x: 10
    inc(dx) -> {
        self.x = self.x + dx
        ret self.x
    }
}
v = counter.missing or 42
y = counter.inc(v)
nums = [3, 1, 2].sorted().map((n) -> { n * 10 })
println("y=${y};nums=${nums[0]},${nums[1]},${nums[2]}")
"""

_PARA_CTRL_4 = """\
# Loop with break/continue and match value
acc = 0
i = 0
loop {
    i = i + 1
    if i == 2 {
        continue
    }
    if i > 5 {
        break
    }
    acc = acc + i
}
tag = match acc {
    13: "thirteen"
    ...: "other"
}
println("${tag}:${acc}")
"""

_ZENPP_CTRL_1 = """\
// Functions, while loop, and vector operations
fn gcd(a, b) {
    while b != 0 {
        t = a % b
        a = b
        b = t
    }
    return a
}
v = [12, 18, 24]
push(v, 30)
println(gcd(v[0], v[1]), pop(v), len(v))
"""

_ZENPP_CTRL_2 = """\
// Three forms of for loop, postfix factorial, and conditionals
s = 0
for i 5 {
    s += i
}
for j 2 5 {
    s += j
}
for k 6 0 -2 {
    s += k
}
if s > 20 && !(s == 99) {
    println(s, 5!)
} else {
    println("bad")
}
"""

_ZENPP_CTRL_3 = """\
// Structs, maps, sets, and string ASCII indexing
struct Point {
    fn init(x, y) {
        self.x = x
        self.y = y
    }
    fn dist() {
        return (self.x ** 2 + self.y ** 2)
    }
}
p = Point()
p.init(3, 4)
m = map()
m.set("k", 7)
st = set()
st.add(9)
word = "hi"
println(p.dist(), m.get("k", 0), st.has(9), word[0], chr(65))
"""

_ZENPP_CTRL_4 = """\
// Pre/post increment, bitwise ops, and stdlib math
x = 5
a = x++
b = ++x
c = (12 & 10) | (3 ^ 1)
println(a, b, c, modpow(2, 10, 1000))
"""

_EPSEUDO_CTRL_1 = """\
// List and string operations from ePseudocode README
l = {1, "abc", 3, 2+6}
scrie(lung(l))
scrie(":")
l = l + 11 + 12
scrie(lung(l))
scrie(":")
a = "foo\\n\\tbar"
a[3] = "o"
a[4] = "b"
scrie(a + "|")
scrie(2 + "baz")
"""

_EPSEUDO_CTRL_2 = """\
// Functions, conditionals, and recursion
func fact(n)
    daca n <= 1 atunci
        ret 1
    altfel
        ret n * fact(n - 1)
    sfdaca
sffunc
scrie(fact(6))
scrie("|")
scrie(0x10 + 0o10)
"""

_EPSEUDO_CTRL_3 = """\
// Loops (cattimp / pt), stop, continua, and logic
s = 0
i = 0
cattimp i < 10 executa
    i = i + 1
    daca i == 3 atunci
        continua
    sfdaca
    daca i == 7 atunci
        stop
    sfdaca
    s = s + i
sfcattimp
pt k = 1, 3 executa
    s = s + k * 10
sfpt
scrie(s)
"""

_EPSEUDO_CTRL_4 = """\
// Structs and string comparison
struct Punct x, y sfstruct
p = Punct(3, 4)
daca ("abc" != "ABC") si ("a" <= "b") atunci
    scrie(p.x * p.x + p.y * p.y)
altfel
    scrie(0)
sfdaca
"""

_SHEEPPIG_CTRL_1 = """\
/* Block comment and math module import */
using {
    sqrt from math
}

# Entry point
fun main() {
    var a: int = 1
    pi: float = 3.0
    a = a + 2
    a += 3
    println(do_stuff(a))
    println(sqrt(16.0) + pi)
}

fun do_stuff(value: int): string {
    b: string = "Hello"
    c: char = 'C'
    long_variable = -1 + 2 - (3 * 4 / 5) % 6 ** 2 << 1 >> 1 + \\
        10 & 11 | 12 ^ 13
    if value > 1 && 2 < 3 || 4 >= 5 && !(6 <= 7) {
        return "fun"
    } else {
        return "no"
    }
}
"""

_SHEEPPIG_CTRL_2 = """\
# Recursive fibonacci and conditionals
fun fib(n: int): int {
    if n <= 1 {
        return n
    } else {
        return fib(n - 1) + fib(n - 2)
    }
}

fun main() {
    println(fib(8))
}
"""

_SHEEPPIG_CTRL_3 = """\
# Bitwise, shifts, and type annotations
fun compute(x: int, flag: bool): int {
    if !flag {
        return (x << 2) ^ 5
    } else {
        return ~x
    }
}

fun main() {
    res: int = compute(7, false)
    println(res)
}
"""

_SHEEPPIG_CTRL_4 = """\
# Line continuation and char/string output
fun main() {
    ch: char = 'Z'
    msg: string = "ok"
    total: int = 10 + \\
        20 + \\
        12
    println(ch, msg, total)
}
"""

_MARVELLOUS_CTRL_1 = """\
AVENGERS ASSEMBLE
    MISSION Variables, arithmetic, and CAP/SAM/BUCKY/DEATH
    FURY PAGED ANIMAL "MAUS"
    BLIP ANIMAL ZEMO "CAT"
    CAP
        LETS VANISH "CAT"
    SAM BLIP ANIMAL ZEMO "MAUS"
        LETS VANISH "MAUS:"OK"
    BUCKY
        LETS VANISH "OTHER"
    DEATH
    FURY PAGED X MIDGARD 3 ZEMO ASGARD 4 ZEMO 5
    LETS VANISH "X=" X
ENDGAME
"""

_MARVELLOUS_CTRL_2 = """\
AVENGERS ASSEMBLE
    SPLMISSION Switch / case with fallthrough and ENDCREDITS ACCOMPLISHED
    FURY PAGED COLOR "Y"
    COLOR, HAIL HYDRA
        OMG "R"
            LETS VANISH "RED"
            ENDCREDITS
        OMG "Y"
            LETS VANISH "YELLOW"
        OMG "G"
        OMG "B"
            LETS VANISH "FLAVOR"
            ENDCREDITS
        USGOV
            LETS VANISH "NONE"
    DEATH
ENDGAME
"""

_MARVELLOUS_CTRL_3 = """\
AVENGERS ASSEMBLE
    MISSION Functions (HOUSEPARTY PROTOCOL) and recursion
    HOUSEPARTY PROTOCOL FACT ON N
        BLIP N ZEMO MUSPELHEIM OF N ZEMO 1
        CAP
            SOKOVIAN ACCORD SAYS 1
        DEATH
        SOKOVIAN ACCORD SAYS ASGARD N ZEMO FRIDAY INITIATE FACT ON JOTUNHEIM N ZEMO 1 JARVIS
    CLEANSLATE PROTOCOL

    LETS VANISH "fact=" FRIDAY INITIATE FACT ON 5 JARVIS
ENDGAME
"""

_MARVELLOUS_CTRL_4 = """\
AVENGERS ASSEMBLE
    MISSION Loops (DR STRANGE CASTS) and PEGGY / STAN / PHIL
    FURY PAGED ACC 0
    DR STRANGE CASTS LOOP1 MARK1 ON I TILL BLIP I ZEMO 5
        FURY PAGED ACC MIDGARD ACC ZEMO I
    SET ME FREE LOOP1
    PEGGY "sum=" ZEMO STAN ACC A PARKER ZEMO "::done" JARVIS
    LETS VANISH PHIL
ENDGAME
"""


SPECS = {
    'para85059': (
        'para',
        'ParaScript system & parallel CLI scripting language (para N for, obj, match, or/?, ${expr}, println) / CPython WASI',
        'https://github.com/ShadowPower/para',
        [
            (_PARA_CTRL_1, 'path=/var/log/nginx/access.log|parent=/var/log/nginx\n'),
            (_PARA_CTRL_2, '0:m4a\n1:mp3\n2:mka\n'),
            (_PARA_CTRL_3, 'y=52;nums=10,20,30\n'),
            (_PARA_CTRL_4, 'thirteen:13\n'),
        ],
        [
            'println(missing_var)\n',
            'x = "unterminated\n',
            'if true {\n    println(1)\n',
        ],
    ),
    'zenpp85059': (
        'zen-plus-plus',
        'Zen++ competitive programming language (fn, struct, vector/map/set, 3-form for, ! factorial, print/println) / CPython WASI',
        'https://github.com/zainmarshall/zen-plus-plus',
        [
            (_ZENPP_CTRL_1, '6 30 3\n'),
            (_ZENPP_CTRL_2, '31 120\n'),
            (_ZENPP_CTRL_3, '25 7 1 104 A\n'),
            (_ZENPP_CTRL_4, '5 7 10 24\n'),
        ],
        [
            'println(missing_var)\n',
            'x = 1 / 0\n',
            'fn f(x) { return x\n',
        ],
    ),
    'epseudo85059': (
        'ePseudocode',
        'ePseudocode Romanian-keyword pseudocode language (daca/cattimp/pt/func/struct/scrie/lung) / CPython WASI',
        'https://github.com/paulbarbu/ePseudocode',
        [
            (_EPSEUDO_CTRL_1, '4:6:fooobbar|2baz'),
            (_EPSEUDO_CTRL_2, '720|24'),
            (_EPSEUDO_CTRL_3, '78'),
            (_EPSEUDO_CTRL_4, '25'),
        ],
        [
            'scrie(undeclared_var)\n',
            'daca adevarat atunci\n    scrie(1)\n',
            'scrie(1 / 0)\n',
        ],
    ),
    'sheeppig85059': (
        'sheeppig-lang',
        'SheepPig statically typed functional-imperative language (fun, var/immutable, using, if/else, println) / CPython WASI',
        'https://github.com/AlphaSheep/sheeppig-lang',
        [
            (_SHEEPPIG_CTRL_1, 'fun\n7.0\n'),
            (_SHEEPPIG_CTRL_2, '21\n'),
            (_SHEEPPIG_CTRL_3, '25\n'),
            (_SHEEPPIG_CTRL_4, 'Z ok 42\n'),
        ],
        [
            'fun main() {\n    pi: float = 3.14\n    pi = 2.0\n}\n',
            'fun main() {\n    x: int = "wrong"\n    println(x)\n}\n',
            'fun helper() { println(1) }\n',
        ],
    ),
    'marvellous85059': (
        'Marvellous',
        'MARVELLOUS 1.0 MCU-themed imperative esolang (AVENGERS ASSEMBLE/ENDGAME, FURY, CAP/DEATH, HAIL HYDRA, LETS VANISH) / CPython WASI',
        'https://github.com/ParthGaneriwala/Marvellous',
        [
            (_MARVELLOUS_CTRL_1, 'MAUS"OK\nX=23\n'),
            (_MARVELLOUS_CTRL_2, 'YELLOW\nFLAVOR\n'),
            (_MARVELLOUS_CTRL_3, 'fact=120\n'),
            (_MARVELLOUS_CTRL_4, 'sum=10:done\n'),
        ],
        [
            'LETS VANISH "NO WRAPPER"\n',
            'AVENGERS ASSEMBLE\n    FURY C\n    MIDGARD C ZEMO 1\nENDGAME\n',
            'AVENGERS ASSEMBLE\n    LETS VANISH "UNTERMINATED\nENDGAME\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85059a.py', k], tests, ref)
