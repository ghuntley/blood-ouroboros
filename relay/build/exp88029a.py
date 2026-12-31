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


def emit_splax(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('splax wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'splax88029')


wrap = {
    'splax88029': emit_splax,
}


# --- Positive controls & negative checks ---

_SPLAX_CTRL_1 = """\
// Variables, null default, lexical scoping, and arithmetic
let uninit;
let a = 1;
let f = 2.5;
print uninit;
{
    let a = 2;
    print a;
}
print a;
print (17 % 5) + (7 / 2) + f - (-a);
"""

_SPLAX_CTRL_2 = """\
// Conditionals, boolean logic, and comparison operators
let x = 10;
let y = 20;
if (x < y and !(x == y)) {
    print "ordered";
} else {
    print "bad";
}
if (x > y or y >= 20) {
    print true;
} else {
    print false;
}
if (x != 10) {
    print "fail";
} else if (x <= 10) {
    print "le10";
} else {
    print "other";
}
"""

_SPLAX_CTRL_3 = """\
// While loop and for loop accumulation
let w = 4;
let prod = 1;
while (w > 1) {
    prod = prod * w;
    w = w - 1;
}
print prod;

let sum = 0;
for (let i = 0; i < 5; i = i + 1) {
    sum = sum + i;
}
print sum;
"""

_SPLAX_CTRL_4 = """\
// Functions, string concatenation, closures, and recursion
fn greet(name) {
    print "Hello " + name;
}

fn countdown(n, prefix) {
    if (n > 0) {
        print prefix;
        countdown(n - 1, prefix + "!");
    }
}

greet("Splax");
countdown(3, "go");
"""


SPECS = {
    'splax88029': (
        'splax',
        'Splax dynamically-typed tree-walk language (// comments, let/null, +-*/% comparisons/and/or/!, lexical {} scopes, if/else, while, for, fn, print expr;) / CPython WASI',
        'https://github.com/prashantrahul141/splax',
        [
            (_SPLAX_CTRL_1, 'null\n2\n1\n9.0\n'),
            (_SPLAX_CTRL_2, 'ordered\ntrue\nle10\n'),
            (_SPLAX_CTRL_3, '24\n10\n'),
            (_SPLAX_CTRL_4, 'Hello Splax\ngo\ngo!\ngo!!\n'),
        ],
        [
            'print "missing semicolon"\n',
            'print unknown_var;\n',
            'print 1 + "bad";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88029a.py', k], tests, ref)
