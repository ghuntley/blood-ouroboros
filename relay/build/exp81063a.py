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


def _esc_c(s, extra_brace=False):
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )
    if extra_brace:
        s = s.replace('{', '\\{')
    return s


def _encode_split(raw, extra_brace=False):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _esc_c(left, extra_brace) + D + _esc_c(right, extra_brace)


def emit_copper(raw):
    return _make_source(raw, 'print("' + _encode_split(raw) + '")\n', 'copper81063')


def emit_xe(raw):
    if not raw.endswith('\n'):
        raise ValueError('XE wrapper requires trailing LF')
    return _make_source(raw, 'print("' + _encode_split(raw[:-1]) + '")\n', 'xe81063')


def emit_vilok(raw):
    if not raw.endswith('\n'):
        raise ValueError('ViLok wrapper requires trailing LF')
    return _make_source(raw, 'show "' + _encode_split(raw[:-1]) + '"\n', 'vilok81063')


def emit_xzaar(raw):
    if not raw.endswith('\n'):
        raise ValueError('XzaarScript wrapper requires trailing LF')
    return _make_source(raw, '$console.log("' + _encode_split(raw[:-1]) + '");\n', 'xzaar81063')


def emit_snello(raw):
    return _make_source(raw, 'func main() { fmt.Print("' + _encode_split(raw) + '") }\n', 'snello81063')


def emit_brazuka(raw):
    return _make_source(
        raw,
        'funcao principal() { escreva("' + _encode_split(raw) + '"); }\n',
        'brazuka81063',
    )


def emit_musket(raw):
    return _make_source(
        raw,
        'print "' + _encode_split(raw, extra_brace=True) + '"\n',
        'musket81063',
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
    'copper81063': emit_copper,
    'xe81063': emit_xe,
    'vilok81063': emit_vilok,
    'xzaar81063': emit_xzaar,
    'snello81063': emit_snello,
    'brazuka81063': emit_brazuka,
    'musket81063': emit_musket,
}


# ---- Control Programs ----

_COPPER_FIB = """\
fibonacci = {
\tret([a=0 b=1]{
\t\tthis.peek = +(this.a: this.b:)
\t\tthis.a = this.b
\t\tthis.b = this.peek
\t\tret(this.peek:)
\t})
}
fibber = fibonacci()
loop {
\ta = fibber()
\tif ( gte(a: 100) ) {
\t\tstop
\t}
\tif ( equal(a: 13) ) {
\t\tskip
\t} elif ( equal(a:, 21) ) {
\t\tprint("Still young!")
\t}
\tprint("Value = ", a: "\\n")
}
"""

_COPPER_FACT = """\
fact = [n=6 acc=1]{
\tloop {
\t\tif ( lte(this.n: 1) ) {
\t\t\tret(this.acc:)
\t\t}
\t\tthis.acc = *(this.acc: this.n:)
\t\tthis.n = -(this.n: 1)
\t}
}
print("6!=", fact(), "\\n")
"""

_COPPER_ARITH = """\
calc = [x=7 y=6]{
\tz = -( *(this.x: this.y:) /(20: 4) )
\tif ( equal(z: 37) ) {
\t\tprint("OK:", z:)
\t} else {
\t\tprint("BAD")
\t}
}
calc()
"""

_XE_SHAPES = """\
enum Shape:
    Circle(radius)
    Rect(width, height)

fun area(shape):
    match shape:
        case Shape.Circle(r):
            return pi * r ** 2
        case Shape.Rect(w, h):
            return w * h

fun main():
    shapes = [Shape.Circle(1.5), Shape.Rect(3, 4), Shape.Rect(10, 2)]
    areas = [area(s) for s in shapes]
    for i, a in enumerate(areas):
        label = "fits" if 0 < a <= 12 else "too big"
        print(f"shape {i}: {round(a, 2)} ({label})")

main()
"""

_XE_FACT = """\
fun fact(n: int) -> int:
    if n <= 1:
        return 1
    return n * fact(n - 1)

print(fact(6))
"""

_XE_COMP = """\
vals = [x * x for x in range(1, 6) if x % 2 == 1]
total = 0
for v in vals:
    total = total + v
print(total)
"""

_VILOK_DEC = """\
note Decimal exactness test
set price to 0.10
set quantity to 3
set total to price * quantity
show "Total:" with total
set unit to 19.99
set big to unit * 3
set avg to big / 3
round avg to 2 places
show "Average:" with avg
"""

