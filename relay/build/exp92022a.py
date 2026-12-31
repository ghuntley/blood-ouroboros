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


def _escape_step(s):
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


def emit_step(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Step wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_step(left) + D + _escape_step(right) + '");\n'
    return _make_source(raw, prog, 'step92022')


wrap = {
    'step92022': emit_step,
}


_STEP_CTRL_1 = """\
# Arithmetic, string/list ops, subscript assignment, and comments
a = 123;
a = a + 1;
a = a + 1.0;
b = "abc # not a comment";
c = [10, 20, [30, 40]];
c[0] = 100;
c[2][0] = 300;
d = ("xy" * 2) + ":" + b[0] + b[2];
print(a, 6 / 4, 6 % 4, (3 + 4) * 5, d);
print(c);
"""

_STEP_CTRL_2 = """\
# Global-only variables, first-class functions, return, and builtin equality
def mutate(a) {
    b = 200;
    if (a > 50) {
        return "hi";
    }
    if (a == 50) {
        return [1, 2];
    }
    return;
}

a = 1;
b = 2;
r1 = mutate(100);
print(a, b, r1);
fn = mutate;
print(fn(50), fn(10));
print(print == print, "print" == print, None == None, [1, [2, "a"]] == [1, [2, "a"]]);
"""

_STEP_CTRL_3 = """\
# Truthiness (0, "", [], None falsy), while, break, continue, if/else, and/or
i = 0;
acc = 0;
while (i < 10) {
    i = i + 1;
    if (i < 4) {
        continue;
    }
    if (i == 8) {
        break;
    }
    acc = acc + i;
}
if (0 or "" or [] or None) {
    print("bad");
} else {
    print("acc=" + str(acc), 1 and 1, 1 and 0, 0 or 1, 1 < 2, 1 >= 2);
}
"""

_STEP_CTRL_4 = """\
# Builtins: len, int, str, sqrt, append, assert
arr = [];
append(arr, 10);
append(arr, "ok");
assert(len(arr) == 2, "len should be 2");
n = int("123") + len("abcd");
r = sqrt(144.0);
print(n, r, str([1, 2, 3]), str(None), arr);
"""


SPECS = {
    'step92022': (
        'step_language',
        'Step educational language (Python3-derived types/expressions, ; statement terminators, { } blocks, global-only variables, 1/0 truthiness, def/return/if/else/while/break/continue, print/assert/len/int/str/sqrt/append) / CPython WASI',
        'https://github.com/xharaken/step_language',
        [
            (_STEP_CTRL_1, '125.0 1.5 2 35 xyxy:ac\n[100, 20, [300, 40]]\n'),
            (_STEP_CTRL_2, '100 200 hi\n[1, 2] None\n1 0 1 1\n'),
            (_STEP_CTRL_3, 'acc=22 1 0 1 1 0\n'),
            (_STEP_CTRL_4, '127 12.0 [1, 2, 3] None [10, \'ok\']\n'),
        ],
        [
            'print(missing_var);\n',
            'x = 1;\nassert(x == 2, "bad x");\n',
            'x = 1\nprint(x);\n',
            'print("abc" / 2);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92022a.py', k], tests, ref)
