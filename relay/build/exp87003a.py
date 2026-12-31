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


def emit_ivpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = '."' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    else:
        left, right = raw.split(D)
        prog = '$sys;\nsys.stdout.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ivpy87003')


def emit_lab(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lab wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'lab87003')


def emit_nfa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NFA wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'nfa87003')


wrap = {
    'ivpy87003': emit_ivpy,
    'lab87003': emit_lab,
    'nfa87003': emit_nfa,
}


# --- Positive controls & negative checks ---

_IVPY_CTRL_1 = """\
// Conditionals, booleans, and f-string print
a = 33;
b = 200;
?b > a && !(a == 0):
    .f"b={b}>a={a}";
:?a == b:
    ."equal";
:
    ."other";
?;
flag = ++;
other = --;
empty = ??;
?flag && !other && empty == ??:
    ."bools ok";
?;
"""

_IVPY_CTRL_2 = """\
// While loop with break and continue plus prefix compound assignment
i = 0;
acc = 1;
[
    +i;
    ?i > 6:
        \\;
    ?;
    ?i == 3:
        /;
    ?;
    +acc:i;
]
*acc:2;
-acc:4;
.acc;
"""

_IVPY_CTRL_3 = """\
// Functions (single-line return and block form) and list membership
>mul5(x)
<5 * x;

>noop()
    ;
<;

>classify(val, items)
    ?val >> items:
        ."found";
    :
        ."missing";
    ?;
<;

noop();
.mul5(7);
classify(3, [1, 2, 3, 4]);
"""

_IVPY_CTRL_4 = """\
// Try/except/raise and module import
$math;
!:
    .undefined_var;
!!NameError:
    ."caught NameError";
!!:
    ."other";
!;

!:
    !!!ValueError("bad value");
!!ValueError:
    .f"floor={math.floor(4.9)}";
!;
"""

_LAB_CTRL_1 = """\
// Hello world and multi-arg output
x = "Hello"
out x "world!"
out "Area:" 3.0 * 4.0 / 2.0
"""

_LAB_CTRL_2 = """\
// Factorial via while..elihw loop
n = 6
vysledek = 1
while n > 1
vysledek = n * vysledek
n = n - 1
elihw
out vysledek
"""

_LAB_CTRL_3 = """\
// Ternary operator chaining (FizzBuzz subset)
x = 1
while x <= 15
vysledek = x % 3 == 0 ? "Fizz" : x
vysledek = x % 5 == 0 ? "Buzz" : vysledek
vysledek = x % 3 == 0 && x % 5 == 0 ? "Fizz Buzz" : vysledek
out vysledek
x = x + 1
elihw
"""

_LAB_CTRL_4 = """\
// Precedence and nested while loops
i = 1
sum = 0
while i <= 4
j = 1
while j <= i
sum = sum + i * j
j = j + 1
elihw
i = i + 1
elihw
tag = sum % 2 == 0 ? "even" : "odd"
out sum tag
"""

_NFA_CTRL_1 = """\
// Variables, strings, arrays, mutability, and len()
let msg = "Hello " + "NFA"
print(msg)
let my_list = [10, "Gold", [1, 2]]
my_list[0] = 50
print(my_list)
print(len(my_list))
print(len("NFA"))
"""

_NFA_CTRL_2 = """\
// Arithmetic precedence and Rust-style if expressions
let math_result = (5 + 5) * (20 / 2)
let mod_result = 10 % 3
let threshold = 50
let status = if (threshold >= 50) 1 else 0
print(math_result + mod_result + status)
"""

_NFA_CTRL_3 = """\
// Block-scoped while loop and outer variable mutation
let x = 5
let total = 0
while (x > 0) {
    let inner = x * 2
    total = total + inner
    x = x - 1
}
print(total)
"""

_NFA_CTRL_4 = """\
// Functions with implicit return and recursion
fn multiply(a, b) {
    a * b
}

fn factorial(n) {
    if (n == 0)
        1
    else
        n * factorial(n - 1)
}

print(multiply(7, 6))
print(factorial(5))
"""


SPECS = {
    'ivpy87003': (
        'ivpy',
        'ivpy punctuation-heavy Python-semantic language (.expr; print, ?..:..?; if, [..] while, >fn..<; functions, !:..!!..!; try/except, +x;/+x:n; compound ops) / CPython WASI',
        'https://github.com/ionvop/ivpy',
        [
            (_IVPY_CTRL_1, 'b=200>a=33\nbools ok\n'),
            (_IVPY_CTRL_2, '34\n'),
            (_IVPY_CTRL_3, '35\nfound\n'),
            (_IVPY_CTRL_4, 'caught NameError\nfloor=4\n'),
        ],
        [
            'print("plain python rejected");\n',
            '?1 > 0:\n    ."missing close";\n',
            'if 1:\n    ."python if rejected";\n',
        ],
    ),
    'lab87003': (
        'lab',
        'LAB imperative language (// comments, int/float/string assignment, arg[i], arithmetic/comparisons, ? : ternary, while..elihw, out) / CPython WASI',
        'https://github.com/marijadebe/lab',
        [
            (_LAB_CTRL_1, 'Hello world!\nArea: 6.0\n'),
            (_LAB_CTRL_2, '720\n'),
            (
                _LAB_CTRL_3,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizz Buzz\n',
            ),
            (_LAB_CTRL_4, '65 odd\n'),
        ],
        [
            'while 1 < 2\nout "unterminated"\n',
            'out undefined_var\n',
            'x = arg[0]\nout x\n',
        ],
    ),
    'nfa87003': (
        'NFA',
        'NFA dynamically-typed C/Rust-inspired language (// comments, let, arrays & indexing, len(), PEMDAS, if-else expressions, while loops, fn implicit return, print) / CPython WASI',
        'https://github.com/Jahin-Tazwar/NFA',
        [
            (_NFA_CTRL_1, 'Hello NFA\n[50, "Gold", [1, 2]]\n3\n3\n'),
            (_NFA_CTRL_2, '102\n'),
            (_NFA_CTRL_3, '30\n'),
            (_NFA_CTRL_4, '42\n120\n'),
        ],
        [
            'x = 10\nprint(x)\n',
            'let x = 5\nwhile (x > 0) {\n    let inner = 1\n    x = x - 1\n}\nprint(inner)\n',
            'fn f(x) {\n    return x\n}\nprint(f(1))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87003a.py', k], tests, ref)
