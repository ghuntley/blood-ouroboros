D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_str(s, extra_chars=''):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ch in extra_chars:
            out.append('\\' + ch)
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_ulox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ulox print() requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_str(left, '{') + D + _escape_c_str(right, '{') + '");\n',
        'ulox81061',
    )


def emit_siyo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_str(left, '$') + D + _escape_c_str(right, '$') + '")\n',
        'siyo81061',
    )


def emit_tagalang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tagalang ipahayag requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(
        raw,
        'ipahayag ang "' + _escape_c_str(left) + D + _escape_c_str(right) + '"\n',
        'tagalang81061',
    )


def emit_coo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'put("' + _escape_c_str(left) + D + _escape_c_str(right) + '")\n',
        'coo81061',
    )


def emit_protos(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('protos print() requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_str(left) + D + _escape_c_str(right) + '")\n',
        'protos81061',
    )


def emit_nsl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_str(left) + D + _escape_c_str(right) + '", end = "")\n',
        'nsl81061',
    )


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'ulox81061': emit_ulox,
    'siyo81061': emit_siyo,
    'tagalang81061': emit_tagalang,
    'coo81061': emit_coo,
    'protos81061': emit_protos,
    'nsl81061': emit_nsl,
}


# ---- ulox controls ----
_ULOX_1 = """
fun VecAdd(x1, y1, x2, y2) (x, y) {
    if (x1 == 0) {
        x = x1;
        y = y1;
        return;
    }
    x = x1 + x2;
    y = y1 + y2;
}
var (rx, ry) = VecAdd(1, 2, 3, 4);
match rx + ry {
    9: print("nine");
    10: print(rx * 10 + ry);
}
"""

_ULOX_2 = """
enum Kind {
    Alpha = 7,
    Beta,
}
class Base {
    var a = 1, b = 2;
    init(a) {}
    Sum() { retval = a + b; }
}
class Extra {
    var c = 5;
    Triple() { retval = c * 3; }
}
class Combined {
    mixin Base, Extra;
    init(a) {}
}
var obj = Combined(10);
var empty = Base(0);
var ok = obj meets empty;
var items = [Kind.Beta, obj.Sum(), obj.Triple()];
var total = 0;
loop items {
    total += item;
}
print("ok=" + ok + " total=" + total);
"""

_ULOX_3 = """
var who = "Steve";
var s = "Hi {who} \\{ok\\}";
var acc = 0;
for (var i = 1; i <= 5; i += 1) {
    if (i % 2 == 0) continue;
    acc += i;
}
print(s + ":" + acc);
"""

# ---- SiyoCompiler controls ----
_SIYO_1 = """
type Result = Ok(int) | Err(string)

fn evalPair(a: int, b: int) -> Result {
    if b == 0 { return Err("div0") }
    Ok(a / b)
}

fn main() {
    imut r1 = evalPair(84, 2)
    imut r2 = evalPair(5, 0)
    mut s1 = match r1 {
        Ok(v) => "ok=" + toString(v),
        Err(m) => "err=" + m,
    }
    mut s2 = match r2 {
        Ok(v) => "ok=" + toString(v),
        Err(m) => "err=" + m,
    }
    println(s1 + "," + s2)
}
"""

_SIYO_2 = """
fn makeMultiplier(factor: int) -> fn(int) -> int {
    return fn(x: int) -> int { x * factor }
}

imut triple = makeMultiplier(3)
imut times10 = makeMultiplier(10)
mut words = ["banana", "apple", "cherry"]
sort(words, fn(a: string, b: string) -> int {
    if a < b { return -1 }
    if a > b { return 1 }
    return 0
})
println("${triple(7)}-${times10(7)}-" + words[0] + "," + words[2])
"""

