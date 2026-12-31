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


def emit_jimlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jimlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jim89049')


wrap = {
    'jim89049': emit_jimlang,
}


_JIMLANG_CTRL_1 = """\
function two() { return 2 ; } ;
function one() { return 1 ; } ;
var x = one() + two() ;
println("this message is from jimlang!!!");
println(x);

function fib(n) {
    if (n <= 1) { return n; }
    return fib(n - 1) + fib(n - 2);
}

function find_first_gt(arr, limit) {
    for (var i = 0; i < arr.length; i = i + 1) {
        if (arr[i] > limit) {
            return arr[i];
        }
    }
    return -1;
}

println(fib(8));
println(find_first_gt([3, 7, 12, 19], 10));
"""

_JIMLANG_CTRL_2 = """\
var o = { a: 1, b: [2, 3] };
var j = json_encode(o);
var decoded = json_decode(j);
println(j);
println(decoded.b[1]);

var scores = [2, 3, 5, 7];
var sum = 0;
var k = 0;
while (k < scores.length) {
    sum = sum + scores[k];
    k = k + 1;
}
println("sum=" + sum);
"""

_JIMLANG_CTRL_3 = """\
var p = println;
p("ok");

function add(a, b) {
    return a + b;
}
var d = add;
p(d(2, 3));

function mul3(a, b, c) {
    return a * b + c;
}
var f = partial(mul3, 4);
p(f(5, 6));
"""

_JIMLANG_CTRL_4 = """\
var multi = '''alpha
beta
gamma''';
println(multi);
println(1 + 2 * 3);
var rec = { "user-id": "u123", active: true };
println(rec["user-id"]);
println(rec.active);
"""


SPECS = {
    'jim89049': (
        'jimlang',
        'JimLang JVM/CatBase language (var, first-class functions, closures, partial, early return, if/while/for, arrays, objects, json_encode/json_decode, triple-quoted strings, println) / CPython WASI',
        'https://github.com/dafei1288/jimlang',
        [
            (_JIMLANG_CTRL_1, 'this message is from jimlang!!!\n3\n21\n12\n'),
            (_JIMLANG_CTRL_2, '{"a":1,"b":[2,3]}\n3\nsum=17\n'),
            (_JIMLANG_CTRL_3, 'ok\n5\n26\n'),
            (_JIMLANG_CTRL_4, 'alpha\nbeta\ngamma\n7\nu123\ntrue\n'),
        ],
        [
            'println(missing_var);\n',
            'function add(a, b) { return a + b; }\nprintln(add(1));\n',
            'println(10 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89049a.py', k], tests, ref)
