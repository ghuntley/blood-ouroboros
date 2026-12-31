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


def emit_basescript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BaseScript.lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'basescript84039')


def emit_gslang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('gs-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'System.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'gslang84039')


def emit_belish(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Belish wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'belish84039')


def _max_quote_run(s):
    best = 0
    cur = 0
    for ch in s:
        if ch == '"':
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 0
    return best


def emit_subpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if '"' not in left and '"' not in right:
        prog = 'print_str("' + left + D + right + '",);\n'
        return _make_source(raw, prog, 'subpl84039')
    lead_q = len(left) - len(left.lstrip('"'))
    trail_q = len(right) - len(right.rstrip('"'))
    mid_left = left[lead_q:]
    mid_right = right[: len(right) - trail_q] if trail_q else right
    max_run = max(_max_quote_run(mid_left), _max_quote_run(mid_right), 2)
    delim = '"' * (max_run + 1)
    core = f'print_str({delim}{mid_left}{D}{mid_right}{delim},)'
    if lead_q == 0 and trail_q == 0:
        return _make_source(raw, core + ';\n', 'subpl84039')
    parts = [f'bind _l{i} = print(34,) in' for i in range(lead_q)]
    if trail_q:
        parts.append(f'bind _mid = {core} in')
        for i in range(trail_q - 1):
            parts.append(f'bind _r{i} = print(34,) in')
        parts.append('print(34,)')
    else:
        parts.append(core)
    return _make_source(raw, ' '.join(parts) + ';\n', 'subpl84039')


def emit_microc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'PROGRAM tbl\nBEGIN\n'
        'STRING s := "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'FUNCTION VOID main()\nBEGIN\n'
        'WRITE(s);\n'
        'END\nEND\n'
    )
    return _make_source(raw, prog, 'microc84039')


def emit_ardan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ardan-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ardan84039')


wrap = {
    'basescript84039': emit_basescript,
    'gslang84039': emit_gslang,
    'belish84039': emit_belish,
    'subpl84039': emit_subpl,
    'microc84039': emit_microc,
    'ardan84039': emit_ardan,
}


_BS_CTRL_1 = """\
// Variables, slicing, objects, and pipes
let obj = {a: 'a'}
obj.{
    b: 'b',
    c: 'c'
}
LOG obj.b + ':' + obj['c']
let s = "Hello world"
print s[4]
print s[]
print s[0:5:-1]
let total = 1_000 + 250
print typeof(1000n)
print total ~/ 300
let res = 10 + 5 |> Array(0, 1, .)
print res.join('-')
"""

_BS_CTRL_2 = """\
function add(Int a, Int b) {
    return a + b
}
def mul(Int x, Int y):=> x * y
let sum = add(10, 20)
print sum
print mul(6, 7)
let name = 'Danny'
if name is ('John', 'Danny', 'Charlie') {
    print 'matched'
} else {
    print 'missed'
}
unless false:
    print 'ok-unless'
"""

_BS_CTRL_3 = """\
let acc = 0
for i from 1 through 5 {
    acc = acc + i
}
print acc
let acc2 = 0
for j from 0 till 4 {
    acc2 = acc2 + j
}
print acc2
let n = 3
n times {
    acc2 = acc2 + 1
}
print acc2
let err = switch 404 {
    case* 403: 'Forbidden'
    case* 404: 'Not Found'
    default: 'Other'
}
print err
"""

_BS_CTRL_4 = """\
type NotEmptyArray (Array value) {
    if value.length !== 0: => true
}
function firstItem(NotEmptyArray xs) {
    return xs[0]
}
print firstItem([9, 8, 7])
try: firstItem([])
catch: print err
finally: print 'done'
let arr = [10, 20, 30]
arr[] = 99
print arr[2]
print sizeof({k1: 1, k2: 2})
"""

_GS_CTRL_1 = """\
module People;
Person = (name) -> {
    this.name = name;
    getName = () -> { return this.name; };
    return this;
};
Person john = new Person("John");
System.print(john.getName());
names = new ["Johny", "Calvin", "Clara"];
System.print(names[1]);
ageMap = new ["Johny" => 32, "Calvin" => 25, "Clara" => 16];
System.print(ageMap["Clara"]);
"""