_SIYO_3 = """
actor Store { data: map }
impl Store {
    fn new() -> Store { Store { data: map() } }
    fn set(self, k: string, v: string) -> string {
        self.data.set(k, v)
        "OK"
    }
    fn get(self, k: string) -> string {
        if self.data.has(k) { return toString(self.data.get(k)) }
        "(nil)"
    }
}
mut store = spawn Store.new()
imut st = store.set("lang", "siyo")
mut msg = try {
    throw "boom"
} catch e {
    e + ":" + st + ":" + store.get("lang")
}
println(msg)
"""

# ---- tagalang controls ----
_TAGA_1 = """@ TagaLang MDAS example
baryabol operation_1 ay 2 + 5 * 5
baryabol operation_2 ay 3
ipahayag ang operation_1 + operation_2
"""

_TAGA_2 = """
baryabol pangalan ay "Jabez"
kung pangalan ay "Jabez" tapos
    ipahayag ang "Kumusta, " + pangalan + "!"
iba tapos
    ipahayag ang "Hindi kilala"
pagtatapos
"""

_TAGA_3 = """
tukuyin ang fact(n) tapos
    kung n <= 1 tapos
        ibalik ang 1
    iba tapos
        ibalik ang n * fact(n - 1)
    pagtatapos
pagtatapos
ipahayag ang fact(6)
"""

# ---- coo controls ----
_COO_1 = """
def fibonacci(n: int): int {
    if n <= 1 {
        ret n
    } else {
        ret fibonacci(n - 1) + fibonacci(n - 2)
    }
}
for var i = 5; i <= 7; i = i + 1 {
    println("%d:%d", i, fibonacci(i))
}
"""

_COO_2 = """
def sort(array: []int, n: int, cmp: (int, int)->bool): void {
    for var i = 0; i < n; i = i + 1 {
        for var j = 0; j < n - 1 - i; j = j + 1 {
            if cmp(array[j], array[j + 1]) == false {
                var temp = array[j]
                array[j] = array[j + 1]
                array[j + 1] = temp
            }
        }
    }
}
var arr: [5]int = {4, 1, 5, 2, 3}
sort(arr, 5, (a: int, b: int): bool -> {
    if a <= b {
        ret true
    } else {
        ret false
    }
})
for var i = 0; i < 5; i = i + 1 {
    println("%d", arr[i])
}
"""

_COO_3 = """
var x = 1.5f + 2.5f
put("sum=")
println("%f", x)
"""

# ---- protos controls ----
_PROTOS_1 = """
animal: {
    alive: true
    speak: () => {
        print(name)
    }
}
dog: animal {
    name: "Rex"
}
f: dog.speak
f()
"""

_PROTOS_2 = """
base: {
    tag: () => { "A" }
}
sub: base {
    tag: () => { super.tag() + "B" }
}
a: { x: 1 }
b: { x: 1 }
print(sub.tag())
print((1 == 1.0))
print((1 === 1.0))
print((("hel" + "lo") === "hello"))
print((a === b))
"""

_PROTOS_3 = """
find: (items) => {
    items.each((item) => {
        if (item > 10) {
            ^item
        }
    })
    null
}
print(find([3, 7, 42, 99]))
"""

# ---- NSL controls ----
_NSL_1 = """
fungsi fib(n):
    jika n < 2:
        hasil n
    hasil fib(n - 1) + fib(n - 2)

buat total = 0
untuk i dalam range(7):
    total += fib(i)
print(total)
"""

_NSL_2 = """
kelas Animal {
    func __init__(self, name, sound = "a sound") {
        self.name = name
        self.sound = sound
    }
    func speak(self) {
        print(self.name, self.sound, sep = "-", end = "!")
    }
}
kelas Dog(Animal) {
    func __init__(ini, name) {
        ini.name = name
        ini.sound = "bark"
    }
}
Dog("Rex").speak()
"""

_NSL_3 = """
xs = [1, 2, 3, 4, 5]
sq = [n * n for n in xs if n > 2]
fn = lambda x: x + 1
s = "aratnasuN"[::-1]
print(f"{s}:{fn(sq[0])}:{sq[2]}")
"""


