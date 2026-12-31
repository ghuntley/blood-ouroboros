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


def _escape_zamak_double(s):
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


def emit_zamak(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zamak wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main():\n    println("' + _escape_zamak_double(left) + D + _escape_zamak_double(right) + '")\n'
    return _make_source(raw, prog, 'zamak90015')


wrap = {
    'zamak90015': emit_zamak,
}


_ZAMAK_CTRL_1 = """\
struct Person:
    name: string
    age: i64

fn parse_age(text: &string) -> i64!string:
    let age = string.parse_i64(text)?
    if age < 0:
        fail "age must not be negative"
    age

fn main() -> !string:
    let mut names: [string] = []
    for i in 0..3:
        names.push(f"user{i}")

    let age = parse_age("42") catch e:
        println(f"bad input: {e}")
        return

    let p = Person(name: "Ada", age: age)
    for name in &names:
        println(f"{name} is {string.byte_len(name)} bytes")
    println(f"{p.name} is {p.age}")
"""

_ZAMAK_CTRL_2 = """\
fn main():
    let text = "to be or not to be"
    let mut counts: {string: i64} = {}

    for word in text.words():
        counts[word] = counts.get(word, 0) + 1

    for word, n in counts.items():
        print(f"{word}: {n}")
"""

_ZAMAK_CTRL_3 = """\
fn check_pos(s: &string) -> i64!string:
    let v = string.parse_i64(s)?
    if v <= 0:
        fail "non-positive"
    v

fn main():
    let bad = check_pos("-5") catch err:
        println(f"caught: {err}")
        0
    let xs = [10, 20, 30, 40, 50]
    let mid = xs[1:3]
    println(f"bad={bad} last={xs[-1]} mid={mid} len={len(xs)}")
    println(f"div={7 / 2} fdiv={7 // 2}")
"""

_ZAMAK_CTRL_4 = """\
fn fib(n: i64) -> i64:
    if n < 2:
        return n
    fib(n - 1) + fib(n - 2)

fn main():
    let mut acc = 0
    for i in range(6):
        acc = acc + fib(i)
    let orig = [1, 2, 3]
    let mut cloned = copy(orig)
    cloned.push(acc)
    println(f"orig={orig} cloned={cloned}")
"""


SPECS = {
    'zamak90015': (
        'Zamak',
        'Zamak statically-typed Python-syntax compiled language (indentation blocks, struct, fn, let/mut, T!E fail/?/catch, ranges, slices, maps, f-strings, print/println) / CPython WASI',
        'https://github.com/VeyraLux/Zamak',
        [
            (_ZAMAK_CTRL_1, 'user0 is 5 bytes\nuser1 is 5 bytes\nuser2 is 5 bytes\nAda is 42\n'),
            (_ZAMAK_CTRL_2, 'to: 2\nbe: 2\nor: 1\nnot: 1\n'),
            (_ZAMAK_CTRL_3, 'caught: non-positive\nbad=0 last=50 mid=[20, 30] len=5\ndiv=3.5 fdiv=3\n'),
            (_ZAMAK_CTRL_4, 'orig=[1, 2, 3] cloned=[1, 2, 3, 12]\n'),
        ],
        [
            'fn main():\n    let names = [1, 2]\n    let moved = names\n    println(names)\n',
            'fn main():\n    let x = 5\n    x = 6\n',
            'fn main():\n    println(10 // 0)\n',
            'fn bad() -> i64:\n    fail "boom"\nfn main():\n    println(bad())\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90015a.py', k], tests, ref)
