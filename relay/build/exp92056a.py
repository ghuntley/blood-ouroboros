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


def _escape_xmascript(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control character in Xmascript string: 0x{o:02x}')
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


def emit_xmascript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xmascript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'io_put ("' + _escape_xmascript(left) + D + _escape_xmascript(right) + '")\n'
    return _make_source(raw, prog, 'xmascript92056')


wrap = {
    'xmascript92056': emit_xmascript,
}


_XMAS_CTRL_1 = """\
# Arithmetic, compound assignments, strings, membership, and std.string
from std.string import to_string

a = 7
b = 3
sum_v = a + b
prod_v = a * b
pow_v = a ** b
div_v = a // b
rem_v = a % b

acc = 10
acc += 5
acc *= 2
acc -= 4
acc //= 3
acc %= 7

name = "John Snow"
greet = "Hello, " ++ name ++ "!"
has_no = "no" in name
no_z = "z" not in name

io_put (to_string(sum_v) ++ "|" ++ to_string(prod_v) ++ "|" ++ to_string(pow_v) ++ "|" ++ to_string(div_v) ++ "|" ++ to_string(rem_v) ++ "|" ++ to_string(acc))
io_put (greet ++ "|" ++ to_string(has_no) ++ "|" ++ to_string(no_z))
"""

_XMAS_CTRL_2 = """\
# Lambdas, recursion, match pattern matching, destructuring, and indexing
from std.string import to_string

map = \\func, list = match list: (
    x::xs -> func(x) :: map(func, xs),
    _ -> [],
)

squares = map(\\x = x ** 2, [1, 2, 3, 4, 5])
[p, q] = [10, 20]
head::tail = squares
safe_hit = squares @ 2
safe_miss = squares @? 99

io_put to_string(squares)
io_put (to_string(p + q) ++ "|" ++ to_string(head) ++ "|" ++ to_string(tail) ++ "|" ++ to_string(safe_hit) ++ "|" ++ to_string(safe_miss))
"""

_XMAS_CTRL_3 = """\
# Conditionals, boolean logic, pattern atoms, cons, and chained comparisons
from std.string import to_string

classify = \\n = if n % 2 == 0 then "even" else "odd"
check = \\x = (x >= 1) and (x <= 10) and (not (x == 5))

describe = \\v = match v: (
    -1 -> "neg-one",
    0 -> "zero",
    "hi" -> "greeting",
    [a, b] -> "pair:" ++ to_string(a + b),
    other -> "other:" ++ to_string(other),
)

lst = 0 :: [1, 2, 3]
ok = (1 < 3 <= 3) or False

io_put (classify(10) ++ "|" ++ classify(7) ++ "|" ++ to_string(check(4)) ++ "|" ++ to_string(check(5)) ++ "|" ++ to_string(ok))
io_put (describe(-1) ++ "|" ++ describe(0) ++ "|" ++ describe("hi") ++ "|" ++ describe([8, 9]) ++ "|" ++ describe(42))
io_put to_string(lst)
"""

_XMAS_CTRL_4 = """\
# String escapes, closures, right-associative power, string cons, and list concat
from std.string import to_string

esc = "row\\t1\\n\\"ok\\"\\'q\\'\\\\end"
io_put esc

make_adder = \\k = \\x = x + k
add5 = make_adder(5)
right_pow = 2 ** 3 ** 2
joined = [1, 2] ++ [3, 4]

first_char = \\s = match s: (
    c::rest -> c ++ ":" ++ rest,
    "" -> "empty",
)

io_put (to_string(add5(12)) ++ "|" ++ to_string(right_pow) ++ "|" ++ to_string(joined) ++ "|" ++ first_char("abc"))
"""


SPECS = {
    'xmascript92056': (
        'Xmascript',
        'Xmascript expression-based functional language (lambdas, closures, match patterns, list/cons destructuring, @/@? indexing, :: cons, ++ concat, if/then/else, in/not in, escapes, std.string.to_string, io_put) / CPython WASI',
        'https://github.com/BesserwisserErsterKlasse/Xmascript',
        [
            (_XMAS_CTRL_1, '10|21|343|2|1|1\nHello, John Snow!|True|True\n'),
            (_XMAS_CTRL_2, '[1, 4, 9, 16, 25]\n30|1|[4, 9, 16, 25]|9|None\n'),
            (_XMAS_CTRL_3, 'even|odd|True|False|True\nneg-one|zero|greeting|pair:17|other:42\n[0, 1, 2, 3]\n'),
            (_XMAS_CTRL_4, 'row\t1\n"ok"\'q\'\\end\n17|512|[1, 2, 3, 4]|a:bc\n'),
        ],
        [
            'error "boom"\n',
            'io_put ([1, 2] @ 5)\n',
            'x = 10 // 0\nio_put x\n',
            'io_put undefined_var\n',
            'match [1]: ( [a, b] -> io_put a )\n',
            'if 123 then io_put "a" else io_put "b"\n',
            's = "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {
    k: {
        'name': name,
        'desc': desc,
        'ref': ref,
        'vm': 'python',
        'args': ['-B', '/tools/exp92056a.py', k],
    }
    for k, (name, desc, ref, _, _) in SPECS.items()
}
tools = ['exp92056a.py', 'lang_xmascript.py']


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92056a.py', k], tests, ref)
