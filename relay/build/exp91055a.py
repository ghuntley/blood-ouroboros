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


def emit_dixlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DixLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'WRITE("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'dixlang91055')


def emit_cebra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cebra91055')


wrap = {
    'dixlang91055': emit_dixlang,
    'cebra91055': emit_cebra,
}


_DIXLANG_CTRL_1 = """\
~ Functions, recursion, and string concatenation
FN greet(name) -> "Hello, " + name
WRITE(greet("Alice"))

FN fib(n)
    IF n <= 1 THEN RET n
    RET fib(n - 1) + fib(n - 2)
END
WRITE("Fib(10)=" + fib(10))
"""

_DIXLANG_CTRL_2 = """\
~ Loops, CONT, BR, and inline VAR
WRITE((VAR a = 5) + (VAR b = 2) * 3)

FOR i = 1 TO 8 THEN
    IF i == 3 THEN
        CONT
    EIF i == 6 THEN
        BR
    END
    WRITE(i)
END

FOR j = 6 TO 0 STEP -2 THEN
    WRITE("step=" + j)
END
"""

_DIXLANG_CTRL_3 = """\
~ Lists, built-ins, and WHILE loop
VAR nums = [1, 2, 3]
APPEND(nums, 4)
EXTEND(nums, [5, 6])
VAR popped = POP(nums, 1)
WRITE(popped)
WRITE(nums)
WRITE("len=" + LENGTH(nums))
WRITE(IS_LIST(nums))
WRITE(IS_NUM(popped))
WRITE(IS_STR("ok"))

VAR c = 3
WHILE c > 0 THEN
    WRITE("c=" + c)
    VAR c = c - 1
END
"""

_DIXLANG_CTRL_4 = """\
~ Single-line IF/EIF/ELSE, WRITE_RET, power, and type predicates
FN classify(x)
    IF x < 0 THEN WRITE("neg") EIF x == 0 THEN WRITE("zero") ELSE WRITE("pos")
END
classify(-4)
classify(0)
classify(9)

VAR echoed = WRITE_RET("p=" + (2 ^ 5))
WRITE(IS_FN(classify))
WRITE(IS_STR(echoed))
"""


_CEBRA_CTRL_1 = """\
// Recursive Fibonacci defined after top-level call
result := fib(10)
print("fib(10)=" + result as string + "\\n")

fib :: (i: int) -> (int) {
    if i < 2 {
        -> i
    }
    -> fib(i - 1) + fib(i - 2)
}
"""

_CEBRA_CTRL_2 = """\
// Structs, List<T>, and Stack operations
Stack :: struct {
    values: List<string> = List<string>()
    count: int = 0
}

push :: (s: Stack, n: string) -> () {
    s.values[s.count] = n
    s.count = s.count + 1
}

pop :: (s: Stack) -> (string) {
    ret: string = s.values[s.count - 1]
    s.count = s.count - 1
    -> ret
}

st := Stack()
push(st, "one")
push(st, "two")
push(st, "three")

while st.count > 0 {
    print(pop(st) + "\\n")
}
"""

_CEBRA_CTRL_3 = """\
// Multi-return functions, for-loop, and when-is switch
sum_and_diff :: (a: int, b: int) -> (int, int) {
    -> a + b, a - b
}

s, d := sum_and_diff(11, 4)
print(s as string + "," + d as string + "\\n")

for i: int = 0, i < 5, i = i + 1 {
    when i {
        is 1 {
            print("one ")
        }
        is 3 {
            print("three ")
        }
        else {
            print(i as string + " ")
        }
    }
}
print("\\n")
"""

_CEBRA_CTRL_4 = """\
// Struct field mutation, nil, booleans, and else-if
Coord :: struct {
    x: int = 1
    y: int = 2
}

c := Coord()
c.x = 25
c.y = c.x + 5
empty: Coord = nil
flag: bool = (c.y == 30) && !(empty != nil)

if flag {
    print("ok:" + c.y as string + "\\n")
} else if c.x > 0 {
    print("pos\\n")
} else {
    print("no\\n")
}
"""


SPECS = {
    'dixlang91055': (
        'DixLang',
        'DixLang BASIC-inspired interpreted language (VAR, FN/->/RET, IF/EIF/ELIF/ELSE/END, FOR/TO/STEP, WHILE, CONT/BR, lists, WRITE/WRITE_RET) / CPython WASI',
        'https://github.com/sedfarouk/DixLang',
        [
            (_DIXLANG_CTRL_1, 'Hello, Alice\nFib(10)=55\n'),
            (_DIXLANG_CTRL_2, '11\n1\n2\n4\n5\nstep=6\nstep=4\nstep=2\n'),
            (_DIXLANG_CTRL_3, '2\n[1, 3, 4, 5, 6]\nlen=5\n1\n1\n1\nc=3\nc=2\nc=1\n'),
            (_DIXLANG_CTRL_4, 'neg\nzero\npos\np=32\n1\n1\n'),
        ],
        [
            'WRITE(1 / 0)\n',
            'WRITE(missing_var)\n',
            'IF 1 < 2 THEN\n    WRITE("unclosed")\n',
        ],
    ),
    'cebra91055': (
        'cebra',
        'Cebra typed/inferred scripting language (:: struct/fn, :=, multi-return, if/else/while/for/when-is, List<T>, as string, print) / CPython WASI',
        'https://github.com/tbui468/cebra',
        [
            (_CEBRA_CTRL_1, 'fib(10)=55\n'),
            (_CEBRA_CTRL_2, 'three\ntwo\none\n'),
            (_CEBRA_CTRL_3, '15,7\n0 one 2 three 4 \n'),
            (_CEBRA_CTRL_4, 'ok:30\n'),
        ],
        [
            'x := 1 / 0\n',
            'print(undefined_sym)\n',
            'if 42 { print("bad") }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91055a.py', k], tests, ref)
