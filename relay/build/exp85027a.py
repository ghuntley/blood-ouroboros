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


def _escape_1y_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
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


def emit_1y(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('1y wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_1y_double(left) + D + _escape_1y_double(right) + '")\n'
    return _make_source(raw, prog, 'oney85027')


def emit_rawlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RawLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rawlang85027')


wrap = {
    'oney85027': emit_1y,
    'rawlang85027': emit_rawlang,
}


# --- Positive controls & negative checks ---

_ONEY_CTRL_1 = """\
// Functions, arbitrary-precision ints, persistent Vec, and pipe operator
fn fib(n) -> Int {
    if n < 2 { n } else { fib(n - 1) + fib(n - 2) }
}
fn double(x) { x * 2 }

let xs = [-1, 1, 2, 3]
let ys = push(xs, 4)
let result = ys |> filter(fn(x) { x > 0 }) |> map(double) |> sum
let big = fact(30)
println("fib={fib(10)}|xs={len(xs)}|ys={len(ys)}|pipe={result}|big={big}")
"""

_ONEY_CTRL_2 = """\
// Enums, pattern matching with guards & Or-patterns, and string interpolation
enum Opt { SomeVal(Int), Empty, Fail(String) }

fn classify(opt) {
    match opt {
        SomeVal(x) if x > 0 => "positive:{x}",
        SomeVal(_) => "non-positive",
        Empty | Fail(_) => "nothing"
    }
}

let a = classify(SomeVal(7))
let b = classify(SomeVal(0))
let c = classify(Fail("bad"))
println("{a}|{b}|{c}|{variant_name(Empty)}")
"""

_ONEY_CTRL_3 = """\
// Actors and Software Transactional Memory (shared + transact)
actor Counter {
    state count = 0
    on inc() { count = count + 1 }
    on add(k) { count = count + k }
    on get() -> Int { reply(count) }
}

let c = spawn Counter()
c ! inc()
c ! add(4)
let n = c ? get()

shared total = 10
transact {
    total = total + n
}
try {
    transact {
        total = total + 100
        raise "abort"
    }
} rescue err {
    println("actor={n}|shared={total}|err={err}")
}
"""

_ONEY_CTRL_4 = """\
// Reflection (ast_of, eval), try/rescue/ensure, and triple-quoted strings
let ast = ast_of("1 + 2")
let typ = ast["type"]
let doubled = eval("let k = 10; k * 2")
enum EvError { Bad(String) }
let v = eval("Bad(\\"boom\\")")
let trace = ""
try {
    raise "fail"
} rescue e {
    trace = "rescued:{e}"
} ensure {
    trace = trace + "|ensured"
}
let msg = \"\"\"done\\{ok\\}\"\"\"
println("{typ}|{doubled}|{variant_name(v)}|{trace}|{msg}")
"""

_RAWLANG_CTRL_1 = """\
// Functions, return values, and if/else
func add(a, b) {
    return a + b
}
func multiply(a, b) {
    return a * b
}

x = 7
if x > 5 {
    out(add(x, multiply(3, 4)))
} else {
    out("Value too small")
}
"""

_RAWLANG_CTRL_2 = """\
# While loop, elif chain, and integer division/modulo
i = 1
acc = 0
while i <= 6 {
    if i % 2 == 0 {
        acc = acc + i * 3
    } elif i == 5 {
        acc = acc + 10
    } else {
        acc = acc + i
    }
    i = i + 1
}
out("acc=" + acc + ",div=" + (47 / 5))
"""

_RAWLANG_CTRL_3 = """\
// For loop with nested conditionals and string concatenation
sum = 0
for idx = 0 to 5 {
    if idx > 1 && idx < 4 {
        sum = sum + idx * 10
    } else {
        sum = sum + idx
    }
}
out("for_sum=" + sum)
"""

_RAWLANG_CTRL_4 = """\
// Recursive function and boolean operators
func fact(n) {
    if n <= 1 {
        return 1
    }
    return n * fact(n - 1)
}

a = true
b = false
if (a or b) and not (a and b) {
    out("fact6=" + fact(6))
} else {
    out("fail")
}
"""


SPECS = {
    'oney85027': (
        '1y',
        '1y functional/concurrent language (fn/let/if-else/match/|>/actor/shared-transact/enum/try-rescue/println) / CPython WASI',
        'https://github.com/Okysu/1y',
        [
            (_ONEY_CTRL_1, 'fib=55|xs=4|ys=5|pipe=20|big=265252859812191058636308480000000\n'),
            (_ONEY_CTRL_2, 'positive:7|non-positive|nothing|Empty\n'),
            (_ONEY_CTRL_3, 'actor=5|shared=15|err=abort\n'),
            (_ONEY_CTRL_4, 'Program|20|Bad|rescued:fail|ensured|done{ok}\n'),
        ],
        [
            'println(undefined_symbol)\n',
            'let x = 10\nmatch x { 1 => "one" }\n',
            'shared s = 0\ns = 1\n',
        ],
    ),
    'rawlang85027': (
        'rawlang-language',
        'RawLang imperative/functional language (func/return/if-else/while/for-to/out/in) / CPython WASI',
        'https://github.com/Tejwardeep-Singh/rawlang-language',
        [
            (_RAWLANG_CTRL_1, '19\n'),
            (_RAWLANG_CTRL_2, 'acc=50,div=9\n'),
            (_RAWLANG_CTRL_3, 'for_sum=55\n'),
            (_RAWLANG_CTRL_4, 'fact6=720\n'),
        ],
        [
            'out(missing_var)\n',
            'if 1 < 2 {\n    out("unclosed")\n',
            'x = in\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85027a.py', k], tests, ref)
