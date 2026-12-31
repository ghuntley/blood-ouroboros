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


def _escape_zyphor(s):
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


def emit_alkoholiq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'prints "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'alkoholiq82017')


def emit_kestrel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kestrel wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fun main() {\n'
        '    say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'kestrel82017')


def emit_sic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SIC-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'LANGUAGE "SIC 1.0".\n'
        'GRAMMAR CANONICAL.\n'
        'SCROLL Relay.\n'
        'MODE CHANT.\n'
        'PROFILE CIVIL.\n\n'
        'WORK MAIN:\n'
        '    SAY: "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'CEASE WORK.\n'
    )
    return _make_source(raw, prog, 'sic82017')


def emit_zyphor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zyphor wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_zyphor(left) + D + _escape_zyphor(right) + '"\n'
    return _make_source(raw, prog, 'zyphor82017')


def emit_huil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Huil wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'huil82017')


def emit_nyaa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NYAA-PL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'uWu_nyaa() => {\n'
        '    yomu("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'nyaa82017')


def emit_oster(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Oster wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'extern fn puts(s: str) -> i32;\n\n'
        'fn main() -> i32 {\n'
        '    puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'oster82017')


def emit_sec(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sec wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'module main\n\n'
        'import fmt\n\n'
        'fn main() int {\n'
        '    fmt.Println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'sec82017')


def emit_hate(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'program RELAY {\n'
        '    cinout << "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '}\n'
    )
    return _make_source(raw, prog, 'hate82017')


def emit_fusy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = 'out:print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'fusy82017')


def emit_ankara(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ankara wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ankara82017')


wrap = {
    'alkoholiq82017': emit_alkoholiq,
    'kestrel82017': emit_kestrel,
    'sic82017': emit_sic,
    'zyphor82017': emit_zyphor,
    'huil82017': emit_huil,
    'nyaa82017': emit_nyaa,
    'oster82017': emit_oster,
    'sec82017': emit_sec,
    'hate82017': emit_hate,
    'fusy82017': emit_fusy,
    'ankara82017': emit_ankara,
}


# --- Positive controls ---

_ALKOHOLIQ_CTRL_1 = """\
set f_n-1 1
set f_n-2 1
set n 10

printc f_n-1
prints " "
printc f_n-2
prints " "

dec_by n 2

while_nz n
    copy f_n-1 f_n
    add f_n f_n-2

    printc f_n

    if_neq n 1
        prints ' '
    end

    copy f_n-2 f_n-1
    copy f_n f_n-2

    dec n
end
prints '\\n'
"""

_ALKOHOLIQ_CTRL_2 = """\
set acc 0
set i 5
while_nz i
    add acc i
    dec i
end
prints "sum="
printc acc
prints '\\n'
"""

_ALKOHOLIQ_CTRL_3 = """\
set x 7
if_eq x 7
    prints "eq7"
end
if_neq x 3
    prints ":neq3\\n"
end
"""

_KESTREL_CTRL_1 = """\
fun add(a: int, b: int) -> int {
    return a + b
}

fun main() {
    let name = "Jojin"
    var total = add(2, 3)
    say("Hello, " + name)
    say(total)
}
"""

_KESTREL_CTRL_2 = """\
fun divide(a: int, b: int) -> int ! {
    if b == 0 {
        fail "division by zero"
    }
    return a / b
}

@limit(memory: 16MB, steps: 1000)
fun safe_div(a: int, b: int) -> int {
    return try divide(a, b) or -1
}

fun main() {
    say(str(safe_div(20, 4)) + ":" + str(safe_div(10, 0)))
}
"""

_KESTREL_CTRL_3 = """\
struct Point {
    x: int,
    y: int
}

fun main() {
    let p = Point { x: 3, y: 4 }
    let xs = [10, 20, 30]
    var sum = p.x + p.y
    for v in xs {
        sum = sum + v
    }
    let m = map[string, int]{"a": sum}
    say(str(has(m, "a")) + ":" + str(m["a"]))
}
"""

_SIC_CTRL_1 = """\
LANGUAGE "SIC 1.0".
GRAMMAR CANONICAL.
SCROLL FirstLight.
MODE CHANT.
PROFILE CIVIL.

WORK Calibrate
    WITH SIGIL capacity AS INTEGER,
         SIGIL demand AS INTEGER
    MUST YIELD INTEGER:

    BESTOW capacity - demand

CEASE WORK.

WORK MAIN:
    SIGIL capacity BE 120
    SIGIL demand BE 85

    SUMMON WORK Calibrate
        WITH SIGIL capacity, SIGIL demand
        TO YIELD SIGIL reserve

    DISCERN reserve IS AT LEAST 10:
        SAY: "The core is stable."
        SAY: reserve
    OTHERWISE:
        RAISE OMEN "insufficient_capacity"
    CEASE DISCERN
CEASE WORK.
"""

_SIC_CTRL_2 = """\
LANGUAGE "SIC 1.0".
GRAMMAR CANONICAL.
SCROLL Fact.
MODE CHANT.
PROFILE CIVIL.

WORK Factorial
    WITH SIGIL n AS INTEGER
    MUST YIELD INTEGER:

    DISCERN n IS AT MOST 1:
        BESTOW 1
    OTHERWISE:
        SIGIL prev BE n - 1
        SUMMON WORK Factorial WITH SIGIL prev TO YIELD SIGIL sub
        BESTOW n * sub
    CEASE DISCERN
CEASE WORK.

WORK MAIN:
    SIGIL k BE 6
    SUMMON WORK Factorial WITH SIGIL k TO YIELD SIGIL ans
    SAY: ans
CEASE WORK.
"""

_SIC_CTRL_3 = """\
LANGUAGE "SIC 1.0".
GRAMMAR CANONICAL.
SCROLL Gate.
MODE CHANT.
PROFILE CIVIL.

WORK MAIN:
    SIGIL x BE 4
    DISCERN x IS GREATER THAN 5:
        SAY: "gt5"
    OTHERWISE:
        DISCERN x IS EQUAL TO 4:
            SAY: "eq4"
        OTHERWISE:
            SAY: "other"
        CEASE DISCERN
    CEASE DISCERN
CEASE WORK.
"""

_ZYPHOR_CTRL_1 = """\
let answer = 42
answer = answer + 1
if answer > 40 {
    "big:" + "Zy" + "phor"
} else {
    "small"
}
"""

_ZYPHOR_CTRL_2 = """\
let make_adder = fn(base) {
    fn(x) {
        return base + x
    }
}
let add10 = make_adder(10)
add10(32)
"""

_ZYPHOR_CTRL_3 = """\
let i = 0
let acc = 0
while i < 5 {
    i = i + 1
    acc = acc + i
}
acc * 2
"""

_HUIL_CTRL_1 = """\
fn add(a, b):
    return a + b

fn mult(c, d):
    let res = c * d
    return res

let var1 = 2
let var2 = 4
let res = add(var1, mult(var2, 2))
print(res)
"""

_HUIL_CTRL_2 = """\
let x = 0
while x != 4:
    print(x)
    x = x + 1
"""

_HUIL_CTRL_3 = """\
let num = 3
let letter = match num:
    | 0 -> "zero"
    | 1 -> "one"
    | 3 -> "three"
    | * -> "unknown"
print(letter)
"""

_NYAA_CTRL_1 = """\
kawaii add(x, y) => {
    modoru x + y
}

uWu_nyaa() => {
    result = add(19, 23)
    yomu("sum", result)
}
"""

_NYAA_CTRL_2 = """\
uWu_nyaa() => {
    x = 7
    nani (x > 10) {
        yomu("big")
    } nandesuka (x == 7) {
        yomu("lucky")
    } baka {
        yomu("small")
    }
    for i => (1, 4) {
        yomu(i)
    }
}
"""

_NYAA_CTRL_3 = """\
kawaii double(n) => modoru n * 2

uWu_nyaa() => {
    i = 0
    daijoubu (i < 3) {
        yomu(double(i))
        i = i + 1
    }
}
"""

_OSTER_CTRL_1 = """\
extern fn puts(s: str) -> i32;

enum Result { Err(str), Ok(i32) }

fn divide(a: i32, b: i32) -> Result {
    if b == 0 { return Result::Err("div0"); }
    return Result::Ok(a / b);
}

fn compute() -> Result {
    let x = divide(42, 2)?;
    return Result::Ok(x + 1);
}

fn main() -> i32 {
    let r = compute();
    match r {
        Result::Ok(v) if v > 20 => { puts("ok22"); }
        _ => { puts("fail"); }
    }
    return 0;
}
"""

_OSTER_CTRL_2 = """\
extern fn puts(s: str) -> i32;

enum Shape { Circle(i32), Rect(i32), Empty }

fn describe(s: Shape) -> str {
    match s {
        Shape::Circle(r) if r > 10 => { return "big circle"; }
        Shape::Circle(r) => { return "circle"; }
        _ => { return "other"; }
    }
}

fn main() -> i32 {
    puts(describe(Shape::Circle(15)));
    puts(describe(Shape::Circle(5)));
    puts(describe(Shape::Empty));
    return 0;
}
"""

_OSTER_CTRL_3 = """\
extern fn puts(s: str) -> i32;

fn main() -> i32 {
    let arr = [1, 2, 3, 4];
    let mut sum = 0;
    for x in arr {
        if x == 3 { continue; }
        sum = sum + x;
    }
    if sum == 7 { puts("sum7"); }
    return 0;
}
"""

_SEC_CTRL_1 = """\
module main
import fmt

type Percent int range 0..100

fn ReadPercent(value: int) Result[Percent, ContractError] {
    let percent := try Percent(value)
    return Ok(percent)
}

fn main() int {
    match ReadPercent(75) {
        Ok(p) => fmt.Println(p)
        Err(e) => fmt.Println(e)
    }
    match ReadPercent(150) {
        Ok(p) => fmt.Println(p)
        Err(e) => fmt.Println("bad")
    }
    return 0
}
"""

_SEC_CTRL_2 = """\
module main
import fmt

type Point struct {
    X: int
    Y: int
}

impl Point {
    fn IsOrigin() bool {
        return X == 0 && Y == 0
    }
}

fn Sum(values: ref int[]) int {
    let mut total := 0
    for value in values {
        total += value
    }
    return total
}

fn main() int {
    let p := Point { X: 0, Y: 0 }
    let xs: int[4] := [10, 20, 30, 40]
    fmt.Println(p.IsOrigin(), Sum(xs))
    return 0
}
"""

_SEC_CTRL_3 = """\
module main
import fmt

fn Work() void {
    defer {
        fmt.Println("deferred")
    }
    let factor := 10
    let mul := capture(factor) fn(v: int) int {
        return v * factor
    }
    fmt.Println(mul(4))
}

fn main() int {
    Work()
    return 0
}
"""

_HATE_CTRL_1 = """\
program TEST {
    int f(int k) { return 1; };
    int f(string k) { return 2; };
    int f(double k) { return 3; };

    cinout << f(1) << " " << f("1") << " " << f(1.0) << endl;
}
"""

_HATE_CTRL_2 = """\
program FACT {
    int fact(int n) {
        if (n == 0) {
            return 1;
        } else {
            return n * fact(n - 1);
        }
    };
    # compute 5! #
    cinout << str(fact(5)) << endl;
}
"""

_HATE_CTRL_3 = """\
program ARR {
    int arr[4];
    for (int i = 0; i < 4; i += 1) {
        arr[i] = i ^ 2;
    }
    cinout << arr[0] << "," << arr[1] << "," << arr[2] << "," << arr[3] << endl;
}
"""

_FUSY_CTRL_1 = """\
\\\\ Fusy Subject & record test
#edges = [
  .a [ .b [ 7 ] ]
  .a [ .c [ 9 ] ]
]
@record Link( String from, String to, Integer cost ) <
#l = new Link("a", "b", edges.in("a").in("b"):asInt)
out:println("{ l:from }->{ l:to }:{ l:cost }")
"""

_FUSY_CTRL_2 = """\
@Integer sumTo(Integer n)
  #acc = 0
  #i = 1
  while i <= n
    acc = acc + i
    i = i + 1
  <
  > acc
<

#res = sumTo(5)
out:println(res == 15 ? "ok15" !! "bad")
"""

_FUSY_CTRL_3 = """\
#items = [ 10, 20, 30 ]
#tot = 0
for #x items
  if x > 10, tot = tot + x
<
out:println("tot={ tot }")
"""

_ANKARA_CTRL_1 = """\
let x = 1;
let y = 2;

watch added = {
    x + y
};

print(added);
x = 100;
print(added);
"""

_ANKARA_CTRL_2 = """\
let objAndArray = [1, bar: 10, baz: 20];
for (i in objAndArray) {
    print(i);
};
print(objAndArray["bar"]);
print(objAndArray["baz"]);
"""

_ANKARA_CTRL_3 = """\
let add = fn (a, b) {
    a + b
};

let func1 = fn () {
    let val = {
        add(3, 4) * 2
    };
    return val;
};

print(func1());
"""


SPECS = {
    'alkoholiq82017': (
        'alkoholiq',
        'Alkoholiq Brainfuck-targeting LIR language (set/copy/add/dec_by/while_nz/if_neq/printc/prints) / CPython WASI',
        'https://github.com/3top1a/alkoholiq',
        [
            (_ALKOHOLIQ_CTRL_1, '1 1 2 3 5 8 13 21 34 55\n'),
            (_ALKOHOLIQ_CTRL_2, 'sum=15\n'),
            (_ALKOHOLIQ_CTRL_3, 'eq7:neq3\n'),
        ],
        [
            'while_nz x\n    dec x\n',
            'printc undefined_var\n',
        ],
    ),
    'kestrel82017': (
        'kestrel',
        'Kestrel memory-safe systems language (fun/let/var/struct/map/-> !/try/or/@limit/say) / CPython WASI',
        'https://github.com/jojin1709/kestrel',
        [
            (_KESTREL_CTRL_1, 'Hello, Jojin\n5\n'),
            (_KESTREL_CTRL_2, '5:-1\n'),
            (_KESTREL_CTRL_3, 'true:67\n'),
        ],
        [
            'fun main() {\n    let x = 1\n    x = 2\n}\n',
            'fun helper() {\n    say("no main")\n}\n',
        ],
    ),
    'sic82017': (
        'SIC-lang',
        'SIC-Lang ritual orchestration language (GRAMMAR CANONICAL/WORK/SIGIL/SUMMON/DISCERN/BESTOW/SAY) / CPython WASI',
        'https://github.com/RobertP-SyndicateLabs/SIC-lang',
        [
            (_SIC_CTRL_1, 'The core is stable.\n35\n'),
            (_SIC_CTRL_2, '720\n'),
            (_SIC_CTRL_3, 'eq4\n'),
        ],
        [
            'WORK MAIN:\n    SAY: "missing canonical"\nCEASE WORK.\n',
            'LANGUAGE "SIC 1.0".\nGRAMMAR CANONICAL.\nWORK MAIN:\n    RAISE OMEN "boom"\nCEASE WORK.\n',
        ],
    ),
    'zyphor82017': (
        'zyphor',
        'Zyphor Zig-implemented expression language (let/fn closures/if-else/while/last-expr output) / CPython WASI',
        'https://github.com/Tinix/zyphor',
        [
            (_ZYPHOR_CTRL_1, 'big:Zyphor\n'),
            (_ZYPHOR_CTRL_2, '42\n'),
            (_ZYPHOR_CTRL_3, '30\n'),
        ],
        [
            'if 1 {\n    "bad"\n}\n',
            '1 / 0\n',
        ],
    ),
    'huil82017': (
        'huil',
        'Huil indentation-based imperative language (fn/let/if-elif-else/while/match/print) / CPython WASI',
        'https://github.com/evasseure/huil',
        [
            (_HUIL_CTRL_1, '10\n'),
            (_HUIL_CTRL_2, '0\n1\n2\n3\n'),
            (_HUIL_CTRL_3, 'three\n'),
        ],
        [
            'let x = 1 / 0\n',
            'let y = match 9:\n    | 1 -> "one"\n',
        ],
    ),
    'nyaa82017': (
        'NYAA-PL',
        'NYAA-PL anime-themed language (kawaii/uWu_nyaa/nani/nandesuka/baka/daijoubu/for =>/yomu/modoru) / CPython WASI',
        'https://github.com/SageTendo/NYAA-PL',
        [
            (_NYAA_CTRL_1, 'sum 42\n'),
            (_NYAA_CTRL_2, 'lucky\n1\n2\n3\n'),
            (_NYAA_CTRL_3, '0\n2\n4\n'),
        ],
        [
            'kawaii f(x) => modoru x\n',
            'uWu_nyaa() => yomu(1 / 0)\n',
        ],
    ),
    'oster82017': (
        'Oster',
        'Oster systems language (extern fn/enum/? propagation/match guards/for-in/puts) / CPython WASI',
        'https://github.com/kapimati/Oster',
        [
            (_OSTER_CTRL_1, 'ok22\n'),
            (_OSTER_CTRL_2, 'big circle\ncircle\nother\n'),
            (_OSTER_CTRL_3, 'sum7\n'),
        ],
        [
            'extern fn puts(s: str) -> i32;\nenum Result { Err(str), Ok(i32) }\nfn main() -> i32 {\n    let x = Result::Err("boom")?;\n    return 0;\n}\n',
            'fn main() -> i32 {\n    let x = 1;\n    x = 2;\n    return 0;\n}\n',
        ],
    ),
    'sec82017': (
        'sec',
        'Sec statically-typed systems language (range contracts/struct/impl/Result/try/match/defer/capture/fmt.Println) / CPython WASI',
        'https://github.com/YoePro/sec',
        [
            (_SEC_CTRL_1, '75\nbad\n'),
            (_SEC_CTRL_2, 'true 100\n'),
            (_SEC_CTRL_3, '40\ndeferred\n'),
        ],
        [
            'module main\nfn main() int {\n    let x := 1\n    x = 2\n    return 0\n}\n',
            'module main\nfn helper() int { return 0 }\n',
        ],
    ),
    'hate82017': (
        'edu-hate-lang-compiler',
        'HATE statically-typed imperative language (program/overloaded functions/arrays/for-while/cinout) / CPython WASI',
        'https://github.com/Nepike/edu-hate-lang-compiler',
        [
            (_HATE_CTRL_1, '1 2 3\n'),
            (_HATE_CTRL_2, '120\n'),
            (_HATE_CTRL_3, '0,1,4,9\n'),
        ],
        [
            'program BAD {\n    int x = "not_int";\n}\n',
            'program BAD {\n    cinout << undeclared;\n}\n',
        ],
    ),
    'fusy82017': (
        'fusy',
        'Fusy Subject-tree scripting language (Subject trees/@record/@Type fn </for/while/out:print/{expr}/? !!) / CPython WASI',
        'https://github.com/lpogic/fusy',
        [
            (_FUSY_CTRL_1, 'a->b:7\n'),
            (_FUSY_CTRL_2, 'ok15\n'),
            (_FUSY_CTRL_3, 'tot=50\n'),
        ],
        [
            'if true\n    out:println("missing closing lt")\n',
            'out:println(1 / 0)\n',
        ],
    ),
    'ankara82017': (
        'Ankara',
        'Ankara language (watch reactive vars/block-level return/unified array-object/fn/for/print) / CPython WASI',
        'https://github.com/islandryu/Ankara',
        [
            (_ANKARA_CTRL_1, '3\n102\n'),
            (_ANKARA_CTRL_2, '1\n10\n20\n10\n20\n'),
            (_ANKARA_CTRL_3, '14\n'),
        ],
        [
            'print(missing_var);\n',
            'print(1 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82017a.py', k], tests, ref)
