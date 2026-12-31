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


def emit_axscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('AxScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'axscript91003')


wrap = {
    'axscript91003': emit_axscript,
}


_AXSCRIPT_CTRL_1 = """\
// Variables, comparisons, arrays, and functions
var x = 42;
var result = x + 8;
print result;

var num = 7;
compeq(num, 5) {
    print "eq5";
} else if compg(num, 5) {
    print "gt5";
} else {
    print "lt5";
}

var mixedArray = [1, 2, "hello", true, 3.14];
mixedArray[1] = 200;
print mixedArray;

var data;
data[5] = {1, 2, 3};
print data;

fun add(a, b) {
    return a + b;
}
print "sum=" + add(add(1, 2), add(3, 4));
"""

_AXSCRIPT_CTRL_2 = """\
/* Multi-line
   loop and break/continue test */
var acc = 0;
loop i = 0 to 10 step 2 {
    compeq(i, 4) {
        continue;
    }
    compeq(i, 10) {
        break;
    }
    acc = acc + i;
}
print acc;

loop k = 5 to 1 down {
    compneq(k, 3) and compge(k, 2) {
        print "k=" + k;
    }
}
"""

_AXSCRIPT_CTRL_3 = """\
fun fib(n) {
    comple(n, 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

var a1 = [10, 20];
var a2 = [30, 40];
var joined = a1 + a2;
print joined[3];

var ok = true;
var no = false;
compeq(ok, true) or compeq(no, true) {
    print "fib7=" + fib(7);
}
print "done\\t!";
"""

_AXSCRIPT_CTRL_4 = """\
fun fact(n) {
    compl(n, 2) {
        return 1;
    }
    return n * fact(n - 1);
}

var v = 100 / 4 - 5 * 2;
print v;
print fact(6);
"""


SPECS = {
    'axscript91003': (
        'AxScript',
        'AxScript imperative/functional scripting language (var, dynamic & fixed-size arrays, compeq..compl, and/or/not, loop to/down/step, fun/return, print) / CPython WASI',
        'https://github.com/sthaarwin/AxScript',
        [
            (_AXSCRIPT_CTRL_1, '50\ngt5\n[1, 200, "hello", true, 3.14]\n[1, 2, 3, 0, 0]\nsum=10\n'),
            (_AXSCRIPT_CTRL_2, '16\nk=5\nk=4\nk=2\n'),
            (_AXSCRIPT_CTRL_3, '40\nfib7=13\ndone\t!\n'),
            (_AXSCRIPT_CTRL_4, '15\n720\n'),
        ],
        [
            'print(missing_var);\n',
            'var x = "hello" - 5;\n',
            'var arr = [1, 2, 3]; print arr[10];\n',
            'fun add(a, b) { return a + b; } print add(1);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91003a.py', k], tests, ref)
