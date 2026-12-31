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


def emit_jux(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'jux88013')


def emit_minilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('minilang-interpreter wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'minilang88013')


wrap = {
    'jux88013': emit_jux,
    'minilang88013': emit_minilang,
}


# --- Positive controls & negative checks ---

_JUX_CTRL_1 = """\
# Custom word definitions, stack ops, and integer arithmetic
"square" "Squares top integer" [ dup mul ] def
"sum_sq" "Sum of squares" [ [ square ] dip square add ] def
3 4 sum_sq 10 dec inc add
"sum=" swap integer_to_string string_append puts
"""

_JUX_CTRL_2 = """\
# Quotations, cons, uncons, map, reverse, sum
[ 1 2 3 ] 4 cons
dup length integer_to_string "len=" swap string_append " " string_append print
[ dup mul ] map
dup sum integer_to_string "sum=" swap string_append " " string_append print
reverse uncons integer_to_string "first=" swap string_append
swap length integer_to_string " rem=" swap string_append string_append puts
"""

_JUX_CTRL_3 = """\
# Recursive factorial via ifte, comparisons, and boolean logic
"fact" "Factorial" [
  [ dup 1 lte ]
  [ pop 1 ]
  [ dup dec fact mul ]
  ifte
] def

"xor_check" "Boolean xor" [
  dup2 or [ and not ] dip and
] def

6 fact integer_to_string "fact6=" swap string_append
true false xor_check to_string " xor=" swap string_append string_append puts
"""

_JUX_CTRL_4 = """\
# Redefinition, callable?, bitwise ops, identifier conversion, and multiline string
"greet" "
Multiline documentation string
" [ "hi" ] def
/greet callable? to_string "c1=" swap string_append " " string_append print
"greet" "Updated" [ "yo" ] redef
greet " " string_append print
12 10 bxor integer_to_string "bxor=" swap string_append " " string_append print
/alpha.beta? identifier_to_string puts
"""

_MINI_CTRL_1 = """\
/* README example: functions, recursion, shadowing, and real/int mix */
def square(x : real) : real {
    return x * x;
}

def repeat_string(s : string, n : int) : string {
    /* Repeats string s, n times */
    var s_rep : string = "";
    while (n > 0) {
        set s_rep = s_rep + s;
        set n = n - 1;
    }
    return s_rep;
}

def fac(n : int) : int {
    /* Recursive factorial */
    if (n == 0) { return 1; }
    else { return n * fac(n - 1); }
}

print fac(5) - square(5.);
print repeat_string("Hello", 3);
print square(fac(5) + 0.);

def f(x : int) : int {
    def g(x : int) : int {
        set x = 2 * x;
        return x + 3;
    }
    return g(x) + 7;
}

print f(5);
"""

_MINI_CTRL_2 = """\
// Signature-based overloading, int-to-real variable coercion, and while loop
def tag(v : int) : string {
    return "int";
}

def tag(v : real) : string {
    return "real";
}

var r : real = 7;
var i : int = 7;
print tag(i) + ":" + tag(r);

var acc : int = 0;
var k : int = 1;
while (k <= 5) {
    if (k != 3) {
        set acc = acc + k;
    } else {
        set acc = acc + 10;
    }
    set k = k + 1;
}
print acc;
"""

_MINI_CTRL_3 = """\
// Boolean logic, unary operators, and lexical block shadowing
var x : int = -4;
var flag : bool = ((x < 0) and (not false)) or (x == 99);
print flag;
{
    var x : int = +10;
    if ((x >= 10) and ("ab" < "ac")) {
        print x;
    }
}
print x;
"""

_MINI_CTRL_4 = """\
// Multi-argument recursion: gcd and fib
def gcd(a : int, b : int) : int {
    if (b == 0) {
        return a;
    } else {
        return gcd(b, a - (a / b) * b);
    }
}

def fib(n : int) : int {
    if (n <= 1) {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

print gcd(48, 18);
print fib(10);
"""


SPECS = {
    'jux88013': (
        'Jux',
        'Jux stack-based concatenative functional language (# comments, quotations/lists, def/redef, dip/i/ifte, arithmetic/logic/bitwise/list ops, print/puts) / CPython WASI',
        'https://github.com/Qqwy/Jux',
        [
            (_JUX_CTRL_1, 'sum=35\n'),
            (_JUX_CTRL_2, 'len=4 sum=30 first=1 rem=3\n'),
            (_JUX_CTRL_3, 'fact6=720 xor=true\n'),
            (_JUX_CTRL_4, 'c1=true yo bxor=6 alpha.beta?\n'),
        ],
        [
            '1 2 undefined_word\n',
            '"unterminated string\n',
            '[1 2 3\n',
            '1 pop pop\n',
        ],
    ),
    'minilang88013': (
        'minilang-interpreter',
        'MiniLang strongly-typed expression-oriented imperative/functional language (int/real/bool/string, var/set/def/return/if/else/while/print, overloading, shadowing, // and /* */ comments) / CPython WASI',
        'https://github.com/drmenguin/minilang-interpreter',
        [
            (_MINI_CTRL_1, '95\nHelloHelloHello\n14400\n20\n'),
            (_MINI_CTRL_2, 'int:real\n22\n'),
            (_MINI_CTRL_3, 'true\n10\n-4\n'),
            (_MINI_CTRL_4, '6\n55\n'),
        ],
        [
            'def sq(x : real) : real { return x * x; }\nprint sq(5);\n',
            'var x : int = "hello";\n',
            'print unknown_var;\n',
            '/* unterminated comment\nprint 1;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88013a.py', k], tests, ref)