_GS_CTRL_2 = """\
sum = 0;
for (a = 0; a < 6; a++) {
    if (a == 3) {
        continue;
    }
    sum = sum + a;
}
print(sum);
k = 1;
while (k < 100) {
    k = k * 3;
    if (k > 20) {
        break;
    }
}
print(k);
"""

_GS_CTRL_3 = """\
try {
    a = true + 5;
    print("Not good");
} catch (e) {
    print("Caught");
}
try {
    throw "boom";
} catch (err) {
    print("Err:" + err);
}
create = () -> {
    return new {
        this.tag = "anon";
    };
};
obj = create();
print(obj.tag);
"""

_GS_CTRL_4 = """\
factTail = (n, acc) -> {
    if (n <= 1) {
        return acc;
    }
    return factTail(n - 1, acc * n);
};
System.print(factTail(6, 1));
x = 0;
y = 14;
if (y > 10 && true) {
    System.print("yes");
}
"""

_BELISH_CTRL_1 = """\
# Belish Subject-Predicate-Object and imperative print
I say "Hello!";
I.sister = { name: "Jane" };
def say -> sister(a, b) {
    print a + " " + b;
}
my sister say "Hello,", "John!";
print "Direct!";
"""

_BELISH_CTRL_2 = """\
// Interval ~~, in/of, hex/oct/bin literals
let rng = 2 ~~ 6;
let sum = 0;
for (let x in rng) {
    sum += x;
}
print sum;
print 4 in rng;
print 0x10 + 0o10 + 0b101;
"""

_BELISH_CTRL_3 = """\
let base = 10;
let ptr -> base;
let dbl => base * 2;
print ptr, dbl;
ptr = 15;
print base, dbl;
let obj = { b: 42 };
let v1 = obj.b;
let v2 = obj["b"];
print v1 + v2;
"""

_BELISH_CTRL_4 = """\
def add-nums(x, y) {
    return x + y;
}
let acc = 1;
let i = 1;
while (i <= 4) {
    acc *= i;
    i++;
}
print add-nums(acc, 2 ** 3);
"""

_SUBPL_CTRL_1 = """\
let fact = fn n -> if n == 1 then 1 else n * fact(n - 1,);
print_int(fact(5, ), ) ;
"""

_SUBPL_CTRL_2 = """\
let double = fn x -> x * 2;
bind n = 15 + 3 in
bind n_double = double(n, ) in
print_int(n_double,);
bind x = true in
if x then
  print_str("bonjour is true",)
else
  print_str("bonjour is false",);
"""

_SUBPL_CTRL_3 = """\
print_underscore("bonjour", 0, 7,);
let print_underscore = fn str n l ->
  if n == l then 0
  else
    bind c = getc(str, n,) in
    bind _a = print(c,) in
    bind _b = print_str("_",) in
    print_underscore(str, n + 1, l,)
;
"""

_SUBPL_CTRL_4 = """\
print_str(\"\"\" Hello "sub" \"\"\",);
bind p = @Point{ .x = 2, .y = @Point{ .x = 69, .y = 15, }, } in
print_int(p.x + (p.y.x),);
struct Point {
  x, y,
};
"""

_MICROC_CTRL_1 = """\
PROGRAM fibonacci
BEGIN
    STRING space := " ";
    STRING eol := "\\n";

    FUNCTION INT F (INT n)
    BEGIN
        IF (n > 2)
            RETURN F(n-1)+F(n-2);
        ELSE
            IF (n = 0)
                RETURN 0;
            ELSE
                IF(n = 1)
                    RETURN 1;
                ELSE
                    RETURN 1;
                FI
            FI
        FI
    END

    FUNCTION VOID main ()
    BEGIN
        INT i, end, result;
        end := 7;
        FOR (i := 0; i != end; i := i + 1)
            result := F(i);
            WRITE (i,space);
            WRITE (result,eol);
        ROF
    END
END
"""

