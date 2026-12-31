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


def emit_weaklang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('weak-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'p "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'weaklang91045')


wrap = {
    'weaklang91045': emit_weaklang,
}


_WEAK_CTRL_1 = """\
# ND-arrays, reshape (sa), shape (s), elementwise arithmetic, and 2D matrix multiply (@)
a zeroes = [0] sa [3, 3, 3];
zeroes[1, 2, 0] = 4;
p zeroes[1, 2, 0];

a mat = [1, 1] sa [2, 2];
mat = mat * 2;
p mat;
mat = mat * mat;
p mat;

a mat_a = [1, 2, 3, 4] sa [2, 2];
a mat_b = 4 * mat_a + 1;
p mat_a @ mat_b;
p s mat_a;
"""

_WEAK_CTRL_2 = """\
# Recursive functions (f/r), conditionals (i), and custom infix operators (o)
f factorial(n) {
    i (n == 1) {
        r n;
    }
    r n * factorial(n - 1);
}

o choose(n, k) {
    r factorial(n) / (factorial(k) * factorial(n - k));
}

p 5 choose 2;
p 7 choose 3;
"""

_WEAK_CTRL_3 = """\
# Loops (w), boolean precedence (A tighter than O), unary ops, assertions (v), pass-by-copy, null (N)
a j = 0;
a acc = 0;
w (j < 10) {
    j = j + 1;
    acc = acc + j;
}
p j;
p acc;

p !(T O F);
p !F;
p F A T O T;
p F A (T O F);
p -(3 + 2);
p -(-5);

f dim(mat) {
    r (s (s mat))[0];
}

f bump_copy(arr) {
    arr[0] = 99;
    r arr[0];
}

a base = [10, 20];
v dim(base) == 1;
p bump_copy(base);
p base[0];

f greet(msg, unused) {
    p msg;
}
greet("Hi", N);
"""

_WEAK_CTRL_4 = """\
# 4D reshape to 2D, float formatting, string concatenation, and nested shape queries
a arr = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16] sa [2, 2, 2, 2];
a two = arr sa [4, 4];
a half = 2.5;
a msg = "dims=" + "2d";
p (s (s arr))[0];
p (s (s two))[0];
p two[2, 3];
p half;
p msg;
"""


SPECS = {
    'weaklang91045': (
        'weak-lang',
        'WeakLang scientific/imperative language (# comments, a var decls, doubles/strings/T/F/N/nd-arrays, sa/s/@ matrix ops, A/O/! logic, i/w control flow, pass-by-copy f/r functions, custom infix o operators, v assertions, p stdout) / CPython WASI',
        'https://github.com/RArbore/weak-lang',
        [
            (_WEAK_CTRL_1, '4\n[2, 2, 2, 2] sa [2, 2]\n[4, 4, 4, 4] sa [2, 2]\n[31, 43, 67, 95] sa [2, 2]\n[2, 2]\n'),
            (_WEAK_CTRL_2, '10\n35\n'),
            (_WEAK_CTRL_3, '10\n55\nFalse\nTrue\nTrue\nFalse\n-5\n5\n99\n10\nHi\n'),
            (_WEAK_CTRL_4, '4\n2\n12\n2.5\ndims=2d\n'),
        ],
        [
            'a x = [1, 2] sa [2, 2];\nv (s x)[0] == 3;\n',
            'a x = [1, 2] sa [1, 2];\na y = [1, 2] sa [1, 2];\np x @ y;\n',
            'p missing_var;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91045a.py', k], tests, ref)
