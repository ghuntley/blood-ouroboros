"""Build module for Wave 910 Lane 27 (work/exp910/a27)."""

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


def emit_goku(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('goku wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'goku91027')


def emit_espresso(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('interpreter-espresso wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'int main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'espresso91027')


wrap = {
    'goku91027': emit_goku,
    'espresso91027': emit_espresso,
}


_GOKU_CTRL_1 = """\
# Variables, arithmetic, lambdas, and assertions
let x = 42
let name = "Goku"
let greeting = "Hello, " ++ name ++ "!"
print greeting
let add = (a, b) -> a + b
let double = (n) -> n * 2
let doubled = double(add(5, 3))
print doubled
assert (x + 10) * 2 == 104
assert x % 3 == 0
"""

_GOKU_CTRL_2 = """\
# Lists, cons, and list built-ins
let numbers = [1, 2, 3, 4, 5]
let extended = 0 :: numbers
let combined = append(numbers, 6) ++ [7]
print head(extended)
print head(tail(numbers))
print length(combined)
print nth(reverse(numbers), 1)
print elem(3, numbers)
print empty([])
"""

_GOKU_CTRL_3 = """\
# Conditionals, while loop, and mutable set
let max = (a, b) -> if a > b then a else b
print max(10, 5)
let i = 1
let total = 0
while i < 6 do {
    set total = total + i
    set i = i + 1
}
print total
print 17 // 5
"""

_GOKU_CTRL_4 = """\
# Higher-order lambda and string escapes
let make_adder = (k) -> (n) -> n + k
let add10 = make_adder(10)
print add10(7)
print("line1\\nline2\\t\\"ok\\"")
"""

_ESPRESSO_CTRL_1 = """\
// Functions, while loop, and conditionals
int fact(int n) {
    int acc = 1
    while (n > 1) {
        acc = acc * n
        n--
    }
    return acc
}

int main() {
    int val = fact(5)
    if (val > 100 && true) {
        print("big")
    } else {
        print("small")
    }
    print(val)
    return 0
}
"""

_ESPRESSO_CTRL_2 = """\
/* Read-only for loop and nested block scoping */
int main() {
    int sum = 0
    for int i = 1 to 5 {
        sum = sum + i
    }
    print(sum)
    int x = 10
    {
        int x = 20
        x++
        print(x)
    }
    print(x)
    return 0
}
"""

_ESPRESSO_CTRL_3 = """\
# Lambdas, functions as arguments/returns, and closures
int(int) make_adder(int k) {
    return (int x) => { return x + k }
}

int apply_twice(int(int) f, int v) {
    return f(f(v))
}

int main() {
    int(int) inc3 = make_adder(3)
    print(apply_twice(inc3, 10))
    boolean ok = (5 % 2 == 1) || false
    print(ok)
    return 0
}
"""

_ESPRESSO_CTRL_4 = """\
int main() {
    int a = 9
    int b = 4
    print(a + b * 2)
    print(a / b)
    print(a % b)
    print("row1\\nrow2\\t\\"end\\"")
    return 0
}
"""


SPECS = {
    'goku91027': (
        'goku',
        'Goku functional language (let/set, lambdas, if/then/else, while/do, cons ::, ++ concat, list builtins, assert, print, escaped strings) / CPython WASI',
        'https://github.com/woodRock/goku',
        [
            (_GOKU_CTRL_1, 'Hello, Goku!\n16\n'),
            (_GOKU_CTRL_2, '0\n2\n7\n4\ntrue\ntrue\n'),
            (_GOKU_CTRL_3, '10\n15\n3\n'),
            (_GOKU_CTRL_4, '17\nline1\nline2\t"ok"\n'),
        ],
        [
            'assert 1 == 2\n',
            'print(10 % 0)\n',
            'print(head([]))\n',
            'print(missing_var)\n',
        ],
    ),
    'espresso91027': (
        'interpreter-espresso',
        'Espresso statically-parsed imperative language with BNFC grammar, nested functions, closures/lambdas, read-only for loops, while, if/else, print / CPython WASI',
        'https://github.com/zofja/interpreter-espresso',
        [
            (_ESPRESSO_CTRL_1, 'big\n120\n'),
            (_ESPRESSO_CTRL_2, '15\n21\n10\n'),
            (_ESPRESSO_CTRL_3, '16\ntrue\n'),
            (_ESPRESSO_CTRL_4, '17\n2\n1\nrow1\nrow2\t"end"\n'),
        ],
        [
            'int main() { print(1 / 0); return 0; }\n',
            'int main() { print(missingVar); return 0; }\n',
            'int helper() { return 1; }\n',
            'int main() { for int i = 1 to 3 { i = 9; } return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91027a.py', k], tests, ref)
