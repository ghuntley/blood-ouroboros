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


def emit_vibex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'vibex87029')


def emit_owi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OWI wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'mode.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '") ::\n'
    return _make_source(raw, prog, 'owi87029')


wrap = {
    'vibex87029': emit_vibex,
    'owi87029': emit_owi,
}


# --- Positive controls & negative checks ---

_VIBEX_CTRL_1 = """\
# Arithmetic, power, abs, base literals, comments, uppercase keywords
var:double p = 2**4;
var:int foo = (| 4 - 6 |)
var:int bar = (| foo - 12 |)
var:int bits = (bin 1010) + (oct 12) + (hex 1f)
bits += 1;
VAR:int ## inline wrapped comment ## masked = (bits & hex 3F) << 1
PRINT "p=" + p + " bar=" + bar
PRINTLN(" masked=" + masked)
"""

_VIBEX_CTRL_2 = """\
## Functions, recursion, and elif/else without parens ##
fun:int fact(int n) {
    if n <= 1 {
        ret 1
    } elif n == 2 {
        return 2
    } else {
        return n * fact(n - 1)
    }
}

var:int f6 = fact(6)
if f6 == 720 and not false {
    println("fact(6)=720")
} else {
    println("fail")
}
"""

_VIBEX_CTRL_3 = """\
# Arrays, for, while, do-while, switch-case, break/continue
arr[5]:int xs = {3, 1, 4, 1, 5}
xs[1] = 9
var:int sum = 0
for (var:int i = 0; i < 5; i++) {
    if i == 2 {
        continue
    }
    sum += xs[i]
}
var:int k = 0
do {
    k++
} while k < 3
switch k {
    case 3:
        println("sum=" + sum + " k=3")
        break
    default:
        println("bad")
        break
}
"""

_VIBEX_CTRL_4 = """\
# Globals, label/goto, and single+double quoted string concat
global var:int acc = 0
var:int n = 4
label loop_top:
acc += n
n--
if n > 0 {
    goto loop_top
}
var:string msg = 'acc=' + acc + " done"
println msg
"""

_OWI_CTRL_1 = """\
# Variables, conditionals, lists, and mode.print
let nombre = "OWI" ::
let mut contador = 0 ::
text saludo = "Hola" ::
num edad = 20 ::
list colores = ["rojo", "verde", "azul"] ::
contador = contador + 3 ::
check (edad > 18 && contador == 3) {
    mode.print(saludo + " " + nombre) ::
    mode.print(colores) ::
} else {
    mode.print("Menor") ::
}
"""

_OWI_CTRL_2 = """\
# Functions via using_function / using_<name>
using_function fib(n) {
    check (n <= 1) {
        return n ::
    }
    return using_fib(n - 1) + using_fib(n - 2) ::
}

num r = using_fib(7) ::
mode.print(r) ::
"""

_OWI_CTRL_3 = """\
# for .. to and while loops
num total = 0 ::
for i = 1 to 5 {
    total = total + i ::
}
let mut c = 1 ::
while (c < 4) {
    total = total + c ::
    c = c + 1 ::
}
mode.print(total) ::
"""

_OWI_CTRL_4 = """\
# Pattern matching with match / with and list indexing
let dia = 2 ::
list dias = ["Lunes", "Martes", "Miercoles"] ::
match dia {
    with 1 => { mode.print(dias[0]) :: }
    with 2 => { mode.print(dias[1]) :: }
    with _ => { mode.print("Otro dia") :: }
}
"""


SPECS = {
    'vibex87029': (
        'Vibex',
        'Vibex statically-typed C++-transpiled imperative/structured language (var:type, arr[dim]:type, global, bin/oct/dec/hex, **, (|...|) abs, if/elif/else, switch/case, while/do-while/for, label/goto, fun:type, print/println, #/##...## comments) / CPython WASI',
        'https://github.com/YourVibes/Vibex',
        [
            (_VIBEX_CTRL_1, 'p=16 bar=10 masked=104\n'),
            (_VIBEX_CTRL_2, 'fact(6)=720\n'),
            (_VIBEX_CTRL_3, 'sum=18 k=3\n'),
            (_VIBEX_CTRL_4, 'acc=10 done\n'),
        ],
        [
            'unknownVar = 5;\n',
            '## unterminated comment\nprintln("bad")\n',
            'var:int x = 10\ngoto missing_label\n',
        ],
    ),
    'owi87029': (
        'OWI',
        'OWI Rust/Python-inspired :: statement-terminated language (let, let mut, text, num, list, check/else, for..to, while, match/with..=>, using_function/using_<fn>/return, mode.print) / CPython WASI',
        'https://github.com/a18106557-commits/OWI',
        [
            (_OWI_CTRL_1, 'Hola OWI\n["rojo", "verde", "azul"]\n'),
            (_OWI_CTRL_2, '13\n'),
            (_OWI_CTRL_3, '21\n'),
            (_OWI_CTRL_4, 'Martes\n'),
        ],
        [
            'let x = 10 ::\nx = 20 ::\n',
            'mode.print("missing terminator")\n',
            'num z = using_missing(1, 2) ::\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87029a.py', k], tests, ref)
