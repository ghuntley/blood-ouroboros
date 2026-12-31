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


def emit_chisa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'chisa88062')


wrap = {
    'chisa88062': emit_chisa,
}


# --- Positive controls & negative checks ---

_CHISA_CTRL_1 = """\
// Variables, const, negative literals, if/else expr, while & for loops
let x = 10
const y = 42
x = 50
let n = -7
let flag = if (x > y && !(n > 0)) 1 else 0
print("flag=")
print(flag)
print(" n=")
print(n)
print(" while:")
let w = 3
while (w > 0) {
    print(w)
    w = w - 1
}
print(" for:")
for (let i = 0; i < 8; i = i + 1) {
    if (i == 6) break
    if (i == 3) continue
    print(i)
}
print("\\n")
"""

_CHISA_CTRL_2 = """\
/* Functions: expression body, block body, recursion, overloading, block expr */
fn get_ten(): number = 10

fn add(a: number, b: number): number {
    return a + b
}

fn fib(n: number): number {
    if (n <= 1) return n
    return fib(n - 1) + fib(n - 2)
}

fn process(x: number): number = x * 2
fn process(x: string): string = str_concat("[", str_concat(x, "]"))

let blk = {
    let a = get_ten()
    let b = add(15, 17)
    a + b
}

print("blk=")
print(blk)
print(" fib8=")
print(fib(8))
print(" ov=")
print(process(21))
print(":")
print(process("ok"))
print("\\n")
"""

_CHISA_CTRL_3 = """\
// Structs, generic structs, enums, use, and exhaustive match
struct Point { x: number, y: number }
struct Pair<T, U> { first: T, second: U }

enum Option {
    Some(number),
    None
}

use Option.{Some, None}

let p = Point { x: 10, y: 20 }
let pair = Pair<number, String> { first: p.x + p.y, second: "sum" }
let opt1 = Option.Some(41)
let opt2 = None

let r1 = match opt1 {
    Option.Some(v) -> v + 1,
    Option.None -> 0
}
let r2 = match opt2 {
    Some(v) -> v,
    None -> 99
}

print(pair.second)
print("=")
print(pair.first)
print(" match=")
print(r1)
print(",")
print(r2)
print("\\n")
"""

_CHISA_CTRL_4 = """\
// Arrays, repeat syntax, .length, pointers, chars, and string stdlib
let arr = [10, 20, 30]
arr[1] = 25
let ones = [1; 5]
let px = ptr(arr[1] + ones.length)
let buf = alloc(4)
buf[0] = 'O'
buf[1] = 'K'
let c0 = buf[0]
let c1 = buf[1]
free(buf, 4)

let s = str_concat("Chisa", "-lang")
let sub = substr(s, 0, 5)
let eq = str_eq(sub, "Chisa")
let ch = char_at(s, 5)

print(c0)
print(c1)
print(" deref=")
print(deref(px))
print(" eq=")
print(eq)
print(" ch=")
print(ch)
print("\\n")
"""


SPECS = {
    'chisa88062': (
        'Chisa',
        'Chisa (ZenScript) statically-typed Zig-compiled language (let/const, fn expression/block bodies & overloading, struct/Pair<T,U>, enum/use/exhaustive match, arrays/[val;cnt], ptr/deref/alloc/free, if/while/for, print/char_at/str_eq/str_concat/substr) / CPython WASI',
        'https://github.com/mrnektom/Chisa',
        [
            (_CHISA_CTRL_1, 'flag=1 n=-7 while:321 for:01245\n'),
            (_CHISA_CTRL_2, 'blk=42 fib8=21 ov=42:[ok]\n'),
            (_CHISA_CTRL_3, 'sum=30 match=42,99\n'),
            (_CHISA_CTRL_4, 'OK deref=30 eq=true ch=-\n'),
        ],
        [
            'const y = 10\ny = 20\n',
            'enum Option { Some(number), None }\nlet x = Option.Some(1)\nlet r = match x { Option.Some(v) -> v }\n',
            'print("unterminated\n',
            'let arr = [1, 2]\nprint(arr[5])\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88062a.py', k], tests, ref)
