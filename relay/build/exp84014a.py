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


def emit_bon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Bon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'bon84014')


def emit_maroon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'PutStr["' + _escape_c_double(left) + D + _escape_c_double(right) + '"]\n'
    return _make_source(raw, prog, 'maroon84014')


def emit_greenlight(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GreenLight wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'greenlight84014')


def emit_osclan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('OSCLAN wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '.MODULE "MAIN"\n'
        'DECLARE PUBLIC [UINT(4)]::MAIN()\n'
        '    PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '    RET OK\n'
        'END\n'
    )
    return _make_source(raw, prog, 'osclan84014')


wrap = {
    'bon84014': emit_bon,
    'maroon84014': emit_maroon,
    'greenlight84014': emit_greenlight,
    'osclan84014': emit_osclan,
}


# --- Positive controls & negative checks ---

_BON_CTRL_1 = """\
def fib(x):
    if x < 2:
        x
    else:
        fib(x - 1) + fib(x - 2)

print("Hello, World!")
print(fib(15) == 610)
print(fib(10))
"""

_BON_CTRL_2 = """\
typeclass Shape(T):
    def area(self: T) -> float

class Circle(Shape):
    Circle(radius: float)

    def area(self: Circle) -> float:
        pi = 4.0 * atan(1.0)
        return pi * self.radius ** 2.0

class Rectangle(Shape):
    Rectangle(width: float, height: float)

    def area(self: Rectangle) -> float:
        return self.width * self.height

def print_area(shape):
    print(int(shape.area() * 100))

def main():
    circle = Circle(10.0)
    print_area(circle)
    rectangle = Rectangle(12.8, 0.25)
    print_area(rectangle)

main()
"""

_BON_CTRL_3 = """\
def sum_to(n: int) -> int:
    acc = 0
    i = 1
    while i <= n:
        acc = acc + i
        i = i + 1
    return acc

print(sum_to(10))
print(not (sum_to(5) == 14))
"""

_MAROON_CTRL_1 = """\
2 = Succ[1]
3 = Succ[2]
4 = Succ[3]

Exp = M.N.(
    Div[N[Mul[M]][M]][M]
)

two_to_the_nth_power = Exp[2]
PutStrln[
    If[False]["a"]["b"]
]
PutStrln[
    NumToStr[two_to_the_nth_power[3]]
]
"""

_MAROON_CTRL_2 = """\
2 = Succ[1]
xs = Cons["alpha"][Cons["beta"][Cons["gamma"][Nil]]]
PutStrln[Head[xs]]
PutStrln[Index[xs][2]]
PutStrln[
    If[In["maroon-lang"]["oon"]]["found"]["missing"]
]
PutStrln[Replace["foo bar foo"]["foo"]["baz"]]
"""

_MAROON_CTRL_3 = """\
2 = Succ[1]
4 = StrToNum["4"]
5 = StrToNum["5"]
12 = StrToNum["12"]
Put[Add[Mul[5][12]][Sub[12][5]]]
Newln[none]
PutStrln[RangeStr["abcdefgh"][2][4]]
"""

_GREENLIGHT_CTRL_1 = """\
fun say_hello(name) {
    print("Hello, " + name);
}

call say_hello("Reader");
var total = 0;
let nums = [10, 20, 30];
nums[1] = 25;
for (var i = 0; i < 3; i += 1) {
    total += nums[i];
}
print(total);
"""

_GREENLIGHT_CTRL_2 = """\
let obj = {
    "key": "hello world",
    "nestedObject": {
        "nested": "hi!"
    }
};
print(obj>>key);
print(obj>>nestedObject>>nested);
print(objToJsonString(getObjectKeys(obj)));
"""

_GREENLIGHT_CTRL_3 = """\
const base = [2, 4, 1, 3];
print(arrMin(base));
print(arrMax(base));
print(arrSum(base));
print(arrAvg([10, 20]));
print(bin(13));
print(sha256("data"));
print(trueTypeOf(base));
"""

_OSCLAN_CTRL_1 = """\
.MODULE "MAIN"

DECLARE PUBLIC [UINT(4)]::MAIN()
    PRINT "HELLO WORLD!"
    DECLARE [UINT(4)]RETURN-CODE : OK
    RET RETURN-CODE
END
"""

