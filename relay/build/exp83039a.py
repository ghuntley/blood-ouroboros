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


def emit_cub(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cub wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cub83039')


def emit_minima(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'extern print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'minima83039')


wrap = {
    'cub83039': emit_cub,
    'minima83039': emit_minima,
}


# --- Positive controls & negative checks ---

_CUB_CTRL_1 = """\
// Recursive factorial & do-times loop (from spec examples)
func factorial(x) returns {
    if x > 1 {
        return x * factorial(x - 1)
    }
    return 1
}
a = factorial(5)
print(a)

p = 1
n = 10
do n times {
    p += p
}
print(p)
"""

_CUB_CTRL_2 = """\
// Nested functions, power operator, repeat-while, and string concatenation
func make_pow_label(base, exp) returns {
    func pow_val(b, e) returns {
        return b ^ e
    }
    res = pow_val(base, exp)
    if res == 81 {
        return "nine_sq"
    } else if res > 10 {
        return "large"
    } else {
        return "small"
    }
}
print("tag=" + make_pow_label(3, 4))

k = 0
repeat {
    k += 1
} while k < 3
print(k)
"""

_CUB_CTRL_3 = """\
// Arrays, structs, for-in, while, break/continue
struct Pair { x, y }
pt = Pair(10, 20)
pt.x += 5
nums = [1, 2, 3, 4, 5]
sum = 0
for v in nums {
    if v == 2 {
        continue
    }
    if v == 5 {
        break
    }
    sum += v
}
print(pt.x + pt.y)
print(sum)
"""

_CUB_CTRL_4 = """\
// C-style for loop and boolean logic
acc = 0
for i = 1; i <= 6; i += 1 {
    if i % 2 == 0 && !(i == 4) {
        acc += i
    }
}
print(acc)
print(true || false)
"""

_MINIMA_CTRL_1 = """\
// Count down with dec (from spec example)
set i to 5
while dec i {
    extern printl(i)
}
"""

_MINIMA_CTRL_2 = """\
// FizzBuzz with inc and if/elif/else (from spec example, 1..15)
set i to 0
while inc i <= 15 {
    if i % 15 == 0 {
        extern print("fizzbuzz")
    }
    elif i % 5 == 0 {
        extern print("fizz")
    }
    elif i % 3 == 0 {
        extern print("buzz")
    }
    else {
        extern print(i)
    }
    extern printl
}
"""

_MINIMA_CTRL_3 = """\
// Recursive Fibonacci and Factorial (from spec examples)
proc fib(n) {
    if n <= 1 {
        return n
    }
    return goproc fib(n - 1) + goproc fib(n - 2)
}

proc fact(n) {
    if n {
        return n * goproc fact(n - 1)
    }
    return 1
}

extern print(goproc fib(10))
extern print(",")
extern printl(goproc fact(12))
"""

_MINIMA_CTRL_4 = """\
// String concatenation, while break/continue, and boolean operators
set k to 0
set sum to 0
while inc k <= 7 {
    if k == 3 {
        continue
    }
    if k == 6 {
        break
    }
    set sum to sum + k
}
extern print("sum=" + "ok:")
extern printl(sum)
"""


SPECS = {
    'cub83039': (
        'cub',
        'Swift-inspired dynamic scripting language (func/returns/do-times/repeat-while/for/structs/arrays/print) / CPython WASI',
        'https://github.com/louisdh/cub',
        [
            (_CUB_CTRL_1, '120\n1024\n'),
            (_CUB_CTRL_2, 'tag=nine_sq\n3\n'),
            (_CUB_CTRL_3, '35\n8\n'),
            (_CUB_CTRL_4, '8\ntrue\n'),
        ],
        [
            'print(unknown_var)\n',
            'func f(x) { return x }\nprint(f(1))\n',
            'print(10 / 0)\n',
            'break\n',
        ],
    ),
    'minima83039': (
        'minima',
        'Bytecode-interpreted imperative scripting language (set-to/inc/dec/while/if-elif-else/proc-goproc/extern print+printl) / CPython WASI',
        'https://github.com/TheRealMichaelWang/minima',
        [
            (_MINIMA_CTRL_1, '4\n3\n2\n1\n'),
            (
                _MINIMA_CTRL_2,
                '1\n2\nbuzz\n4\nfizz\nbuzz\n7\n8\nbuzz\nfizz\n11\nbuzz\n13\n14\nfizzbuzz\n',
            ),
            (_MINIMA_CTRL_3, '55,479001600\n'),
            (_MINIMA_CTRL_4, 'sum=ok:12\n'),
        ],
        [
            'extern print(missing_var)\n',
            'set x 10\nextern print(x)\n',
            'extern print(10 / 0)\n',
            'proc f(a) { return a }\nextern print(goproc f(1, 2))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83039a.py', k], tests, ref)
