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


def emit_hudson(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hudson-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'hudson89052')


wrap = {
    'hudson89052': emit_hudson,
}


_HUDSON_CTRL_1 = """\
// Recursive factorial & README loop example
fnc factorial(n int) int {
    if (n == 0) {
        return 1;
    } else {
        return n * factorial(n - 1);
    }
}

int i = 0;
while (i < 4) {
    print(i);
    i++;
}
if (i == 4) {
    print("Done!");
} else {
    print("Err");
}
int res = factorial(6);
print(res);
"""

_HUDSON_CTRL_2 = """\
int sum = 0;
for (int k = 1; k <= 10; k++) {
    if (k == 4 || k == 6) {
        continue;
    }
    if (k == 9) {
        break;
    }
    sum += k;
}
print(sum);

int x = 100;
x -= 15;
x *= 2;
x /= 5;
x %= 19;
x--;
print(x);
"""

_HUDSON_CTRL_3 = """\
int a = (1 << 4) | 3;
int b = (a ^ 5) & 31;
int c = (b >> 1) + (~0);
int ok = (a < b) && !(0 || (3 == 4));
str msg = "vals:" + "\\t";
print(a);
print(b);
print(c);
print(ok);
print(msg + "\\"ok\\"");
"""

_HUDSON_CTRL_4 = """\
fnc apply_twice(fn (x int) int, v int) int {
    return fn(fn(v));
}

fnc make_adder(base int) fnc {
    return fnc (n int) int {
        return base + n;
    };
}

fnc add7 = make_adder(7);
print(apply_twice(add7, 10));
print(apply_twice(fnc (z int) int { return z * 2; }, 5));
"""


SPECS = {
    'hudson89052': (
        'hudson-lang',
        'Hudson statically-typed imperative language (int/str/fnc, if/else, while, for, break/continue, bitwise/logical ops, named & anonymous closures, print) / CPython WASI',
        'https://github.com/cdoucy/hudson-lang',
        [
            (_HUDSON_CTRL_1, '0\n1\n2\n3\nDone!\n720\n'),
            (_HUDSON_CTRL_2, '26\n14\n'),
            (_HUDSON_CTRL_3, '19\n22\n10\n1\nvals:\t"ok"\n'),
            (_HUDSON_CTRL_4, '24\n20\n'),
        ],
        [
            'int x = "not_an_int";\nprint(x);\n',
            'print(undeclared_var);\n',
            'int y = 10 / 0;\nprint(y);\n',
            'break;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89052a.py', k], tests, ref)