_OSCLAN_CTRL_2 = """\
.MODULE "FACTORIAL"

DECLARE PRIVATE [UINT(4)]::FACT([UINT(4)]N)
    IF N <= 1 THEN
        RET 1
    ELSE
        RET N * FACT(N - 1)
    END
END

DECLARE PUBLIC [UINT(4)]::MAIN()
    DECLARE [UINT(4)]ANS : FACT(6)
    PRINT ANS
    RET OK
END
"""

_OSCLAN_CTRL_3 = """\
.MODULE "LOOP"

DECLARE PUBLIC [UINT(4)]::MAIN()
    DECLARE [UINT(4)]I : 0
    DECLARE [UINT(4)]SUM : ZERO
    FOR I < 5 BEGIN
        INCREMENT I
        SUM : SUM + I
    END
    PRINT "SUM=", SUM
    DECREMENT SUM
    PRINT SUM
    RET OK
END
"""


SPECS = {
    'bon84014': (
        'bon',
        'Bon statically-typed Python-syntax language (def/if-else/typeclass/class/recursion/print) / CPython WASI',
        'https://github.com/daniel-p-gonzalez/bon',
        [
            (_BON_CTRL_1, 'Hello, World!\nTrue\n55\n'),
            (_BON_CTRL_2, '31415\n320\n'),
            (_BON_CTRL_3, '55\nTrue\n'),
        ],
        [
            'typeclass Shape(T):\n    def area(self: T) -> float\n\nclass Bad(Shape):\n    Bad(x: float)\n',
            'def f(x: int) -> int:\n    return "not_an_int"\nprint(f(1))\n',
        ],
    ),
    'maroon84014': (
        'maroon-lang',
        'Maroon lambda-calculus functional language (X.(body), F[X], =, @ primitives, Church numerals, Cons, PutStrln) / CPython WASI',
        'https://github.com/adam-mcdaniel/maroon-lang',
        [
            (_MAROON_CTRL_1, 'b\n8\n'),
            (_MAROON_CTRL_2, 'alpha\ngamma\nfound\nbaz bar baz\n'),
            (_MAROON_CTRL_3, '67\ncdef\n'),
        ],
        [
            'PutStrln["unclosed\n',
            'UnknownSymbol["ok"]\n',
        ],
    ),
    'greenlight84014': (
        'GreenLight',
        'GreenLight scripting language (fun/call, var/const/let, objects with >>, arrays, stdlib math/hash/JSON, print) / CPython WASI',
        'https://github.com/PrivateGER/GreenLight',
        [
            (_GREENLIGHT_CTRL_1, 'Hello, Reader\n65\n'),
            (_GREENLIGHT_CTRL_2, 'hello world\nhi!\n["key","nestedObject"]\n'),
            (
                _GREENLIGHT_CTRL_3,
                '1\n4\n10\n15\n1101\n'
                '3a6eb0790f39ac87c94f3856b2dd2c5d110e6811602261a9a923d3bb23adc8b7\n'
                'array\n',
            ),
        ],
        [
            'const x = 10;\nx = 20;\nprint(x);\n',
            'fun f(a) { print(a); }\nf(1);\n',
        ],
    ),
    'osclan84014': (
        'OSCLAN',
        'OSCLAN case-insensitive imperative language (.MODULE/DECLARE/INT/UINT/STRING/IF-THEN-ELSE/FOR/INCREMENT/PRINT/RET) / CPython WASI',
        'https://github.com/nedroden/OSCLAN',
        [
            (_OSCLAN_CTRL_1, 'HELLO WORLD!\n'),
            (_OSCLAN_CTRL_2, '720\n'),
            (_OSCLAN_CTRL_3, 'SUM=15\n14\n'),
        ],
        [
            '.MODULE "NOMAIN"\nDECLARE PRIVATE [UINT(4)]::HELPER()\n    PRINT "NO"\n    RET OK\nEND\n',
            '.MODULE "BADUINT"\nDECLARE PUBLIC [UINT(4)]::MAIN()\n    DECLARE [UINT(4)]X : 0\n    DECREMENT X\n    RET OK\nEND\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84014a.py', k], tests, ref)
