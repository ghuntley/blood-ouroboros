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
        tag = '~T%d~' % i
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
    res = "print(('" + _escape_py_str(a) + tag + _escape_py_str(b) + "').replace('" + tag + "', '" + D + "'), end='')\n"
    assert res.count(D) == 1
    return res


def emit_rocklang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n',
        'rocklang81036',
    )


def emit_autolang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n',
        'autolang81036',
    )


def emit_sono(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sono wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    return _make_source(
        raw,
        'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n',
        'sono81036',
    )


def emit_gscript3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n',
        'gscript381036',
    )


def emit_vyb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'main() -> {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n',
        'vyb81036',
    )


def emit_ach(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    return _make_source(
        raw,
        'def main in\n  "' + _escape_c_double(left) + D + _escape_c_double(right) + '" puts\nend\n',
        'ach81036',
    )


wrap = {
    'rocklang81036': emit_rocklang,
    'autolang81036': emit_autolang,
    'sono81036': emit_sono,
    'gscript381036': emit_gscript3,
    'vyb81036': emit_vyb,
    'ach81036': emit_ach,
}


# ---------------------------------------------------------------------------
# Controls & Negative Tests
# ---------------------------------------------------------------------------

_ROCK_SIEVE = """\
mem_set = (vec: vec, val: number, n: number): vec => {
    i = 0
    while i < n {
        vec_set(vec, i, val)
        i = i + 1
    }
    vec
}

sieve = (n: number): void => {
    v = vec_new()
    prime = mem_set(v, 1, n + 1)
    p = 2
    while p * p <= n {
        if vec_get(prime, p) == 1 {
            i = p * p
            while i <= n {
                vec_set(prime, i, 0)
                i = i + p
            }
        }
        p = p + 1
    }
    p = 2
    while p <= n {
        if vec_get(prime, p) == 1 {
            print(string(p))
            print("\\n")
        }
        p = p + 1
    }
}

sieve(20)
"""

_ROCK_FIB = """\
fib = (n: number): number => {
    if n <= 1 {
        return n
    }
    fib(n - 1) + fib(n - 2)
}
print(string(fib(10)))
"""

_ROCK_LOGIC = """\
absval = (x: number): number => {
    if x < 0 {
        0 - x
    } else {
        x
    }
}
a = absval(-17)
b = 25
if a < b && b != 0 {
    print("ok:" + string(a + b))
} else {
    print("fail")
}
"""

_AUTO_WHEN = """\
var name: String? = null
val greeting = "Hello, " + (name ?? "Guest")
val code = 200
val status = when (code) {
    200 -> "Success"
    404 -> "Not Found"
    else -> "Unknown"
}
println(greeting + ":" + status)
"""

_AUTO_PIPE = """\
val numbers = arrayOf(1, 2, 3, 4, 5, 6)
val evens = numbers.filter { n -> n % 2 == 0 }.map { n -> n * n }
var total = 0
for (x in evens) {
    total += x
}
println(evens)
println("sum=" + total)
"""

_AUTO_TRY = """\
fun divide(a: Int, b: Int): Int {
    require(b != 0, "zero divisor")
    return a / b
}
try {
    println(divide(10, 2))
    println(divide(10, 0))
} catch (e) {
    println("Caught: " + e)
} finally {
    println("done")
}
"""

_SONO_STRUCT = """\
struct Point class {
    var x;
    var y;
    init(x, y) => {
        this.x = x;
        this.y = y;
    }
    getStr() => {
        return "(" + str this.x + ", " + str this.y + ")";
    }
}
var p = new Point(3, 4);
print(p);
"""

_SONO_LOOP_SWITCH = """\
var nums = {1, 2, 3, 4};
i in nums do {
    i += 1;
}
var acc = 0;
n in nums do {
    acc += n ** 2;
}
acc switch {
    54 goto {
        print("fifty-four");
    }
} else {
    print("other");
}
"""

_SONO_PHONO = """\
var w = `pata`;
var r = S |> 'p' -> 'b' // null .. [+|syl, -|cons];
print(w >> r);
var a = 0;
f() => {
    refer a;
}
f() = 42;
print(a);
"""

_GS3_PROTO = """\
const Obj = {
    prop: "bar",
    test: func(self) {
        print self.prop ~ ":";
    }
};
const f = new Obj;
Obj.prop = 10;
f.test();
f.prop = 5;
f.test();
print (f.prop: Number);
"""

_GS3_MACRO_VAR = """\
macro sum(a, b) = a + b;
func accum {
    let args = $$;
    return $0 + args[1] + args.length;
}
let x = 0;
macro cond = (x < 3);
while (cond) {
    x += 1;
}
print sum{x, 4} ~ "," ~ accum(10, 20);
"""

_GS3_CORO = """\
const th = spawn func {
    let i = 0;
    i += 1;
    yield i;
    i += 2;
    yield i;
    i += 3;
    return i;
};
let running = true;
while (running) {
    let v = await th;
    running = th.running;
    print v ~ " ";
}
"""

_VYB_SELECT = """\
main()<Int> -> {
    numbers<Vec<Int>> = Vec()
    numbers.push(10)
    numbers.push(20)
    result<Int> = select(numbers.len()) -> {
        0 -> 0,
        2 -> {
            sum<Int> = numbers.get(0) + numbers.get(1)
            pass sum
        },
        ? -> -1
    }
    return result
}
"""

_VYB_DEFER_SET = """\
parity(x<Int>)<String> -> {
    return select(x) -> {
        {1, 3, 5, 7, 9} -> "odd",
        {2, 4, 6, 8}    -> "even",
        ?               -> "other"
    }
}

main()<Int> -> {
    defer println("first")
    defer println(parity(7))
    println("start")
    return 0
}
"""

_VYB_STR_MATH = """\
main() -> {
    csv<String> = "alpha,beta,gamma"
    parts<Vec<String>> = csv.split(",")
    println(parts.get(0).to_upper())
    tmpl<String> = "User {} has {} badge(s)."
    println(tmpl.format("Vyb", parts.len()))
    x<Int> = abs(-42)
    println(typename(x) + ":" + x)
}
"""

_ACH_ARITH = """\
def main in
  12 13 + dump
  14 12 - dump
  7 3 * dump
  9 2 / dump dump
  10 20 30 rot dump pop pop
end
"""

_ACH_LOGIC = """\
def main in
  1 2 = dump
  3 2 > dump
  12 12 >= dump
  4 0 and dump
  3 4 and dump
  0 not dump
  12 1 << dump
  12 1 >> dump
end
"""

_ACH_PROC = """\
def sq int -> int in
  dup *
end

def main in
  7 sq putu
  ":" puts
  "hello" puts
  "\\n" puts
  "abc" pop putu
end
"""


SPECS = {
    'rocklang81036': (
        'rocklang',
        'Imperative/functional scripting language with => functions, while/if, vec primitives / CPython WASI',
        'https://github.com/jarkonik/rocklang',
        [
            (_ROCK_SIEVE, '2\n3\n5\n7\n11\n13\n17\n19\n'),
            (_ROCK_FIB, '55'),
            (_ROCK_LOGIC, 'ok:42'),
            (emit_rocklang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print("unterminated',
            'print(string(undefined_var))',
            'if { print("bad") }',
            'missing_fn(1, 2)',
        ],
    ),
    'autolang81036': (
        'Autolang',
        'Statically-typed capability-sandboxed Kotlin-like language with fail-early checks and when / CPython WASI',
        'https://github.com/hoansdz/Autolang',
        [
            (_AUTO_WHEN, 'Hello, Guest:Success\n'),
            (_AUTO_PIPE, '[4, 16, 36]\nsum=56\n'),
            (_AUTO_TRY, '5\nCaught: zero divisor\ndone\n'),
            (emit_autolang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'println("must_not_run")\nunknownCall(123)',
            'val x = 1\nx = 2',
            'val x: Int = "wrong_type"',
            'require(false, "boom")',
        ],
    ),
    'sono81036': (
        'Sono',
        'Phonology-inspired OOP and procedural scripting language with rules, structs, switch, refer / CPython WASI',
        'https://github.com/Nallantli/Sono',
        [
            (_SONO_STRUCT, '(3, 4)\n'),
            (_SONO_LOOP_SWITCH, 'fifty-four\n'),
            (_SONO_PHONO, 'bata\n42\n'),
            (emit_sono('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'var x = 1 + "a";',
            'undeclared = 10;',
            'var a = 1 var b = 2;',
            'var z = 5 / 0;',
        ],
    ),
    'gscript381036': (
        'gscript3',
        'Concurrent dynamically-typed scripting language with prototypes, variadics, coroutines, macros / CPython WASI',
        'https://github.com/gecko0307/gscript3',
        [
            (_GS3_PROTO, '10:5:true'),
            (_GS3_MACRO_VAR, '7,32'),
            (_GS3_CORO, '1 3 6 '),
            (emit_gscript3('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'const x = 1; x = 2;',
            'let x = 1 let y = 2;',
            'let x = 5; x();',
            'print "unterminated;',
        ],
    ),
    'vyb81036': (
        'Vyb',
        'Systems language with name-first functions, select patterns, Vec, defer, String methods / CPython WASI',
        'https://github.com/rickenator/Vyb',
        [
            (_VYB_SELECT, '30\n'),
            (_VYB_DEFER_SET, 'start\nodd\nfirst\n'),
            (_VYB_STR_MATH, 'ALPHA\nUser Vyb has 3 badge(s).\nInt:42\n'),
            (emit_vyb('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'main() -> {\n    x<Int const> = 5\n    x = 6\n}',
            'helper()<Int> -> { return 1 }',
            'main() -> {\n    x<Int> = "bad"\n}',
            'main() -> {\n    y = select(1) -> { {} -> 1, ? -> 0 }\n}',
        ],
    ),
    'ach81036': (
        'ach',
        'Stack-based RPN language with def/let, [len, str] strings, stack intrinsics, puts/putu/dump / CPython WASI',
        'https://github.com/Mespyr/ach',
        [
            (_ACH_ARITH, '25\n2\n21\n1\n4\n10\n'),
            (_ACH_LOGIC, '0\n1\n1\n0\n1\n1\n24\n6\n'),
            (_ACH_PROC, '49:hello\n3'),
            (emit_ach('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'def foo in 1 dump end',
            'def main in 1 + end',
            'def main in 10 0 / end',
            'def main in 1 dump',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81036a.py', k], tests, ref)
