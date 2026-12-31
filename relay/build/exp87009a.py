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


def emit_inkling(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Inkling wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'display "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'inkling87009')


def emit_hiw(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('hiw-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'hiwlang87009')


wrap = {
    'inkling87009': emit_inkling,
    'hiwlang87009': emit_hiw,
}


# --- Positive controls & negative checks ---

_INKLING_CTRL_1 = """\
btw: Recursive fibonacci and constants
greeting is always Text "fib(7)="
function fibonacci(x is Num) is Num {
    if (x <= 1) {
        gimme x
    }
    gimme fibonacci(x - 1) + fibonacci(x - 2)
}
fyi: multi-line comment
     ignored cleanly :xoxo
display greeting
display fibonacci(7)
"""

_INKLING_CTRL_2 = """\
btw: FizzBuzz with for..in range and else-if
function fizzbuzz(n is Num) is void {
    for i is Num in range(1, n + 1) {
        if (i % 3 == 0 and i % 5 == 0) {
            display "fizzbuzz"
        } else if (i % 3 == 0) {
            display "fizz"
        } else if (i % 5 == 0) {
            display "buzz"
        } else {
            display i
        }
    }
}
fizzbuzz(6)
"""

_INKLING_CTRL_3 = """\
btw: Prime checker, arrow function, and ternary
function isPrime(x is Num) is Bool {
    start is Num 2
    while (start <= x^0.5) {
        if (x % start++ < 1) {
            gimme false
        }
    }
    gimme x > 1
}
classify is always (v is Num) is Text => {
    isPrime(v) ? gimme "prime" : gimme "composite"
}
display classify(11)
display classify(12)
display !false
"""

_INKLING_CTRL_4 = """\
btw: Lists, Dicts, prefix inc/dec, and logical or
nums is List [10, 20, 30]
meta is Dict {"tag": "ok", "count": 3}
total is Num 0
for item is Num in nums {
    total is total + item
}
display meta["tag"]
display ++total
display --total != 60 or nums[1] == 20
"""

_HIW_CTRL_1 = """\
// Variables, strings, arithmetic, and if/else
a = 1;
b = 2;
c = a + b;
str1 = "Hello, ";
str2 = "hiw!";
print(str1 + str2);
if c < 5 {
    print("less");
} else {
    print("bigger");
};
"""

_HIW_CTRL_2 = """\
// Functions, UFCS calls, and dynamic arrays
define show_labeled(v, tag) {
    print(tag + ":");
    print(v);
};
define echo_val(x) {
    print(x);
};
arr = [1, "string", true];
print(arr);
x = 42;
x.echo_val();
x.show_labeled("ans");
"""

_HIW_CTRL_3 = """\
// While loop and for-in-range loop
a = 0;
sum_w = 0;
while a < 5 {
    sum_w = sum_w + a;
    a = a + 1;
};
sum_f = 0;
for i in 4 {
    sum_f = sum_f + i;
};
print(sum_w);
print(sum_f);
"""

_HIW_CTRL_4 = """\
// Recursive function with return, modulo, and comparisons
define fact(n) {
    if n <= 1 {
        return 1;
    };
    return n * fact(n - 1);
};
f5 = fact(5);
print(f5);
print(f5 % 7 == 1);
print(false);
"""


SPECS = {
    'inkling87009': (
        'Inkling',
        'Statically-typed language (btw:/fyi:...:xoxo comments, is/always, Num/Text/Bool/List/Dict/Set/Void, function/gimme, arrow functions, for..in range, while, ternary, ^, display) / CPython WASI',
        'https://github.com/mpeglerg/Inkling',
        [
            (_INKLING_CTRL_1, 'fib(7)=\n13\n'),
            (_INKLING_CTRL_2, '1\n2\nfizz\n4\nbuzz\nfizz\n'),
            (_INKLING_CTRL_3, 'prime\ncomposite\ntrue\n'),
            (_INKLING_CTRL_4, 'ok\n61\ntrue\n'),
        ],
        [
            'z is always Num 10\nz is 20\n',
            'x is Num 5\ndisplay x + "mismatch"\n',
            'function f() is Void {\n    gimme 1\n}\nf()\n',
            'for i is Num in 42 {\n    display i\n}\n',
        ],
    ),
    'hiwlang87009': (
        'hiw-lang',
        'Imperative/UFCS language (// comments, dynamic variables, arrays, if/else, while, for-in, define functions, UFCS a.foo(), print) / CPython WASI',
        'https://github.com/mealet/hiw-lang',
        [
            (_HIW_CTRL_1, 'Hello, hiw!\nless\n'),
            (_HIW_CTRL_2, '[1, "string", true]\n42\nans:\n42\n'),
            (_HIW_CTRL_3, '10\n6\n'),
            (_HIW_CTRL_4, '120\ntrue\nfalse\n'),
        ],
        [
            'a = 1\nprint(a);\n',
            'print(undefined_var);\n',
            'x = 1 + "two";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87009a.py', k], tests, ref)