SPECS = {
    'ulox81061': (
        'ulox',
        'Unity/C# scripting language with named returns, match, mixins, meets, and interpolation / CPython WASI',
        'https://github.com/stevehalliwell/ulox',
        [
            (_ULOX_1, '46\n'),
            (_ULOX_2, 'ok=true total=35\n'),
            (_ULOX_3, 'Hi Steve {ok}:9\n'),
            (emit_ulox('a"b\\c{x}\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{x}\nd\nZ\n'),
        ],
        [
            'var x = 2; match x { 1: print("one"); }\n',
            'panic "boom";\n',
            'print(undeclared_var);\n',
            'var x = 1\n',
        ],
    ),
    'siyo81061': (
        'SiyoCompiler',
        'Statically-typed JVM/interpreted language with sum types, closures, actors, and match / CPython WASI',
        'https://github.com/urunsiyabend/SiyoCompiler',
        [
            (_SIYO_1, 'ok=42,err=div0\n'),
            (_SIYO_2, '21-70-apple,cherry\n'),
            (_SIYO_3, 'boom:OK:siyo\n'),
            (emit_siyo('a"b$c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b$c\\d\nZ\n'),
        ],
        [
            'type Opt = Some(int) | None\nimut x = Some(1)\nmatch x { Some(v) => println(v) }\n',
            'imut x = 5\nx = 6\n',
            'println(missingVar)\n',
            'fn bad() {\n',
        ],
    ),
    'tagalang81061': (
        'tagalang',
        'Tagalog-keyword procedural language with baryabol, kung/tapos, tukuyin, and ipahayag / CPython WASI',
        'https://github.com/jabezborja/tagalang',
        [
            (_TAGA_1, '30\n'),
            (_TAGA_2, 'Kumusta, Jabez!\n'),
            (_TAGA_3, '720\n'),
            (emit_tagalang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'kung 1 ay 1 tapos\n    ipahayag ang "unclosed"\n',
            'ipahayag ang missing_var\n',
            'ipahayag ang 10 / 0\n',
            'unknown_stmt foo bar\n',
        ],
    ),
    'coo81061': (
        'coo',
        'Statically-typed LLVM-targeted language with def, lambdas, arrays, put, and println / CPython WASI',
        'https://github.com/coo-lang/coo',
        [
            (_COO_1, '5:5\n6:8\n7:13\n'),
            (_COO_2, '1\n2\n3\n4\n5\n'),
            (_COO_3, 'sum=4.0\n'),
            (emit_coo('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'var x: int = "wrong"\n',
            'println("%d", missing)\n',
            'var arr: [2]int = {1, 2}\nprintln("%d", arr[5])\n',
            'def f(): int {\n',
        ],
    ),
    'protos81061': (
        'protos',
        'Prototype-based OO language with :/= slots, delegation, closures, and non-local returns / CPython WASI',
        'https://github.com/protoslang/protos',
        [
            (_PROTOS_1, 'Rex\n'),
            (_PROTOS_2, 'AB\ntrue\nfalse\ntrue\nfalse\n'),
            (_PROTOS_3, '42\n'),
            (emit_protos('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'animal: { alive: true }\ndog: animal { name: "Rex" }\ndog.alive = false\n',
            'o: { x: 1 }\no.freeze()\no.x = 2\n',
            'o: { x: 1 }\nprint(o.missing)\n',
            'x: 2.\n',
        ],
    ),
    'nsl81061': (
        'NSL',
        'Bilingual Indonesian/English language (Nusantara) with colons/braces, OOP, and slices / CPython WASI',
        'https://github.com/NusaLang/NSL',
        [
            (_NSL_1, '20\n'),
            (_NSL_2, 'Rex-bark!'),
            (_NSL_3, 'Nusantara:10:25\n'),
            (emit_nsl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'lempar "uncaught"\n',
            'jika benar:\nprint(1)\n',
            'print(missing_var)\n',
            'print(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81061a.py', k], tests, ref)
