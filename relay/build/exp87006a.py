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


def emit_pimacs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '%princ("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pimacs87006')


wrap = {
    'pimacs87006': emit_pimacs,
}


# --- Positive controls & negative checks ---

_PIM_CTRL_1 = """\
# Variables, constants, conditionals, and Elisp message
var x: Int
x = 1
let delta = 4
x = x + delta
if x > 0:
    print("x is positive")
elif x < 0:
    print("x is negative")
else:
    print("x is zero")
%message("Hello, world!")
"""

_PIM_CTRL_2 = """\
# Typed recursive functions and generic template functions
fun fact(n: Int) -> Int:
    if n <= 1:
        return 1
    return n * fact(n - 1)

fun pick[T](x: T, y: T) -> T:
    return x

var f: Int = fact(5)
var p: Int = pick[Int](42, 99)
%message("fact=%d pick=%d", f, p)
"""

_PIM_CTRL_3 = """\
# Classes, methods, field mutation, and %princ
class Point:
    var x: Int
    var y: Int

    fun __init__(self, x: Int, y: Int):
        self.x = x
        self.y = y

    fun move(self, dx: Int, dy: Int):
        self.x += dx
        self.y += dy

var p = Point(1, 2)
p.move(3, 4)
%princ(%format("pt=(%d,%d)\\n", p.x, p.y))
"""

_PIM_CTRL_4 = """\
# Generic class wrapper over Emacs Lisp hash-table and hyphenated identifiers
class hash-table[K, V]:
    var tbl: Lisp

    fun __init__(self, raw: Lisp):
        self.tbl = raw

    fun __getitem__(self, key: K) -> V:
        return %gethash(key, self.tbl)

    fun __setitem__(self, key: K, value: V):
        %puthash(key, value, self.tbl)

    fun __contains__(self, key: K) -> bool:
        return %not(%eq(%gethash(key, self.tbl, %'no-value), %'no-value))

fun hash-table[K, V]() -> hash-table[K, V]:
    return hash-table(%make-hash-table(%:test, %'equal))

var my-buffer-name = %buffer-name()
var ht = hash-table()
ht["alpha"] = 99
%message("buf=%s has_a=%s has_b=%s val=%d", my-buffer-name, "alpha" in ht, "beta" in ht, ht["alpha"])
"""


SPECS = {
    'pimacs87006': (
        'pimacs',
        'Pimacs statically-typed Python/Swift-inspired language transpiling to Emacs Lisp (var/let, fun with generics [T], class/fields/__init__/methods, if/elif/else, %symbol elisp interop, print, # comments) / CPython WASI',
        'https://github.com/Superjomn/pimacs',
        [
            (_PIM_CTRL_1, 'x is positive\nHello, world!\n'),
            (_PIM_CTRL_2, 'fact=120 pick=42\n'),
            (_PIM_CTRL_3, 'pt=(4,6)\n'),
            (_PIM_CTRL_4, 'buf=*scratch* has_a=t has_b=nil val=99\n'),
        ],
        [
            'let c = 1\nc = 2\n',
            'var x: Int = "oops"\n',
            'print(undefined_var)\n',
            'fun bad(a: Int) -> Int:\n    return "not_int"\nbad(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87006a.py', k], tests, ref)
