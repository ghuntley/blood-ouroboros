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


def emit_endo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('endo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'uses console\nprintln "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'endo89059')


def emit_zust(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern fn printf(fmt: string, ...) -> int32_t;\n'
        'fn main() {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zust89059')


wrap = {
    'endo89059': emit_endo,
    'zust89059': emit_zust,
}


_ENDO_CTRL_1 = """\
uses console

/// What each person pays, and never more than there is to pay.
let share (total: i64) (people: i64): i64
    requires total >= 0 && people > 0
    ensures result >= 0 && result <= total
  = total / people

let name = "endo"
println $"Hello, {name}!"
println (share 90 4)
"""

_ENDO_CTRL_2 = """\
uses console

println ([10; 25; 3; 42; 7] |> filter (_ > 10) |> map (fun (x: bigint) -> x * 2))

let add (x: bigint) (y: bigint) = x + y
let add10 = add 10
println ([1; 2; 3] |> map add10)

let double: bigint -> bigint = _ * 2
let inc: bigint -> bigint = _ + 1
let doubleThenInc = double >> inc
println (doubleThenInc 5)
"""

_ENDO_CTRL_3 = """\
uses console, env

let safeDiv (x: bigint) (y: bigint) =
    if y == 0 then Error "division by zero"
    else Ok (x / y)

match safeDiv 10 0 with
| Ok n    -> println $"Result: {n}"
| Error e -> println $"Failed: {e}"

match safeDiv 20 4 with
| Ok n    -> println $"Result: {n}"
| Error e -> println $"Failed: {e}"

let cfg =
    match (env "OS") with
    | Some "Windows_NT" -> "win"
    | _                 ->
        let fallback = (env "HOME") ?| "/tmp"
        $"{fallback}/.config/endo"
println cfg
"""

_ENDO_CTRL_4 = """\
uses console

let evens = [for x in [1..12] when x % 2 == 0 -> x]
println evens

let rec sum (acc: bigint) (lst: list<bigint>): bigint =
    match lst with
    | [] -> acc
    | head :: tail -> sum (acc + head) tail

println (sum 0 [1; 2; 3; 4; 5])
"""


_ZUST_CTRL_1 = """\
extern fn printf(fmt: string, ...) -> int32_t;

fn factorial(x: uint64_t) -> uint64_t{
    fn multiply(x: uint64_t, y: uint64_t) -> uint64_t{
        return x * y;
    }
    if(x <= 1){
        return 1;
    }else{
        return multiply(x, factorial(x - 1));
    }
}

fn main() {
    printf("Factorial of 10: %d\\n", factorial(10));
}
"""

_ZUST_CTRL_2 = """\
extern fn printf(fmt: string, ...) -> int32_t;

fn classify(n: int32_t) -> string {
    if (n < 0) {
        return "neg";
    } elif (n == 0) {
        return "zero";
    } elif ((n % 2) == 0) {
        return "even";
    } else {
        return "odd";
    }
}

fn main() {
    printf("%s,%s,%s,%s\\n", classify(-4), classify(0), classify(7), classify(12));
}
"""

_ZUST_CTRL_3 = """\
extern fn printf(fmt: string, ...) -> int32_t;

fn fib(n: uint64_t) -> uint64_t {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn gcd(a: uint64_t, b: uint64_t) -> uint64_t {
    if (b == 0) {
        return a;
    }
    return gcd(b, a % b);
}

fn main() {
    printf("fib=%d gcd=%d\\n", fib(9), gcd(48, 18));
}
"""

_ZUST_CTRL_4 = """\
extern fn printf(fmt: string, ...) -> int32_t;

fn sum_range(lo: int32_t, hi: int32_t) -> int32_t {
    fn valid(a: int32_t, b: int32_t) -> bool {
        return !(a > b) && (b >= 0 || a < 0);
    }
    if (!valid(lo, hi)) {
        return 0;
    }
    if (lo == hi) {
        return lo;
    }
    return lo + sum_range(lo + 1, hi);
}

fn main() {
    printf("sum=%d ok=100%%\\n", sum_range(1, 10));
}
"""


SPECS = {
    'endo89059': (
        'endo',
        'Endo functional shell language (uses console/env, let/let rec, requires/ensures contracts, currying, fun/placeholder _ lambdas, |> pipelines, >>, match/with, list comprehensions, $"..." interpolation, println) / CPython WASI',
        'https://github.com/contour-terminal/endo',
        [
            (_ENDO_CTRL_1, 'Hello, endo!\n22\n'),
            (_ENDO_CTRL_2, '[50; 84]\n[11; 12; 13]\n11\n'),
            (_ENDO_CTRL_3, 'Failed: division by zero\nResult: 5\n/tmp/.config/endo\n'),
            (_ENDO_CTRL_4, '[2; 4; 6; 8; 10; 12]\n15\n'),
        ],
        [
            'uses console\nlet share (total: i64) (people: i64): i64 requires total >= 0 && people > 0 = total / people\nprintln (share 90 0)\n',
            'uses console\nprintln missing_identifier\n',
            'uses console\nlet f (x: bigint) = x + 1\nprintln (f "not_an_int")\n',
        ],
    ),
    'zust89059': (
        'zust',
        'zust statically typed language (extern fn printf, fn/nested fn declarations, uint64_t/int32_t/string/bool types, TypeChecker, if/elif/else, return, arithmetic/comparison/logic/unary ops) / CPython WASI',
        'https://github.com/LowLevelLore/zust',
        [
            (_ZUST_CTRL_1, 'Factorial of 10: 3628800\n'),
            (_ZUST_CTRL_2, 'neg,zero,odd,even\n'),
            (_ZUST_CTRL_3, 'fib=34 gcd=6\n'),
            (_ZUST_CTRL_4, 'sum=55 ok=100%\n'),
        ],
        [
            'extern fn printf(fmt: string, ...) -> int32_t;\nfn sq(x: uint64_t) -> uint64_t { return x * x; }\nfn main() { printf("%d\\n", sq("bad")); }\n',
            'extern fn printf(fmt: string, ...) -> int32_t;\nfn main() { printf("%d\\n", unknown_fn(5)); }\n',
            'extern fn printf(fmt: string, ...) -> int32_t;\nfn div0(a: int32_t, b: int32_t) -> int32_t { return a / b; }\nfn main() { printf("%d\\n", div0(10, 0)); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89059a.py', k], tests, ref)
