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


def _escape_eld_str(s):
    out = []
    for c in s:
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
        elif c == '\0':
            out.append('\\0')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        else:
            o = ord(c)
            if o < 32 or o == 127:
                raise ValueError(f'Unsupported control byte 0x{o:02x} in Eld string')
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


def emit_eld(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Eld wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_eld_str(left) + D + _escape_eld_str(right) + '");\n'
    return _make_source(raw, prog, 'eld92047')


wrap = {
    'eld92047': emit_eld,
}


_ELD_CTRL_1 = """\
// Primitive types, wrapping arithmetic, unions, and format/raw strings
/* Block comment across
   multiple lines */
const byte: i8 = 127;
var wrap8: i8 = 127;
const prev8: i8 = wrap8++;
const short: i16 = 32_767;
const small: i32 = 1_000;
const big: i64 = 9_000_000_000;
const flt: f32 = 0.5;
const dbl: f64 = 1.25;
const ch: char = 'x';
type NumOrStr = i32 | string;
var poly: NumOrStr = 5;
poly = "eld";
const raw = r"a\\b\\n";
const fmt = rf"C:\\{poly}\\{{ok}}";
const unk = "\\q";
print(f"{byte}:{prev8}:{wrap8}:{short + small}:{big}:{flt + dbl}:{ch}:{raw}:{fmt}:{unk}");
"""

_ELD_CTRL_2 = """\
// Records, classes, visibility, method references, interfaces, and Type<T>
record Point(x: i32, y: i32);

class Counter {
    public var value = 0;
    public func next() i32 {
        return this.value++;
    }
}

interface Animal {}
class Dog implements Animal {}
record Cat() implements Animal;

const origin = new Point(0, 0);
const moved = origin.copy(x: 5);
const counter = new Counter(10);
const nextFn = counter.next;
const a = nextFn();
const b = nextFn();

const selected: Type<Animal> = Dog;
const names: Map<Type<Animal>, string> = {Dog: "dog", Cat: "cat", Animal: "animal"};
switch (selected) {
    case Dog => print(f"pt=({moved.x},{moved.y})|cnt={a},{b}|kind={names.get(Dog)}|dir={dir(counter)}")
    else => print("miss")
}
"""

_ELD_CTRL_3 = """\
// Functions, defaults, named args, closures, arrays, slices, spread, tuples, loops
func calc(a: i32, b: i32 = 10, c?: i32) i32 {
    const extra = c == null ? 0 : 1;
    return a * b + extra;
}

var acc = 0;
const bump = (step: i32) => {
    acc = acc + step;
    return acc;
};

const first = [1, 2];
const second = [3, 4];
const combined: [i32] = [0, ...first, ...second, 5];
combined[0] = 9;
const sl = combined[1:4];
const pair: (i32, string) = (calc(b: 3, a: 4), "ok");
var sum = 0;
for (v, idx : sl) {
    sum = sum + v + idx;
}
var dw = 0;
do {
    dw++;
} while (dw < 2);
print(f"{bump(2)}|{bump(5)}|{combined[-1]}|{sl}|{pair == (12, \"ok\")}|{sum}|{dw}");
"""

_ELD_CTRL_4 = """\
// Value-returning if/switch expressions, Regex, and try/catch/finally
const flag = true;
const picked = if (flag) {
    yield 42;
} else {
    yield 0;
};
const sw = switch (picked) {
    case 10, 42 => "hit"
    else => "miss"
};
const matcher = Regex.compile(r"\\d+").matcher("id=789!");
const found = matcher.find() ? matcher.group() : "none";

func fail() {
    throw new IOException("disk_err");
}

var trace = "";
try {
    fail();
} catch (e: IOException) {
    trace = trace + e.getMessage();
} finally {
    trace = trace + ":done";
}
print(f"{picked}|{sw}|{found}|{trace}");
"""


SPECS = {
    'eld92047': (
        'eld',
        'Eld statically-typed JVM-targeted language (// and /* */ comments, i8..i64/f32/f64/bool/char/string/null/any/unions, explicit escapes + r""/f""/rf"", const/var/func/class/record/interface/type, slices/spread/tuples/maps, lambdas, try/catch/finally, Regex, print stdout) / CPython WASI',
        'https://github.com/AndreasArvidsson/eld',
        [
            (_ELD_CTRL_1, '127:127:-128:33767:9000000000:1.75:x:a\\b\\n:C:\\eld\\{ok}:\\q\n'),
            (_ELD_CTRL_2, 'pt=(5,0)|cnt=10,11|kind=dog|dir=["next", "value"]\n'),
            (_ELD_CTRL_3, '2|7|5|[1, 2, 3]|true|9|2\n'),
            (_ELD_CTRL_4, '42|hit|789|disk_err:done\n'),
        ],
        [
            'const x = 10;\nx = 20;\n',
            'const x: i8 = 300;\nprint(x);\n',
            'const x: any = 1;\nswitch (x) {\n    case 1 => print("a")\n    else => print("b")\n}\n',
            'class Box {\n    var secret = 7;\n}\nconst b = new Box(7);\nprint(b.secret);\n',
            'const v = if (true) { yield 1; };\nprint(v);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92047a.py', k], tests, ref)
