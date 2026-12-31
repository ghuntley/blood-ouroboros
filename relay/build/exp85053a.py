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


def emit_iotift(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Iotift wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'iotift85053')


def emit_pisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '" 0)\n'
    return _make_source(raw, prog, 'pisp85053')


def emit_cya(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('cya-parser wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cya85053')


def emit_bolteso(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_parts = left.split('"')
    r_parts = right.split('"')
    before = ''.join('"' + p + '" 34 $ ' for p in l_parts[:-1]) + '"' + l_parts[-1]
    after = r_parts[0] + '"' + ''.join(' 34 $ "' + p + '"' for p in r_parts[1:])
    prog = before + D + after
    return _make_source(raw, prog, 'bolteso85053')


wrap = {
    'iotift85053': emit_iotift,
    'pisp85053': emit_pisp,
    'cya85053': emit_cya,
    'bolteso85053': emit_bolteso,
}


# --- Positive controls & negative checks ---

_IOTIFT_CTRL_1 = """\
@device esp32
const int SCALE = 2;
int a = 3 + 5 * SCALE;
bool ok = true;
if a > 12 && ok {
    print("hi:" + a);
} else {
    print("no");
}
"""

_IOTIFT_CTRL_2 = """\
struct Pair {
    int k;
    int v;
}
fn fib(int n) -> int {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}
Pair p;
p.k = 7;
p.v = fib(p.k);
int acc[3];
acc[0] = 10;
acc[1] = 20;
acc[2] = p.v;
int s = 0;
for int i = 0; i < 3; i += 1 {
    s += acc[i];
}
print("sum=" + s);
"""

_IOTIFT_CTRL_3 = """\
/* while + break/continue + math */
int i = 0;
int total = 0;
while i < 10 {
    i += 1;
    if i % 2 == 0 {
        continue;
    }
    if i > 7 {
        break;
    }
    total += i; // 1 + 3 + 5 + 7 = 16
}
int r = floor(sqrt(pow(3, 2) + pow(4, 2)));
print(total + ":" + r);
"""

_IOTIFT_CTRL_4 = """\
pin LED = output 2;
pin R = pwm 13 freq 5000 resolution 8;
R.setup(5000, 8);
R.write(128);
int ms = 2s + 500ms;
if ms < 1000 {
    print("short");
} else if ms == 2500 {
    print("ms=" + ms);
} else {
    print("other");
}
"""

_PISP_CTRL_1 = """\
# factorial with def and if/else
def fact n:
  if eq(n 0):
    1
  else:
    mul(n fact(sub(n 1)))

debug(fact(6))
"""

_PISP_CTRL_2 = """\
def rev xs: foldl(lambda acc cur: cons(cur acc) [] xs)
def tag x:
  cond:
    case eq(x 1): "one"
    case eq(x 2): "two"
    else: "many"

print(tag(2) 0)
print(":" 0)
debug(rev([1 2 3]))
"""

_PISP_CTRL_3 = """\
debug(map(strToChars ["Pisp" "-" "lang"])@concat@strFromChars)
"""

_PISP_CTRL_4 = """\
def r: print('A' (lambda x y: add(x y))(19 23))
debug(r)
"""

_CYA_CTRL_1 = """\
# range loop and std.io
io = import("std.io");
for x in 1, 3 {
    io.print(x + "^2=" + x**2);
}
"""

_CYA_CTRL_2 = """\
fib = fn (n) {
    if n <= 1 return 1;
    return fib(n - 1) + fib(n - 2);
};
print(fib(6));
"""

_CYA_CTRL_3 = """\
t = ["a": 10, "b": 25];
sum = 0;
for k, v in t {
    sum += v;
}
match sum // 10 {
    case 2 print("twenty");
    case 3 print("thirty:" + (sum % 10));
    default print("other");
}
"""

_CYA_CTRL_4 = """\
a = (fn () { return 1; }) + [];
b = ("" or 0) or "ok";
c = not null;
k = 3;
acc = 1;
while k > 0 {
    acc *= 2;
    k -= 1;
}
if a == null and b and c {
    print("null_ok:" + acc);
} else {
    print("bad");
}
"""

_BOLTESO_CTRL_1 = """\
1 2 3 &(+3*) # " " #
"""

_BOLTESO_CTRL_2 = """\
\\s ^*
5 s # ":" 4 { 'x $ }
"""

_BOLTESO_CTRL_3 = """\
1 2 0 2 3 ; # # # ":" 0 0 2 3 < # # # ":" 3 2 1 3 . # # #
"""

_BOLTESO_CTRL_4 = """\
4 [ ^ # 1 - ] ":" 0 ~ # ":" 0 9 - ` # ":" 17 5 % #
"""


SPECS = {
    'iotift85053': (
        'Iotift',
        'Iotift ESP32/MCU language (@device, pin, int/float/bool/str/const/struct/arrays, fn, if/while/for/loop, time literals, math, print) / CPython WASI',
        'https://github.com/CoolNinja2009/Iotift',
        [
            (_IOTIFT_CTRL_1, 'hi:13\n'),
            (_IOTIFT_CTRL_2, 'sum=43\n'),
            (_IOTIFT_CTRL_3, '16:5\n'),
            (_IOTIFT_CTRL_4, 'ms=2500\n'),
        ],
        [
            'print(missing_var);\n',
            'const int K = 5;\nK = 6;\n',
            'int x = "wrong";\n',
        ],
    ),
    'pisp85053': (
        'Pisp',
        'Pisp Python-styled Lisp-inspired functional language (def/lambda/if-else/cond-case-else/@ pipe/lists/print/debug) / CPython WASI',
        'https://github.com/pkaterski/Pisp',
        [
            (_PISP_CTRL_1, '720\n'),
            (_PISP_CTRL_2, 'two:[3 2 1]\n'),
            (_PISP_CTRL_3, 'Pisp-lang\n'),
            (_PISP_CTRL_4, 'A42\n'),
        ],
        [
            'debug(unknown_var)\n',
            'print("unclosed 0)\n',
            'if true: 1\n',
        ],
    ),
    'cya85053': (
        'cya-parser',
        'cya Lua-inspired dynamically-typed language (int/float/str/table/fn/null, if/elif/else, while, for, match/case, # comments, print) / CPython WASI',
        'https://github.com/AbdullahMamin/cya-parser',
        [
            (_CYA_CTRL_1, '1^2=1\n2^2=4\n3^2=9\n'),
            (_CYA_CTRL_2, '13\n'),
            (_CYA_CTRL_3, 'thirty:5\n'),
            (_CYA_CTRL_4, 'null_ok:8\n'),
        ],
        [
            'x = 5; x(1);\n',
            'if (1 { print(1); }\n',
            'print("unclosed);\n',
        ],
    ),
    'bolteso85053': (
        'bolt-esolang',
        'Bolt stack-based esoteric language (^/:/;/</., arithmetic, &(...)/[...]/repeat {...}, macros, $/$/#/o/"..." stdout) / CPython WASI',
        'https://github.com/bettywolfy/bolt-esolang',
        [
            (_BOLTESO_CTRL_1, '3 9'),
            (_BOLTESO_CTRL_2, '25:xxxx'),
            (_BOLTESO_CTRL_3, '012:002:321'),
            (_BOLTESO_CTRL_4, '4321:1:-1:2'),
        ],
        [
            '+\n',
            '"unclosed\n',
            '(1 2 +\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85053a.py', k], tests, ref)
