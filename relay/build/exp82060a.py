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
        + "'));\n"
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


def emit_alir(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'tulis_teks("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'alir82060')


def emit_semrut(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() -> i64 {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'semrut82060')


def emit_blop(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BLOP wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'blop82060')


def emit_uplang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "use libc\nprintf('%s', '" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'uplang82060')


wrap = {
    'alir82060': emit_alir,
    'semrut82060': emit_semrut,
    'blop82060': emit_blop,
    'uplang82060': emit_uplang,
}


# --- Positive Controls ---

_ALIR_CTRL_1 = """\
struktur Titik {
    x: int;
    y: int;
}

struktur Kotak {
    awal: Titik;
    akhir: Titik;
}

fungsi jumlah(p: Titik) -> int {
    kembali p.x + p.y;
}

state k: Kotak = {{3, 4}, {10, 20}};
state t: Titik = k.awal;
cetak(jumlah(t) + k.akhir.y);
"""

_ALIR_CTRL_2 = """\
enum Warna {
    Merah,
    Hijau,
    Biru
}

fungsi kuadrat(x: int) -> int {
    kembali x * x;
}

state w: Warna = Hijau;
jika (w == Hijau) {
    state i: int = 0;
    selama (i < 3) {
        jika (i == 1) {
            cetak(kuadrat(i + 2));
        } selain {
            cetak(i);
        }
        i = i + 1;
    }
}
"""

_ALIR_CTRL_3 = """\
state nama: teks = teks_gabung("Al", "ir");
state arr: int[4] = {65, 66, 67};
state hasil: teks = teks_dari_arr(arr, 0, 3);
jika (teks_eq(nama, "Alir") && panjang(hasil) == 3) {
    tulis_teks(hasil);
    tulis_byte(58);
    cetak(byte_teks(nama, 0));
}
"""

_ALIR_CTRL_4 = """\
state d: int = daftar_baru();
daftar_dorong(d, 10);
daftar_dorong(d, 25);
daftar_ubah(d, 1, 32);
cetak(daftar_panjang(d) * 100 + daftar_ambil(d, 0) + daftar_ambil(d, 1));
daftar_bebas(d);
"""

_SEMRUT_CTRL_1 = """\
struct Point {
    x: i64,
    y: i64,
}

impl Point {
    fn new(x: i64, y: i64) -> Point {
        return Point { x: x, y: y };
    }
    fn distance(self: Point) -> i64 {
        let x: i64 = self.x;
        let y: i64 = self.y;
        return x + y;
    }
}

fn main() -> i64 {
    let p: Point = Point::new(3, 4);
    let d: i64 = p.distance();
    print("dist=");
    print_int(d);
    return 0;
}
"""

_SEMRUT_CTRL_2 = """\
enum Option {
    Some(i64),
    None,
}

fn unwrap(opt: Option) -> i64 {
    let result: i64 = match opt {
        Option::Some(v) => v,
        Option::None => 0,
    };
    return result;
}

fn main() -> i64 {
    let a: Option = Option::Some(42);
    let b: Option = Option::None;
    print_int(unwrap(a) + unwrap(b));
    return 0;
}
"""

_SEMRUT_CTRL_3 = """\
trait Printable {
    fn show(self: BoxVal);
}

struct BoxVal {
    v: i64,
}

impl Printable for BoxVal {
    fn show(self: BoxVal) {
        print_int(self.v);
    }
}

fn emit<T: Printable>(x: T) {
    Printable::show(x);
}

fn double_it(n: &mut i64) {
    *n = *n * 2;
}

fn main() -> i64 {
    let mut k: i64 = 7;
    double_it(&mut k);
    let b: BoxVal = BoxVal { v: k };
    emit(b);
    return 0;
}
"""

_BLOP_CTRL_1 = """\
def add3(a, b, c) = a + b * c
var partial = add3(_, 4, _)
print(partial(10, 5))

def apply_twice(f) =
    x => f(f(x))

var inc2 = apply_twice(n => n + 3)
print(inc2(1))
"""

_BLOP_CTRL_2 = """\
struct Pair:
    element1
    element2

impl Pair:
    fn sum(self) = self._0 + self._1

var p = Pair(10, 20)
p.element2 = 25
if p?element1 and not (p?missing):
    print(p.sum())
else:
    print(0)
"""

_BLOP_CTRL_3 = """\
def fact(n, acc) =
    if n <= 1:
        acc
    else:
        fact(n - 1, acc * n)

def collect(*args) =
    print(args)

print(fact(6, 1))
collect(1, 2, 3)
"""

_UPLANG_CTRL_1 = """\
use libc

int a = 42
$b = 8
a += --b
a++
log(a)
printf('sum=%d\\n', a + b)
"""

_UPLANG_CTRL_2 = """\
use libc

int fact(int n)
    n <= 1 ?
        ret 1
    or
        ret n * fact(n - 1)

$acc = 0
for i=1 to 5
    acc += i

for j=3 to 1
    log(j)

printf('fact=%d acc=%d\\n', fact(5), acc)
"""

_UPLANG_CTRL_3 = """\
use libc
cdef num cosf(num)

bool ok = yes
$flag = no
ok && !flag ?
    printf('ok=%.2f\\n', cosf(0.0))
or ok == flag ?
    log(0)
or
    log(-1)
"""


SPECS = {
    'alir82060': (
        'alir',
        'Alir Indonesian C11 systems language v0.2 (struktur/enum/fungsi/jika/selama/cetak/tulis_teks/daftar_*) / CPython WASI',
        'https://github.com/manusiaeljj-oss/alir',
        [
            (_ALIR_CTRL_1, '27\n'),
            (_ALIR_CTRL_2, '0\n9\n2\n'),
            (_ALIR_CTRL_3, 'ABC:65\n'),
            (_ALIR_CTRL_4, '242\n'),
        ],
        [
            'state a: teks = "hi";\nstate b: bool = (a == "hi");\n',
            'state arr: int[2] = {1, 2};\ncetak(arr[5]);\n',
            'state d: int = daftar_baru();\ndaftar_bebas(d);\ndaftar_bebas(d);\n',
        ],
    ),
    'semrut82060': (
        'semrut',
        'SemRut Rust-like systems language (fn/let/ownership/struct+impl/enum+match/generics/trait/print) / CPython WASI',
        'https://github.com/MrXploisLite/semrut',
        [
            (_SEMRUT_CTRL_1, 'dist=7\n'),
            (_SEMRUT_CTRL_2, '42\n'),
            (_SEMRUT_CTRL_3, '14\n'),
        ],
        [
            'struct S { v: i64 }\nfn main() -> i64 {\n    let a: S = S { v: 1 };\n    let b: S = a;\n    print_int(a.v);\n    return 0;\n}\n',
            'fn main() -> i64 {\n    let x: i64 = 10;\n    x = 20;\n    return 0;\n}\n',
            'fn helper() -> i64 { return 1; }\n',
        ],
    ),
    'blop82060': (
        'blop-lang',
        'BLOP indentation-based functional language (def/var/lambdas/partial _/varargs/struct+impl/enum/print) / CPython WASI',
        'https://github.com/HectorHW/blop-lang',
        [
            (_BLOP_CTRL_1, '30\n7\n'),
            (_BLOP_CTRL_2, '35\n'),
            (_BLOP_CTRL_3, '720\nVector [Int 1, Int 2, Int 3]\n'),
        ],
        [
            'x = 10\nprint(x)\n',
            'def f(a, b) = a + b\nprint(f(1))\n',
        ],
    ),
    'uplang82060': (
        'Up-Lang',
        'Up statically-typed Python-like language transpiled to C (use libc/int/num/bool/yes-no/$ auto/for/?-or/printf) / CPython WASI',
        'https://github.com/Cc618/Up-Lang',
        [
            (_UPLANG_CTRL_1, '50\nsum=57\n'),
            (_UPLANG_CTRL_2, '3\n2\n1\nfact=120 acc=15\n'),
            (_UPLANG_CTRL_3, 'ok=1.00\n'),
        ],
        [
            "printf('no libc')\n",
            '$nil u\nlog(u)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82060a.py', k], tests, ref)
