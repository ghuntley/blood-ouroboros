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


def emit_pyscriptzero(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pyscript-zero wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pyscriptzero91034')


wrap = {
    'pyscriptzero91034': emit_pyscriptzero,
}


_PYSCRIPT_CTRL_1 = """\
# Variables, arithmetic & strings, if/else
let x = 10
let name = "world"
print(x * 2 + 1)
print("Hello, " + name)

if (x > 5) {
    print("big")
} else {
    print("small")
}
"""

_PYSCRIPT_CTRL_2 = """\
# While loop & recursion
let i = 0
let sum = 0
while (i < 5) {
    sum = sum + i
    i = i + 1
}
print(sum)

fn fib(n) {
    if (n <= 1) { return n }
    return fib(n - 1) + fib(n - 2)
}
print(fib(10))
"""

_PYSCRIPT_CTRL_3 = """\
# Lexical closures with mutable captured state
fn make_counter(start) {
    let count = start
    fn inc() { count = count + 1; return count }
    return inc
}
let c1 = make_counter(0)
let c2 = make_counter(100)
print(c1())
print(c1())
print(c2())
print(c1())
"""

_PYSCRIPT_CTRL_4 = """\
# Lists, append, len, indexing, and string escapes
let nums = [1, 2, 3]
append(nums, 4)
append(nums, 9)
nums[1] = 20
print(nums[0])
print(nums[1])
print(len(nums))
print("A\\tB\\"C")
"""


SPECS = {
    'pyscriptzero91034': (
        'pyscript-zero',
        'PyScript Zero (let/=, # comments, arithmetic/string +, if/else, while, fn recursion & closures, lists/append/len/index, print) / CPython WASI',
        'https://github.com/hassankhan606/pyscript-zero',
        [
            (_PYSCRIPT_CTRL_1, '21\nHello, world\nbig\n'),
            (_PYSCRIPT_CTRL_2, '10\n55\n'),
            (_PYSCRIPT_CTRL_3, '1\n2\n101\n3\n'),
            (_PYSCRIPT_CTRL_4, '1\n20\n5\nA\tB"C\n'),
        ],
        [
            'let x = ;\nprint(x)\n',
            'print(missing_var)\n',
            'fn add2(a, b) { return a + b }\nprint(add2(1))\n',
            'let xs = [10, 20]\nprint(xs[5])\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91034a.py', k], tests, ref)
