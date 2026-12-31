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


def emit_csquared(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'csquared92015')


wrap = {
    'csquared92015': emit_csquared,
}


_CSQUARED_CTRL_1 = """\
var person = {
    var name = "chris";
    var age = 21;
    var toString = () => name + ": " + age;
};
person["name"] = "ada";
println(person.toString());

var box = {};
box <- 10;
box <- 20;
box <- 30;
var first;
var last;
first <- box;
box -> last;
println(first + "-" + last + "-" + count(box));

var letters = ["x", "y", "z"];
foreach (ch in letters) {
    print(ch);
}
println("");
"""

_CSQUARED_CTRL_2 = """\
var makeAdder = (base) => (x) => base + x;
var addFive = makeAdder(5);

var fib = (n) => {
    if (n <= 1) {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
};

var arr = [addFive(3), fib(7)](4);
arr[3] = 99;
var i = 0;
while (i < count(arr)) {
    if (arr[i]) {
        println(i + "=" + arr[i]);
    } else {
        println(i + "=null");
    }
    i = i + 1;
}
"""

_CSQUARED_CTRL_3 = """\
var r = 3.5;
var n = toInt(r);
var f = toReal(n) + 0.25;
println(isReal(r) + "," + isInt(n) + "," + isBool(true) + "," + f);

var word = "hi";
foreach (c in word) {
    print("[" + c + "]");
}
println("");

var acc = 10;
lock (acc) {
    acc = acc * 2 + 1;
}
inject("acc = acc + 4;");
println(toString(acc) + ":" + empty("") + ":" + empty("a"));
"""

_CSQUARED_CTRL_4 = """\
var sum = 0;
var nums = [2, 4, 6, 8];
parallel foreach (v in nums) {
    lock (sum) {
        sum = sum + v;
    }
}
var doubled = async (() => sum * 2)();
var ok = (sum == 20) & !(false | (3 != 3));
println(sum + ":" + doubled + ":" + ok);
"""


SPECS = {
    'csquared92015': (
        'csquared',
        'CSquared interpreted language (var letters-only ids, ints/full reals/arrays/objects, lambdas, <-/-> anon ops, foreach/while/if/else, lock/async/parallel foreach, inject, print/println) / CPython WASI',
        'https://github.com/chcaru/csquared',
        [
            (_CSQUARED_CTRL_1, 'ada: 21\n10-30-1\nxyz\n'),
            (_CSQUARED_CTRL_2, '0=8\n1=13\n2=null\n3=99\n'),
            (_CSQUARED_CTRL_3, 'true,true,true,3.25\n[h][i]\n25:true:false\n'),
            (_CSQUARED_CTRL_4, '20:40:true\n'),
        ],
        [
            'x = 5;\nprint(x);\n',
            'var x = .5;\nprint(x);\n',
            'var a1 = 5;\nprint(a1);\n',
            'print(missingVar);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92015a.py', k], tests, ref)