_MICROC_CTRL_2 = """\
PROGRAM mathdemo
BEGIN
    FLOAT scale;
    STRING sep := ":";
    STRING eol := "\\n";

    FUNCTION INT square (INT k)
    BEGIN
        RETURN k * k;
    END

    FUNCTION VOID main ()
    BEGIN
        INT a, b;
        a := 4;
        b := square(a) + 3;
        scale := 2.5;
        WRITE(a, sep, b, sep, scale, eol);
    END
END
"""

_MICROC_CTRL_3 = """\
PROGRAM branches
BEGIN
    STRING msg := "sum=";
    STRING eol := "\\n";

    FUNCTION VOID main ()
    BEGIN
        INT k, acc;
        acc := 0;
        FOR (k := 1; k <= 5; k := k + 1)
            IF (k != 3)
                acc := acc + k;
            FI
        ROF
        WRITE(msg, acc, eol);
    END
END
"""

_MICROC_CTRL_4 = """\
PROGRAM countdown
BEGIN
    STRING nl := "\\n";

    FUNCTION INT sumdown (INT n)
    BEGIN
        IF (n <= 0)
            RETURN 0;
        ELSE
            RETURN n + sumdown(n - 1);
        FI
    END

    FUNCTION VOID main ()
    BEGIN
        INT res;
        res := sumdown(6);
        WRITE(res, nl);
    END
END
"""

_ARDAN_CTRL_1 = """\
function factorial(n) {
    if (n <= 1) return 1;
    return n * factorial(n - 1);
}
print("5! =", factorial(5));

let nums = [1, 2, 3, 4, 5];
let sum = 0;
for (let num of nums) {
    sum += num;
}
print("Sum:", sum);

let dog = { name: "Max", age: 4 };
for (let key in dog) {
    print(key, dog[key]);
}
"""

_ARDAN_CTRL_2 = """\
class Animal {
    var name;
    constructor(name) {
        this.name = name;
    }
    speak() {
        print(this.name + " makes a noise.");
    }
}
class Dog extends Animal {
    speak() {
        print(this.name + " barks.");
    }
}
let d = new Dog("Rex");
d.speak();
console.log(d instanceof Dog, d instanceof Animal);
enum Direction {
    Up = 1,
    Down,
    Left,
    Right,
}
print(Direction.Up, Direction.Right);
"""

_ARDAN_CTRL_3 = """\
function demo(a, b = 2, ...rest) {
    return a + b + rest.reduce((x, y) => x + y, 0);
}
print(demo(1));
print(demo(1, undefined, 3, 4, 5));
let x = null ?? 42;
print(x, 5 == "5", 5 === "5", typeof 67);
let mask = 0b1010 & 0b1100;
print(mask, 2 ** 4);
"""

_ARDAN_CTRL_4 = """\
let y = 1;
{
    let y = 9;
    print(y);
}
print(y);
try {
    throw "err-msg";
} catch (e) {
    print("caught:", e);
} finally {
    print("finally");
}
let s = "";
for (let i = 0; i < 5; i++) {
    if (i == 2) continue;
    if (i == 4) break;
    s += i;
}
print(s);
"""


