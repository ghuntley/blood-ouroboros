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


def emit_mylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MyLanguage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" .\n'
    return _make_source(raw, prog, 'mylang85033')


def emit_zelky(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main(): none {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zelky85033')


def emit_quazi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Quazi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'quazi85033')


def emit_mapleleaf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('mapleleaf wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'mapleleaf85033')


def emit_currencypl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('currency-pl wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'void main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'currencypl85033')


wrap = {
    'mylang85033': emit_mylang,
    'zelky85033': emit_zelky,
    'quazi85033': emit_quazi,
    'mapleleaf85033': emit_mapleleaf,
    'currencypl85033': emit_currencypl,
}


# --- Positive controls ---

_MYLANG_CTRL_1 = """\
import "std.mylang"
"Hello, World!" print
5 4 - print
10 2 / print
"""

_MYLANG_CTRL_2 = """\
# Conditionals and stack manipulation
5 4 > if
    "gt" .
else
    "le" .
end
3 4 swap . .
"""

_MYLANG_CTRL_3 = """\
# While loop countdown
5 while dup 0 > do
    dup .
    1 -
end
drop
"""

_MYLANG_CTRL_4 = """\
# Macros as reusable blocks and constants
macro square
    dup *
end
macro TEN 10 end
TEN square .
7 dup + .
"""

_ZELKY_CTRL_1 = """\
// Recursive Fibonacci
func fib(n: num): num {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

func main(): none {
    let msg: str = "fib(10)=";
    let n: num = fib(10);
    print(msg + n + "\\n");
}
"""

_ZELKY_CTRL_2 = """\
// Pipe operator
func a(n: num): num {
    return n + 1;
}
func b(n: num): num {
    return n * 3;
}
func c(n: num): num {
    return n + 2;
}
func main(): none {
    let result: num = a(4) |> b() |> c();
    print("Pipe: " + result + "\\n");
}
"""

_ZELKY_CTRL_3 = """\
// Lists and for-loop
func main(): none {
    let num_list: List = [];
    for (let i: num = 0; i <= 4; i = i + 1) {
        push(num_list, i * 2);
    }
    print(num_list);
    print("\\n");
}
"""

_ZELKY_CTRL_4 = """\
// While loop and conditionals
func main(): none {
    let k: num = 1;
    let prod: num = 1;
    while (k <= 5) {
        if (k % 2 == 1) {
            prod = prod * k;
        }
        k = k + 1;
    }
    print("oddprod=" + prod + "\\n");
}
"""

_QUAZI_CTRL_1 = """\
x = 5;
print(x * 3);
for(i, range(4)) {
    print(i);
}
"""

_QUAZI_CTRL_2 = """\
condition = false;
if (condition) {
    print(100);
} else {
    print(200);
}
"""

_QUAZI_CTRL_3 = """\
// Explicit evaluation of deferred code blocks
block = { print(2); print(3); };
?block
"""

_QUAZI_CTRL_4 = """\
// Lambdas with local snapshots and recursion
gcd = (x, y) => {
    if (y == 0) {
        return(x);
    };
    return(gcd(y, x % y));
};
print(gcd(96, 124));
"""

_MAPLELEAF_CTRL_1 = """\
# Arithmetic, overloaded +, and string subtraction -
print((3 + 5) * 2);
var q = "Hello";
var r = 0;
print(q + r);
var s = "Hello";
var t = "ell";
print(s - t);
"""

_MAPLELEAF_CTRL_2 = """\
# Block scoping shadowing
var a = "outer";
{
    var a = "inner";
    print("in:" + a);
}
print("out:" + a);
"""

_MAPLELEAF_CTRL_3 = """\
# Nested from loops
from (var i = 0; i < 3; i = i + 1) {
    from (var j = 0; j < 2; j = j + 1) {
        print(i + j);
    }
}
"""

_MAPLELEAF_CTRL_4 = """\
# until loop and if/else
var k = 1;
var acc = 0;
until (k > 4) {
    if (k % 2 == 0) {
        acc = acc + k * 10;
    } else {
        acc = acc + k;
    }
    k = k + 1;
}
print("acc=" + acc);
"""

_CURRENCYPL_CTRL_1 = """\
# Functions, while loop, and conditionals
dec add(dec a, dec b) {
    return a + b;
}

void main() {
    dec counter = 0;
    dec result = 0;
    while (counter < 4) {
        if (!(result > 10)) {
            print("le10:", result);
        } else {
            print("gt10:", result);
        }
        result = add(8, counter);
        counter = counter + 1;
    }
    print("final:", result);
}
"""

_CURRENCYPL_CTRL_2 = """\
# Currency declarations, prefix/postfix conversions, and getCurrency
void main() {
    cur a = 5 eur;
    cur b = a pln;
    cur c = eur b usd;
    print("b=", b, "|c=", c, "|unit=", getCurrency(c));
}
"""

_CURRENCYPL_CTRL_3 = """\
# Currency addition adopts first operand currency
void main() {
    cur a = 5 eur;
    cur b = a pln;
    cur sum = a + b;
    cur scaled = pln (eur a usd + b / 2) chf;
    print("sum=", sum, "|scaled=", scaled);
}
"""

_CURRENCYPL_CTRL_4 = """\
# Currency vs numeric and currency vs currency comparisons
void main() {
    cur x = 10 usd;
    cur y = 5 eur;
    if ((x > 8) & (x > y)) {
        print("x_wins");
    } else {
        print("y_wins");
    }
}
"""


SPECS = {
    'mylang85033': (
        'MyLanguage',
        'MyLang stack-based language (+ - * / >, dup/swap/drop, if/else/end, while/do/end, macro, ./print) / QuickJS WASI',
        'https://github.com/hugolindberg3/MyLanguage',
        [
            (_MYLANG_CTRL_1, 'Hello, World!\n1\n5\n'),
            (_MYLANG_CTRL_2, 'gt\n3\n4\n'),
            (_MYLANG_CTRL_3, '5\n4\n3\n2\n1\n'),
            (_MYLANG_CTRL_4, '100\n14\n'),
        ],
        [
            '+\n',
            '10 0 /\n',
            '5 if 1 .\n',
            'import "nonexistent.mylang"\n',
        ],
    ),
    'zelky85033': (
        'zelky',
        'Zelky statically-typed bytecode language (func/main/let/List/if-else/for/while/|> pipe/push/print) / QuickJS WASI',
        'https://github.com/SzymonJaroslawski/zelky',
        [
            (_ZELKY_CTRL_1, 'fib(10)=55\n'),
            (_ZELKY_CTRL_2, 'Pipe: 17\n'),
            (_ZELKY_CTRL_3, '[0, 2, 4, 6, 8]\n'),
            (_ZELKY_CTRL_4, 'oddprod=15\n'),
        ],
        [
            'func helper(): num { return 1; }\n',
            'func main(): none { let x: num = "wrong"; }\n',
            'func main(): none { print(missing); }\n',
            'func main(): none { let y: num = 1 / 0; }\n',
        ],
    ),
    'quazi85033': (
        'quazi',
        'Quazi expression-only evaluation-control esolang (?block, => lambdas, local snapshots, if/else, for/range) / QuickJS WASI',
        'https://github.com/Procez/quazi',
        [
            (_QUAZI_CTRL_1, '15\n0\n1\n2\n3\n'),
            (_QUAZI_CTRL_2, '200\n'),
            (_QUAZI_CTRL_3, '2\n3\n'),
            (_QUAZI_CTRL_4, '4\n'),
        ],
        [
            'print(undeclared_var);\n',
            'x = 5; x(1);\n',
            'print(10 % 0);\n',
            'if (true) { print(1);\n',
        ],
    ),
    'mapleleaf85033': (
        'mapleleaf',
        'mapleleaf block-scoped imperative language (var, {...} scopes, from/until, +/- string ops, print) / QuickJS WASI',
        'https://github.com/peterg98/mapleleaf',
        [
            (_MAPLELEAF_CTRL_1, '16\nHello0\nHo\n'),
            (_MAPLELEAF_CTRL_2, 'in:inner\nout:outer\n'),
            (_MAPLELEAF_CTRL_3, '0\n1\n1\n2\n2\n3\n'),
            (_MAPLELEAF_CTRL_4, 'acc=64\n'),
        ],
        [
            '{ var secret = 1; }\nprint(secret);\n',
            'x = 10;\n',
            'print(5 / 0);\n',
            'from (var i = 0; i < 3; i = i + 1) {\n',
        ],
    ),
    'currencypl85033': (
        'currency-pl',
        'CurrencyPL statically-typed imperative language with built-in cur currency type and conversions / QuickJS WASI',
        'https://github.com/marcelkawski/currency-pl',
        [
            (_CURRENCYPL_CTRL_1, 'le10:0\nle10:8\nle10:9\nle10:10\nfinal:11\n'),
            (_CURRENCYPL_CTRL_2, 'b=9.45 pln|c=0.82215 usd|unit=usd\n'),
            (_CURRENCYPL_CTRL_3, 'sum=6.4175 eur|scaled=1.571437 chf\n'),
            (_CURRENCYPL_CTRL_4, 'x_wins\n'),
        ],
        [
            'void helper() { print("no main"); }\n',
            'void main() { cur a = 5 eur; dec b = 2; print(a + b); }\n',
            'void main() { cur a = 5 eur; cur b = 2 usd; print(a * b); }\n',
            'void main() { dec a = 2; cur b = 5 eur; print(a * b); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp85033a_{k}.js'], tests, ref)
