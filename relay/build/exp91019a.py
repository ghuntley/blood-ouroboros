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


def _escape_ametrix(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        else:
            o = ord(c)
            if o < 32 or o == 127:
                raise ValueError(f'Unsupported control char in Amatrix string: {o:#x}')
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


def emit_amatrix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Amatrix wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_ametrix(left) + D + _escape_ametrix(right) + '"\n'
    return _make_source(raw, prog, 'amatrix91019')


def emit_accretion(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('accretion wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'accretion91019')


def emit_myn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'myn91019')


def emit_tl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'tl91019')


wrap = {
    'amatrix91019': emit_amatrix,
    'accretion91019': emit_accretion,
    'myn91019': emit_myn,
    'tl91019': emit_tl,
}


_AMATRIX_CTRL_1 = """\
# Closures, multiple return, and recursion
fun fib(n) {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

fun contador(inicial) {
    valor = inicial
    fun incrementar() {
        valor += 1
        return valor
    }
    return incrementar
}

fun divmod2(a, b) {
    return a // b, a % b
}

c1 = contador(10)
q, r = divmod2(17, 5)
print fib(10)
print c1()
print c1()
print q
print r
"""

_AMATRIX_CTRL_2 = """\
# Lists, dicts, tuples, for-in, while, break/continue
numeros = [1, 2, 3, 4]
numeros[0] = 10
pessoa = {"nome": "Ametrix", "ver": 1}
pessoa["ver"] = 2

soma = 0
for item in numeros {
    if item == 2 {
        continue
    }
    if item == 4 {
        break
    }
    soma += item
}

ponto = (7, 8)
px, py = ponto
print soma
print len(numeros)
print pessoa["nome"]
print px + py
"""

_AMATRIX_CTRL_3 = """\
# Operators, scoping, and explicit conversions
x = 10
if true {
    x = 5
}
y = 2 ** 3 * 2
z = int("42")
print x
print y
print z
print type(z)
print !false && (3 < 4 || false)
"""

_AMATRIX_CTRL_4 = """\
import py:math
total = 0
for i in range(1, 6) {
    if i % 2 == 0 {
        total += i * 10
    } elif i == 5 {
        total += 5
    } else {
        total += 1
    }
}
print total
print int(math.sqrt(81))
"""

_ACCRETION_CTRL_1 = """\
// Overloading, shadowing, and recursion
void foo(int a) {
    print a;
}

void foo(string a) {
    print a + "!";
}

void foo(double b) {
    print b * 2;
}

int fib(int n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

foo(5);
foo("5");
foo(5.0);
print fib(9);
"""

_ACCRETION_CTRL_2 = """\
// Loops, break/continue, ternary, and nested scope shadowing
int acc = 0;
for (int i = 0; i < 8; i = i + 1) {
    if (i == 3) continue;
    if (i == 6) break;
    acc = acc + i;
}

int outer(int a, bool b) {
    int inner() {
        print a;
        if (b) {
            return outer(4, false);
        }
        return 0;
    }
    return inner();
}

outer(5, true);
string tag = (acc > 10) ? "big" : "small";
print tag + ":" + acc;
"""

_ACCRETION_CTRL_3 = """\
// Implicit promotion, chained decls, math builtins
bool t1 = bool t2 = !5;
float z = 23;
print t1;
print t2;
print z;
print abs(-7);
print max(3, 9);
print floor(3.9) + ceil(1.2);
"""

_ACCRETION_CTRL_4 = """\
// Nested overload + while loop + logical ops
int bar(int a) { return a; }

void baz() {
    int bar(int a) { return a * 3; }
    print bar(4);
}

baz();
int k = 1;
int prod = 1;
while (k <= 5 and !(k == 0)) {
    prod = prod * k;
    k = k + 1;
}
print prod;
"""

_MYN_CTRL_1 = """\
FN Fibonacci(n)
    IF n < 0
        Print "bad"
    ELIF n == 0
        RETURN 0
    ELIF n == 1 OR n == 2
        RETURN 1
    ELSE
        RETURN Fibonacci(n - 1) + Fibonacci(n - 2)

Print "fib7=", Fibonacci(7), "\\n"
"""

_MYN_CTRL_2 = """\
i = 0; b = [2, 3, 5, 7, 11, 13, 17]
DO
    i += 1
    IF i % 2 == 0
        CONTINUE
    IF i > 5
        BREAK
    Print b[i], " "
WHILE i < Len(b)
Print "\\n"

a = ['\\x31', '2', '\\x33']
FOR k = 0 TO Len(a) - 1
    Print a[k]
Print "\\n"
"""

_MYN_CTRL_3 = """\
a = 1; b = 2

FN Modify(x, &y)
    IF Type(y) != INTEGER
        RETURN
    x = 3; y = 4

Modify(a, b)
Print "a=", a, ", b=", b, "\\n"

PR PrintTag msg
    StreamWriteString STDOUT, "[", msg, "]\\n"

PrintTag "ok"
"""

_MYN_CTRL_4 = """\
fn sum_even(n)
    total = 0
    for i = 1 to n
        if i % 2 == 0
            total += i
    return total

print "sum=", str(sum_even(8)), "\\n"
"""

_TL_CTRL_1 = """\
def is_prime(p) {
    ret = True;
    counter = 2;
    while (ret and (counter <= int(p / 2))) {
        if ((p % counter) == 0) {
            ret = False;
        };
        counter += 1;
    };
    return ret;
};

for (i, 2, 12, 1) {
    if (is_prime(i)) {
        printLn i;
    };
};
"""

_TL_CTRL_2 = """\
def factorial(n) {
    acc = 1;
    for (count, 1, n, 1) {
        acc *= count;
    };
    return acc;
};

printLn factorial(6);

andrew = 49;
select
    case (andrew < 30) {
        print "young\\n";
    }
    case (andrew < 60) {
        print "mid\\n";
    }
    case (True) {
        print "old\\n";
    };
"""

_TL_CTRL_3 = """\
name = "tl";
age = 19;

subroutine print_details() {
    printLn global name;
    global age += 1;
    new k = 3;
    while (k > 0) {
        print (str k) + ",";
        k -= 1;
    };
    print "\\n";
};

invoke print_details();
printLn age;
"""

_TL_CTRL_4 = """\
xs = [1, 2, 3, 4];
tot = 0;
for_each v in xs {
    tot += v;
};
printLn tot;
printLn 2 * 3 + 4;
printLn 2 ^ 5;
printLn (True xor False);
printLn (10 /= 20);
"""


SPECS = {
    'amatrix91019': (
        'Amatrix',
        'Amatrix / Ametrix dynamically-typed brace-delimited language (fun closures, multiple return, lists/dicts/tuples, if/elif/else, while, for-in, &&/||/!, //, **) / CPython WASI',
        'https://github.com/brianleonan244-eng/Amatrix',
        [
            (_AMATRIX_CTRL_1, '55\n11\n12\n3\n2\n'),
            (_AMATRIX_CTRL_2, '13\n4\nAmetrix\n15\n'),
            (_AMATRIX_CTRL_3, '5\n16\n42\nint\ntrue\n'),
            (_AMATRIX_CTRL_4, '67\n9\n'),
        ],
        [
            'print unknown_var\n',
            'x = 1 / 0\n',
            'if true {\n    print 1\n',
        ],
    ),
    'accretion91019': (
        'accretion',
        'Accretion statically-typed C-style language (overloaded functions, implicit promotions, ternary ?:, for/while/if-else, break/continue, math builtins, print) / CPython WASI',
        'https://github.com/super1iminal/accretion',
        [
            (_ACCRETION_CTRL_1, '5\n5!\n10.0\n34\n'),
            (_ACCRETION_CTRL_2, '5\n4\nbig:12\n'),
            (_ACCRETION_CTRL_3, 'false\nfalse\n23.0\n7\n9\n5\n'),
            (_ACCRETION_CTRL_4, '12\n120\n'),
        ],
        [
            'void foo() { print missing_var; }\nint missing_var = 1;\nfoo();\n',
            'int x = 1 / 0;\n',
            'int y = "not_a_number";\n',
        ],
    ),
    'myn91019': (
        'Myn',
        'Myn C-hosted indentation-based scripting language (case-insensitive keywords, fn/pr/return, &ref params, do-while, for-to, byte literals, arrays, print/stream_write_string) / CPython WASI',
        'https://github.com/thomasfuhringer/Myn',
        [
            (_MYN_CTRL_1, 'fib7=13\n'),
            (_MYN_CTRL_2, '3 7 13 \n123\n'),
            (_MYN_CTRL_3, 'a=1, b=4\n[ok]\n'),
            (_MYN_CTRL_4, 'sum=20\n'),
        ],
        [
            'Print missing_name\n',
            'x = 10 / 0\n',
            'FN Bad(a)\nRETURN a\n',
        ],
    ),
    'tl91019': (
        'TL-Programming-Language',
        'TL Haskell-hosted dynamically-typed language (right-to-left evaluation, select-case, for/for_each/while, pure def, impure subroutine/new/global/invoke, ^/xor//=, print/printLn) / CPython WASI',
        'https://github.com/andrew-m-h/TL-Programming-Language',
        [
            (_TL_CTRL_1, '2\n3\n5\n7\n11\n'),
            (_TL_CTRL_2, '720\nmid\n'),
            (_TL_CTRL_3, 'tl\n3,2,1,\n20\n'),
            (_TL_CTRL_4, '10\n14\n32\nTrue\nTrue\n'),
        ],
        [
            'x = 1\ny = 2;\n',
            'x = 5;\ndef bad() { return x; };\nprintLn bad();\n',
            'subroutine s() { z = 1; };\ninvoke s();\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91019a.py', k], tests, ref)
