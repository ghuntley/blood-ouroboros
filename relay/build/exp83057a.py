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


def emit_quixey(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'quixey83057')


def emit_basal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'basal83057')


wrap = {
    'quixey83057': emit_quixey,
    'basal83057': emit_basal,
}


# --- Positive controls & negative checks ---

_QUIXEY_CTRL_1 = """\
// auto return type, auto uninitialized declaration, and type predicates
auto foo(int x) {
    if (x) {
        return "Hello";
    } else {
        return 42;
    }
}

auto describe(auto v) {
    if (is_string(v)) {
        printf("str:%s\\n", v);
    } else if (is_integer(v)) {
        printf("int:%d\\n", v);
    } else if (is_character(v)) {
        printf("char:%c\\n", v);
    } else {
        puts("other");
    }
}

auto n1 = foo(1);
auto n2 = foo(0);
auto n3;
if (0) {
    n3 = "A String!";
} else {
    n3 = 'Z';
}
describe(n1);
describe(n2);
describe(n3);
"""

_QUIXEY_CTRL_2 = """\
/* Heterogeneous arrays, ranged for, string indexing, and lambdas */
string s = "hello";
char ch = s[3];
auto arr = ['a', 1234, "HELLO", [10, 20], function(int k) { return k * 2 + 1; }];
printf("len=%d,ch=%c:", size(arr), ch);
for (auto e : arr) {
    if (is_character(e)) {
        putchar(e);
    } else if (is_integer(e)) {
        printf(",%d", e);
    } else if (is_string(e)) {
        printf(",%s", e);
    } else if (is_array(e)) {
        printf(",sum=%d", e[0] + e[1]);
    } else if (is_function(e)) {
        printf(",fn=%d", e(20));
    }
}
putchar('\\n');
"""

_QUIXEY_CTRL_3 = """\
// Loops (for/while/do-while), bitwise/shift ops, and compound assignments
int acc = 1;
for (int i = 1; i <= 5; i += 1) {
    acc *= i;
}
int mask = (0x0f << 2) | 3;
mask ^= 0x15;
int bits = 0;
int v = mask & 0xff;
while (v > 0) {
    bits += (v & 1);
    v >>= 1;
}
int k = 3;
do {
    k -= 1;
} while (k > 0);
printf("fact=%d,mask=%d,bits=%d,k=%d\\n", acc, mask, bits, k);
"""

_QUIXEY_CTRL_4 = """\
// Block shadowing, recursion, and least-significant-byte hex/octal escapes
int fib(int n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

int x = 100;
{
    int x = 7;
    printf("inner=%d,", x);
}
char h = '\\x12345678';
char o = '\\101';
printf("outer=%d,fib7=%d,h=%c,o=%c\\n", x, fib(7), h, o);
"""

_BASAL_CTRL_1 = """\
# English and French polyglot Fibonacci (from spec example)
integer a = 0
integer b = 1

print a

for integer i=0 until 10:
    print ", "
    b = a + b
    a = b - a
    print a
end

print "\\n------------\\n"

entier c = 0
entier d = 1

impr c

pour entier i=0 jusque 10:
    impr ", "
    d = d + c
    c = d - c
    impr c
fin

impr "\\n"
"""

_BASAL_CTRL_2 = """\
# Conditionals (if/else if/else, si/sinon si/sinon) and while/tantque GCD
integer p = 84
integer q = 30
tantque q != 0:
    integer rem = p % q
    p = q
    q = rem
fin
impr "gcd=", p, ":"

if p > 10:
    print "big"
else if p == 6:
    print "six"
else:
    print "other"
end
print "\\n"
"""

_BASAL_CTRL_3 = """\
# Booleans (bin/binaire), 16-bit floats (dec/decimal), and logic ops
bin flag = true
binaire inv = non flag
dec half = 3.5
decimal total = half * 2.0 + 1.5
si flag et (non inv):
    impr "ok:"
sinon:
    impr "bad:"
fin
print flag, ",", inv, ",", total, "\\n"
"""

_BASAL_CTRL_4 = """\
# 16-bit signed VM wrap-around and nested loops
int top = 32767
int wrapped = top + 1
ent sum = 0
pour ent i = 1 jusque 5:
    for int j = 1 until 4:
        sum = sum + i * j
    end
fin
print "w=", wrapped, ",sum=", sum, "\\n"
"""


SPECS = {
    'quixey83057': (
        'quixey',
        'C-like scripting language (int/char/string/auto, if/else, for/ranged-for/while/do-while, arrays, lambdas, printf/puts/putchar/size/is_*) / CPython WASI',
        'https://github.com/eteran/quixey',
        [
            (_QUIXEY_CTRL_1, 'str:Hello\nint:42\nchar:Z\n'),
            (_QUIXEY_CTRL_2, 'len=5,ch=l:a,1234,HELLO,sum=30,fn=41\n'),
            (_QUIXEY_CTRL_3, 'fact=120,mask=42,bits=3,k=0\n'),
            (_QUIXEY_CTRL_4, 'inner=7,outer=100,fib7=13,h=x,o=A\n'),
        ],
        [
            'auto x = 1;\nx = \'A\';\nprintf("%d", x);\n',
            'if (1) printf("braceless");\n',
            'printf("%d", 10 / 0);\n',
            'int x = 1\nprintf("%d", x);\n',
        ],
    ),
    'basal83057': (
        'Basal-Lang',
        'Polyglot English/French 16-bit VM imperative language (int/integer/entier/ent, bin/binary/binaire, dec/decimal, if/else/si/sinon, for/pour, while/tantque, print/impr) / CPython WASI',
        'https://github.com/roackim/Basal-Lang',
        [
            (_BASAL_CTRL_1, '0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55\n------------\n0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55\n'),
            (_BASAL_CTRL_2, 'gcd=6:six\n'),
            (_BASAL_CTRL_3, 'ok:true,false,8.5\n'),
            (_BASAL_CTRL_4, 'w=-32768,sum=60\n'),
        ],
        [
            'x = 5\nprint x\n',
            'integer a = "bad"\nprint a\n',
            'if 1 == 1\nprint "no colon"\nend\n',
            'print 10 / 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83057a.py', k], tests, ref)
