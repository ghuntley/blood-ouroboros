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


def _escape_arcticc_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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


def emit_arcticc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_arcticc_double(left) + D + _escape_arcticc_double(right) + '");\n'
    return _make_source(raw, prog, 'arcticc83045')


wrap = {
    'arcticc83045': emit_arcticc,
}


# --- Positive controls & negative checks ---

_ARCTICC_CTRL_1 = """\
// Functions, optional type annotations, print and izpisi (from spec examples)
func minutes(readings: number): number {
    return readings * 5;
}
func greet(name) {
    print("Hello, ");
    print(name);
    print("\\n");
}
print(minutes(3), ";");
izpisi(minutes(4), ";");
greet("ArcticC");
"""

_ARCTICC_CTRL_2 = """\
/* Recursion, while loop, if/else if/else, and boolean xor/and/or/not */
func fib(n: number): number {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

a = 84;
b = 30;
while (b != 0) {
    r = a % b;
    a = b;
    b = r;
}

flag = (true xor false) and (not false) and (false or (a == 6));
if (fib(7) > 20) {
    print("big");
} else if (flag) {
    print("fib7=", fib(7), ",gcd=", a, "\\n");
} else {
    print("bad");
}
"""

_ARCTICC_CTRL_3 = """\
#jezik sl
func vsota(xs) {
    total = 0;
    za x v xs {
        ce (x > 2) {
            total = total + x;
        } sicer {
            total = total + 1;
        }
    }
    vrni total;
}

n = vsota([1, 2, 3, 4]);
switch (n) {
    case 9:
        izpisi("sum=${n},", resnica in (ne laz), "\\n");
    default:
        izpisi("other\\n");
}
"""

_ARCTICC_CTRL_4 = """\
// Named arguments, default parameter values, C-style for loop, and array mutation
export func scale(val: number, factor: number = 3, offset: number = 1): number {
    return val * factor + offset;
}

arr = [10, 20, 30, 40];
for (i = 0; i < len(arr); i = i + 1) {
    arr[i] = scale(offset: i, val: arr[i]);
}
print(arr[0], ":", arr[3], "\\n");
"""


SPECS = {
    'arcticc83045': (
        'ArcticC',
        'Imperative/functional language with English & Slovenian aliases (func/export func/if/while/for/switch/print/izpisi/xor/interp) / CPython WASI',
        'https://github.com/zannx/ArcticC',
        [
            (_ARCTICC_CTRL_1, '15;20;Hello, ArcticC\n'),
            (_ARCTICC_CTRL_2, 'fib7=13,gcd=6\n'),
            (_ARCTICC_CTRL_3, 'sum=9,true\n'),
            (_ARCTICC_CTRL_4, '30:123\n'),
        ],
        [
            'print("missing semicolon")\n',
            'x = undefined_var + 1;\nprint(x);\n',
            'x = 10 / 0;\nprint(x);\n',
            'print("unterminated);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83045a.py', k], tests, ref)
