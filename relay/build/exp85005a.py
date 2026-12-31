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


def _escape_shortcake_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '#':
            out.append('\\#')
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


def _escape_etude_double(s):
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
        elif c == '\0':
            out.append('\\0')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control byte {o:#x} in etude string')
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


def emit_shortcake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Shortcake wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'print("'
        + _escape_shortcake_double(left)
        + '" + [=['
        + D
        + ']=] + "'
        + _escape_shortcake_double(right)
        + '")\n'
    )
    return _make_source(raw, prog, 'shortcake85005')


def emit_obstruct(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    $"' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '}\n'
    )
    return _make_source(raw, prog, 'obstruct85005')


def emit_etude(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'def main() = print("'
        + _escape_etude_double(left)
        + D
        + _escape_etude_double(right)
        + '");\n'
    )
    return _make_source(raw, prog, 'etude85005')


def _ioscript_emit_literal(s):
    lines = []
    buf = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            if buf:
                lines.append('print ' + ''.join(buf))
                buf.clear()
            lines.append('print **')
            i += 1
        elif c == ' ':
            if buf:
                lines.append('print ' + ''.join(buf))
                buf.clear()
            lines.append('print ??')
            i += 1
        elif c in '*?' and buf and buf[-1] == c:
            lines.append('print ' + ''.join(buf))
            buf.clear()
            buf.append(c)
            i += 1
        else:
            buf.append(c)
            i += 1
    if buf:
        lines.append('print ' + ''.join(buf))
    return lines


def emit_ioscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if '\r' in raw:
        raise ValueError('IoScript wrapper does not support CR bytes')
    left, right = raw.split(D)
    lines = []
    lines.extend(_ioscript_emit_literal(left))
    lines.append('print ' + D)
    lines.extend(_ioscript_emit_literal(right))
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'ioscript85005')


wrap = {
    'shortcake85005': emit_shortcake,
    'obstruct85005': emit_obstruct,
    'etude85005': emit_etude,
    'ioscript85005': emit_ioscript,
}


# --- Positive controls & negative checks ---

_SHORTCAKE_CTRL_1 = """\
# Variables, interpolation, range loops, and conditionals
x = 5
y: i32 = 10
sum = x + y
print("Sum: #{sum}")
acc = 0
for i in 1..10 by 2 do
    acc += i
end
if acc > 20 do
    print("acc=#{acc}")
else do
    print("small")
end
"""

_SHORTCAKE_CTRL_2 = """\
# Structs, methods, and operator overloading
struct Vec do
    x: i64
    y: i64
end
fn Vec.mag2 do
    self.x ** 2 + self.y ** 2
end
op Vec + Vec = Vec(left.x + right.x, left.y + right.y)
v1 = Vec(3, 4)
v2 = Vec(1, 2)
v3 = v1 + v2
print(format("mag2={},sum=({},{})", v1.mag2, v3.x, v3.y))
"""

_SHORTCAKE_CTRL_3 = """\
# ADTs and pattern matching
type Option = Some(value: i32) | None
fn unwrap_or(opt: Option, fallback: i32) do
    opt ~ do
        Some(v) do v end
        None do fallback end
    end
end
a = unwrap_or(Some(42), 0)
b = unwrap_or(None, 7)
print("a=#{a},b=#{b}")
"""

_SHORTCAKE_CTRL_4 = """\
# Effects, handlers, and guard clauses
effect Counter do
    fn get() : i32
    fn add(n: i32)
end
handler Counter(initial: i32) do
    handle get() do
        current
    end
    handle add(n) do
        current = current + n
    end
end
fn safe_div(a: i32, b: i32) do
    guard b != 0 else return -1
    a / b
end
handle Counter(10) do
    Counter.add(32)
    print("cnt=#{Counter.get()},div=#{safe_div(9, 0)}")
end
"""

_OBSTRUCT_CTRL_1 = """\
// Variables, conditionals, functions, and print statements
fn main() {
    #x = 10;
    #@y = 5.0;
    ? x > 5 {
        y = y + 1.0;
    } ~? x == 5 {
        y = y - 1.0;
    } ~ {
        y = 0.0;
    };
    #res = add(x, 7);
    $res;
    $":";
    $$y;
    ret;
};

fn add(a: i32, b: i32) i32 {
    ret a + b;
};
"""

_OBSTRUCT_CTRL_2 = """\
// Recursion and logical short-circuiting
fn fib(n: i32) i32 {
    ? n <= 1 {
        ret n;
    };
    ret fib(n - 1) + fib(n - 2);
}

fn main() {
    #ok = (`t && !`f) || (`f && (1 / 0 == 0));
    ? ok {
        $$fib(7);
    } ~ {
        $$0;
    };
}
"""

_OBSTRUCT_CTRL_3 = """\
// Structs (cls), chars, empty string (`s), and exponentiation
cls Box {
    w: i32,
    h: i32,
}

fn main() {
    #b = Box(3, 4);
    b.h = 5;
    #ch: char = 'Z';
    #empty = `s;
    #p = 2 ** 5;
    $empty;
    $ch;
    $":";
    $(b.w * b.h);
    $":";
    $$p;
}
"""

_OBSTRUCT_CTRL_4 = """\
// Mutable params (@), compile-time del, and string concatenation
fn bump(@n: i32, d: i32) i32 {
    n = n + d;
    ret n;
}

fn main() {
    #prefix = "val=";
    #tmp = 99;
    del tmp;
    #out = bump(15, 27);
    $prefix;
    $$out;
}
"""