SPECS = {
    'basescript84039': (
        'BaseScript.lang',
        'BaseScript JavaScript-targeting scripting language (let/const/\\decl, slices, .{}, BigInt, pipes |>/<|, switch case*, times, for-till/through, custom type) / CPython WASI',
        'https://github.com/basescriptnet/BaseScript.lang',
        [
            (_BS_CTRL_1, 'b:c\no\nd\nolleH\nBigInt\n4\n0-1-15\n'),
            (_BS_CTRL_2, '30\n42\nmatched\nok-unless\n'),
            (_BS_CTRL_3, '15\n6\n9\nNot Found\n'),
            (_BS_CTRL_4, '9\nCustom type check failed for NotEmptyArray\ndone\n99\n2\n'),
        ],
        [
            'const X = 5\nX = 6\nprint X\n',
            'print missing_ident\n',
            'ERROR "boom"\n',
        ],
    ),
    'gslang84039': (
        'gs-lang',
        'GScript object-oriented and functional GVM scripting language (module, new [...], new [... => ...], new {...}, (args)->{...}, for/while/try-throw-catch, tail calls) / CPython WASI',
        'https://github.com/geertvos/gs-lang',
        [
            (_GS_CTRL_1, 'John\nCalvin\n16\n'),
            (_GS_CTRL_2, '12\n27\n'),
            (_GS_CTRL_3, 'Caught\nErr:boom\nanon\n'),
            (_GS_CTRL_4, '720\nyes\n'),
        ],
        [
            'a = true + 5;\n',
            'throw "unhandled";\n',
            'print(missing_sym);\n',
        ],
    ),
    'belish84039': (
        'Belish',
        'Belish English subject-predicate-object language (let noun =/pronoun -> =>, def verb-name, I say ..., omitted-subject print, ~~ interval, in/of, 0x/0o/0b) / CPython WASI',
        'https://github.com/Link14349/Belish',
        [
            (_BELISH_CTRL_1, 'Hello!\nHello, John!\nDirect!\n'),
            (_BELISH_CTRL_2, '14\ntrue\n29\n'),
            (_BELISH_CTRL_3, '10 20\n15 30\n84\n'),
            (_BELISH_CTRL_4, '32\n'),
        ],
        [
            'print missing_var;\n',
            'let x = ;\n',
            'my unknown_member say "hi";\n',
        ],
    ),
    'subpl84039': (
        'sub_pl',
        'sub_pl functional language (let/fn ->/bind-in/if-then-else, struct/@Struct, trailing-comma calls, variable-quote """...""" strings, getc/print/print_str/print_int) / CPython WASI',
        'https://github.com/Sublime12/sub_pl',
        [
            (_SUBPL_CTRL_1, '120\n'),
            (_SUBPL_CTRL_2, '36\nbonjour is true'),
            (_SUBPL_CTRL_3, 'b_o_n_j_o_u_r_'),
            (_SUBPL_CTRL_4, ' Hello "sub" 71\n'),
        ],
        [
            'print_int("not-an-int",);\n',
            'print_str(123,);\n',
            'bind p = @Unknown{ .x = 1, } in print_int(p.x,);\n',
        ],
    ),
    'microc84039': (
        'Microc',
        'Purdue ECE 468 Micro statically-typed language (PROGRAM-BEGIN-END, STRING/INT/FLOAT, FUNCTION-RETURN, IF-ELSE-FI, FOR-ROF, :=, WRITE, READ) / CPython WASI',
        'https://github.com/jkshtj/Microc',
        [
            (_MICROC_CTRL_1, '0 0\n1 1\n2 1\n3 2\n4 3\n5 5\n6 8\n'),
            (_MICROC_CTRL_2, '4:19:2.5\n'),
            (_MICROC_CTRL_3, 'sum=12\n'),
            (_MICROC_CTRL_4, '21\n'),
        ],
        [
            'PROGRAM nomain BEGIN INT x; END\n',
            'PROGRAM bad BEGIN FUNCTION VOID main() BEGIN INT x; x := "str"; END END\n',
            'PROGRAM bad2 BEGIN FUNCTION VOID main() BEGIN WRITE(undeclared); END END\n',
        ],
    ),
    'ardan84039': (
        'ardan-lang',
        'Ardan dynamically-typed JS-like language (var/let/const, closures, default+...rest args, class/extends/super, enum, for-in/of, switch, try-catch-finally, ??) / CPython WASI',
        'https://github.com/ardan-lang/ardan-lang',
        [
            (_ARDAN_CTRL_1, '5! = 120\nSum: 15\nname Max\nage 4\n'),
            (_ARDAN_CTRL_2, 'Rex barks.\ntrue true\n1 4\n'),
            (_ARDAN_CTRL_3, '3\n15\n42 true false number\n8 16\n'),
            (_ARDAN_CTRL_4, '9\n1\ncaught: err-msg\nfinally\n013\n'),
        ],
        [
            'const fail;\n',
            'const c = 1; c = 2;\n',
            'throw "uncaught";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84039a.py', k], tests, ref)
