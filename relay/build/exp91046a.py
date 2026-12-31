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


def emit_xiao(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'IO.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'xiao91046')


wrap = {
    'xiao91046': emit_xiao,
}


_XIAO_CTRL_1 = """\
// Functions, lambdas, default/named args, while, if/else, assert
fun fib(n: Int): Int {
    if n < 2 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

let make_pair = (a: Int = 10, b: Int = 20): (Int, Int) => (a, b)
assert make_pair(b = 5) == (10, 5)

let mut acc = 0
let mut i = 1
while i <= 5 {
    acc = acc + i
    i = i + 1
}

IO.println("fib7=" ++ fib(7))
IO.println("sum5=" ++ acc)
"""

_XIAO_CTRL_2 = """\
// Records, extends, vectors, tuples, destructuring
let Color = record {
    mut r: Int = 0
    mut g: Int = 0
    mut b: Int = 0
}
let Id = record {
    id: Int
}
let Pixel = record {
    mut alpha: Int = 255
} extends Color, Id

let p = Pixel(id = 42, r = 128)
let [id: pid, r: pr, alpha: pa] = p

let mut x = 3
let mut y = 9
(y, x) = (x, y)

let vec: Int[] = [10, 20]
Vectors.append(vec, 30)
vec[0] = 15

IO.println("pix=" ++ pid ++ ":" ++ pr ++ ":" ++ pa)
IO.println("swap=" ++ x ++ "," ++ y)
IO.println("vec=" ++ Vectors.size(vec) ++ ":" ++ (vec[0] + vec[2]))
"""

_XIAO_CTRL_3 = """\
// Pattern matching with guards, tuples, records, and types
fun classify(val) = match val {
    case () -> "empty-tuple"
    case [:] -> "empty-rec"
    case (a, b) if a > b -> "gt:" ++ (a - b)
    case (a, b) if a == b -> "eq:" ++ a
    case [tag: t, n: n] -> t ++ "=" ++ n
    case s: Str -> "str:" ++ s
    case _ -> "other"
}

IO.println(classify(()))
IO.println(classify([:]))
IO.println(classify((11, 4)))
IO.println(classify((6, 6)))
IO.println(classify([tag: "k", n: 99]))
IO.println(classify("ok"))
"""

_XIAO_CTRL_4 = """\
// Modules, imports, custom infix operators, operator extraction, lazy if()
module MathOps {
    fun pair(a: Int, b: Int): Int = a * 10 + b
}

import pair as combine from MathOps
import *, print as echo from IO

infixn >..<
let >..< = (a: Int, b: Int) => a * b

let mut hits = 0
let chosen = if(true, combine(4, 2), {
    hits = hits + 1
    0
})

let prim_plus = `+`
{
    let + = (a: Int, b: Int) => a - b
    assert 5 + 2 == 3
    assert prim_plus(5, 2) == 7
}
assert 5 + 2 == 7

echo("A=" ++ chosen ++ "\n")
echo("B=" ++ (3 >..< 4) ++ ";hits=" ++ hits ++ "\n")
"""


SPECS = {
    'xiao91046': (
        'xiao',
        'Xiao statically/gradually-typed functional/imperative language (let/mut, records & extends, tuples, vectors, destructuring, fun/lambdas, match/case/guards, if/else, while, module/import, custom infix ops, IO.print/IO.println) / CPython WASI',
        'https://github.com/goghcrow/xiao',
        [
            (_XIAO_CTRL_1, 'fib7=13\nsum5=15\n'),
            (_XIAO_CTRL_2, 'pix=42:128:255\nswap=9,3\nvec=3:45\n'),
            (_XIAO_CTRL_3, 'empty-tuple\nempty-rec\ngt:7\neq:6\nk=99\nstr:ok\n'),
            (_XIAO_CTRL_4, 'A=42\nB=12;hits=0\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'assert 1 == 2\n',
            'IO.println(missing_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91046a.py', k], tests, ref)
