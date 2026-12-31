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


_LAMBDUCK_ECHO = r"`\`\`+\``++-\`+\``++-\`-`*+"


def emit_lambduck(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    prog = _LAMBDUCK_ECHO + raw
    return _make_source(raw, prog, 'lambduck86050')


def emit_myria(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('myria wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'myria86050')


wrap = {
    'lambduck86050': emit_lambduck,
    'myria86050': emit_myria,
}


# --- Positive controls & negative checks ---

_LAMBDUCK_FIX = r"\`\`+\``++-\`+\``++-"
_LAMBDUCK_SUCC = r"\\\`+``*+-"
_LAMBDUCK_C64 = r"``\\``-+``-+``-+``-+``-++\\`+`+-\\\`*`+-"
_LAMBDUCK_C65 = "`" + _LAMBDUCK_SUCC + _LAMBDUCK_C64
_LAMBDUCK_C66 = "`" + _LAMBDUCK_SUCC + _LAMBDUCK_C65
_LAMBDUCK_PAIR = r"\\\``-*+"
_LAMBDUCK_FST = r"\`-\\+"
_LAMBDUCK_SND = r"\`-\\-"

_LAMBDUCK_CTRL_1 = r"`-``\\``-+``-+``-+``-+``-++\\`+`+-\\\`*`+-"
_LAMBDUCK_CTRL_2 = _LAMBDUCK_ECHO + "Hello, lambduck!\\`+-*\n"
_LAMBDUCK_CTRL_3 = "`" + _LAMBDUCK_FIX + r"\`-`*\`*`" + _LAMBDUCK_SUCC + "-" + "IBM"
_LAMBDUCK_CTRL_4 = (
    "`"
    + (r"\`\`*" + "`" + _LAMBDUCK_FST + "+`+`" + _LAMBDUCK_SND + "-")
    + "``"
    + _LAMBDUCK_PAIR
    + _LAMBDUCK_C65
    + _LAMBDUCK_C66
)

_MYRIA_CTRL_1 = """\
# Types, casts, strings as char lists, and dot-indexing
let m = "Hello, world"
let ok1 = ('H' == m.0)
let ok2 = (2 == Int("94"))
let ok3 = (50 == Int(50.55))
let ok4 = (Char == Type('c'))
let ok5 = (Type == Type(Type("type")))
print(ok1, ok2, ok3, ok4, ok5, m)
"""

_MYRIA_CTRL_2 = """\
# Blocks, if-expressions, while loops, non-short-circuiting &&, compound assign
var acc = 0
var i = 1
let last_val = while i <= 5 {
    acc += i
    i += 1
    acc
}
var side = 0
let bump = func() { side += 1; true }
let cond = false && bump()
let label = if acc == 15 && !cond {
    let x = 10
    x * 2 + mod(17, 5)
} else {
    0
}
print(acc, last_val, side, label)
"""

_MYRIA_CTRL_3 = """\
# Functions, recurs, lists, get/replace, and uninitialized let
let fact
fact = func(n) {
    if n <= 1 { 1 } else { n * recurs(n - 1) }
}
var xs = [10, 20, 30]
let ys = replace(xs, -1, 99)
print(fact(6), get(xs, -1), get(ys, -1), Int(ys))
"""

_MYRIA_CTRL_4 = """\
# Instances, empty(), class sugar, and isolated eval
class Point(x0, y0) {
    let self.x = x0
    var self.y = y0
}
let p = Point(3, 4)
p.y += 6
let inst = empty()
let inst.tag = "ok"
let hidden = 123
let ev = eval("let hidden = 7; hidden * 6")
print(p.x, p.y, inst.tag, hidden, ev)
"""


SPECS = {
    'lambduck86050': (
        'lambduck',
        'De-Bruijn lambda-calculus esolang (\\ lambda, ` apply, - here/putchar, + there/getchar, * yonder; trailing stdin) / QuickJS WASI',
        'https://github.com/imjakingit/lambduck',
        'qjs',
        ['--std', '--script', '/tools/exp86050a_lambduck86050.js'],
        [
            (_LAMBDUCK_CTRL_1, '@'),
            (_LAMBDUCK_CTRL_2, 'Hello, lambduck!\\`+-*\n'),
            (_LAMBDUCK_CTRL_3, 'JCN'),
            (_LAMBDUCK_CTRL_4, 'BA'),
        ],
        [
            'comments only without tokens\n',
            '`\\-',
            '*',
        ],
    ),
    'myria86050': (
        'myria',
        'ASCII expression-based language (# comments, { } blocks, var/let, func/recurs, if/else, class/empty(), lists/.0, print) / CPython WASI',
        'https://github.com/GrayBarredOwl/myria',
        'python',
        ['-B', '/tools/exp86050a.py', 'myria86050'],
        [
            (_MYRIA_CTRL_1, 'true true true true true Hello, world\n'),
            (_MYRIA_CTRL_2, '15 15 1 22\n'),
            (_MYRIA_CTRL_3, '720 30 99 3\n'),
            (_MYRIA_CTRL_4, '3 10 ok 123 42\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'let x\nprint(x)\n',
            'let o = empty()\nlet o.a = 1\nprint(o .a)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
