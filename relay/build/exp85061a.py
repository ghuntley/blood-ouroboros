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


def emit_onda(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = ': main "' + _escape_c_double(left) + D + _escape_c_double(right) + '" .s ;\n'
    return _make_source(raw, prog, 'onda85061')


def emit_bikelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main() {\n'
        '    print#("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bikelang85061')


def emit_cirno(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '", "")\n'
    return _make_source(raw, prog, 'cirno85061')


def emit_parasite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('parasite wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'parasite85061')


def emit_vache(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('vache wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() {\n    debug("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'vache85061')


wrap = {
    'onda85061': emit_onda,
    'bikelang85061': emit_bikelang,
    'cirno85061': emit_cirno,
    'parasite85061': emit_parasite,
    'vache85061': emit_vache,
}


# --- Positive controls & negative checks ---

_ONDA_CTRL_1 = """\
// Sum of odd numbers up to n using locals and while/if/next
: sum_odd_to ( n ) [ acc ]
  0 -> acc
  while n 0 > do
    if n 2 % 0 == then
      n -- -> n
      next
    end
    acc n + -> acc
    n -- -> n
  end
  acc
;

: main 10 sum_odd_to . "\\n" .s ;
"""

_ONDA_CTRL_2 = """\
// Recursive factorial and stack manipulation
: fact ( n )
  if n 1 <= then
    1
  else
    n n 1 - fact *
  end
;

: main "fact(6)=" .s 6 fact . "\\n" .s ;
"""

_ONDA_CTRL_3 = """\
// Compile-time aliases, const data writes, and byte/halfword memory reads
::SZ { 40 24 + } ;
const data header SZ
  0x4f b!
  0x1234 h!
  at 32
  0xff b!
;

: main
  header b@ . "," .s
  header 1 + h@ . "," .s
  header 32 + b@ . "," .s
  header.size . "\\n" .s
;
"""

_ONDA_CTRL_4 = """\
// Dynamic malloc buffer write/read and stack ops (dup, swap, over)
: main [ buf ]
  16 malloc -> buf
  65 buf b!
  90 buf 4 + b!
  buf b@ . ":" .s buf 4 + b@ . ":" .s
  3 7 over + + . "\\n" .s
;
"""

_BIKE_CTRL_1 = """\
// README add + main example
func add(i32 a, i32 b) -> i32 {
    return a + b
}

func main() {
    let i32 a = 1;
    let i32 b = 2;
    let i32 c = add(a, b);
    print#(c, "\\n");
}
"""

_BIKE_CTRL_2 = """\
// Recursive factorial with if/else and comparisons
func fact(i32 n) -> i32 {
    if n <= 1 {
        return 1;
    } else {
        return n * fact(n - 1);
    }
}

func main() {
    print#("fact=", fact(6), "\\n");
}
"""

_BIKE_CTRL_3 = """\
// Loops, break, shadowing, pointers (& / *), and casts
func main() {
    let i32 sum = 0;
    let i32 i = 1;
    while i <= 10 {
        if i == 7 {
            break;
        }
        let i32 step = i * 2;
        sum = sum + step;
        i = i + 1;
    }
    let *i32 p = &sum;
    *p = *p + 5;
    let i64 big = <i64>sum;
    print#("sum=", big, "\\n");
}
"""

_BIKE_CTRL_4 = """\
// Arithmetic operators and loop/continue
func main() {
    let i32 x = 25;
    let i32 y = 4;
    let i32 acc = 0;
    let i32 k = 0;
    loop {
        k = k + 1;
        if k == 3 {
            continue;
        }
        if k > 5 {
            break;
        }
        acc = acc + k;
    }
    print#(x / y, ":", x % y, ":", acc, "\\n");
}
"""

_CIRNO_CTRL_1 = """\
# Fibonacci sequence from README
fn fib(n)
    a = 0
    b = 1
    while a < n
        print(a, " ")
        c = a
        a = b
        b = c + b
    end
end

fib(100)
print()
"""

_CIRNO_CTRL_2 = """\
# String slice replacement and typeof from README
x = "Goodbye, World!"
x["Goodbye"] = "Hello"
print(x)
a = ["h", 10, nova, true]
print(typeof a + ":" + typeof a[0] + ":" + typeof a[1] + ":" + typeof a[2] + ":" + typeof a[3])
"""

_CIRNO_CTRL_3 = """\
# for-in-range, conditionals, and break
sum = 0
for i in range(1, 10)
    if i % 2 == 0
        sum = sum + i
    elif i == 7
        break
    else
        sum = sum + 1
    end
end
print("sum=" + sum)
"""

_CIRNO_CTRL_4 = """\
# Global variables and list mutation
global g
g = 10
fn bump(lst)
    global g
    g = g + lst[1]
    lst[0] = 99
end
xs = [1, 5, 8]
bump(xs)
print(g + ":" + xs[0])
"""

_PARASITE_CTRL_1 = """\
// Aspect interception with before/after and function.args iteration
sum(a: int, b: int) int {
    return a + b
}

aspect logSum(sum) {
    before {
        print("before:" + function.name)
        for arg in function.args {
            if arg.type is int {
                print(arg.name + "=" + (arg.value -> str))
            }
        }
    }
    after {
        print("after:" + (function.result -> str))
    }
}

main() {
    int r = sum(4, 9)
    print("r=" + (r -> str))
}
"""

_PARASITE_CTRL_2 = """\
// Recursive fibonacci and static typing
fibonacci(n: int) int {
    if n <= 1 {
        return n
    } else {
        return fibonacci(n - 1) + fibonacci(n - 2)
    }
}

main() {
    int res = fibonacci(7)
    print("fib7=" + (res -> str))
}
"""

_PARASITE_CTRL_3 = """\
// Scope shadowing, while loop, elif, and casts
main() {
    int a = 10
    int b = 12
    if b > 10 {
        int a = 15
        print(a -> str)
    }
    int i = 0
    int acc = 0
    while i < 5 {
        if i == 0 {
            acc = acc + 1
        } elif i < 3 {
            acc = acc + 2
        } else {
            acc = acc + i
        }
        i = i + 1
    }
    bool ok = ("" -> bool)
    print((a -> str) + ":" + (acc -> str) + ":" + (ok -> str))
}
"""

_PARASITE_CTRL_4 = """\
// Float arithmetic and regex aspect attachment
triangleArea(a: int, h: int) float {
    return 0.5 * a * h
}

aspect traceCalc("^triangle.*") {
    int count = 0
    after {
        count = count + 1
        print("calls=" + (count -> str))
    }
}

main() {
    float area = triangleArea(3, 7)
    print(area -> str)
}
"""

_VACHE_CTRL_1 = """\
// Value-cloning vs @ mutable reference semantics from README
fn main() {
    var n = 2;
    var x = n;
    n = n + 2;
    debug(n, x);

    var m = 2;
    var y = @m;
    m = m + 2;
    debug(m, y);
}
"""

_VACHE_CTRL_2 = """\
// Kitchen sink loop, break/continue, array push(@a, v), and assert
fn main() {
    var x = 12;
    while x < 20 {
        x = x + 1;
        if x > 16 {
            continue;
        }
        if x == 15 {
            break;
        }
    }
    var a = [1, 2, 3];
    push(@a, 4);
    assert(a == [1, 2, 3, 4]);
    debug(x, a);
}
"""

_VACHE_CTRL_3 = """\
// Structs, value cloning of structs, and functions
struct Point {
    x: int,
    y: int,
}

fn sum_pt(p: Point) -> int {
    return p.x + p.y;
}

fn main() {
    var p1 = Point { x: 10, y: 20 };
    var p2 = p1;
    p1.x = 99;
    debug(sum_pt(p1), sum_pt(p2));
}
"""

_VACHE_CTRL_4 = """\
// Recursion and else-if chain
fn fib(n: int) -> int {
    if n <= 1 {
        return n;
    } else if n == 2 {
        return 1;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

fn main() {
    debug("fib8", fib(8));
}
"""


SPECS = {
    'onda85061': (
        'onda',
        'Onda Forth-inspired stack-based language (: main .. ;, locals, ->, while/if/next, data/const data, ./ .s) / CPython WASI',
        'https://github.com/0xFFCarlo/onda',
        [
            (_ONDA_CTRL_1, '25\n'),
            (_ONDA_CTRL_2, 'fact(6)=720\n'),
            (_ONDA_CTRL_3, '79,4660,255,64\n'),
            (_ONDA_CTRL_4, '65:90:13\n'),
        ],
        [
            ': helper 1 2 + ;',
            ': main unknown_word ;',
            ': main "unclosed ;',
        ],
    ),
    'bikelang85061': (
        'bikelang',
        'Bikelang statically typed C/Rust-inspired compiled language (func/main, let, pointers, casts, print#) / CPython WASI',
        'https://github.com/davawen/bikelang',
        [
            (_BIKE_CTRL_1, '3\n'),
            (_BIKE_CTRL_2, 'fact=720\n'),
            (_BIKE_CTRL_3, 'sum=47\n'),
            (_BIKE_CTRL_4, '6:1:12\n'),
        ],
        [
            'func helper() { print#("no main"); }',
            'func main() { let i32 x = "bad"; }',
            'func main() { print#(missing_var); }',
        ],
    ),
    'cirno85061': (
        'Cirno',
        'Cirno scripting language (fn/end, for-in-range, while/break, lists, string slice replace, typeof, nova, print) / CPython WASI',
        'https://github.com/immphamous/Cirno',
        [
            (_CIRNO_CTRL_1, '0 1 1 2 3 5 8 13 21 34 55 89 \n'),
            (_CIRNO_CTRL_2, 'Hello, World!\nList:String:Number:Nova:Bool\n'),
            (_CIRNO_CTRL_3, 'sum=15\n'),
            (_CIRNO_CTRL_4, '15:99\n'),
        ],
        [
            'print(undefined_var)',
            'if true\n    print("missing end")\n',
            '1 / 0',
        ],
    ),
    'parasite85061': (
        'parasite',
        'Parasite aspect-oriented statically typed language (main, aspect before/after, if/elif/else, while/for, -> casts) / CPython WASI',
        'https://github.com/DawidBudzynsky/parasite',
        [
            (_PARASITE_CTRL_1, 'before:sum\na=4\nb=9\nafter:13\nr=13\n'),
            (_PARASITE_CTRL_2, 'fib7=13\n'),
            (_PARASITE_CTRL_3, '15\n10:12:false\n'),
            (_PARASITE_CTRL_4, 'calls=1\n10.5\n'),
        ],
        [
            'main() { int a = 10 + "5" }',
            'main() { int a = 10\n a = "hi" }',
            'aspect empty(main) { int c = 0 }\nmain() { print("x") }',
        ],
    ),
    'vache85061': (
        'vache',
        'Vache value-cloning imperative language with @ mutable references (fn main, var, arrays/push, struct, assert, debug) / CPython WASI',
        'https://github.com/jarctan/vache',
        [
            (_VACHE_CTRL_1, '4 2\n4 4\n'),
            (_VACHE_CTRL_2, '15 [1, 2, 3, 4]\n'),
            (_VACHE_CTRL_3, '119 30\n'),
            (_VACHE_CTRL_4, 'fib8 21\n'),
        ],
        [
            'fn main() { assert(1 == 2); }',
            'fn main() { debug(missing); }',
            'fn helper() { debug(1); }',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85061a.py', k], tests, ref)
