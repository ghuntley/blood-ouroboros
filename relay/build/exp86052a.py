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


def emit_pagan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pagan86052')


wrap = {
    'pagan86052': emit_pagan,
}


# --- Positive controls & negative checks ---

_PAGAN_CTRL_1 = """\
/* Block comment
   across lines */
// Line comment
var globalVar
var globalVar2 = 55

function calc(a, b) {
    var c = a + b
    c = (c - a) * b + c / a
    c
}

print("g2=", globalVar2, " calc=", calc(3, 4))
if (0) print(" nope")
else if ((1 & 2) | 3) {
    println(" branch=ok")
}
else {
    println(" else")
}
"""

_PAGAN_CTRL_2 = """\
// First-class closures, recursion, and while loops
function makeAdder(base) {
    function (x) { base + x }
}

function fact(n) {
    if (n <= 1) 1
    else n * fact(n - 1)
}

var add10 = makeAdder(10)
var i = 1
var sum = 0
while (i <= 5) {
    sum = sum + add10(i)
    i = i + 1
}
println("sum=", sum, " fact(5)=", fact(5))
"""

_PAGAN_CTRL_3 = """\
// Named, nested, and anonymous OOP-style structs
struct s {
    var field1
    var field2 = 2
    struct s2 {
        var field1 = 6
        var field2
    }
}

s.field2 = 5
s.s2.field2 = 3

function Object() {
    struct {
        var v
        function getV() { v }
        function setV(value) { v = value }
        function complexCalculation(number) { v = ((v + v) * number) }
        function copy(otherObject) { v = otherObject.v }
    }
}

var obj1 = Object()
obj1.setV(10)
obj1.complexCalculation(22)
var obj2 = Object()
obj2.copy(obj1)
println("s=", s.field2, ":", s.s2.field2, " obj2=", obj2.getV())
"""

_PAGAN_CTRL_4 = """\
// Array and string built-ins
var arr = Array(4)
var i = 0
while (i < 4) {
    arraySet(arr, i, (i + 1) * 10)
    i = i + 1
}
var msg = "Pagan!"
var n = stringLength(msg)
println("a2=", arrayGet(arr, 2), " len=", n, " ch=", getStringCharacter(msg, n - 1))
arrayDelete(arr)
"""


SPECS = {
    'pagan86052': (
        'pagan',
        'Pagan dynamically-typed semicolon-free C-like language (var, first-class function closures, last-expr return, nested/anonymous structs, if/else, while, Array/string/print builtins) / CPython WASI',
        'https://github.com/prwoodbury/pagan',
        [
            (_PAGAN_CTRL_1, 'g2=55 calc=18 branch=ok\n'),
            (_PAGAN_CTRL_2, 'sum=65 fact(5)=120\n'),
            (_PAGAN_CTRL_3, 's=5:3 obj2=440\n'),
            (_PAGAN_CTRL_4, 'a2=30 len=6 ch=!\n'),
        ],
        [
            'var x = 1;\n',
            'println(undeclaredVar)\n',
            '/* unterminated comment\nprintln("bad")\n',
            'var a = Array(2)\narrayDelete(a)\narrayGet(a, 0)\n',
            '@MissingInclude.pgn\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86052a.py', k], tests, ref)
