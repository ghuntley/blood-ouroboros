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


def _escape_hayashi_double(s):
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


def emit_hayashi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_hayashi_double(left) + D + _escape_hayashi_double(right) + '", end="")\n'
    return _make_source(raw, prog, 'hayashi91024')


wrap = {
    'hayashi91024': emit_hayashi,
}


_HAYASHI_CTRL_1 = """\
// Block scoping, const vs let, and closures
const BASE = 10
let x = 5
if true {
    let temp = 7
    x = x + temp
}
fn add(a, b) {
    let s = a + b
    return s
}
let scale = |v| v * 2
let total = add(BASE, scale(x))
print("total =", total)
"""

_HAYASHI_CTRL_2 = """\
// Pipe chains, list transformations, and f-string formatting
let out = [5, 3, 1, 4, 2]
    |> filter(|x| x > 2)
    |> sort
    |> map(|x| x * 10)
    |> reverse
let joined = join(out, "-")
let ratio = 12.5
print(f"vals={joined}, r={ratio:.2f}")
"""

_HAYASHI_CTRL_3 = """\
// Match expressions, for-range loops, while/continue/break, and try/catch
let acc = 0
for i in 1..7 {
    if i == 4 {
        continue
    }
    acc += i
}
let label = match acc {
    17 => "seventeen",
    _ => "other"
}
let msg = ""
try {
    assert(false, "bad input")
} catch e {
    msg = e
}
print(label, msg, sep=":")
"""

_HAYASHI_CTRL_4 = """\
// Dicts, regex builtins, membership, and recursive fn
fn fib(n) {
    if n < 2 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}
let cfg = {"host": "box", "port": 8080}
let ok = "ox" in cfg["host"]
let num = regexs("ver=3.14", "([0-9]+\\.[0-9]+)")
print(fib(9), ok, num, sep="|")
"""


SPECS = {
    'hayashi91024': (
        'hayashi',
        'Hayashi econometrics/scripting language (let/const, block scope, fn/closures, if/match/for/while/try, |> pipes, lists/dicts, f-strings, print sep/end) / CPython WASI',
        'https://github.com/sheep-farm/hayashi',
        [
            (_HAYASHI_CTRL_1, 'total = 34\n'),
            (_HAYASHI_CTRL_2, 'vals=50-40-30, r=12.50\n'),
            (_HAYASHI_CTRL_3, 'seventeen:bad input\n'),
            (_HAYASHI_CTRL_4, '34|true|3.14\n'),
        ],
        [
            'const K = 1\nK = 2\nprint(K)\n',
            'const PI = 3\nif true {\n    let PI = 4\n    print(PI)\n}\n',
            'print(missing_var)\n',
            'assert(false, "fail")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91024a.py', k], tests, ref)
