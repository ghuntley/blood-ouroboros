"""Wave 840 Lane 47 language modules: bude, jo-language, LTAlang, i-was-bored, h0rsescript, SimpleSL."""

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


def _escape_h0rse_double(s):
    return _escape_c_double(s).replace(':', '\\:')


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


def emit_bude(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'bude84047')


def emit_jo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jo-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jo84047')


def emit_lta(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LTAlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lta84047')


def emit_iwb(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('i-was-bored wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'iwb84047')


def emit_h0rse(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('h0rsescript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '$define main\n'
        '$include console\n'
        '    console.write_line ["'
        + _escape_h0rse_double(left)
        + D
        + _escape_h0rse_double(right)
        + '"]\n'
        '$end\n'
    )
    return _make_source(raw, prog, 'h0rse84047')


def emit_simplesl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SimpleSL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'std.io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'simplesl84047')


wrap = {
    'bude84047': emit_bude,
    'jo84047': emit_jo,
    'lta84047': emit_lta,
    'iwb84047': emit_iwb,
    'h0rse84047': emit_h0rse,
    'simplesl84047': emit_simplesl,
}

labels = {
    'bude84047': [
        'bude',
        'Stack-based language (pack/comp structs, func/ret, if-elif-else, while/for, array) / Python WASI',
    ],
    'jo84047': [
        'jo-language',
        'Dynamic imperative/OO language (let/fn/struct/switch/for/while/string-array-math methods) / Python WASI',
    ],
    'lta84047': [
        'LTAlang',
        'ES2017-targeting functional/imperative language (lambdas, hashes, loop, if, this, puts) / Python WASI',
    ],
    'iwb84047': [
        'i-was-bored',
        'Swift-like block-scoped scripting language (var/const, shadowing, if-else, while, print) / Python WASI',
    ],
    'h0rse84047': [
        'h0rsescript',
        'Quirky functional/macro language ($define/$include/$return, ->/<->/>/<-/<, :var interp) / Python WASI',
    ],
    'simplesl84047': [
        'SimpleSL',
        'Rust-hosted scripting language (:=, tuples, [v; n] arrays, typed closures, if, **, std.io.print) / Python WASI',
    ],
}

bad = {
    'bude84047': [
        '1 + print',
        'func broken def\n  42\n',
        '10 0 / print',
    ],
    'jo84047': [
        'let x = ;',
        'print(missingVar);',
        'print(10 / 0);',
    ],
    'lta84047': [
        'if (true) { puts("unclosed")',
        'puts(unknownIdent)',
        'puts(10 / 0)',
    ],
    'iwb84047': [
        'const c = 100\nc = 500\nprint(c)',
        'print("0" + 1)',
        'if true { print(1)',
    ],
    'h0rse84047': [
        '$define main\n$include h0, console\n    x -> data ["hi"]\n    <- x\n    console.write_line [x]\n$end',
        '$define main\n    c <-> data [1]\n    c > data [2]\n$end',
        '$define broken\n    print ["oops"]\n',
    ],
    'simplesl84047': [
        'std.io.print(missing_name)',
        'f := (x: int) -> int { return x }\nstd.io.print(f())',
        'std.io.print(1 / 0)',
    ],
}

_BUDE_CTRL_1 = """\
# Pack and Comp field access + unpack/decomp
pack RGBA def
    r -> u8
    g -> u8
    b -> u8
    a -> u8
end
70u8 130u8 180u8 255u8 RGBA
150 <- a
unpack
print
"-" print print "-" print print "-" print print
"""

_BUDE_CTRL_2 = """\
func int int diff-squares -> int def
    dupe * swap
    dupe * swap
    -
end
10 4 diff-squares print
"""

_BUDE_CTRL_3 = """\
var acc -> int end
0 <- acc
for i to 6 do
    acc i + <- acc
end
acc 15 = if then
    "sum=15" print
else
    "bad" print
end
"""

_JO_CTRL_1 = """\
struct Counter {
    fn init(start) {
        self.val = start;
    }
    fn add(n) {
        self.val += n;
        return self.val;
    }
}
let c = Counter(10);
print(c.type(), c.add(5), c.add(7));
"""

_JO_CTRL_2 = """\
fn fib(n) {
    if (n <= 1) { return n; }
    return fib(n - 1) + fib(n - 2);
}
let arr = [];
for (let i = 0; i < 6; i += 1) {
    arr.push(fib(i));
}
print(arr.join("-"));
"""

_JO_CTRL_3 = """\
let s = "hello world hello";
print(s.replace("hello", "hi", -1).upper());
let x = 2;
switch (x) {
    case 1:
        print("one");
        break;
    case 2, 3:
        print("two-or-three");
        break;
    default:
        print("other");
}
"""

_LTA_CTRL_1 = """\
(: Curried map multiplier
times = |n| => { return(|arr| => {
    return(arr.map(|el| => {
        return(el * n)
    }))
}) }
a = [1, 2, 3, 4]
puts(times(3)(a))
"""

_LTA_CTRL_2 = """\
(: Anonymous recursion with this
fact = |n| => {
    if (n <= 1) { return(1) }
    return(n * this(n - 1))
}
puts(fact(6))
"""

_LTA_CTRL_3 = """\
cfg = | mode: "hash", scale: 4 |
sum = 0
i = 1
loop (i <= cfg.scale) {
    sum = sum + i
    i = i + 1
}
puts(cfg.mode + ":" + sum)
"""

_IWB_CTRL_1 = """\
var a = 12
{
    var a = a * 3
    {
        var a = "inner"
        print(a)
    }
    print(a)
}
print(a)
"""

_IWB_CTRL_2 = """\
print(true == false)
print(nil == nil)
print("0" == 0)
if false {
    print("no")
} else if 15 < 6 {
    print("no2")
} else {
    print("branch-ok")
}
"""

_IWB_CTRL_3 = """\
var i = 4
var total = 0
while i > 0 {
    total = total + i
    i = i - 1
}
print(total)
"""

_H0RSE_CTRL_1 = """\
$define main
$include h0, console
$parameters args
    greeting -> greet ["Bude"]
    console.write_line [greeting]
$end

$define greet
$include h0
$parameters name
    result -> data ["Hello :name!"]
    $return result
$end
"""

_H0RSE_CTRL_2 = """\
$define main
$include h0, math, conditionals, console
    fact -> factorial [5]
    console.write_line [fact]
$end

$define factorial
$parameters n
$include h0, math, conditionals
    result -> data [n]
    is_zero -> conditionals.equals [n, 0]
    is_one -> conditionals.equals [n, 1]
    is_base -> conditionals.or [is_zero, is_one]

    $define step
        n > math.subtract [n, 1]
        more -> conditionals.more_than [n, 0]
        $define mul_step
            result > math.multiply [result, n]
            step []
        $end
        conditionals.run_if [more, mul_step, {}]
    $end

    $define ret_one
        result > data [1]
    $end

    conditionals.run_if_else [is_base, ret_one, {}, step, {}]
    $return result
$end
"""

_H0RSE_CTRL_3 = """\
$define main
$include h0, array, conditionals, math, console
    items -> data [{"alpha", "beta", "gamma"}]
    len -> array.length [items]
    second -> array.get [items, 1]
    sum -> math.add [len, 7]
    console.write_line [":second-:sum"]
$end
"""

_SIMPLESL_CTRL_1 = """\
name := "Tom"
print := std.io.print
x := () {
    print("Hello " + name)
}
x()
name := "Jerry"
x()
"""

_SIMPLESL_CTRL_2 = """\
delta := (a: float, b: float, c: float) -> float {
    return b ** 2.0 + 4.0 * a * c
}
std.io.print(delta(1.0, 3.0, 2.0))
arr := [7; 3]
std.io.print(arr)
"""

_SIMPLESL_CTRL_3 = """\
tup := (4, "rgg", 56)
std.io.print(tup)
rec := (n: int) {
    if n > 0 {
        rec(n - 1)
        std.io.print(n)
    }
}
rec(3)
"""


def register(reg):
    tool = '/tools/exp84047a.py'
    reg(
        'bude84047',
        'python',
        ['-B', tool, 'bude84047'],
        [
            (_BUDE_CTRL_1, '150-180-130-70'),
            (_BUDE_CTRL_2, '84'),
            (_BUDE_CTRL_3, 'sum=15'),
        ],
        'https://github.com/Ninesquared81/bude',
    )
    reg(
        'jo84047',
        'python',
        ['-B', tool, 'jo84047'],
        [
            (_JO_CTRL_1, 'Counter 15 22\n'),
            (_JO_CTRL_2, '0-1-1-2-3-5\n'),
            (_JO_CTRL_3, 'HI WORLD HI\ntwo-or-three\n'),
        ],
        'https://github.com/overlorddamygod/jo-language',
    )
    reg(
        'lta84047',
        'python',
        ['-B', tool, 'lta84047'],
        [
            (_LTA_CTRL_1, '[3, 6, 9, 12]\n'),
            (_LTA_CTRL_2, '720\n'),
            (_LTA_CTRL_3, 'hash:10\n'),
        ],
        'https://github.com/jjant/LTAlang',
    )
    reg(
        'iwb84047',
        'python',
        ['-B', tool, 'iwb84047'],
        [
            (_IWB_CTRL_1, 'inner\n36\n12\n'),
            (_IWB_CTRL_2, 'false\ntrue\nfalse\nbranch-ok\n'),
            (_IWB_CTRL_3, '10\n'),
        ],
        'https://github.com/alexfedosov/i-was-bored',
    )
    reg(
        'h0rse84047',
        'python',
        ['-B', tool, 'h0rse84047'],
        [
            (_H0RSE_CTRL_1, 'Hello Bude!\n'),
            (_H0RSE_CTRL_2, '120\n'),
            (_H0RSE_CTRL_3, 'beta-10\n'),
        ],
        'https://github.com/FlamingH0rse/h0rsescript',
    )
    reg(
        'simplesl84047',
        'python',
        ['-B', tool, 'simplesl84047'],
        [
            (_SIMPLESL_CTRL_1, 'Hello Tom\nHello Tom\n'),
            (_SIMPLESL_CTRL_2, '17.0\n[7, 7, 7]\n'),
            (_SIMPLESL_CTRL_3, '(4, "rgg", 56)\n1\n2\n3\n'),
        ],
        'https://github.com/mpolosak/SimpleSL',
    )
