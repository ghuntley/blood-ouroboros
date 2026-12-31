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


def emit_brainspoil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []

    def emit_text(s):
        buf = []
        for ch in s:
            if ch in '"\\\n\r\t' or ord(ch) < 32 or ord(ch) == 127:
                if buf:
                    parts.append('"' + ''.join(buf) + '";')
                    buf.clear()
                if ch == '\n':
                    parts.append('"\\n";')
                else:
                    parts.append(f'print {ord(ch)};')
            else:
                buf.append(ch)
        if buf:
            parts.append('"' + ''.join(buf) + '";')

    emit_text(left)
    parts.append('"' + D + '";')
    emit_text(right)
    prog = ''.join(parts) + '\n'
    return _make_source(raw, prog, 'brainspoil91059')


wrap = {
    'brainspoil91059': emit_brainspoil,
}


_CTRL_1 = """\
# Factorial and boolean logic
const BASE = '0';
let i = 5;
let acc = 1;
while i {
    acc = acc * i;
    i = i - 1;
}
"5!=";
print acc;
"\\n";
if (acc > 100) && !(acc < 120) {
    "ok\\n";
} else {
    "no\\n";
}
"""

_CTRL_2 = """\
# Lexical scopes, shadowing, and comparisons
let a = 65;
{
    let a = 66;
    print a;
}
print a;
if a == 65 {
    ":eq";
}
if (a <= 64) || (a >= 65) {
    ":ge";
}
"\\n";
"""

_CTRL_3 = """\
# Arrays and pass-by-reference macros
const N = 4;
arr xs[N];
xs[0] = 70;
xs[1] = 79;
xs[2] = 79;
xs[3] = 33;

macro bump(&v, delta) {
    v = v + delta;
}

macro dump(&a, len) {
    let idx = 0;
    while idx < len {
        print a[idx];
        idx = idx + 1;
    }
}

let k = 1;
bump(&k, 2);
xs[3] = xs[3] + k;
dump(&xs, N);
"\\n";
"""

_CTRL_4 = """\
# Value-returning macro* with Result
macro* poly(x, y) {
    Result = 2 + 3 * (x - y);
}

macro* sum_range(n) {
    let s = 0;
    while n {
        s = s + n;
        n = n - 1;
    }
    Result = s;
}

let r = poly(25, 4);
print r;
let t = sum_range(11);
print t;
"\\n";
"""


SPECS = {
    'brainspoil91059': (
        'Brainspoil',
        'Brainspoil C-like Brainfuck-targeting language (8-bit unsigned ints, const, arr, lexical scopes, if/else, while, macro/macro* with Result and & ref params, print/read, string literals) / CPython WASI',
        'https://github.com/Laxin0/Brainspoil',
        [
            (_CTRL_1, '5!=x\nok\n'),
            (_CTRL_2, 'BA:eq:ge\n'),
            (_CTRL_3, 'FOO$\n'),
            (_CTRL_4, 'AB\n'),
        ],
        [
            'const C = 10;\nC = 20;\nprint C;\n',
            'let x = 10 / 2;\nprint x;\n',
            'print missing_var;\n',
            'macro mut(&a) { a = 1; }\nlet x = 0;\nmut(x);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91059a.py', k], tests, ref)
