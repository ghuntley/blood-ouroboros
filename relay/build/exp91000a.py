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


def _escape_ferris(s):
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
            raise ValueError(f'Unsupported control character in ferris-lang string: 0x{o:02x}')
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


def emit_ferris(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ferris-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_ferris(left) + D + _escape_ferris(right) + '");\n'
    return _make_source(raw, prog, 'ferris91000')


wrap = {
    'ferris91000': emit_ferris,
}


_FERRIS_CTRL_1 = """\
// Fibonacci sequence and countdown
let a = 0;
let b = 1;
let count = 0;
print("Fibonacci:");
print(a);
print(b);
while (count < 8) {
    let next = a + b;
    print(next);
    a = b;
    b = next;
    count = count + 1;
}
"""

_FERRIS_CTRL_2 = """\
// Conditionals, nested else, and arithmetic precedence
let temperature = 75;
if (temperature > 80) {
    print("It's hot!");
} else {
    if (temperature > 60) {
        print("Perfect weather!");
    } else {
        print("It's cold!");
    }
}
let width = 10;
let height = 5;
let area = width * height;
print("Area: " + area);
let neg = -3 + 10 * 2 - 4 / 2;
print(neg);
"""

_FERRIS_CTRL_3 = """\
// String escapes, comparisons, and equality
let tag = "row\\t1\\n\\"ok\\"\\\\end";
print(tag);
if ("alpha" == "alpha") {
    print("eq-str");
}
if ("alpha" != "beta") {
    print("neq-str");
}
let f = 3.14;
print("pi=" + (f * 2));
"""

_FERRIS_CTRL_4 = """\
// Reassignment, blocks, and comparison operators
let sum = 0;
let i = 1;
while (i <= 5) {
    {
        sum = sum + i;
    }
    i = i + 1;
}
print(sum);
if (sum >= 15) {
    if (10 < 20) {
        print("range-ok");
    }
}
"""


SPECS = {
    'ferris91000': (
        'ferris-lang',
        'Ferris educational imperative language (let decls/assign, numbers/strings, \\n/\\t/\\r/\\\\/\\" escapes, + concat, arithmetic/comparisons, if/else, while, blocks, // comments, print(expr);) / CPython WASI',
        'https://github.com/lazzerex/ferris-lang',
        [
            (_FERRIS_CTRL_1, 'Fibonacci:\n0\n1\n1\n2\n3\n5\n8\n13\n21\n34\n'),
            (_FERRIS_CTRL_2, "Perfect weather!\nArea: 50\n15\n"),
            (_FERRIS_CTRL_3, 'row\t1\n"ok"\\end\neq-str\nneq-str\npi=6.28\n'),
            (_FERRIS_CTRL_4, '15\nrange-ok\n'),
        ],
        [
            'unknown_var = 10;\nprint(unknown_var);\n',
            'let x = 10 / 0;\nprint(x);\n',
            'print("bad\\qescape");\n',
            'let s = "unterminated;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91000a.py', k], tests, ref)
