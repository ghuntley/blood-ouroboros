"""Build contract for Wave 880 Lane 22 (work/exp880/a22): borzoi."""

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


def emit_borzoi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'cfn printf(byte[] fmt, *) int\n'
        'fn main() {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'borzoi88022')


wrap = {
    'borzoi88022': emit_borzoi,
}


_BORZOI_CTRL_1 = """\
# Basic arithmetic, cfn alias, for/while/do-while, break/continue
cfn print from printf(byte[] format, *) int
fn main() int {
    let int a = 8
    let int b = 3
    let int sum = 0
    for i from 0 until a {
        mut sum = sum + i
    }
    while a > b {
        if a == 5 { mut a = a - 1 continue }
        mut a = a - 1
    }
    do while a > b {
        mut a = a - 1
    }
    while true {
        mut a = a + 1
        if a == 10 break
    }
    print("sum=%d a=%d\\n", sum, a)
    ret 0
}
"""

_BORZOI_CTRL_2 = """\
# Order-independent functions, runtime array allocation *(len), string concat, GC &&
fn main() {
    let byte[] a = "Hello, "
    let byte[] b = "Borzoi!"
    printf("%s\\n", concat(a, b))
}

fn concat(byte[] a, byte[] b) byte[] && {
    let byte[] c = *(a.len + b.len)
    for i from 0 until a.len mut c[i] = a[i]
    for i from a.len until b.len + a.len mut c[i] = b[i - a.len]
    ret c
}

cfn printf(byte[] fmt, *) int
"""

_BORZOI_CTRL_3 = """\
# Pointers (@, @@), heap allocation (let@), and structs (type / Name!{...})
type labeledv3 {
    byte[] label,
    int x,
    int y,
    int z
}

cfn printf(byte[] fmt, *) int

fn main() {
    let int v = 5
    let int@ vp = @v
    let int@@ vpp = @vp
    mut vpp@@ = 12
    let@ int hv = 7

    let labeledv3 a = labeledv3!{&"V:", 1, 2, 3}
    let labeledv3 b = labeledv3!{label = &"B", x = 2, y = 4, z = 6}
    mut a.x = 4
    let labeledv3@ ap = @a
    mut ap@.y = 9
    printf("%s%d,%d,%d\\n", a.label, v + hv@, a.x * b.z, ap@.y)
}
"""

_BORZOI_CTRL_4 = """\
# Fixed-size/literal arrays, casts (->byte, ->float), and boolean logic (and/or)
cfn printf(byte[] fmt, *) int

fn main() {
    let int[] xs = [10, 20, 30, 40]
    let int[4] ys = []
    mut ys[0] = xs[1] + xs[2]
    let int n = 261
    let byte by = n->byte
    let float fl = ys[0]->float
    if (true and not_zero(by)) or false {
        printf("by=%d fl=%.1f\\n", by, fl)
    }
}

fn not_zero(byte b) int {
    ret b != 0
}
"""


SPECS = {
    'borzoi88022': (
        'borzoi',
        'Borzoi C-like statically-typed compiled language with frame-based GC and no semicolons (cfn [alias from] imports, fn order-independent functions, ret, let/let@, mut, if, for..from..until, while, do while, break/continue, type structs with Name!{...}, @/@@ pointers, []/[N]/*(len) arrays, ->type casts, && GC frames, # comments, printf) / CPython WASI',
        'https://github.com/meowgoo-me/borzoi',
        [
            (_BORZOI_CTRL_1, 'sum=28 a=10\n'),
            (_BORZOI_CTRL_2, 'Hello, Borzoi!\n'),
            (_BORZOI_CTRL_3, 'V:19,24,9\n'),
            (_BORZOI_CTRL_4, 'by=5 fl=50.0\n'),
        ],
        [
            'fn main() {\n    unknown_fn(1)\n}\n',
            'cfn printf(byte[] fmt, *) int\nfn main() {\n    let int x = 10\n    mut y = 20\n}\n',
            'cfn printf(byte[] fmt, *) int\nfn main() {\n    let int[] xs = [1, 2]\n    printf("%d", xs[5])\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88022a.py', k], tests, ref)
