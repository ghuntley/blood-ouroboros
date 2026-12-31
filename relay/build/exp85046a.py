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


def emit_adilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('AdiLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out->"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'adilang85046')


def emit_joro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('joro-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'joro85046')


def emit_hinterpret(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printnobr "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'hinter85046')


def emit_pho(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pho wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'pho85046')


wrap = {
    'adilang85046': emit_adilang,
    'joro85046': emit_joro,
    'hinter85046': emit_hinterpret,
    'pho85046': emit_pho,
}


# --- Positive controls ---

_ADI_CTRL_1 = """\
// Variables and literals from README
var(greeting = "Hello, AdiLang!")
var(answer = 42)
var(newAnswer = answer)
out->greeting
out->newAnswer
"""

_ADI_CTRL_2 = """\
% Multi-line comment
  testing fordude loop and arithmetic
%
var(total = 0)
fordude i in range(5) {
    total = total + i * 2
}
fordude j in range(3) {
    out->"aditya"
}
out->total
"""

_ADI_CTRL_3 = """\
// Lexical block scoping and ifdude conditionals
var(x = 100)
{
    var(x = 7)
    ifdude x == 7 {
        out->"inner:" + x
    }
}
ifdude x > 50 {
    out->"outer:" + x
}
"""

_ADI_CTRL_4 = """\
// Nested loops and modulo condition
var(acc = 1)
fordude i in range(1, 6) {
    ifdude i % 2 == 1 {
        acc = acc * i
    }
}
out->acc
"""

_JORO_CTRL_1 = """\
// Recursive Fibonacci from README
fn fib(n) {
    if (n) >= 2 {
        return fib((n) - 1) + fib((n) - 2);
    };
    if (n) < 2 {
        return n;
    };
}

fn main() {
    print(fib(10));
}
"""

_JORO_CTRL_2 = """\
/* Builtins str(), int(), print() return value, and concatenation */
fn main() {
    let s = "42";
    let n = int(s) + 8;
    let rc = print("val=" + str(n));
    print("rc", rc);
}
"""

_JORO_CTRL_3 = """\
// While loop, if/else, and variable reassignment
fn main() {
    let i = 1;
    let sum = 0;
    while (i <= 8) {
        if (i % 2 == 0) {
            sum = sum + i * 3;
        } else {
            sum = sum + i;
        }
        i = i + 1;
    }
    print(sum);
}
"""

_JORO_CTRL_4 = """\
// Multi-parameter recursive function (gcd)
fn gcd(a, b) {
    if (b == 0) {
        return a;
    }
    return gcd(b, a % b);
}

fn main() {
    print(gcd(84, 30));
}
"""

_HINT_CTRL_1 = """\
// Variables, += concatenation, print and printnobr
let a = "Hello"
let b = "World"
b += "!"
printnobr a + " "
print b
exit
print "unreachable"
"""

_HINT_CTRL_2 = """\
// Functions (fn) and caching functions (cfn)
fn add v t
    | return = v + t

cfn mul_add x y
    | return = x * y + 1

add 10 25 out1
mul_add 6 7 out2
mul_add 6 7 out3
print out1
print out2 + out3
"""

_HINT_CTRL_3 = """\
// Loops (loop/break and for) with pipe-indented if
let i = 0
let sum = 0
loop
    | if i == 6
    | | break
    | sum += i
    | i += 1
print sum

for j 4
    | printnobr j
print ""
"""

_HINT_CTRL_4 = """\
// Lists (+=, -=, at, len) and string len
let li = []
li += 1
li += 2
li += 3
li -= 2
print li
let el = li at 1
print el
print li len
let text = "hello"
print text len
"""

_PHO_CTRL_1 = """\
// Variables, print, and arithmetic
print "Hello World"
set a = 5
set b = a * 3 + 2
print b
"""

_PHO_CTRL_2 = """\
/* Recursive function with fun/ret and bracket calls */
fun fact[n] {
    if [n <= 1]
        ret 1
    else
        ret n * fact[n - 1]
}
print fact[6]
"""

_PHO_CTRL_3 = """\
// While loop and if-else with single statements and blocks
set i = 0
set total = 0
while [i <= 5] {
    if [i % 2 == 0]
        total = total + i
    else
        total = total + 1
    i = i + 1
}
print total
"""

_PHO_CTRL_4 = """\
// For loop syntax
set acc = 0
for [set i = 1 : i <= 4 : i = i + 1] {
    acc = acc + i * i
}
print acc
"""


SPECS = {
    'adilang85046': (
        'AdiLang',
        'AdiLang minimalist toy language (var(name=expr), out->expr, fordude..in range(), ifdude, {scope}, // and %..% comments) / CPython WASI',
        'https://github.com/AdityaByte/AdiLang',
        [
            (_ADI_CTRL_1, 'Hello, AdiLang!\n42\n'),
            (_ADI_CTRL_2, 'aditya\naditya\naditya\n20\n'),
            (_ADI_CTRL_3, 'inner:7\nouter:100\n'),
            (_ADI_CTRL_4, '15\n'),
        ],
        [
            '{ var(local_only = 1) }\nout->local_only\n',
            '% unclosed comment\nout->"bad"\n',
            'ifdude 1 == 1\n',
        ],
    ),
    'joro85046': (
        'joro-lang',
        'Joro procedural C-like language (fn/return, fn main(), let, if/else, while, print/str/int/input) / CPython WASI',
        'https://github.com/enriktigasna/joro-lang',
        [
            (_JORO_CTRL_1, '55\n'),
            (_JORO_CTRL_2, 'val=50\nrc 0\n'),
            (_JORO_CTRL_3, '76\n'),
            (_JORO_CTRL_4, '6\n'),
        ],
        [
            'fn helper() { return 1; }\n',
            'fn main() { print(missing_var); }\n',
            'fn main() { print(10 / 0); }\n',
        ],
    ),
    'hinter85046': (
        'hinterpret',
        'hinterpret pipe-indented scripting language (let/=/+=/ -=, print/printnobr, if, loop/break, for, fn/cfn, lists at/len, exit) / CPython WASI',
        'https://github.com/peg0ne/hinterpret',
        [
            (_HINT_CTRL_1, 'Hello World!\n'),
            (_HINT_CTRL_2, '35\n86\n'),
            (_HINT_CTRL_3, '15\n0123\n'),
            (_HINT_CTRL_4, '[1,3]\n3\n2\n5\n'),
        ],
        [
            'print undefined_var\n',
            'break\n',
            '| | print 1\n',
        ],
    ),
    'pho85046': (
        'pho',
        'Pho tree-walk imperative language (print, set, fun/ret, bracket calls f[x], if/else, while, for) / CPython WASI',
        'https://github.com/AlexPham0209/pho',
        [
            (_PHO_CTRL_1, 'Hello World\n17\n'),
            (_PHO_CTRL_2, '720\n'),
            (_PHO_CTRL_3, '9\n'),
            (_PHO_CTRL_4, '30\n'),
        ],
        [
            'print missing_var\n',
            'ret 5\n',
            'if [1 == 1\nprint "bad"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85046a.py', k], tests, ref)
