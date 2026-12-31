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
        elif c == '\a':
            out.append('\\a')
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


def emit_tiq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tiqlang wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = []
    for ln in lines:
        if D in ln:
            left, right = ln.split(D)
            parts.append('print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n')
        else:
            parts.append('print("' + _escape_c_double(ln) + '")\n')
    return _make_source(raw, ''.join(parts), 'tiq91032')


def emit_novasrc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('novascript-source wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    parts = []
    for ln in lines:
        if D in ln:
            left, right = ln.split(D)
            parts.append('print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n')
        else:
            parts.append('print("' + _escape_c_double(ln) + '");\n')
    return _make_source(raw, ''.join(parts), 'novasrc91032')


wrap = {
    'tiq91032': emit_tiq,
    'novasrc91032': emit_novasrc,
}


_TIQ_CTRL_1 = """\
// Functions and recurrences
square n -> n * n
larger a b -> a > b ? a : b
add a: i32 b: i32 : i32 -> a + b

fib = [0, 1, ... (a, b) -> a + b]
factorial = [1, ... (x; i) -> x * i]
powers base -> [1, ... (x) -> x * base]

print(square(7))
print(larger(3, 8))
print(add(20, 22))
print(fib[10])
print(factorial[5])
print(powers(2)[10])
print(powers(3)[4])
"""

_TIQ_CTRL_2 = """\
// Range loops, while loops, skip (^), break ($)
total <- 0
[n <- 1..11] {
    n % 2 == 0 ? { ^ }
    total += n
}
print(total)

remaining <- 3
[remaining > 0] {
    print(remaining)
    remaining -= 1
}

pairs <- 0
[i <- 0..4, j <- 0..i] {
    pairs += 1
}
print(pairs)

stopped <- 0
[k <- 1..20] {
    k == 5 ? { $ }
    stopped += k
}
print(stopped)
"""

_TIQ_CTRL_3 = """\
// Option/Result, ?, ??, pattern match (~), records, slices
half n: i64 : Result[i64, i64] ->
    n % 2 == 0 ? ok(n / 2) : err(1)

half_plus_one n: i64 : Result[i64, i64] -> {
    value = ?half(n)
    ok(value + 1)
}

print(half_plus_one(40) ?? -1)
print(half_plus_one(41) ?? -1)
print(none ?? 8080)

reading = some(42)
message = reading ~ {
    some(value) => int_str(value),
    _ => "no reading"
}
print(message)

Point = { x: i64, y: i64 }
squared_length p: Point : i64 -> p.x * p.x + p.y * p.y
print(squared_length(Point { x: 3, y: 4 }))

values = [10, 20, 30, 40]
middle = values[1..3]
name = "tiqlang"
print(len(middle))
print(middle[0])
print(name[..3])
"""

_TIQ_CTRL_4 = """\
// Mutable borrows (&<-), defer (@), enum, bitwise & escaped string
increment value: &<- i64 -> {
    value += 1
}

answer = 42
count <- 41
increment(&<- count)
print(count == answer)

Light = { Red, Green }
sig = Light.Green
label = sig ~ {
    Light.Red => "stop",
    Light.Green => "go",
    _ => "other"
}
print(label)

run_defer -> {
    @print("deferred")
    print("body")
}
run_defer()

config = "{\\"name\\":\\"Tiq\\",\\"port\\":8080}"
print(config)
print((6 & 3) | (1 << 3))
"""

_NOVASRC_CTRL_1 = """\
/(
Multi-line comment in NovaScript Source
)/
mut foo = 23;
foo = 91;
print(foo);

const bar = 1 + 4;
const baz = 2 + 1;
print(bar == baz);
print(bar >= baz);
print(bar > baz);

const obj = {
    msg: "hello world",
    complex: {
        insideVar: 14
    }
};
print(obj.msg);
print(obj.complex.insideVar);

const a = "foo";
const b = "bar";
print(concat(a, b));
"""

_NOVASRC_CTRL_2 = """\
func add(x, y) {
    const value = x + y;
    value;
}

func sub(x, y) {
    const value = x - y;
    return value;
}

print(add(10, 4));
print(sub(10, 4));

const x = 3;
const y = 2;
if (x < y) {
    print(100);
} else if (x == y) {
    print(300);
} else {
    print(200);
}

mut acc = 0;
for (mut i = 1; i <= 4; i = i + 1) {
    acc = acc + i;
}
print(acc);

mut u = 1;
until (u == 4) {
    print(u);
    u = u + 1;
}
"""

_NOVASRC_CTRL_3 = """\
const arr = [1, 2, 3, "bar", ["foobar", "true"], true];
print(arr[0]);
print(arr[4][0]);

try {
    print("before error");
    const locked = "foo";
    locked = "bar";
    print("unreachable");
} catch {
    print("caught const error");
}

const n = null;
const n2 = 2 + n;
print(n);
print(n2);
"""

_NOVASRC_CTRL_4 = """\
class Person {
    const name = "foo";

    func sayName() {
        const internalName = "fizzbuzz";
        internalName;
    }
}

const p = new Person();
print(p.name);
print(p.sayName());

print(sum([2, 4, 6, 8]));
print(pow(2, 5));
print("line1\\tcol2");
"""


SPECS = {
    'tiq91032': (
        'tiqlang',
        'Tiq statically-typed compiled language (= and <- bindings, f x -> expr, recurrences [seed, ... ->], range/while loops with ^/$, ?/??/~ Option/Result, records/enums/slices, &<- borrows, @ defer, print) / CPython WASI',
        'https://github.com/vyquocvu/tiqlang',
        [
            (_TIQ_CTRL_1, '49\n8\n42\n55\n120\n1024\n81\n'),
            (_TIQ_CTRL_2, '25\n3\n2\n1\n6\n10\n'),
            (_TIQ_CTRL_3, '21\n-1\n8080\n42\n25\n2\n20\ntiq\n'),
            (_TIQ_CTRL_4, 'true\ngo\nbody\ndeferred\n{"name":"Tiq","port":8080}\n10\n'),
        ],
        [
            'x = 10\nx <- 20\nprint(x)\n',
            'x = 10\ny = >x\nprint(x)\n',
            'print(1 ? 2 : 3)\n',
            'print(10 / 0)\n',
        ],
    ),
    'novasrc91032': (
        'novascript-source',
        'NovaScript Source multi-paradigm language (mut/const, func implicit/explicit return, /( )/ comments, if/while/for/until, arrays/objects, try/catch, class/new, concat/sum/pow, print) / CPython WASI',
        'https://github.com/aritrabiswas2004/novascript-source',
        [
            (_NOVASRC_CTRL_1, '91\nfalse\ntrue\ntrue\nhello world\n14\nfoobar\n'),
            (_NOVASRC_CTRL_2, '14\n6\n200\n10\n1\n2\n3\n'),
            (_NOVASRC_CTRL_3, '1\nfoobar\nbefore error\ncaught const error\nnull\nnull\n'),
            (_NOVASRC_CTRL_4, 'foo\nfizzbuzz\n20\n32\nline1\tcol2\n'),
        ],
        [
            'const x = 1;\nx = 2;\nprint(x);\n',
            'const x;\nprint(x);\n',
            'print(missingVar);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91032a.py', k], tests, ref)
