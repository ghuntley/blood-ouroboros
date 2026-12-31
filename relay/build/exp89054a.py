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


def emit_qkumascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'qkumascript89054')


wrap = {
    'qkumascript89054': emit_qkumascript,
}


_QKS_CTRL_1 = """\
// Recursive factorial & while loop
var fact = function(n) {
    if (n < 2) {
        return 1;
    } else {
        return n * fact(n - 1);
    }
};

var k = 1;
while (k < 6) {
    println "" + k + "!=" + fact(k);
    k = k + 1;
}
"""

_QKS_CTRL_2 = """\
var sum = 0;
for (var i = 1; i < 10; i = i + 1) {
    if (i % 2 == 0 || i == 7) {
        sum = sum + i;
    }
}
print "sum=";
println sum;
println (sum == 27 && !(sum < 10));
println -sum + 100;
"""

_QKS_CTRL_3 = """\
var make_affine = function(a, b) {
    return function(x) {
        return a * (x ** 2) + b;
    };
};

var f = make_affine(3, 5);
println f(4);
print "tab\\t\\"q\\"\\\\end\\n";
"""

_QKS_CTRL_4 = """\
var check = function(n) {
    if (n < 0) {
        return "neg";
    }
    if (n == 0) {
        return "zero";
    }
    return "pos";
};

var void_early = function(x) {
    if (x < 0) {
        return;
    }
    println x;
};

debug 2 ** 3 ** 2;
println check(-3);
println check(0);
println check(9);
void_early(-1);
void_early(42);
"""


SPECS = {
    'qkumascript89054': (
        'QKumaScript',
        'QKumaScript Bison-style scripting language (var, closures via function(...), if/else, while, for, print/println/debug/return, arithmetic/boolean ops) / CPython WASI',
        'https://github.com/querykuma/QKumaScript',
        [
            (_QKS_CTRL_1, '1!=1\n2!=2\n3!=6\n4!=24\n5!=120\n'),
            (_QKS_CTRL_2, 'sum=27\n1\n73\n'),
            (_QKS_CTRL_3, '53\ntab\t"q"\\end\n'),
            (_QKS_CTRL_4, '[debug] 512\nneg\nzero\npos\n42\n'),
        ],
        [
            'println missing_var;\n',
            'println 10 / 0;\n',
            'return 42;\n',
            'var x = "unterminated;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89054a.py', k], tests, ref)
