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


def _escape_pigpl_dq(s):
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
        elif o < 32 or o >= 127:
            raise ValueError(f'Unsupported control/non-ASCII character in PiGPL string: 0x{o:02x}')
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


def emit_pigpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PiGPL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = []
    if left:
        parts.append('"' + _escape_pigpl_dq(left) + '"')
    parts.append('"' + D + '"')
    if right:
        parts.append('"' + _escape_pigpl_dq(right) + '"')
    prog = 'print(' + ' + '.join(parts) + ')\n'
    return _make_source(raw, prog, 'pigpl92059')


wrap = {
    'pigpl92059': emit_pigpl,
}


_PIGPL_CTRL_1 = """\
# Typed variables, arithmetic, truncating vs float div, remainder sign, if/elif/else, logic
let a: int = 7
let b: int = 2
let f: float = 2.0
let ok: bool = true
print(2 + 3 * 4)
print(a / b)
print(a / 2.0)
print(-7 % 3)
print(f)
let score: int = 75
if score >= 90 and ok {
    print("A")
} elif score >= 70 or not ok {
    print("B")
} else {
    print("C")
}
"""

_PIGPL_CTRL_2 = """\
# Functions, forward/mutual calls, global visibility, while loop
let total: int = 10

print(is_even(6))

fn add_to_total(delta: int) {
    total = total + delta
}

fn is_even(n: int) -> bool {
    if n == 0 {
        return true
    }
    return is_odd(n - 1)
}

fn is_odd(n: int) -> bool {
    if n == 0 {
        return false
    }
    return is_even(n - 1)
}

fn fact(n: int) -> int {
    if n <= 1 {
        return 1
    }
    return n * fact(n - 1)
}

let k: int = 3
while k > 0 {
    add_to_total(k)
    k = k - 1
}
print(total)
print(fact(5))
"""

_PIGPL_CTRL_3 = """\
# Lists (value semantics, indexing, nested list division -> float) and for loops
let xs: list = [10, 20, 30]
let ys: list = xs
ys[1] = 99
print(xs)
print(ys)
print([1, 2] == [1, 2])
let m: list = [[1, 2], [5, 6]]
print(m[1][0] / 2)
let sum: int = 0
for i in 5 {
    sum = sum + i
}
print(sum)
let acc: string = ""
for c in "abc" {
    acc = acc + c + "-"
}
print(acc)
"""

_PIGPL_CTRL_4 = """\
# Strings, escapes, concatenation, input(), and empty list
let s: string = "a\\tb\\n\\"ok\\"\\\\end"
print(s)
let empty: string = input()
print(empty == "")
let nums: list = []
print(nums)
"""


SPECS = {
    'pigpl92059': (
        'PiGPL',
        'Python-inspired General Purpose Language (typed let/assign, int/float/bool/string/list value semantics, \\n/\\t/\\"/\\\\ escapes, truncating int / & sign-preserving %, if/elif/else, while, for-in int/list/string, top-level fn with return-path & global-visibility checks, print/input) / CPython WASI',
        'https://github.com/R-PAl-AIhub/PiGPL',
        [
            (_PIGPL_CTRL_1, '14\n3\n3.5\n-1\n2\nB\n'),
            (_PIGPL_CTRL_2, 'true\n16\n120\n'),
            (_PIGPL_CTRL_3, '[10, 20, 30]\n[10, 99, 30]\ntrue\n2.5\n10\na-b-c-\n'),
            (_PIGPL_CTRL_4, 'a\tb\n"ok"\\end\ntrue\n[]\n'),
        ],
        [
            'print(!true)\n',
            'let x: int = 1.5\nprint(x)\n',
            'let xs: list = [1, 2]\nprint(xs[5])\n',
            'fn bad_ret(a: int) -> int {\n    if a > 0 {\n        return 1\n    }\n}\nprint(bad_ret(1))\n',
            'print(10 / 0)\n',
            'let m: list = [[1, 2], [3, 4]]\nm[0][1] = 5\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'pigpl92059': ['/tools/exp92059a.py', '/tools/lang_pigpl.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92059a.py', k], tests, ref)