_ETUDE_CTRL_1 = """\
// README closure composition example
def make_adder(n) = fun(x) => x + n;
def compose(f, g) = fun(x) => f(g(x));
def main() = {
    let add10 = make_adder(10);
    let double = fun(x) => x * 2;
    compose(double, add10)(1)
};
"""

_ETUDE_CTRL_2 = """\
// Recursion, if/else-if/else, int_to_str, concat, and println
def fact(n) = if n <= 1 { 1 } else { n * fact(n - 1) };
def classify(n) = if n < 0 { "neg" } else if n == 0 { "zero" } else { "pos" };
def main() = {
    println(concat(classify(5), concat(":", int_to_str(fact(6)))))
};
"""

_ETUDE_CTRL_3 = """\
// Lexical shadowing, short-circuiting, Rust remainder, and unit ()
def main() = {
    let x = 10;
    let x = x + 7;
    let rem = (-7) % 3;
    let ok = false && (1 / 0 == 0);
    if !ok && () == () {
        print(concat(int_to_str(x), concat(",", int_to_str(rem))))
    }
};
"""

_ETUDE_CTRL_4 = """\
// Mutual recursion and equality on strings/booleans
def even(n) = if n == 0 { true } else { odd(n - 1) };
def odd(n) = if n == 0 { false } else { even(n - 1) };
def main() = {
    let tag = if even(8) && "ab" == concat("a", "b") { "ok" } else { "bad" };
    println(tag)
};
"""

_IOSCRIPT_CTRL_1 = """\
set a = 0
set b = 1
set end = 21
set c = 0
+ c a
set a = b
set b = c
print c
print ,
if c end die
goto 4
"""

_IOSCRIPT_CTRL_2 = """\
func greet print Hello,??;print arguments;print **
call greet world
set msg = Hi
+ msg _IoScript
print msg
print **
"""

_IOSCRIPT_CTRL_3 = """\
set x = 10
* x 4
+ x 5
- x 3
/ x 6
func yes print match=
func no print miss=
set seven = 7
if x seven yes no
print x
print **
"""

_IOSCRIPT_CTRL_4 = """\
func loopfn set i = 0;+ i 1;print i;if i lim die;goto 1
set lim = 4
call loopfn
print !**
"""


SPECS = {
    'shortcake85005': (
        'shortcake',
        'Shortcake statically-typed language (fn/do-end, struct/op, ADT ~ match, effect/handler, #{}, [=[...]=]) / CPython WASI',
        'https://github.com/igorgue/shortcake',
        [
            (_SHORTCAKE_CTRL_1, 'Sum: 15\nacc=25\n'),
            (_SHORTCAKE_CTRL_2, 'mag2=25,sum=(4,6)\n'),
            (_SHORTCAKE_CTRL_3, 'a=42,b=7\n'),
            (_SHORTCAKE_CTRL_4, 'cnt=42,div=-1\n'),
        ],
        [
            'x: i32 = "wrong"\n',
            'print(undefined_name)\n',
            'if true do\nprint("unterminated")\n',
        ],
    ),
    'obstruct85005': (
        'Obstruct',
        'Obstruct terse statically-typed language (#/#@ vars, ?/~?/~, fn/ret, cls, del, $/$$) / CPython WASI',
        'https://github.com/LaEsperantisto/Obstruct',
        [
            (_OBSTRUCT_CTRL_1, '17:6.0\n'),
            (_OBSTRUCT_CTRL_2, '13\n'),
            (_OBSTRUCT_CTRL_3, 'Z:15:32\n'),
            (_OBSTRUCT_CTRL_4, 'val=42\n'),
        ],
        [
            'fn main() { #x = 1; x = 2; }\n',
            'fn main() { #x = 1; del x; $x; }\n',
            'fn main() { #x = 1 + "a"; }\n',
        ],
    ),
    'etude85005': (
        'etude',
        'Etude expression-oriented functional language (def/fun closures, let blocks, non-chaining cmps, static scope checks) / CPython WASI',
        'https://github.com/ranguo118/etude',
        [
            (_ETUDE_CTRL_1, 'Result: 22\n'),
            (_ETUDE_CTRL_2, 'pos:720\n'),
            (_ETUDE_CTRL_3, '17,-1'),
            (_ETUDE_CTRL_4, 'ok\n'),
        ],
        [
            'def main() = 1 < 2 < 3;\n',
            'def dead(x) = missing_var; def main() = 0;\n',
            'def main() = { let x = 1; };\n',
        ],
    ),
    'ioscript85005': (
        'IoScript',
        'IoScript line-oriented imperative esolang (set, print ??/**, func/call, +-*/ , goto, if, die) / CPython WASI',
        'https://github.com/io4/IoScript',
        [
            (_IOSCRIPT_CTRL_1, '0,1,1,2,3,5,8,13,21,'),
            (_IOSCRIPT_CTRL_2, 'Hello, world\nHi_IoScript\n'),
            (_IOSCRIPT_CTRL_3, 'match=7\n'),
            (_IOSCRIPT_CTRL_4, '1234!\n'),
        ],
        [
            'unknowncmd 123\n',
            'goto 99\n',
            'set x = 1\n/ x 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85005a.py', k], tests, ref)
