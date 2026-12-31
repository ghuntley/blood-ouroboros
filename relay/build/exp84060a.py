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


def emit_clown(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CLOWN wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'clown84060')


def emit_restack(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('restack wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'restack84060')


def emit_azor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('azor wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main : INT = let _ = println("' + _escape_c_double(left) + D + _escape_c_double(right) + '") in 0\n'
    return _make_source(raw, prog, 'azor84060')


def emit_ppga(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ppga wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ppga84060')


def emit_ssc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '#include <stdio.h>\n'
        'int main(void) {\n'
        '    fputs("' + _escape_c_double(left) + D + _escape_c_double(right) + '", stdout);\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ssc84060')


def emit_iotallvm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '(def (main:i32)\n'
        '    (printf "%s" "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    0\n'
        ')\n'
    )
    return _make_source(raw, prog, 'iotallvm84060')


wrap = {
    'clown84060': emit_clown,
    'restack84060': emit_restack,
    'azor84060': emit_azor,
    'ppga84060': emit_ppga,
    'ssc84060': emit_ssc,
    'iotallvm84060': emit_iotallvm,
}


# --- Positive controls ---

_CLOWN_CTRL_1 = """\
/* Enum, const, and switch/case/default */
enum Color {
    RED,
    GREEN,
    BLUE = 5
};
const int BASE = 10;
Color c = BLUE;
switch (c) {
    case 0:
        print("red");
        break;
    case 5:
        print("blue=" + (c + BASE));
        break;
    default:
        print("other");
        break;
}
"""

_CLOWN_CTRL_2 = """\
/* Functions, recursion, and if/elif/else */
function fib(int n) {
    if (n <= 1) {
        return n;
    } elif (n == 2) {
        return 1;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}
int res = fib(7);
print(res);
"""

_CLOWN_CTRL_3 = """\
/* while, for, do-while, break, continue, xor, and NULL */
int sum = 0;
for (int i = 0; i < 6; i = i + 1) {
    if (i == 3) {
        continue;
    }
    sum = sum + i;
}
int a = 0;
do {
    a = a + 1;
    if (a == 4) {
        break;
    }
} while (a < 10);
int x = (5 ^ 3);
print(sum + ":" + a + ":" + x);
"""

_RESTACK_CTRL_1 = """\
-- Words, anonymous functions, map, and join
to xs ( 0 3 6 9 )
to +2 (2 +)
xs (3 /) map
"-" join print
10 +2 print
"""

_RESTACK_CTRL_2 = """\
-- Conditionals (if / when) and type predicates
3 "3" =
("true") ("false") if print
3 3 = ("good") when print
to square (number? dup *)
4 square print
"""

_RESTACK_CTRL_3 = """\
-- Macros (@flip and @infix) and stack combinators
to @flip (reverse)
to @infix (swap)
(print "Hello, macro") @flip
(3 + 5) @infix print
"""

_AZOR_CTRL_1 = """\
# Pattern matching, generics, and list cons from README
is_even : BOOL(n : INT) = n % 2 == 0

main : INT =
    let evens = map{INT, BOOL}(is_even, [1, 3, 5, 6])
        all_ok = all(evens)
        any_ok = any(evens)
        msg = concat{INT}("all=", concat{INT}(b2s(all_ok), concat{INT}(",any=", b2s(any_ok))))
        _ = println(msg)
    in 0
"""

_AZOR_CTRL_2 = """\
# Recursive functions and let-in bindings
fold_sum : INT(l : [INT]) =
    if h ~ t <- l
    then h + fold_sum(t)
    else 0

triangular : INT(n : INT) =
    if n == 0 then 0 else n + triangular(n - 1)

main : INT(args : [[INT]]) =
    let nums = range(1, 6)
        s = fold_sum(nums)
        t = triangular(5)
        _ = println(concat{INT}(i2s(s), concat{INT}(":", i2s(t))))
    in 0
"""

_AZOR_CTRL_3 = """\
# Filter, reverse, reduce, and length over lists and strings
gt3 : BOOL(n : INT) = n > 3

main : INT =
    let xs = filter{INT}(gt3, [1, 4, 2, 5, 3, 6])
        rx = reverse{INT}(xs)
        n = length{INT}(rx)
        _ = println(concat{INT}(i2s(n), concat{INT}(":", i2s(reduce{INT, INT}(fn_add, 0, rx)))))
    in 0

fn_add : INT(a : INT, b : INT) = a + b
"""

_PPGA_CTRL_1 = """\
// Arrays, dicts, f-strings, integer div, and default ??
let arr = [10, 20, 30];
let dict = {1 = 2, 3 = 4};
let missing = nil;
let v = missing ?? 7;
let s = arr[0] + dict[3] + (17 \\ 5) + v;
print(f"sum={s} \\{ok\\}");
"""

_PPGA_CTRL_2 = """\
// Error propagation (? and err blocks) and unpack ...
fn recovery() {
    return "recovered", nil;
}

fn may_fail(fail) {
    if fail {
        return nil, "boom";
    }
    return "success", nil;
}

fn main() {
    let ok = may_fail(false)?;
    print(f"First: {ok}");
    let ok2 = may_fail(true) err {
        print(f"Err: {err}");
        return ...recovery();
    }?;
    print(f"Second: {ok2}");
}
"""

_PPGA_CTRL_3 = """\
// Lambdas, variadics @, for-range, for, and fori
fn sum_all(first, @) {
    let acc = first;
    fori idx, val in [@] {
        acc = acc + val;
    }
    return acc;
}
let sq = fn(x) => x * x;
let tot = 0;
for i in range(0, 6, 2) {
    tot = tot + sq(i);
}
print(tot .. ":" .. sum_all(1, 2, 3, 4));
"""

_SSC_CTRL_1 = """\
#include <stdio.h>

flagset AdderFlags {
    LIE,
    TELL_TRUTH,
    SELF_DESTRUCT,
    COMBO = LIE | TELL_TRUTH,
};

object Adder {
    int x;
    private flagset AdderFlags flags;

    void add(int add) {
        this->x += add;
    }

    void inc() {
        ++this->x;
    }

    int get_x() pure {
        return this->x;
    }

    meta int magic() {
        return 7;
    }
};

int main(void) {
    object Adder add = { 0 };
    add.add(5);
    add.inc();
    object Adder *ptr = calloc(1, sizeof(object Adder));
    ptr->add(10);
    typedef object Adder Adder;
    Adder *ap = &add;
    printf("%d:%d:%d:%d\\n", ap->get_x(), ptr->get_x(), Adder::magic(), COMBO);
    return 0;
}
"""

_SSC_CTRL_2 = """\
#include <stdio.h>

int main(void) {
    const char *s = "ssc";
    const int v = swex (s) -> int {
        case "other" => 10;
        case "ssc" => 42;
        default => {
            return -1;
        }
    };
    auto lam = | [ int a, int b ] | --> int { return a * b + 1; };
    int t = if v == 42 then lam(6, 7) else 0;
    printf("%d:%d\\n", v, t);
    return 0;
}
"""

_SSC_CTRL_3 = """\
#include <stdio.h>

tmpl<T>
object Box {
    T val;
    void set_v(T v) {
        this->val = v;
    }
    T get_v() pure {
        return this->val;
    }
};

int main(void) {
    object Box<int> b = { 12 };
    b.set_v(34);
    int (*fn)(object Box<int> *) = Box::get_v;
    printf("%d\\n", fn(&b));
    return 0;
}
"""

_IOTA_CTRL_1 = """\
// Showcase fast inverse square root (bitcast i64 <-> f64)
(def (inv_sqrt:f64 x:f64)
    (var magic:i64 0x5fe6ec85e7de30da)
    (var xhalf:f64 (* x 0.5))
    (var i:i64 (bitcast:i64 x))
    (set i (- magic (>> i 1)))
    (var y:f64 (bitcast:f64 i))
    (set y (* y (- 1.5 (* xhalf y y))))
    (set y (* y (- 1.5 (* xhalf y y))))
    y
)
(def (main:i32)
    (printf "%.4f:%.4f\\n" (inv_sqrt 4.0) (inv_sqrt 2.0))
    0
)
"""

_IOTA_CTRL_2 = """\
// Showcase BrainFuck interpreter from README
(def (brain_fuck code:*i8)
    (var stack (array:i8 1024))
    (var sp 0)
    (var pc 0)
    (while (!= [code pc] 0)
        (var instr [code pc])
        (if (== instr '<') (-- sp))
        (if (== instr '>') (++ sp))
        (if (== instr '+') (set [stack sp] (+ [stack sp] 1)))
        (if (== instr '-') (set [stack sp] (- [stack sp] 1)))
        (if (== instr '.') (putchar [stack sp]))
        (if (and (== instr '[') (== [stack sp] 0))
            (begin
                (var n 1)
                (while (!= n 0)
                    (++ pc)
                    (if (== [code pc] '[') (++ n))
                    (if (== [code pc] ']') (-- n))
                )
            )
        )
        (if (and (== instr ']') (!= [stack sp] 0))
            (begin
                (var n 1)
                (while (!= n 0)
                    (-- pc)
                    (if (== [code pc] '[') (-- n))
                    (if (== [code pc] ']') (++ n))
                )
            )
        )
        (++ pc)
    )
)
(def (main:i32)
    (brain_fuck "++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++.")
    0
)
"""

_IOTA_CTRL_3 = """\
// Array sum, import sqrt, and arithmetic
(import (sqrt:f64 x:f64))
(def (sum:i64 vec:*i32 len:i64)
    (var s 0)
    (var i 0)
    (while (< i len)
        (set s (+ s [vec i]))
        (++ i)
    )
    s
)
(def (main:i32)
    (var v (array:i32 4))
    (set (v 0) 10)
    (set (v 1) 20)
    (set (v 2) 30)
    (set [v 3] 40)
    (printf "%lld:%.1f\\n" (sum v 4) (sqrt 81.0))
    0
)
"""


SPECS = {
    'clown84060': (
        'CLOWN',
        'CLOWN C/Python/JS hybrid language (enum/const/switch/function/for/while/do-while/print) / CPython WASI',
        'https://github.com/HazemAbdo/CLOWN',
        [
            (_CLOWN_CTRL_1, 'blue=15\n'),
            (_CLOWN_CTRL_2, '13\n'),
            (_CLOWN_CTRL_3, '12:4:6\n'),
        ],
        [
            'const int x = 1;\nx = 2;\n',
            'print(missing_var);\n',
            'int a = 1 / 0;\n',
        ],
    ),
    'restack84060': (
        'restack',
        'restack Factor-inspired concatenative stack language (to/(@macro)/(...)/map/if/when/number?/join/print) / CPython WASI',
        'https://github.com/danprince/restack',
        [
            (_RESTACK_CTRL_1, '0-1-2-3\n12\n'),
            (_RESTACK_CTRL_2, 'false\ngood\n16\n'),
            (_RESTACK_CTRL_3, 'Hello, macro\n8\n'),
        ],
        [
            '"abc" number?\n',
            '10 0 /\n',
            'to bad (1 2\n',
        ],
    ),
    'azor84060': (
        'azor',
        'Azor statically-typed impure functional language (INT/BOOL/{T}/~/<-/let-in/if-then-else/println) / CPython WASI',
        'https://github.com/cstuartroe/azor',
        [
            (_AZOR_CTRL_1, 'all=false,any=true\n'),
            (_AZOR_CTRL_2, '15:15\n'),
            (_AZOR_CTRL_3, '3:15\n'),
        ],
        [
            'main : INT = 1 + true\n',
            'foo = foo\nmain : INT = 0\n',
            'helper : INT = 1\n',
        ],
    ),
    'ppga84060': (
        'ppga',
        'PPGA C-syntax scripting language transpiled to Lua (0-indexed arrays/dicts/f-strings/@/.../\\/?/err/fori/print) / CPython WASI',
        'https://github.com/optimalstrategy/ppga',
        [
            (_PPGA_CTRL_1, 'sum=24 {ok}\n'),
            (_PPGA_CTRL_2, 'First: success\nErr: boom\nSecond: recovered\n'),
            (_PPGA_CTRL_3, '56:10\n'),
        ],
        [
            'global uninit;\n',
            'fn bad() { return nil, "err"; }\nbad()?;\n',
            'print(1 \\ 0);\n',
        ],
    ),
    'ssc84060': (
        'SSC_Transpiler',
        'SuperStruct-C systems language (object/private/pure/meta/tmpl/flagset/swex/lambdas/if-then-else/fputs/printf) / CPython WASI',
        'https://github.com/mi-pit/SSC_Transpiler',
        [
            (_SSC_CTRL_1, '6:10:7:3\n'),
            (_SSC_CTRL_2, '42:43\n'),
            (_SSC_CTRL_3, '34\n'),
        ],
        [
            'flagset Bad { A = 5 };\nint main(void) { return 0; }\n',
            'object S { private int x; };\nint main(void) { object S s = { 1 }; return s.x; }\n',
            'object S { int x; pure void f() { this->x = 1; } };\nint main(void) { object S s = { 0 }; s.f(); return 0; }\n',
        ],
    ),
    'iotallvm84060': (
        'iota_llvm',
        'iota_llvm statically-typed S-expression language (var/set/def/while/if/begin/array/bitcast/import/printf/putchar) / CPython WASI',
        'https://github.com/crossplaneV8/iota_llvm',
        [
            (_IOTA_CTRL_1, '0.5000:0.7071\n'),
            (_IOTA_CTRL_2, 'Hello World!\n'),
            (_IOTA_CTRL_3, '100:9.0\n'),
        ],
        [
            '(var x:i32 "not_int")\n',
            '(def (main:i32) (/ 10 0))\n',
            '(var x (bitcast:badtype 1))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84060a.py', k], tests, ref)
