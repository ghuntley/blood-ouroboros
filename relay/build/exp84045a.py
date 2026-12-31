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


def emit_surreal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('surreal wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'pub fn main() {\n    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'surreal84045')


def emit_varyn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Varyn-programming-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'yazdir("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'varyn84045')


def emit_lewiscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LewiScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lewiscript84045')


def emit_zenith(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('zenith wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 's = "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nprint s\n'
    return _make_source(raw, prog, 'zenith84045')


def emit_yaipl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'yaipl84045')


wrap = {
    'surreal84045': emit_surreal,
    'varyn84045': emit_varyn,
    'lewiscript84045': emit_lewiscript,
    'zenith84045': emit_zenith,
    'yaipl84045': emit_yaipl,
}


_SURREAL_CTRL_1 = """\
pub fn main() {
    let pid = spawn(worker());
    send(pid, (:greet, "World", self()));

    receive {
        (:response, msg) => println(msg)
    }
}

fn worker() {
    receive {
        (:greet, name, sender) => {
            let msg = "Hello, " + name + "!";
            send(sender, (:response, msg))
        }
    }
}
"""

_SURREAL_CTRL_2 = """\
struct User {
    id: int,
    name: string,
}

trait Display {
    fn display(self) -> string;
}

impl Display for User {
    pub fn display(self) -> string {
        self.name + "#" + to_string(self.id)
    }
}

enum Status {
    Active,
    Pending { reason: string },
}

fn describe(s: Status) -> string {
    match s {
        Active => "ok",
        Pending { reason } => "wait:" + reason,
    }
}

pub fn main() {
    let u = User { id: 7, name: "ada" };
    println(u.display());
    println(describe(Active));
    println(describe(Pending { reason: "io" }));
}
"""

_SURREAL_CTRL_3 = """\
fn might_fail(x: int) -> Result<int, string> {
    if x < 0 {
        Err("neg")
    } else {
        Ok(x * 2)
    }
}

fn chain_ops(x: int) -> Result<int, string> {
    let a = might_fail(x)?;
    let b = might_fail(a)?;
    Ok(b + 1)
}

fn unwrap_or_zero(r: Result<int, string>) -> string {
    match r {
        Ok(v) => "ok:" + to_string(v),
        Err(e) => "err:" + e,
    }
}

pub fn main() {
    println(unwrap_or_zero(chain_ops(5)));
    println(unwrap_or_zero(chain_ops(-2)));
}
"""

_SURREAL_CTRL_4 = """\
pub fn main() {
    let factor = 3;
    let nums = [1, 2, 3, 4, 5, 6];
    let res = nums
        |> filter(|x| x % 2 == 0)
        |> map(|x| x * factor);
    let sq = for x <- 1..4 { x * x };
    println(res);
    println(sq);
}
"""

_VARYN_CTRL_1 = """\
degisken puan = 85
eger puan >= 90:
    yazdir("Mukemmel")
degilse_eger puan >= 70:
    yazdir("Basarili")
degilse:
    yazdir("Gelistirilmeli")

sabit CARPAN = 3
degisken sayac = 0
degisken top = 0
iken sayac < 4:
    top = top + sayac * CARPAN
    sayac = sayac + 1
yazdir(top)
"""

_VARYN_CTRL_2 = """\
islem fib(n):
    eger n <= 1:
        dondur n
    dondur fib(n - 1) + fib(n - 2)

degisken toplam = 0
dongu i icinde aralik(1, 7):
    eger i == 4:
        devam
    toplam = toplam + fib(i)
yazdir(toplam)
yazdir(mutlak(-19), min_bul([9, 3, 7]), max_bul([9, 3, 7]))
"""

_VARYN_CTRL_3 = """\
sinif Kisi:
    islem __init__(self, isim, yas):
        self.isim = isim
        self.yas = yas

    islem selamla(self):
        yazdir("Merhaba, " + self.isim + ":" + metin(self.yas))

degisken k = Kisi("Varyn", 42)
k.selamla()
degisken d = sozluk()
d["dil"] = "ozdil"
yazdir(d["dil"], uzunluk([10, 20, 30]))
"""

_VARYN_CTRL_4 = """\
degisken s = "45"
degisken n = tam_sayi(s)
degisken f = ondalik("2.5")
yazdir(n + 5, yuvarla(f * 3, 1))
yazdir(mantiksal(0), mantiksal(7))
"""

_LEWISCRIPT_CTRL_1 = """\
class Number:
  var value = 0
  fn add(n):
    this.value = this.value + n
  end
end

var my_number = Number()
my_number.add(5)
my_number.add(12)
print(my_number.value)
"""

_LEWISCRIPT_CTRL_2 = """\
for i in Range(0, 10, 2):
  print("i=", i)
end

var iter = Iterator(Range(1, 6, 2))
var total = 0
while iter:
  total = total + iter.next()
end
print("sum=", total)
"""

_LEWISCRIPT_CTRL_3 = """\
var a = 5 var b = 6 var c = 7
fn make_adder(k):
  fn inner(x):
    return x + k
  end
  return inner
end

var add10 = make_adder(10)
var dbl = fn(n): n * 2 end
print(add10(dbl(a + b - c)))
"""

_LEWISCRIPT_CTRL_4 = """\
fn step(x):
  return -(x := x + 5)
end

var arr = [1, 2]
arr.append(9)
print(arr.size())
print(String(type(arr)), " ", step(3))
"""

_ZENITH_CTRL_1 = """\
g = 10 but constant
mass = 50
velocity = 100
kinetic = mass times velocity squared divided by 2
print "Mass: $mass"
print "Kinetic: $(kinetic plus 1)"
"""

_ZENITH_CTRL_2 = """\
gravity is integer = 10 but constant
message = Welcome to zenith
pi is float = 3.14
print message
print pi
"""

_ZENITH_CTRL_3 = """\
velocity = 15
if velocity greater 10 then do
  print "Slow down"
end if
else do
  print "Cruising"
end else

mass = 0
when mass greater 0 holds do
  force = 10 times mass
end when
otherwise do
  force = 0
end otherwise
print force
"""

_ZENITH_CTRL_4 = """\
result = 2 added to 3 times 4
result2 = (2 added to 3) times 4
quotient = 10 floor divided by 3
rem = 10 modulo 3
root = square root of 64
neg = negative 5
print "vals: $result $result2 $quotient $rem $root $neg"
"""

_YAIPL_CTRL_1 = """\
my_function = (param) {
    param + 5
}
println(my_function(5))
my_function = (param) {
    param * 5
}
println(my_function(5))
"""

_YAIPL_CTRL_2 = """\
fact = (n) {
    if (n <= 1) {
        return 1
    }
    n * fact(n - 1)
}
println(fact(6))
println(typeof(fact))
println(typeof(println))
println(typeof(42))
"""

_YAIPL_CTRL_3 = """\
arr = [3, 6, 9, 12]
sum = 0
for (i = 0; i < arr.length; i = i + 1) {
    sum = sum + arr[i]
}
print("sum=")
println(sum)
"""

_YAIPL_CTRL_4 = """\
x = 1
acc = 1
while (x <= 4) {
    acc = acc * x
    x = x + 1
}
if (acc == 24) {
    println("ok:" + typeof("hi"))
} else {
    println("no")
}
"""


SPECS = {
    'surreal84045': (
        'surreal',
        'Surreal Rust-syntax/BEAM-concurrency language (structs/enums/traits/impl/match/Option-Result/?/pipes |>/closures/for-comprehensions/spawn-send-receive/println) / CPython WASI',
        'https://github.com/scrogson/surreal',
        [
            (_SURREAL_CTRL_1, 'Hello, World!\n'),
            (_SURREAL_CTRL_2, 'ada#7\nok\nwait:io\n'),
            (_SURREAL_CTRL_3, 'ok:21\nerr:neg\n'),
            (_SURREAL_CTRL_4, '[6, 12, 18]\n[1, 4, 9, 16]\n'),
        ],
        [
            'pub fn main() { println(undefined_var); }\n',
            'pub fn main() { match 42 { 0 => println("zero") } }\n',
            'pub fn main() { let a = 1 + ; }\n',
        ],
    ),
    'varyn84045': (
        'Varyn-programming-language',
        'Varyn (OzDil) Turkish-keyword indentation-based bytecode language (degisken/sabit/eger/iken/dongu-icinde-aralik/islem-dondur/sinif/yazdir & builtins) / CPython WASI',
        'https://github.com/rkqze10/Varyn-programming-language',
        [
            (_VARYN_CTRL_1, 'Basarili\n18\n'),
            (_VARYN_CTRL_2, '17\n19 3 9\n'),
            (_VARYN_CTRL_3, 'Merhaba, Varyn:42\nozdil 3\n'),
            (_VARYN_CTRL_4, '50 7.5\nfalse true\n'),
        ],
        [
            'sabit X = 10\nX = 20\nyazdir(X)\n',
            'yazdir(tanimsiz_degisken)\n',
            'eger 1 == 1:\nyazdir("bad indent")\n',
        ],
    ),
    'lewiscript84045': (
        'LewiScript',
        'LewiScript bytecode scripting language without mandatory line endings (var/fn/lambdas/class-this/for-Range/while-Iterator/walrus :=/arrays/String-type-print) / CPython WASI',
        'https://github.com/Lewi97/LewiScript',
        [
            (_LEWISCRIPT_CTRL_1, '17\n'),
            (_LEWISCRIPT_CTRL_2, 'i=0\ni=2\ni=4\ni=6\ni=8\nsum=9\n'),
            (_LEWISCRIPT_CTRL_3, '18\n'),
            (_LEWISCRIPT_CTRL_4, '3\nArray -8\n'),
        ],
        [
            'print(missing_ident)\n',
            'fn bad(a): return a\n',
            'print(10 / 0)\n',
        ],
    ),
    'zenith84045': (
        'zenith',
        'Zenith physics-oriented prose-syntax language (is-type/but constant|mutable/unquoted & quoted strings/verbose math & cmp ops/if-then-do/when-holds-do/print interpolation) / CPython WASI',
        'https://github.com/abh80/zenith',
        [
            (_ZENITH_CTRL_1, 'Mass: 50\nKinetic: 250001\n'),
            (_ZENITH_CTRL_2, 'Welcome to zenith\n3.14\n'),
            (_ZENITH_CTRL_3, 'Slow down\n0\n'),
            (_ZENITH_CTRL_4, 'vals: 14 20 3 1 8 -5\n'),
        ],
        [
            'g = 10 but constant\ng = 20\nprint g\n',
            'print unknown_var\n',
            'if 5 greater 2 then do\nprint "missing end"\n',
        ],
    ),
    'yaipl84045': (
        'yaipl',
        'YAIPL dynamically-typed imperative/functional language (variable & function assignment/reassignment, implicit/explicit return, if-else/while/for, arrays, print/println/typeof) / CPython WASI',
        'https://github.com/LynithDev/yaipl',
        [
            (_YAIPL_CTRL_1, '10\n25\n'),
            (_YAIPL_CTRL_2, '720\nfunction\nnfunction\nint\n'),
            (_YAIPL_CTRL_3, 'sum=30\n'),
            (_YAIPL_CTRL_4, 'ok:string\n'),
        ],
        [
            'println(not_defined)\n',
            'f = (x) { x + 1\n',
            'println(1 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84045a.py', k], tests, ref)
