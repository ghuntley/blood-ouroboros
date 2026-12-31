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


def _escape_lova(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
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


def emit_trill(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main() {\n'
        '  printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'trill84018')


def emit_lyte(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lyte wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lyte84018')


def emit_brtlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('brtlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'yap("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'brtlang84018')


def emit_lova(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lova wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'printn "' + _escape_lova(left) + D + _escape_lova(right) + '"\n'
    return _make_source(raw, prog, 'lova84018')


def emit_myfun(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'main\n'
        '  ? "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'end main;\n'
    )
    return _make_source(raw, prog, 'myfun84018')


def emit_amyscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'amyscript84018')


wrap = {
    'trill84018': emit_trill,
    'lyte84018': emit_lyte,
    'brtlang84018': emit_brtlang,
    'lova84018': emit_lova,
    'myfun84018': emit_myfun,
    'amyscript84018': emit_amyscript,
}


# --- Positive controls ---

_TRILL_CTRL_1 = """\
// Iterative Fibonacci from Trill README
func fib(_ n: Int) -> Int {
  var previous = 0
  var current = 1
  for var i = 0; i < n; i += 1 {
    let tmp = previous
    previous = current
    current = previous + tmp
  }
  return current
}

func main() {
  printf("%d\\n", fib(10))
}
"""

_TRILL_CTRL_2 = """\
struct Point {
  var x: Int
  var y: Int
  func norm2() -> Int {
    return x * x + y * y
  }
}

func main() {
  var p = Point(x: 3, y: 4)
  p.x += 2
  let pair = (p.norm2(), p.y)
  printf("n=%d,y=%d\\n", pair.0, pair.1)
}
"""

_TRILL_CTRL_3 = """\
func classify(_ x: Int) -> String {
  if x < 0 {
    return "neg"
  } else if x == 0 {
    return "zero"
  } else {
    return "pos"
  }
}

func main() {
  var i = -1
  while i <= 1 {
    printf("%s ", classify(i))
    i += 1
  }
  printf("\\n")
}
"""

_TRILL_CTRL_4 = """\
func fact(_ n: Int) -> Int {
  if n <= 1 { return 1 }
  return n * fact(n - 1)
}

func main() {
  printf("6!=%d %%ok\\n", fact(6))
}
"""

_LYTE_CTRL_1 = """\
// Overloaded functions and recursion
add(a: i32, b: i32) -> i32 {
    a + b
}

add(a: f32, b: f32) -> f32 {
    a + b
}

fact(x: i32) -> i32 {
    if x == 1 { return 1 }
    x * fact(x - 1)
}

main {
    assert(add(2, 3) == 5)
    assert(add(1.0, 2.0) == 3.0)
    println(fact(5))
}
"""

_LYTE_CTRL_2 = """\
enum Direction { Up, Down, Left, Right }

is_vertical(d: Direction) -> bool {
    (d == .Up) || (d == .Down)
}

struct Vec2 {
    x: i32,
    y: i32
}

__add(lhs: Vec2, rhs: Vec2) -> Vec2 {
    var v: Vec2
    v.x = lhs.x + rhs.x
    v.y = lhs.y + rhs.y
    v
}

main {
    var a: Vec2
    a.x = 2
    a.y = 5
    var b: Vec2
    b.x = 7
    b.y = 3
    var c = a + b
    assert(is_vertical(.Up))
    assert(!is_vertical(Direction.Left))
    println(c.x * 10 + c.y)
}
"""

_LYTE_CTRL_3 = """\
sum(a: [i32]) -> i32 {
    var s = 0
    for i in 0 .. a.len {
        s = s + a[i]
    }
    s
}

main {
    var data = [10, 20, 30, 40]
    var grid: [i32; 4]
    for i in 0 .. 4 {
        grid[i] = i + 1
    }
    println(sum(data) + sum(grid))
}
"""

_LYTE_CTRL_4 = """\
apply(x: i32, f: i32 -> i32) -> i32 {
    f(x)
}

main {
    var count = 10
    var inc = || count = count + 3
    inc()
    inc()
    var pair = (count, apply(5, |x| x * 2))
    println(pair.0 + pair.1)
}
"""

_BRT_CTRL_1 = """\
// Meme-keyword factorial & loop
skibidi fact(n) {
  edging n <= 1 {
    bussin 1;
  }
  bussin n * fact(n - 1);
}

rizz total = 0;
chillin (rizz i = 1; i <= 4; i++) {
  total = total + fact(i);
}
yap(total);
"""

_BRT_CTRL_2 = """\
rizz x = 7;
edging x < 5 {
  yap("small");
} mid x == 7 {
  yap("lucky");
} amogus {
  yap("other");
}
"""

_BRT_CTRL_3 = """\
rizz k = 3;
rizz acc = 1;
vibin k > 0 {
  acc = acc * 2;
  k--;
}
yap(acc);
"""

_BRT_CTRL_4 = """\
rizz ok = bet && !cap;
rizz empty = nada;
edging ok && empty == nada {
  yap("verified");
}
"""

_LOVA_CTRL_1 = """\
// Lova functions, procloc, and string interpolation
proc GREETING = "Hi"

function show_sum(a, b) {
    procloc s = a + b
    printn "{GREETING}:{s}"
}

show_sum(19, 23)
"""

_LOVA_CTRL_2 = """\
proc MODE = 2

if MODE == 1 {
    printn "one"
} else if MODE == 2 {
    printn "two"
} else {
    printn "other"
}
"""

_LOVA_CTRL_3 = """\
// LIFO defer semantics
defer printn "last"
defer printn "second"
printn "first"
"""

_LOVA_CTRL_4 = """\
proc i = 0
proc sum = 0
while i < 5 {
    i = i + 1
    sum = sum + i
}
printn "sum={sum}"
"""

_MYFUN_CTRL_1 = """\
#* Global vars, out parameter, and string concat *#
integer base := 10;

fun add_into(integer delta, out integer target)
  target := target + delta;
end fun;

main
  var acc := 5;
  add_into(base * 2, @acc);
  ?. "acc=" & acc;
end main;
"""

_MYFUN_CTRL_2 = """\
fun fib(integer n) : integer
  if n <= 1 then
    return n;
  end if;
  return fib(n - 1) + fib(n - 2);
end fun;

main
  integer k := 7;
  ?. fib(k);
end main;
"""

_MYFUN_CTRL_3 = """\
main
  integer i := 1, prod := 1;
  while i <= 5 loop
    prod := prod * i;
    i := i + 1;
  end loop;
  ? 'prod:';
  ?. prod;
end main;
"""

_MYFUN_CTRL_4 = """\
main
  integer q := 17 div 3;
  integer p := 2 ^ 3 ^ 2;
  bool ok := (q = 5) and not (p <> 512);
  ?. "ok=" & ok & ",q=" & q;
end main;
"""

_AMY_CTRL_1 = """\
// Example adapted from AmyScript README
function void printSubstring(char[] str, int start, int end) {
    for (int i = start; i < end; ++i) {
        print(str[i]);
    }
}

char[] msg = "Hello, World!";
printSubstring(msg, 0, 5);
println("");
"""

_AMY_CTRL_2 = """\
function int fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

println(fact(5));
"""

_AMY_CTRL_3 = """\
int[] nums = [4, 8, 15, 16];
int i = 0;
int sum = 0;
while (i < 4) {
    sum += nums[i];
    i++;
}
println(sum);
"""

_AMY_CTRL_4 = """\
int x = 9;
if (x < 5) {
    println("low");
} else if (x == 9) {
    println("nine");
} else {
    println("high");
}
"""


SPECS = {
    'trill84018': (
        'trill',
        'Trill Swift-inspired compiled language (func/let/var/struct/tuple/for/while/if/printf) / CPython WASI',
        'https://github.com/trill-lang/trill',
        [
            (_TRILL_CTRL_1, '89\n'),
            (_TRILL_CTRL_2, 'n=41,y=4\n'),
            (_TRILL_CTRL_3, 'neg zero pos \n'),
            (_TRILL_CTRL_4, '6!=720 %ok\n'),
        ],
        [
            'func main() {\n  let x = 1\n  x = 2\n}\n',
            'func main() {\n  printf("%d\\n", missing_var)\n}\n',
            'func helper() {\n  printf("no main\\n")\n}\n',
        ],
    ),
    'lyte84018': (
        'lyte',
        'Lyte statically-typed Audulus DSP language (main/struct/enum/array/tuple/closure/overload/println) / CPython WASI',
        'https://github.com/audulus/lyte',
        [
            (_LYTE_CTRL_1, '120\n'),
            (_LYTE_CTRL_2, '98\n'),
            (_LYTE_CTRL_3, '110\n'),
            (_LYTE_CTRL_4, '26\n'),
        ],
        [
            'main {\n    let x = 1\n    x = 2\n}\n',
            'main {\n    assert(1 == 2)\n}\n',
            'main {\n    var xs = [1, 2]\n    println(xs[5])\n}\n',
        ],
    ),
    'brtlang84018': (
        'brtlang',
        'brtlang dynamically-typed meme-keyword language (rizz/edging/mid/amogus/vibin/chillin/skibidi/bussin/yap) / CPython WASI',
        'https://github.com/0xMukesh/brtlang',
        [
            (_BRT_CTRL_1, '33\n'),
            (_BRT_CTRL_2, 'lucky\n'),
            (_BRT_CTRL_3, '8\n'),
            (_BRT_CTRL_4, 'verified\n'),
        ],
        [
            'var x = 1;\nyap(x);\n',
            'yap(missing_var);\n',
            'skibidi f(a) { bussin a; }\nyap(f(1, 2));\n',
        ],
    ),
    'lova84018': (
        'Lova-lang',
        'Lova procedural Bash-targeting scripting language (proc/procloc/SVS/function/if-else/defer/printn) / CPython WASI',
        'https://github.com/pacman-pcc/Lova-lang',
        [
            (_LOVA_CTRL_1, 'Hi:42\n'),
            (_LOVA_CTRL_2, 'two\n'),
            (_LOVA_CTRL_3, 'first\nsecond\nlast\n'),
            (_LOVA_CTRL_4, 'sum=15\n'),
        ],
        [
            'printn "{undefined_svs}"\n',
            'unknown_cmd_xyz\n',
            'if 1 == 1 {\n    printn "unclosed"\n',
        ],
    ),
    'myfun84018': (
        'Compilatore-MyFun',
        'MyFun statically-typed procedural language (VarDecl/fun/out/@/if-then-else/while-loop/& concat/? write) / CPython WASI',
        'https://github.com/MCalenda/Compilatore-MyFun',
        [
            (_MYFUN_CTRL_1, 'acc=25\n'),
            (_MYFUN_CTRL_2, '13\n'),
            (_MYFUN_CTRL_3, 'prod:120\n'),
            (_MYFUN_CTRL_4, 'ok=true,q=5\n'),
        ],
        [
            'main\n  integer x := "bad";\nend main;\n',
            'main\n  #* unclosed comment\n  ?. 1;\nend main;\n',
            'main\n  x := 1;\nend main;\n',
        ],
    ),
    'amyscript84018': (
        'AmyScript',
        'AmyScript C/Java-like typed language (function/char[]/arrays/for/while/if-else/print/println) / CPython WASI',
        'https://github.com/16aburnett/AmyScript',
        [
            (_AMY_CTRL_1, 'Hello\n'),
            (_AMY_CTRL_2, '120\n'),
            (_AMY_CTRL_3, '43\n'),
            (_AMY_CTRL_4, 'nine\n'),
        ],
        [
            'int x = "hello";\nprintln(x);\n',
            'println(missing_var);\n',
            'char[] s = "ab";\nprint(s[9]);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84018a.py', k], tests, ref)
