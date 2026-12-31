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


def _escape_dq(s):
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


def emit_postc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PostC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_dq(left) + D + _escape_dq(right) + '" print\n'
    return _make_source(raw, prog, 'postc92031')


def emit_shake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import (\n'
        '    io "std/io"\n'
        ')\n\n'
        '(entry)\n'
        'Main() {\n'
        '    io.Print("' + _escape_dq(left) + D + _escape_dq(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'shake92031')


wrap = {
    'postc92031': emit_postc,
    'shake92031': emit_shake,
}


_POSTC_CTRL_1 = """\
# Recursive Fibonacci and stack arithmetic
:fib 1 param
  dup 2 < if
  else
    dup 1 - fib
    swap 2 - fib
    +
  ;
;

:add2 2 param
  +
;

10 fib print
5 3 4 + * print
5 3 add2 square print
"""

_POSTC_CTRL_2 = """\
# Arrays and dictionaries
5 create_array
42 0 store_array
17 1 store_array
99 2 store_array
0 load_array print
2 load_array print
array_length print

create_dict
"name" "PostC" store_dict
"version" "1.0" store_dict
"name" load_dict print
"turing_complete" dict_has_key print
"name" dict_has_key print
dict_length print
"""

_POSTC_CTRL_3 = """\
# String builtins and bindings
let greeting "Hello "
var target "World!"
greeting target string_concat print
"Hello World!" string_length print
"Hello World!" 6 5 string_substring print
"Hello World!" "World" string_indexof print
var target "PostC"
target print
"""

_POSTC_CTRL_4 = """\
# Loops (for/while), stack ops (over/rot), and logic helpers
1 2 3 rot print print print
10 20 over + + print
0 4 for
  10 +
;
print

3 dup 0 > while
  dup print
  1 - dup 0 >
;
drop

true 100 200 if_else print
false 100 200 if_else print
"""


_SHAKE_CTRL_1 = """\
import (
    "std/math"
    io "std/io"
)

x = 10
y: int = 4
z: int

IsEvenV1(n: int): bool: n % 2 == 0
IsEvenV2(n: int): bool n % 2 == 0

CheckIsEven(a: int, b: int): int {
    r1: int = if IsEvenV1(a) == {
        true: a + b
        false: {
            return 2 * a + Pow(b, 2)
        }
    }
    r2: int = if IsEvenV2(b) == {
        true: b
        false: 2 * b
    }
    return r1 + r2
}

(entry)
Main() {
    io.Print("Result: ", CheckIsEven(x, y), "|", z, "\\n")
}
"""

_SHAKE_CTRL_2 = """\
import (
    io "std/io"
)

struct Person {
    Age: int: if Age > 18
    Name: string: if Age > 32 && Name.len > 2 || Name.len > 10
    pub Job: string
}

(p: Person) Hello(): string {
    return StringFormat("Hello: %", p.Name)
}

(entry) MainProg() {
    p1, err1 = Person {
        Age = 12
        Name = "S"
        Job = "Student"
    }
    p2, err2 = Person {
        Age = 35
        Name = "Ada"
        Job = "Engineer"
    }
    p3: Person
    code1 = if err1 == {
        empty: 0
        else: -1
    }
    code2 = if err2 == {
        empty: 0
        else: -1
    }
    io.Print(p1.Job, "|", code1, "|", p2.Hello(), "|", code2, "|", p3, "\\n")
}
"""

_SHAKE_CTRL_3 = """\
import (
    io "std/io"
)

classify(n: int): string {
    a = if n {
        == 0: "zero"
        >= 10: "large"
        else: "small"
    }
    b = if {
        n < 0: "neg"
        n == 5: "five"
        else: "other"
    }
    c = if n > 0 {
        true: "pos"
        false { return "nonpos" }
    }
    return a + ":" + b + ":" + c
}

(entry) Main() {
    io.Print(classify(0), "|", classify(5), "|", classify(12), "\\n")
}
"""

_SHAKE_CTRL_4 = """\
import (
    io "std/io"
)

export (
    Fib
    Fib as Fibonacci
)

Fib(n: int): int {
    return if n <= 1 {
        true: n
        false: Fib(n - 1) + Fib(n - 2)
    }
}

(entry) Main() {
    s1 = {}
    s2 = { return 42 }
    s3 = if true { return 7 }
    io.Print(s1, "|", s2, "|", s3, "|", Fib(8), "\\n")
}
"""


SPECS = {
    'postc92031': (
        'postc',
        'PostC RPN stack-based language (# comments, int/float/string/bool/array/dict, let/var, :fn N param, if/else, while/for, stack & stdlib ops, print stdout) / CPython WASI',
        'https://github.com/divsmith/postc',
        [
            (_POSTC_CTRL_1, '55\n35\n64\n'),
            (_POSTC_CTRL_2, '42\n99\n5\nPostC\nfalse\ntrue\n2\n'),
            (_POSTC_CTRL_3, 'Hello World!\n12\nWorld\n6\nPostC\n'),
            (_POSTC_CTRL_4, '1\n3\n2\n40\n40\n3\n2\n1\n100\n200\n'),
        ],
        [
            '+\n',
            'let x 1\nlet x 2\n',
            '"unclosed print\n',
            '10 0 / print\n',
        ],
    ),
    'shake92031': (
        'shake',
        'Shake Go-hosted language (value-returning scopes, 5-form if, inline/method/(entry) functions, constrained structs with pub fields, StringFormat, .len, io.Print stdout) / CPython WASI',
        'https://github.com/ShakedGold/shake',
        [
            (_SHAKE_CTRL_1, 'Result: 18|0\n'),
            (_SHAKE_CTRL_2, 'Student|-1|Hello: Ada|0|empty\n'),
            (_SHAKE_CTRL_3, 'zero:other:nonpos|small:five:pos|large:other:pos\n'),
            (_SHAKE_CTRL_4, 'empty|42|7|21\n'),
        ],
        [
            'import ( io "std/io" )\n(entry) Main() { io.Print(missing_ident) }\n',
            'struct P { Age: int: if Age > 18\n pub Job: string }\n(entry) Main() { p, _ = P { Age = 10, Job = "x" }\n p.Age }\n',
            '(entry) Main() { x = "unclosed }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp920_a31_exp92031a.py', k], tests, ref)
