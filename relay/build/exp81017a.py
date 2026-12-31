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


def _escape_c_double(s, esc_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif esc_dollar and c == '$':
            out.append('\\$')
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
    tag = '@@SLOT0@@'
    i = 0
    while tag in t:
        i += 1
        tag = f'@@SLOT{i}@@'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'));\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"
    assert res.count(D) == 1
    return res


def emit_niva(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Niva wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'"{_escape_c_double(left, esc_dollar=True)}{D}{_escape_c_double(right, esc_dollar=True)}" echo\n'
    return _make_source(raw, body, 'niva81017')


def emit_jsjs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'print_string("{_escape_c_double(left)}{D}{_escape_c_double(right)}");\n'
    return _make_source(raw, body, 'jsjs81017')


def emit_vython(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vython wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'show("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, body, 'vython81017')


def emit_lantern(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lantern wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'"{_escape_c_double(left)}{D}{_escape_c_double(right)}" println\n'
    return _make_source(raw, body, 'lantern81017')


def emit_blocklang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Block_lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'print("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, body, 'blocklang81017')


def emit_rfortran(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rFortran wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'program main\nList("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\nend program\n'
    return _make_source(raw, body, 'rfortran81017')


def emit_ialang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ia-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'pub fn main() [io] {{\n    println("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n}}\n'
    return _make_source(raw, body, 'ialang81017')


def emit_jrg(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jrg wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'pub fn main() {{\n    wok("{_escape_c_double(left, esc_dollar=True)}{D}{_escape_c_double(right, esc_dollar=True)}")\n}}\n'
    return _make_source(raw, body, 'jrg81017')


def emit_jsa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n') or '\r' in raw:
        raise ValueError('JSA wrapper requires trailing LF and no CR')
    lines = ['OUT "' + line for line in raw[:-1].split('\n')]
    return _make_source(raw, '\n'.join(lines) + '\n', 'jsa81017')


wrap = {
    'niva81017': emit_niva,
    'jsjs81017': emit_jsjs,
    'vython81017': emit_vython,
    'lantern81017': emit_lantern,
    'blocklang81017': emit_blocklang,
    'rfortran81017': emit_rfortran,
    'ialang81017': emit_ialang,
    'jrg81017': emit_jrg,
    'jsa81017': emit_jsa,
}


# --- Controls ---

_NIVA_1 = """\
Int fib -> Int = | this
| 0 => 1
| 1 => 1
|=> (this - 2) fib + (this - 1) fib

union Shape =
| Rectangle width: Int height: Int
| Circle radius: Int

Shape area -> Int = | this
| Rectangle => width * height
| Circle => radius * radius * 3

6 fib echo
Rectangle width: 5 height: 7, area echo
"""

_NIVA_2 = """\
{1 2 3 4 5 6}
  filter: [it % 2 == 0],
  map: [it toString + "!"],
  joinWith: ",", echo

type Person name: String age: Int
Person greet = "Hi $name" echo
p = Person name: "Ada" age: 30
p greet
"""

_NIVA_3 = """\
i = 1
sum = 0
[i <= 5] whileTrue: [
  sum = sum + i * i
  i = i + 1
]
sum echo
"foo-bar-baz" replace: "-" with: " ", uppercase echo
"""

_JSJS_1 = """\
val gcd = /\\(a, b) => {
  if a == b then a
  else {
    if a > b
    then gcd((a - b), b)
    else gcd((b - a), a);
  };
};
print_num(gcd(12, 8));
print_string("\\n");
val pow = /\\(base, exp) => {
  val aux = /\\(accum, e): num => {
    if (e == 1) then accum
    else aux(accum * base, e - 1);
  };
  aux(base, exp);
};
print_string("Total: ");
print_num(pow(8, 2));
print_string("\\n");
"""

_JSJS_2 = """\
val make_adder = /\\(x) => /\\(y) => x + y;
val add10 = make_adder(10);
val fact = /\\(n) => if n <= 1 then 1 else n * fact(n - 1);
print_num(add10(fact(5)));
print_string("\\n");
"""

_JSJS_3 = """\
val xs = [3, 6, 9, 12];
val sum_list = /\\(arr) =>
  if len(arr) == 0 then 0 else head(arr) + sum_list(tail(arr));
print_num(sum_list(xs));
print_string(" ok\\n");
"""

_VYTHON_1 = """\
## Vython conditional and type check
a = 25
if a > 18 and a < 50 {
    show("Adult")
} else {
    show("Other")
}
if canbe(a, "int") {
    show("Age = " + str(a))
}
"""

_VYTHON_2 = """\
nums = [3, 7, 11, 21]
res = nums[1] * nums[2] - nums[0]
show(res)
if a_flag_check_x = 0 || 1 > 0 {
    show("ok")
}
"""
# Avoid assignment inside if expression in _VYTHON_2:
_VYTHON_2 = """\
nums = [3, 7, 11, 21]
res = nums[1] * nums[2] - nums[0]
show(res)
x = 12
if x > 18 || x == 12 {
    show("match")
}
"""

_VYTHON_3 = """\
i = 1
acc = 0
while i <= 6 {
    acc = acc + i
    i = i + 1
}
show(acc)
show(int("40") + 2)
"""

_LANTERN_1 = """\
1 = counter
while counter 16 < run
    counter 3 % 0 == counter 5 % 0 == and if
        "fizzbuzz" println
    elif counter 3 % 0 == then
        "fizz" println
    elif counter 5 % 0 == then
        "buzz" println
    else
        counter println
    end
    counter 1 + = counter
end
"""

_LANTERN_2 = """\
6 7 * 100 + = ans
"ans=" ans + println
5 10 > if
    "gt" println
else
    "le" println
end
"""

_LANTERN_3 = """\
1 = f
1 = i
while i 6 < run
    f i * = f
    i 1 + = i
end
f println
"""

_BLOCKLANG_1 = """\
func classify(score):
    if score >= 80:
        return "pass"
    elif score >= 60:
        return "border"
    else:
        return "fail"
    block
block

print(classify(85), classify(65), classify(40))
"""

_BLOCKLANG_2 = """\
items = [10, 20, 30, 40]
total = 0
for x in items:
    if x == 20:
        continue
    block
    total = total + x
block
print(total, items.length, sum(range(1, 6)))
"""

_BLOCKLANG_3 = """\
profile = {"name": "Ada", "score": 98}
i = 0
while i < 5:
    i = i + 1
    if i == 4:
        break
    block
block
print(profile["name"], contains(keys(profile), "score"), i, type(profile))
"""

_RFORTRAN_1 = """\
program main
enum cargo [
  BIG,
  SMALL,
  MINI,
  MEDIUM
]
var c = 0
if 1 == 1 or 1 != 1 do
    if 5 and 5 + 5 == 10 do
        c = 100
    else
        c = 50
    end
else
    c = -1
end
List(cargo::SMALL, " ", cargo::BIG, " ", c)
end program
"""

_RFORTRAN_2 = """\
program main
var arr = [2]
var i = 1
while i < 5 do
    arr[i] = (i + 1) * 2
    i = i + 1
end
List(arr, " ", GetType(arr), " ", GetType(arr[0]))
end program
"""

_RFORTRAN_3 = """\
program main
var msg = "rF" concat "-" concat "ok"
var acc = 0
var k = 1
while k <= 6 do
    acc = acc + k * k
    k = k + 1
end
List(msg, ":", acc)
end program
"""

_IALANG_1 = """\
pub struct Transfer {
    from: u64,
    to: u64,
    amount: u64,
}

pub fn apply_transfer(balance: u64, tx: Transfer) -> Result<u64, str> [pure]
    requires(tx.amount > 0)
    ensures(res => match res {
        ok(next) => next == balance - tx.amount,
        err(_) => tx.amount > balance,
    })
{
    if tx.amount > balance {
        return err("insufficient_funds")
    }
    ok(balance - tx.amount)
}

pub fn batch_two(balance: u64, a: Transfer, b: Transfer) -> Result<u64, str> [pure]
    requires(a.amount > 0 && b.amount > 0)
{
    let after_a = apply_transfer(balance, a)?
    let after_b = apply_transfer(after_a, b)?
    ok(after_b)
}

pub fn main() [io] {
    let a = Transfer { from: 1, to: 2, amount: 30 }
    let b = Transfer { from: 2, to: 3, amount: 45 }
    let r = batch_two(100, a, b)
    match r {
        ok(v) => println(i64_to_str(v)),
        err(e) => println(e),
    }
}
"""

_IALANG_2 = """\
pub enum Shape {
    Circle(i64),
    Rect(i64, i64),
}

pub fn area(s: Shape) -> i64 [pure] {
    match s {
        Shape::Circle(r) => r * r * 3,
        Shape::Rect(w, h) => w * h,
    }
}

pub fn main() [io] {
    let nums = [10, 20]
    list_push(nums, 30)
    let mut sum = 0
    for i in 0..3 {
        sum = sum + nums[i]
    }
    println(f"{sum}:{area(Shape::Rect(4, 9))}")
}
"""

_IALANG_3 = """\
pub fn fib(n: i64) -> i64 [pure] {
    if n <= 1 { n } else { fib(n - 1) + fib(n - 2) }
}

pub fn main() [io] {
    assert fib(7) == 13
    let m = map_new()
    map_set(m, "k", fib(8))
    println(i64_to_str(map_get(m, "k")))
}
"""

_JRG_1 = """\
struct Murid { pub nama: string, pub nilai: int }

pub fn main() {
    let kelas = [
        Murid { nama: "Ani", nilai: 92 },
        Murid { nama: "Budi", nilai: 78 },
        Murid { nama: "Citra", nilai: 85 },
    ]
    for _, m in kelas.filter(|m| m.nilai >= 80) {
        wok("${m.nama}:${m.nilai}")
    }
    wok("avg", arr::sum(kelas.map(|m| m.nilai)) / len(kelas))
}
"""

_JRG_2 = """\
pub fn fact(n: int) -> int {
    if n <= 1 { return 1 }
    return n * fact(n - 1)
}

pub fn main() {
    let xs = [10, 20, 30, 40]
    wok(fact(6), xs[-1], xs[-2])
}
"""

_JRG_3 = """\
pub fn main() {
    let i = 1
    let s = 0
    while i <= 5 {
        s = s + i
        i = i + 1
    }
    wok("sum=${s}")
}
"""

_JSA_1 = """\
# Sum 1..10
SET acc, 0
SET i, 1
LAB LOOP
ADD acc, acc, i
ADD i, i, 1
LTE cond, i, 10
IF cond, LOOP
OUT acc
"""

_JSA_2 = """\
ARR xs
PSH 10, xs
PSH 25, xs
PSH 7, xs
ARL n, xs
POP top, xs
MUL prod, n, top
OUT prod
"""

_JSA_3 = """\
OBJ rec
OBS 42, rec, "ans
OBG val, rec, "ans
TYP t, val
GT big, val, 10
IFN big, SKIP
OUT t
OUT val
BRK
LAB SKIP
OUT "bad
"""


SPECS = {
    'niva81017': (
        'Niva',
        'Smalltalk-inspired statically typed language with unary/binary/keyword messages / CPython WASI',
        'https://github.com/gavr123456789/Niva',
        [
            (_NIVA_1, '13\n35\n'),
            (_NIVA_2, '2!,4!,6!\nHi Ada\n'),
            (_NIVA_3, '55\nFOO BAR BAZ\n'),
            (emit_niva('a"b\\c$d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c$d\nZ\n'),
        ],
        [
            '"unterminated echo\n',
            '1 + \n',
            '"abc" unknownMsg echo\n',
        ],
    ),
    'jsjs81017': (
        'JSJS',
        'Strongly typed OCaml-hosted functional/imperative language with /\\ lambdas / CPython WASI',
        'https://github.com/prakhar1989/JSJS',
        [
            (_JSJS_1, '4\nTotal: 64\n'),
            (_JSJS_2, '130\n'),
            (_JSJS_3, '30 ok\n'),
            (emit_jsjs('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'val x = if 1 == 1 then 2;\n',
            'print_num(missing_var);\n',
            'print_num("str" - 1);\n',
        ],
    ),
    'vython81017': (
        'Vython',
        'Brace-delimited Python-hosted scripting language with show/canbe / CPython WASI',
        'https://github.com/cvython/Vython',
        [
            (_VYTHON_1, 'Adult\nAge = 25\n'),
            (_VYTHON_2, '74\nmatch\n'),
            (_VYTHON_3, '21\n42\n'),
            (emit_vython('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'if 1 < 2 { show("oops")\n',
            'show(unknown_var)\n',
            'a = [1, 2]\nshow(a[9])\n',
        ],
    ),
    'lantern81017': (
        'Lantern',
        'Stack-based RPN language with while/run/end and if/elif/then/else / CPython WASI',
        'https://github.com/cococry/Lantern',
        [
            (_LANTERN_1, '1\n2\nfizz\n4\nbuzz\nfizz\n7\n8\nfizz\nbuzz\n11\nfizz\n13\n14\nfizzbuzz\n'),
            (_LANTERN_2, 'ans=142\nle\n'),
            (_LANTERN_3, '120\n'),
            (emit_lantern('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            '+ println\n',
            '1 if "hi" println\n',
            'missing_var println\n',
        ],
    ),
    'blocklang81017': (
        'Block_lang',
        'Native Block control-flow core with block-terminated blocks, lists, and dicts / CPython WASI',
        'https://github.com/O-O1112/Block_lang',
        [
            (_BLOCKLANG_1, 'pass border fail\n'),
            (_BLOCKLANG_2, '80 4 15\n'),
            (_BLOCKLANG_3, 'Ada true 4 dict\n'),
            (emit_blocklang('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'if 1 == 1:\n    print("unclosed")\n',
            'print(missing_var)\n',
            'print(10 / 0)\n',
        ],
    ),
    'rfortran81017': (
        'rFortran',
        'Bytecode-style imperative language with program/end program, enum, and List / CPython WASI',
        'https://github.com/rdalx42/rFortran',
        [
            (_RFORTRAN_1, '1 0 100\n'),
            (_RFORTRAN_2, '[ 2 4 6 8 10 ] array number\n'),
            (_RFORTRAN_3, 'rF-ok:91\n'),
            (emit_rfortran('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'var x = 1\nList(x)\n',
            'program main\nList(nope)\nend program\n',
            'program main\nwhile 1 == 1 do\nList(1)\nend program\n',
        ],
    ),
    'ialang81017': (
        'ia-lang',
        'Systems language with static effects, requires/ensures contracts, and Result/? / CPython WASI',
        'https://github.com/feudracode/ia-lang',
        [
            (_IALANG_1, '25\n'),
            (_IALANG_2, '60:36\n'),
            (_IALANG_3, '21\n'),
            (emit_ialang('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'pub fn bad_pure() [pure] { println("forbidden") }\npub fn main() [io] { bad_pure() }\n',
            'pub fn pos(x: i64) -> i64 [pure] requires(x > 0) { x }\npub fn main() [io] { println(i64_to_str(pos(0))) }\n',
            'pub fn main() [io] { assert 1 == 2 }\n',
        ],
    ),
    'jrg81017': (
        'jrg',
        'JawaRustGo++ multi-paradigm language with struct, filter/map, and wok output / CPython WASI',
        'https://github.com/Olsyren/jrg',
        [
            (_JRG_1, 'Ani:92\nCitra:85\navg 85\n'),
            (_JRG_2, '720 40 30\n'),
            (_JRG_3, 'sum=15\n'),
            (emit_jrg('a"b\\c$d\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c$d\nZ\n'),
        ],
        [
            'pub fn main() {\n    let a = [1, 2]\n    wok(a[5])\n}\n',
            'pub fn nope() {\n    wok(1)\n}\n',
            'pub fn main() {\n    wok(undefined_var)\n}\n',
        ],
    ),
    'jsa81017': (
        'JSA',
        'JavaScript pseudoassembly esolang with registers, labels, arrays, and objects / CPython WASI',
        'https://github.com/Valen-H/JSA',
        [
            (_JSA_1, '55\n'),
            (_JSA_2, '21\n'),
            (_JSA_3, 'number\n42\n'),
            (emit_jsa('a"b\\c\t1\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\t1\nZ\n'),
        ],
        [
            'UNKNOWN_OP x, 1\n',
            'JMP NO_SUCH_LABEL\n',
            'DIV x, 10, 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81017a.py', k], tests, ref)
