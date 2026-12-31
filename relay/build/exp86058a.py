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


def emit_sai(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SAI wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'sai86058')


def emit_lazy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lazy-interpreted-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main(): f32 {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    ret 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lazy86058')


wrap = {
    'sai86058': emit_sai,
    'lazy86058': emit_lazy,
}


# --- Positive controls ---

_SAI_CTRL_1 = """\
# Arithmetic (P/L/M/D), comparisons (~ / ! ~), logical ops, and if/elif/else/end
var a = 10
var b = 4
var val = (a L b) P (16 D 2) M 6
if val ~ 42 and !(b ! ~ 4) then
    print("val=" P str(val))
elif val > 0 then
    print("pos")
else
    print("other")
end
"""

_SAI_CTRL_2 = """\
# Recursive Fibonacci function
fun fib(n):
    if n <= 1 then
        n
    else
        fib(n M 1) P fib(n M 2)
    end
end
print("fib(7)=" P str(fib(7)))
"""

_SAI_CTRL_3 = """\
# For loop with step and while loop
var sum = 0
for i from 1 to 9 step 2 then
    sum = sum P i
end
var k = 3
var prod = 1
while k > 0 then
    prod = prod L k
    k = k M 1
end
print("sum=" P str(sum) P " prod=" P str(prod))
"""

_SAI_CTRL_4 = """\
# Arrays, strings, and ? indexing
var arr = [10, 20, 30]
append(arr, 40)
var word = "saiLang"
print(word ? 0 P word ? 3 P ":" P str(arr ? 2) P ":" P str(len(arr)))
"""

_LAZY_CTRL_1 = """\
fn cube(x: f32): f32 { ret x * x * x; }
fn mul2(x: f32): f32 { ret x * 2.0; }
fn test(x: f32, y: f32): f32 {
    ret if((x > 0 && x < 2) || y < 0, 10, 42);
}

fn main(): f32 {
    print("" : mul2(cube(2)));
    print("" : test(1, 2));
    print("" : test(-1.25, 1));
    ret 0;
}
"""

_LAZY_CTRL_2 = """\
fn fact(n: f32): f32 {
    ret if(n == 0, 1, n * fact(n - 1));
}

fn main(): f32 {
    print("6! = " : fact(6));
    let x: f32 = 12;
    let y: f32 = x * 2 + 2 * (3 - 1);
    let res: f32 = if(x >= 6, x, y);
    print("" : res);
    ret 0;
}
"""

_LAZY_CTRL_3 = """\
fn hang(): f32 {
    ret hang();
}

fn main(): f32 {
    let test: f32 = hang();
    let result: f32 = if(2 == 2, 42, test);
    print("Result: " : result);
    ret 0;
}
"""

_LAZY_CTRL_4 = """\
fn makeMul(m: f32): function {
    ret \\(x: f32): f32 = { ret m * x; };
}

fn main(): f32 {
    let v: f32 = 3;
    v += 5;
    v <<= 1;
    let bits: f32 = (v & 20) % 7;
    print("curried=" : makeMul(2)(4) : " bits=" : bits);
    ret 0;
}
"""


SPECS = {
    'sai86058': (
        'SAI-Programming_Language',
        'SAI word-operator imperative/functional language (var, P/L/M/D, ~/!~, if/then/elif/else/end, for/while, fun..:..end, ? indexing, print) / CPython WASI',
        'https://github.com/saisravan549/SAI-Programming_Language',
        [
            (_SAI_CTRL_1, 'val=42\n'),
            (_SAI_CTRL_2, 'fib(7)=13\n'),
            (_SAI_CTRL_3, 'sum=25 prod=6\n'),
            (_SAI_CTRL_4, 'sL:30:4\n'),
        ],
        [
            'print(undeclared_var)\n',
            'if 1 < 2 then print("unclosed")\n',
            'print(10 D 0)\n',
        ],
    ),
    'lazy86058': (
        'lazy-interpreted-language',
        'Lazy Rust-inspired functional language (fn, f32/function/void, call-by-need let/args, if(c,t,e), \\ lambdas, : concat, print, // comments) / CPython WASI',
        'https://github.com/kamilsan/lazy-interpreted-language',
        [
            (_LAZY_CTRL_1, '16\n10\n42\n'),
            (_LAZY_CTRL_2, '6! = 720\n12\n'),
            (_LAZY_CTRL_3, 'Result: 42\n'),
            (_LAZY_CTRL_4, 'curried=8 bits=2\n'),
        ],
        [
            'fn helper(): f32 { ret 1; }\n',
            'fn main(): f32 { print("" : missing_ident); ret 0; }\n',
            'fn main(): f32 { let x: f32 = 1 / 0; print("" : x); ret 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86058a.py', k], tests, ref)
