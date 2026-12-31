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


def emit_sugarcpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import "stdio.h"\n\n'
        'int main()\n'
        '    printf("%s", "'
        + _escape_c_double(left)
        + D
        + _escape_c_double(right)
        + '")\n'
    )
    return _make_source(raw, prog, 'sugarcpp90018')


wrap = {
    'sugarcpp90018': emit_sugarcpp,
}


_SUGARCPP_CTRL_1 = """\
import "cstdio"
       "cstdlib"
       "vector"

using namespace std

int main()
    for i <- 1 to 9, j <- 1 to 9, i + j == 10, i < 4
        printf("%d+%d=%d;", i, j, i + j)

    a := [[1, 2], [3], [99], [4, 5], [6]]
    sum := 0
    for i <- 4 downto 0 by -1, i != 2, x <- a[i]
        sum += x
    printf("sum=%d;", sum)

    for i <- 1 to 10, i % 3 == 0, i => i * i
        printf("%d,", i)

    for i <- ["12", "21"], i => atoi(i), i => i * 2
        printf("%d,", i)

    grid: int[2, 2]
    grid[1, 1] = 77
    printf("g=%d\\n", grid[1, 1])
"""

_SUGARCPP_CTRL_2 = """\
import "iostream"
       "algorithm"
       "tuple"

using namespace std

int gcd(a: int, b: int) =
    | a == 0 => b
    | _      => gcd(b % a, a)

int step_sum(a: int, b: int) = a + b + k where
    k := a * b

tuple<T, T> sort<T>(a: T, b: T)
    return a < b ? (a, b) : (b, a)

int main()
    t := 0
    plus_ref := (x: int, y: int) --> x + y + t
    plus_val := (x: int, y: int) ==> x + y + t

    fx_ref := plus_ref(5)
    fx_val := plus_val(5)
    t = 10
    cout << fx_ref(3) << ":" << fx_val(3) << endl

    x, y := 18, 7
    (x, y) = sort(x, y)
    cout << x << "," << y << "," << (1 `max` 9 `max` 4) << endl
    cout << gcd(48, 18) << "," << step_sum(3, 4) << endl
"""

_SUGARCPP_CTRL_3 = """\
import "stdio.h"

void run_defer(flag: bool)
    printf("1")
    defer printf("-d1")
    if true
        printf("-2")
        defer printf("-d2")
        if flag
            printf("-3")
            defer printf("-d3")
            return
    printf("-4")

void boom()
    printf("try:")
    defer printf("skip:")
    finally printf("fin:")
    throw(99)

int main()
    run_defer(true)
    printf("|")
    try
        boom()
    catch e: int
        printf("caught=%d|", e)

    n := 5
    printf("ok") if 1 <= n <= 10 and not (n is 4) and (n isnt 9)
    arr: int[5]
    arr[i] = i * 3 if i % 2 == 0 for i <- [1, 2, 3, 4]
    val := nullptr
    val ?= 42
    printf("|%d,%d\\n", arr[4], val ? 0)
"""

_SUGARCPP_CTRL_4 = """\
import "stdio.h"
       "vector"

[FlagAttribute]
enum MyFlags = None | Read | Write | Exec

[ToString]
enum Day = Sunday | Monday | Tuesday

case class Expr
case class Number<T>(value: T): Expr

class Point
    x, y := 0

    Point(px: int, py: int)
        @x = px
        @y = py

    [static]
    int sum(p: Point&) = p.x + p.y

int main()
    d := Tuesday
    num := Number(15)
    pt := Point(4, 9)
    evens := [i * i for i <- 1 to 10, (i & 1) is 0, (i % 3) is 0] : vector<int>

    code := '1'
    switch code
        when '0'
            printf("zero")
        when '1', '2'
            printf("one_two")
        else
            printf("other")

    snippet := @\"\"\"
    A
    B
    \"\"\"
    printf("|%s|%d|%s|%d|%d|%d", d @ToString(), Write | Exec, num.GetType(), Point::sum(pt), evens[0], len(snippet))
"""


SPECS = {
    'sugarcpp90018': (
        'SugarCpp',
        'SugarCpp indentation-based C++11-targeted language (import, :=/typed decls, for/downto/by/filters/maps, suffix if/while/until/for, switch/when, implicit | switch, where, defer/finally, try/catch/throw, curried -->/==> lambdas, list comprehensions, case class, enum FlagAttribute/ToString, infix `fn`, is/isnt/not/and/or, ?/?=, chained comparisons, printf/cout) / CPython WASI',
        'https://github.com/curimit/SugarCpp',
        [
            (_SUGARCPP_CTRL_1, '1+9=10;2+8=10;3+7=10;sum=21;9,36,81,24,42,g=77\n'),
            (_SUGARCPP_CTRL_2, '18:8\n7,18,9\n6,19\n'),
            (_SUGARCPP_CTRL_3, '1-2-3-d3-d2-d1|try:fin:caught=99|ok|12,42\n'),
            (_SUGARCPP_CTRL_4, 'one_two|Tuesday|6|Number|13|36|5'),
        ],
        [
            'int main()\n    printf("%d", missing_var)\n',
            'int helper()\n    return 1\n',
            'int main()\n    throw(5)\n',
            'int main()\n    x := 10 / 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90018a.py', k], tests, ref)
