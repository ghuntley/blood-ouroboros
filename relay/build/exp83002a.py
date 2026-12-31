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


def emit_dsl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'dsl83002')


wrap = {
    'dsl83002': emit_dsl,
}


# --- Positive controls & negative checks ---

_DSL_CTRL_1 = """\
// Loop, conditional, and string + integer concatenation (from spec example)
var x = 0;
var y = 15;
while (x < y) {
    if (x == 10) {
        print "X: " + x + "\\n";
    }
    x = x + 1;
}
print "done=" + x + "\\n";
"""

_DSL_CTRL_2 = """\
/* Iterative Fibonacci and GCD using nested blocks */
var a = 0;
var b = 1;
var i = 0;
while (i < 8) {
    var next = a + b;
    a = b;
    b = next;
    i = i + 1;
}
print "fib8=" + a;

var p = 84;
var q = 30;
while (q != 0) {
    var t = p - (p / q) * q;
    p = q;
    q = t;
}
print ",gcd=" + p + "\\n";
"""

_DSL_CTRL_3 = """\
// Operator precedence, relational operators, and if-else branches
var v = (2 + 3) * 4 - 6 / 2;
print "v=" + v + ":";
if (v >= 17) {
    if (v <= 17) {
        print "exact:";
    } else {
        print "high:";
    }
} else {
    print "low:";
}
if (v > 10) {
    print (v != 0) + "," + (v == 99) + "\\n";
}
"""

_DSL_CTRL_4 = """\
// Lexical block shadowing and outer mutation
var total = 100;
if (1) {
    var delta = 25;
    total = total + delta;
    if (delta == 25) {
        var total = 7;
        print "inner=" + total + ",";
    }
}
print "outer=" + total + "\\n";
"""


SPECS = {
    'dsl83002': (
        'DSL',
        'Minimal imperative DSL (var/assignment/nested {...} blocks/if-else/while/print/arithmetic+relational exprs) / CPython WASI',
        'https://github.com/LouisJenkinsCS/DSL',
        [
            (_DSL_CTRL_1, 'X: 10\ndone=15\n'),
            (_DSL_CTRL_2, 'fib8=21,gcd=6\n'),
            (_DSL_CTRL_3, 'v=17:exact:1,0\n'),
            (_DSL_CTRL_4, 'inner=7,outer=125\n'),
        ],
        [
            'x = 5;\nprint x;\n',
            'var x = 10;\nvar x = 20;\nprint x;\n',
            'print 10 / 0;\n',
            'var x = 1\nprint x;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83002a.py', k], tests, ref)
