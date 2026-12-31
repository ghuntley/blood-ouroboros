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


def emit_snip(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import "io";\n'
        'io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'snip88039')


wrap = {
    'snip88039': emit_snip,
}


# --- Positive controls & negative checks ---

_SNIP_CTRL_1 = """\
// Variables, objects, arrays, if/else, for loop, and global builtins
let x = 5;
let y = 10;
let person = { name: "John", age: 30 };
let arr = [1, 2, 3];
let sum = 0;
for (let i = 0; i < 5; i = i + 1) {
    sum = sum + i;
}
let branch = "less";
if (x > 3) {
    branch = "greater";
} else {
    branch = "less";
}
print(person.name, arr[0], sum, x + y, branch);
print(len("hello"), type(42), str(true), int("123"), bool(0), bool([1]));
"""

_SNIP_CTRL_2 = """\
// Recursive functions, closures, while loop, and io.print/io.println
import "io";

function fib(n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

function make_adder(base) {
    return function(delta) {
        return base + delta;
    };
}

let add10 = make_adder(10);
let k = 0;
io.print("fibs:");
while (k < 7) {
    io.print(" " + str(fib(k)));
    k = k + 1;
}
io.println("");
io.println("add10(32)=" + str(add10(32)));
"""

_SNIP_CTRL_3 = """\
// String, array, and math stdlib modules
import "string";
import "array";
import "math";

let words = string.split(string.strip("  snip,lang,test  "), ",");
let joined = string.join("-", words);
let nums = array.range(1, 6);
array.reverse(nums);
let first = array.pop(nums, 0);
print(string.upper(joined), array.len(nums), first, math.floor(math.sqrt(50)));
"""

_SNIP_CTRL_4 = """\
// Object and types modules (JSON round-trip and dictionary merge)
import "object";
import "types";

let base = { a: 1, b: 2 };
let extra = object.create({ b: 20, c: 30 });
let merged = object.merge(base, extra);
let parsed = types.json_parse("[10, 20, 30]");
print(
    object.has(merged, "c"),
    object.size(merged),
    merged.b,
    parsed[1],
    types.isinstance(parsed, "array"),
    types.json_stringify(merged)
);
"""


SPECS = {
    'snip88039': (
        'snip',
        'Snip dynamically-typed interpreted language (let bindings, functions/closures, if/else, for/while loops, arrays & objects, global len/type/str/int/bool/print, and importable io/string/math/array/object/types stdlib) / CPython WASI',
        'https://github.com/snip-lang/snip',
        [
            (_SNIP_CTRL_1, 'John 1 10 15 greater\n5 number True 123 False True\n'),
            (_SNIP_CTRL_2, 'fibs: 0 1 1 2 3 5 8\nadd10(32)=42\n'),
            (_SNIP_CTRL_3, 'SNIP-LANG-TEST 4 5 7\n'),
            (_SNIP_CTRL_4, 'True 3 20 20 True {"a": 1, "b": 20, "c": 30}\n'),
        ],
        [
            'import "io";\nio.print("unterminated\n',
            'let x = 5\nprint(x);\n',
            'print(undefined_var);\n',
            'let x = 10 / 0;\nprint(x);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88039a.py', k], tests, ref)
