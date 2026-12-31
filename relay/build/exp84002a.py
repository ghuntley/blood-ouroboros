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


def _escape_single(s):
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
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_margn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('margn wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'margn84002')


def emit_proglang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('programming-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "@puts '" + _escape_single(left) + D + _escape_single(right) + "'\n"
    return _make_source(raw, prog, 'proglang84002')


def emit_watim(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern "wasi_snapshot_preview1" "fd_write" fn w(f:i32,i:.I,c:i32,n:.i32)->i32\n'
        'struct I{p:.i8 l:i32}\n'
        'fn main(){uninit<I> @v 0 @n "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '" #v.l #v.p 1 &v 1 &n w drop}\n'
    )
    return _make_source(raw, prog, 'watim84002')


def emit_elite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_single(left) + D + _escape_single(right) + "');\n"
    return _make_source(raw, prog, 'elite84002')


def emit_caglang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('caglang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'caglang84002')


def emit_galluz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(fprint "%s" "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'galluz84002')


def emit_violence(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('violence wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '( say -> "' + _escape_c_double(left) + D + _escape_c_double(right) + '" )\n'
    return _make_source(raw, prog, 'violence84002')


def emit_zask(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'zask84002')


wrap = {
    'margn84002': emit_margn,
    'proglang84002': emit_proglang,
    'watim84002': emit_watim,
    'elite84002': emit_elite,
    'caglang84002': emit_caglang,
    'galluz84002': emit_galluz,
    'violence84002': emit_violence,
    'zask84002': emit_zask,
}


# --- Positive controls & negative checks ---

_MARGN_CTRL_1 = """\
let a = 100;
print "a == 100:";
if a == 100 : {
  print "yes";
  print "a =";
  print a;
};
else : print "no";
"""

_MARGN_CTRL_2 = """\
let x = 0x10;
let y = 0b1010;
let ok = (x > y) and !(y == 0);
assert ok;
print x + y * 2;
print (x - y) / 3;
"""

_MARGN_CTRL_3 = """\
let mask = ~0;
let flag = (true ^ false) and (false or true);
pass;
if !flag : print "bad";
else : {
  assert mask == -1;
  print -(-7) ^ 3;
};
"""

_MARGN_CTRL_4 = """\
let lo = 12;
let hi = 25;
if lo < hi : {
  let diff = hi - lo;
  assert diff >= 13;
  print diff;
};
"""

_PROGLANG_CTRL_1 = """\
### Hoisted recursive Fibonacci with conditional ###
@puts main()

main (;
    fib(10)
)

fib ( n;
    if n <= 1
        n
    else
        fib(n - 1) + fib(n - 2)
    end
)
"""

_PROGLANG_CTRL_2 = """\
sub ( a, b;
    a - b
)
@puts sub(b := 2, a := 1)
@puts [1, 2, 3].map(n; n * 2)
"""

_PROGLANG_CTRL_3 = """\
Flying   { can_fly := true }
Swimming { can_swim := true }
Duck + Flying + Swimming {}
Ostrich + Duck - Flying {}
@puts Ostrich().can_swim
@puts (Duck =>= Swimming)
"""

_PROGLANG_CTRL_4 = """\
name := 'World'
@puts "Hello, `name`! 2 + 2 = `2 + 2`"
x := 0
while x < 3
    x += 1
else
    @puts x
end
"""

_WATIM_CTRL_1 = """\
extern "wasi_snapshot_preview1" "fd_write" fn raw_write(file: i32, iovs: .Iov, iovs_count: i32, written: .i32) -> i32
struct Iov { ptr: .i8 len: i32 }
fn write(file: i32, ptr: .i8, len: i32) -> i32 {
    uninit @iov
    0 @written
    $ptr #iov.ptr
    $len #iov.len
    $file &iov 1 &written raw_write drop
    $written
}
fn main "_start" () {
    1 "Hello, Watim!\\n" write drop
}
"""

_WATIM_CTRL_2 = """\
extern "wasi_snapshot_preview1" "fd_write" fn raw_write(file: i32, iovs: .Iov, iovs_count: i32, written: .i32) -> i32
struct Iov { ptr: .i8 len: i32 }
fn write(file: i32, ptr: .i8, len: i32) -> i32 {
    uninit @iov
    0 @written
    $ptr #iov.ptr
    $len #iov.len
    $file &iov 1 &written raw_write drop
    $written
}
struct Buf { a: i32 b: i32 c: i32 d: i32 }
fn print(n: i32) {
    uninit<Buf> @buf &buf !.i8 @buf
    uninit<Buf> @rev &rev !.i8 @rev
    0 @l
    loop {
        $n 0 = if { break }
        $buf $l + $n 10 % 48 + !i8 store
        $n 10 / #n
        $l 1 + #l
    }
    0 @i
    loop {
        $rev $i + $buf $l 1 - $i - + ~ store
        $i 1 + #i
        $i $l = if { break }
    }
    1 $rev $l write drop
}
fn main() {
    6 7 * print
    1 "\\n" write drop
}
"""

_WATIM_CTRL_3 = """\
extern "wasi_snapshot_preview1" "fd_write" fn raw_write(file: i32, iovs: .Iov, iovs_count: i32, written: .i32) -> i32
struct Iov { ptr: .i8 len: i32 }
fn write(file: i32, ptr: .i8, len: i32) -> i32 {
    uninit @iov 0 @written $ptr #iov.ptr $len #iov.len $file &iov 1 &written raw_write drop $written
}
fn dup<T>(a: T) -> T, T { $a $a }
fn main() {
    5 dup + 10 = if {
        1 "ten\\n" write drop
    } else {
        1 "other\\n" write drop
    }
}
"""

_WATIM_CTRL_4 = """\
extern "wasi_snapshot_preview1" "fd_write" fn raw_write(file: i32, iovs: .Iov, iovs_count: i32, written: .i32) -> i32
extern "wasi_snapshot_preview1" "proc_exit" fn exit(code: i32)
struct Iov { ptr: .i8 len: i32 }
fn write(file: i32, ptr: .i8, len: i32) -> i32 {
    uninit @iov 0 @written $ptr #iov.ptr $len #iov.len $file &iov 1 &written raw_write drop $written
}
fn main() {
    0 @acc
    1 @k
    loop {
        $k 6 = if { break }
        $acc $k + #acc
        $k 1 + #k
    }
    $acc 15 = if { 1 "sum15\\n" write drop }
    0 exit
}
"""

_ELITE_CTRL_1 = """\
define fib(n) {
    | 0 => 0
    | 1 => 1
    | n => fib(n - 1) + fib(n - 2)
}
define classify(x) {
    | n::Number => "num:" ~ n
    | [x:xs] => "head:" ~ x
    | default => "other"
}
println(fib(7));
println(classify(42));
println(classify([9, 8]));
"""

_ELITE_CTRL_2 = """\
define from(n) => [n : &from(n + 1)];
define naturals = from(1);
println(naturals.filter(\\x => x % 2 == 0).map(\\x => x * x).take(5));
println([x * x | x <- [1..10], x % 2 == 0]);
"""

_ELITE_CTRL_3 = """\
define fib(n, a=0, b=1) => n < 2 ? b : fib(n - 1, b, a + b);
define makeAcc(total)(x) => total += x;
define acc = makeAcc(0);
println(fib(10));
println(acc(5));
println(acc(3));
"""

_ELITE_CTRL_4 = """\
stdout << "Hello, " << "ELite!" << endl;
"pipe_ok\\n" -> print;
"""

_CAGLANG_CTRL_1 = """\
def sum_of_cubes(n) = {
    sum = 0
    i = 1
    while (i < n) {
        sum += i * i * i
        i += 1
    }
    sum
}
print(sum_of_cubes(5))
"""

_CAGLANG_CTRL_2 = """\
adt Cell(x: Int, y: Int) =
    Empty,
    Block(id: Int),
    Entity(id: Int, hp: Float)

let c = new Cell::Entity(1, 2, 7, 2f)
match c {
    Cell::Empty => print("Empty")
    Cell::Block(id) => print(id)
    Cell::Entity(id, hp) => {
        print(id)
        print(hp)
    }
}
"""

_CAGLANG_CTRL_3 = """\
def fib(n) = if (n < 2) n else fib(n - 1) + fib(n - 2)
print(fib(8))
"""

_CAGLANG_CTRL_4 = """\
# Newline disambiguation: x + 1 followed by -2 on next line
let x = 10
let y = {
    if (x > 5)
        x + 1
        -2
}
print(y)
print(x + 1 - 2)
"""

_GALLUZ_CTRL_1 = """\
(defn (factorial !int) ((n !int))
    (if (< n 0)
        -1
        (if (== n 0)
            1
            (* n (factorial (- n 1)))
        )
    )
)
(fprint "fact=%d\\n" (factorial 5))
"""

_GALLUZ_CTRL_2 = """\
(global (ALPHA !int) 42)
(scope
    (var (BETA !str) "Hello")
    (fprint "BETA=%s\\n" BETA)
)
(fprint "ALPHA=%d\\n" ALPHA)
"""

_GALLUZ_CTRL_3 = """\
(struct User ((name !str) (age !int)))
(defn (check !void) ((u !User))
    (if (>= (getprop u age) 18)
        (fprint "Adult\\n")
        (fprint "Minor\\n")
    )
)
(var (u !User) (new User (name "John") (age 18)))
(check u)
(setprop u age 17)
(check u)
(fprint "%d\\n" (hasprop u age))
"""

_GALLUZ_CTRL_4 = """\
(var (counter !int) 0)
(var (sum !int) 0)
(while (< counter 5)
    (do
        (set sum (+ sum counter))
        (set counter (+ counter 1))
    )
)
(fprint "sum=%d 100%%\\n" sum)
"""

_VIOLENCE_CTRL_1 = """\
lemon a : 5
word b : a
word c : "Hello " + b
( say -> c )
"""

_VIOLENCE_CTRL_2 = """\
f-> mod -> number -> mod_number -> lemon
    lemon output : number % mod_number
<-f

f-> fizzbuzz -> count -> max_count -> void
    lemon count = count + 1
    word output = ""
    if ( mod -> count -> 3 ) == 0
    word output = output + "fizz"
    if ( mod -> count -> 5 ) == 0
    word output = output + "buzz"
    word temp : count
    if output == ""
    ( say -> temp )
    if output != ""
    ( say -> output )
    if count < max_count
    ( fizzbuzz -> count -> max_count )
<-f

( fizzbuzz -> 0 -> 5 )
"""

_VIOLENCE_CTRL_3 = """\
word s : "42"
lemon n : s
lemon m : n * 2 + 1
word out : m
( say -> out )
"""

_VIOLENCE_CTRL_4 = """\
mood ok : "good"
if ok == true
( say -> "mood_ok" )
"""

_ZASK_CTRL_1 = """\
! Countdown from 3 to 1 !
push 3
@loop
    show
    dec
    cmp 0 jh ;@loop
destroy
write "done\\n"
"""

_ZASK_CTRL_2 = """\
=square
    dup
    mul
    return
end

push 6
call >square
write "sq="
show
destroy
"""

_ZASK_CTRL_3 = """\
push 10
push 3
swip
sub
push 4
add
show
destroy
"""

_ZASK_CTRL_4 = """\
push 5
push 7
val
show
destroy
write "ok\\n"
"""


SPECS = {
    'margn84002': (
        'margn',
        'Margn EBNF scripting language (let read-only vars/print/assert/pass/block/if-else/unary+binary precedence/32-bit int+hex+bin+bool+str) / CPython WASI',
        'https://github.com/193s/margn',
        [
            (_MARGN_CTRL_1, 'a == 100:\nyes\na =\n100\n'),
            (_MARGN_CTRL_2, '36\n2\n'),
            (_MARGN_CTRL_3, '4\n'),
            (_MARGN_CTRL_4, '13\n'),
        ],
        [
            'assert 1 == 2;\n',
            'let x = 1; let x = 2; print x;\n',
            'print missing_var;\n',
        ],
    ),
    'proglang84002': (
        'programming-language',
        'Figgleforth .code gradual-typed OOP/functional language (casing-enforced const/type/var, hoisting, named args, Self/composition, if/while/for/when, @puts) / CPython WASI',
        'https://github.com/figgleforth/programming-language',
        [
            (_PROGLANG_CTRL_1, '55\n'),
            (_PROGLANG_CTRL_2, '-1\n[2, 4, 6]\n'),
            (_PROGLANG_CTRL_3, 'true\ntrue\n'),
            (_PROGLANG_CTRL_4, 'Hello, World! 2 + 2 = 4\n3\n'),
        ],
        [
            'PI := 3.14\nPI = 3\n',
            'y = 4\n',
            'lower :: Integer\n',
        ],
    ),
    'watim84002': (
        'watim',
        'Watim stack-based Wasm/WAT language (extern WASI fd_write, struct, fn, @bind/$push/#assign/&addr/~deref/!cast/store/uninit/loop/break/postfix if-else) / CPython WASI',
        'https://github.com/Kato-Dax/watim',
        [
            (_WATIM_CTRL_1, 'Hello, Watim!\n'),
            (_WATIM_CTRL_2, '42\n'),
            (_WATIM_CTRL_3, 'ten\n'),
            (_WATIM_CTRL_4, 'sum15\n'),
        ],
        [
            'fn helper() { 1 }\n',
            'fn main() { $missing drop }\n',
            'extern "wasi_snapshot_preview1" "proc_exit" fn exit(code: i32)\nfn main() { 1 exit }\n',
        ],
    ),
    'elite84002': (
        'ELite',
        'ELite multi-paradigm language (define pattern-matching/curried/TCO functions, lambdas, lazy sequences/list comprehensions, ~ concat, print/stdout<<endl) / CPython WASI',
        'https://github.com/redhill42/ELite',
        [
            (_ELITE_CTRL_1, '13\nnum:42\nhead:9\n'),
            (_ELITE_CTRL_2, '[4, 16, 36, 64, 100]\n[4, 16, 36, 64, 100]\n'),
            (_ELITE_CTRL_3, '55\n5\n8\n'),
            (_ELITE_CTRL_4, 'Hello, ELite!\npipe_ok\n'),
        ],
        [
            'println(missing_sym);\n',
            'define f(x) { | 0 => 0 }\nprintln(f(5));\n',
            'println(10 / 0);\n',
        ],
    ),
    'caglang84002': (
        'caglang',
        'Caglang expression-oriented language (def functions, adt product/sum/combined types, new, match pattern matching, let/+=, if/while, print) / CPython WASI',
        'https://github.com/CAG2Mark/caglang',
        [
            (_CAGLANG_CTRL_1, '100\n'),
            (_CAGLANG_CTRL_2, '7\n2.0\n'),
            (_CAGLANG_CTRL_3, '21\n'),
            (_CAGLANG_CTRL_4, '-2\n9\n'),
        ],
        [
            'print(undeclared_var)\n',
            'adt A = X, Y\nmatch new A::X() { A::Y => print(1) }\n',
            'print(5 / 0)\n',
        ],
    ),
    'galluz84002': (
        'galluz-language',
        'Galluz statically-typed S-expression language (!int/!double/!str/!bool/!void, var/global/set/scope/do, defn, struct/new/getprop/setprop/hasprop, if/while, fprint) / CPython WASI',
        'https://github.com/alexeev-prog/galluz-language',
        [
            (_GALLUZ_CTRL_1, 'fact=120\n'),
            (_GALLUZ_CTRL_2, 'BETA=Hello\nALPHA=42\n'),
            (_GALLUZ_CTRL_3, 'Adult\nMinor\n1\n'),
            (_GALLUZ_CTRL_4, 'sum=10 100%\n'),
        ],
        [
            '(var (x !int) "not_int")\n',
            '(fprint "%d\\n" missing_var)\n',
            '(defn (f !int) ((x !int)) x)\n(f 1 2)\n',
        ],
    ),
    'violence84002': (
        'violence',
        'Violence scripting language (lemon/word/mood types with dynamic coercion, f->...<-f functions, (fn -> arg) calls, ~ comments, if, say) / CPython WASI',
        'https://github.com/0xleft/violence',
        [
            (_VIOLENCE_CTRL_1, 'Hello 5\n'),
            (_VIOLENCE_CTRL_2, '1\n2\nfizz\n4\nbuzz\n'),
            (_VIOLENCE_CTRL_3, '85\n'),
            (_VIOLENCE_CTRL_4, 'mood_ok\n'),
        ],
        [
            'word a : "abc"\nlemon b : a\n',
            '( say -> undeclared )\n',
            'f-> g -> x -> lemon\n    lemon y : x / 0\n<-f\n( g -> 5 )\n',
        ],
    ),
    'zask84002': (
        'Zask',
        'Zask stack-based esolang (push/pop/swip/dup/destroy/val, add/sub/mul/div/inc/dec, @label/jmp/jz/cmp, =func/end/call/return, !...! comments, show/write) / CPython WASI',
        'https://github.com/Zanon-dev2/Zask',
        [
            (_ZASK_CTRL_1, '3\n2\n1\ndone\n'),
            (_ZASK_CTRL_2, 'sq=36\n'),
            (_ZASK_CTRL_3, '-3\n'),
            (_ZASK_CTRL_4, '2\nok\n'),
        ],
        [
            'pop\n',
            'push 1\npush 0\ndiv\n',
            'jmp ;@missing_label\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84002a.py', k], tests, ref)
