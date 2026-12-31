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


def _escape_squ1d_dq(s):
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
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_squ1dcc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'io.echo("{_escape_squ1d_dq(left)}{D}{_escape_squ1d_dq(right)}");\n'
    return _make_source(raw, prog, 'squ1dcc93039')


wrap = {
    'squ1dcc93039': emit_squ1dcc,
}


_SQU1D_CTRL_1 = """\
# Legacy def(), 1.5 >> functions, higher-order calls, for loop, suppress #
var add = def(a, b) {
    return a + b
};
apply >> (fn, x, y) {
    fn(x, y)
};
var prod = def(x, y) {
    return x * y;
}(3, 4);
suppress 123 + 456
var nums = [10, 20, 30];
var acc = 0;
for (var i = 0; i < array.cat(nums); i = i + 1) {
    acc = acc + nums[i];
}
io.echo(apply(add, 10, 20), "|", prod, "|", acc, "\n");
"""

_SQU1D_CTRL_2 = """\
# Hex literals, conditional expressions, while(true)+break/continue, types #
var hx = 0xFF
var hx2 = 0xABCDEF
var fl = 2.5
var flag = true
var nothing = null
var msg = if (hx > 100 and !false or nothing != null) { "Pos" } el { "Neg" };
var i = 0;
var evens = "";
while (true) {
    suppress if (i >= 6) {
        break
    }
    var cur = i;
    suppress i = i + 1
    if (cur % 2 != 0) {
        continue
    }
    evens = evens + type.d2s(cur);
}
io.echo(hx, "|", hx2, "|", type.tp(hx), "|", msg, "|", evens, "|", type.s2i("42") + type.fl2i(fl), "|", flag, "\n");
"""

_SQU1D_CTRL_3 = """\
# Closures, hash maps (bracket & dot), arrays, string builtins, io.write #
makeCounter >> (start) {
    var count = start;
    return def(step) {
        count = count + step;
        return count;
    };
};
var next = makeCounter(10);
var a = next(5);
var b = next(2);
var student = {
    "name": "John",
    "grades": [85, 92, 78],
    "active": true
};
array.append(student["grades"], 96);
var last = array.pop(student["grades"]);
array.remove(student["grades"], 1);
var words = string.sepr(string.trim("  squ1d lang  "), " ");
var joined = io.write(string.upper(words[0]), ":", string.lower(words[1]));
io.echo(a, "|", b, "|", student.name, "|", last, "|", array.join(student["grades"], ","), "|", joined, "\n");
"""

_SQU1D_CTRL_4 = """\
# unblock, << error pipe, <<< ok pipe, three quote styles, math builtins #
divide >> (a, b) {
    if (b == 0) {
        return {"ok": false, "value": null, "error": "zero"};
    }
    return {"ok": true, "value": a / b, "error": null};
}
var r1 = divide(10, 2);
var r2 = divide(10, 0);
unblock var crashed = def() { return missing_sym }();
var q1 = "A\\"B";
var q2 = 'C\\'D';
var q3 = `E\\`F`;
var m = type.fl2i(math.sqrt(math.pow(3, 2) + math.pow(4, 2))) + math.abs(-7);
io.echo(<<< r1, "|", << r1 == null, "|", <<< r2, "|", << r2, "|", <<< crashed, "|", << crashed != null, "|", q1, " ", q2, " ", q3, "|", m, "\n");
"""


SPECS = {
    'squ1dcc93039': (
        'squ1dcc',
        'SQU1DLang dynamic compiled/VM language (# ... # comments, int/float/lowercase-0x-hex/bool/null/3-quote strings, var/suppress, def() and fn >> () closures, if/el exprs, while/for, unblock and <</<<< pipes, arrays/hashes, io/type/math/string/array builtins) / CPython WASI',
        'https://github.com/SQU1DMAN6/squ1dcc',
        [
            (_SQU1D_CTRL_1, '30|12|60\n'),
            (_SQU1D_CTRL_2, '0xff|0xabcdef|Hex|Pos|024|44|true\n'),
            (_SQU1D_CTRL_3, '15|17|John|96|85,78|SQU1D:lang\n'),
            (_SQU1D_CTRL_4, 'true|true|false|zero|false|true|A"B C\'D E`F|12\n'),
        ],
        [
            'io.echo(missing_var);\n',
            'var x = 10 / 0;\nio.echo(x);\n',
            'io.echo("age=" + 42);\n',
            'var x = 1; # unterminated comment\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93039a.py', k], tests, ref)