_VILOK_LOOP = """\
set i to 1
set sum to 0
repeat 5 times
    set sum to sum + i
    set i to i + 1
end repeat
if sum is at least 15
    show "Sum:" with sum
otherwise
    show "Low"
end if
"""

_VILOK_LIST = """\
add "apples" to groceries
add "bread" to groceries
add "milk" to groceries
set second to item 2 of groceries
show "Pick:" with second
"""

_XZAAR_STRUCT = """\
let console = $console;
struct myStruct {
    myFieldA : str,
    myFieldB : i32
}
let theStruct = myStruct {
    myFieldA: "hello",
    myFieldB: 123
};
struct structWithFunc {
    myLambda: any,
    myFn: any
}
fn weee() {
    console.log("Weee!");
}
let func = structWithFunc {
    myLambda: () => { console.log("Oh you!"); },
    myFn: weee
};
func.myLambda();
func.myFn();
console.log(theStruct.myFieldA + theStruct.myFieldB);
"""

_XZAAR_LOOPS = """\
let console = $console
let sum = 0
for (let i = 1; i <= 5; i++) {
    sum += i
}
let arr = [10, 20];
arr.push(30);
arr.insert(0, 5);
arr.remove(1);
let acc = 0;
foreach (let x in arr) {
    acc += x;
}
console.log("sum=" + sum + ",acc=" + acc + ",len=" + arr.length);
"""

_XZAAR_REBIND = """\
fn greet(str a, i32 n) -> str {
    return a + ":" + n
}
fn alt(a: str, n: i32) -> str {
    return n + "-" + a
}
let g = greet
$console.log(g("x", 0xff))
greet = alt
$console.log(g("y", 0b101))
"""

_SNELLO_ENUM = """\
enum Res {
    OkVal(int),
    ErrMsg(string)
}

func eval_div(a int, b int) Res {
    if b == 0 {
        return ErrMsg("div0")
    }
    return OkVal(a / b)
}

func main() {
    r := eval_div(42, 6)
    match r {
        case OkVal(v):
            fmt.Println("ok", v)
        case ErrMsg(e):
            fmt.Println("err", e)
    }
}
"""

_SNELLO_DEFER = """\
func swap(a int, b int) (int, int) {
    return b, a
}

func step() {
    defer fmt.Print("C")
    defer fmt.Print("B")
    fmt.Print("A")
}

func main() {
    step()
    x, y := swap(10, 20)
    fmt.Print("-", x, ",", y, "\\n")
}
"""

_SNELLO_RANGE = """\
func main() {
    xs := []int{2, 4, 6, 8}
    sum := 0
    for _, v := range xs {
        sum += v
    }
    for i := 0; i < 3; i++ {
        sum += i
    }
    fmt.Println(sum)
}
"""

_BRAZUKA_FIB = """\
funcao inteiro fib(inteiro n)
{
    se (n <= 1) {
        retorne n;
    }
    retorne fib(n - 1) + fib(n - 2);
}

funcao principal()
{
    inteiro r = fib(7);
    escreva("fib(7)=%d", r);
}
"""

_BRAZUKA_LOOP = """\
funcao principal()
{
    inteiro soma = 0;
    para (inteiro i = 1; i <= 6; i++) {
        se (i == 4) {
            continue;
        }
        soma += i;
    }
    escreva("soma=%d", soma);
}
"""

_BRAZUKA_WHILE = """\
funcao principal()
{
    inteiro x = 3;
    inteiro p = 1;
    enquanto (x > 0) {
        p = p * x;
        x--;
    }
    escreva("fact=%d", p);
}
"""

_MUSKET_README = """\
hw|a|b|c = "hello, world"|3|a|b

println ("hello, world")
println "hello, world"
println hw
print "hey did you know {a} = {b} = {c}"

x = subtract(a,b)
y = subtract a,b
z = subtract a and b

func subtract (a,b){
    return a-b
}

println " and that {x} = {y} = {z}"
{var_synt}

var_synt <- (
    println "stopping execution"
)
"""

_MUSKET_LOOP = """\
n|acc = 5|1
while n > 1 {
    acc = acc * n
    n = n - 1
}
println "5!={acc}"
"""

_MUSKET_COND = """\
func max2(p, q) {
    if p > q {
        return p
    } else {
        return q
    }
}
m = max2 14 and 29
print "max={m}"
"""


SPECS = {
    'copper81063': (
        'CopperLang',
        'Function-object imperative scripting language with this-state and print / CPython WASI',
        'https://github.com/chronologicaldot/CopperLang',
        [
            (_COPPER_FIB, 'Value = 1\nValue = 2\nValue = 3\nValue = 5\nValue = 8\nStill young!Value = 21\nValue = 34\nValue = 55\nValue = 89\n'),
            (_COPPER_FACT, '6!=720\n'),
            (_COPPER_ARITH, 'OK:37'),
            (emit_copper('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print("unclosed',
            'unknown_var()',
            'stop',
            'if (1) missing_brace',
        ],
    ),
    'xe81063': (
        'XE',
        'Indentation-based compiled language with enums, match, comprehensions, f-strings / CPython WASI',
        'https://github.com/V8V88V8V88/XE',
        [
            (_XE_SHAPES, 'shape 0: 7.07 (fits)\nshape 1: 12 (fits)\nshape 2: 20 (too big)\n'),
            (_XE_FACT, '720\n'),
            (_XE_COMP, '35\n'),
            (emit_xe('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fun main():\n  print(1)\n print(2)\n',
            'print("unclosed)\n',
            'print(undefined_name)\n',
        ],
    ),
    'vilok81063': (
        'ViLok',
        'English-like decimal-arithmetic language with show/set/round/repeat/if/lists / CPython WASI',
        'https://github.com/sazid63/ViLok',
        [
            (_VILOK_DEC, 'Total: 0.3\nAverage: 19.99\n'),
            (_VILOK_LOOP, 'Sum: 15\n'),
            (_VILOK_LIST, 'Pick: bread\n'),
            (emit_vilok('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'if 1 is 1\nshow "x"\n',
            'repeat 2 times\nshow "x"\n',
            'bogus command here\n',
        ],
    ),
    'xzaar81063': (
        'XzaarScript',
        'Rust/TypeScript-inspired scripting language with fn/lambdas/structs/$console.log / CPython WASI',
        'https://github.com/Shinobytes/XzaarScript',
        [
            (_XZAAR_STRUCT, 'Oh you!\nWeee!\nhello123\n'),
            (_XZAAR_LOOPS, 'sum=15,acc=55,len=3\n'),
            (_XZAAR_REBIND, 'x:255\n5-y\n'),
            (emit_xzaar('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            '$console.log("unclosed',
            'break;',
            'let x = missing_ident;',
        ],
    ),
    'snello81063': (
        'snello',
        'Go-syntax ownership language without GC supporting enum/match/defer/fmt.Print / CPython WASI',
        'https://github.com/snello-lang/snello',
        [
            (_SNELLO_ENUM, 'ok 7\n'),
            (_SNELLO_DEFER, 'ABC-20,10\n'),
            (_SNELLO_RANGE, '23\n'),
            (emit_snello('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'func helper() { fmt.Print("hi") }',
            'func main() { fmt.Print("unclosed) }',
            'func main() { fmt.Print(missing_var) }',
        ],
    ),
    'brazuka81063': (
        'brazuka-script',
        'Portuguese C-style language with funcao principal(), inteiro, se/senao, escreva / CPython WASI',
        'https://github.com/brazuka-script/brazuka-script',
        [
            (_BRAZUKA_FIB, 'fib(7)=13'),
            (_BRAZUKA_LOOP, 'soma=17'),
            (_BRAZUKA_WHILE, 'fact=6'),
            (emit_brazuka('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'funcao outra() { escreva("no main"); }',
            'funcao principal() { escreva("missing semi") }',
            'funcao principal() { escreva(nao_existe); }',
        ],
    ),
    'musket81063': (
        'Musket',
        'Multi-assignment pipe, <- macro blocks, flexible calls, {expr} interpolation / CPython WASI',
        'https://github.com/thearnavrustagi/Musket',
        [
            (
                _MUSKET_README,
                'hello, world\nhello, world\nhello, world\nhey did you know 3 = 3 = 3 and that 0 = 0 = 0\nstopping execution\n',
            ),
            (_MUSKET_LOOP, '5!=120\n'),
            (_MUSKET_COND, 'max=29'),
            (emit_musket('a"b\\c{x}\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{x}\nd\nZ\n'),
        ],
        [
            'println "unclosed',
            '{missing_macro}',
            'func (',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81063a.py', k], tests, ref)
