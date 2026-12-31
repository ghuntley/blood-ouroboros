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


def _encode_zandp_segment(s):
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
            out.append(f'" + chr({o}) + "')
        else:
            out.append(c)
    return ''.join(out)


def emit_zandp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ZandP wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _encode_zandp_segment(left) + D + _encode_zandp_segment(right) + '")\n'
    return _make_source(raw, prog, 'zandp88028')


wrap = {
    'zandp88028': emit_zandp,
}

_ZANDP_CTRL_1 = """# Arithmetic, truncating / and %, globals, else-if, short-circuit logic
a = -7
b = 2
print(a / b)
print(a % b)
print(unset_global + 5)

def classify(n):
    if n < 0:
        return "neg"
    else if n == 0:
        return "zero"
    else:
        return "pos"

print(classify(-3))
print(classify(0))
print(classify(9))
if (True and not False) or (1 / 0 == 0):
    print("logic_ok")
"""

_ZANDP_CTRL_2 = """def fact(n):
    if n <= 1:
        return 1
    return n * fact(n - 1)

def fib(n):
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)

print(fact(6))
print(fib(10))

acc = 0
for i in range(1, 12):
    if i % 3 == 0:
        continue
    if i > 8:
        break
    acc += i
print(acc)

k = 3
res = 1
while k > 0:
    res *= 2
    k -= 1
print(res)
"""

_ZANDP_CTRL_3 = """xs = [10, 20]
append(xs, 30)
xs[1] = 25
top = pop(xs)
print(top)
print(len(xs))
print(xs[0] + xs[1])

d = {"b": 2, "a": 5}
d["c"] = 9
keys = ""
for k in d:
    keys += k
print(keys)
print(has(d, "a"))
print(has(d, "z"))

s = "ZandP"
print(substr(s, 1, 10))
print(ord("A"))
print(chr(90) + str(int("42") + 8))
"""

SPECS = {
    'zandp88028': (
        'zandp',
        'ZandP Python-syntax compiled language (4-space blocks, # comments, 64-bit ints, truncating /, sign-preserving %, text escapes/substr/ord/chr, lists, insertion-ordered dicts, if/else if/else, while, for-range, top-level def recursion, print) / CPython WASI',
        'https://github.com/ZandrixLabs/zandp',
        [
            (_ZANDP_CTRL_1, '-3\n-1\n5\nneg\nzero\npos\nlogic_ok\n'),
            (_ZANDP_CTRL_2, '720\n55\n27\n8\n'),
            (_ZANDP_CTRL_3, '30\n2\n35\nbac\n1\n0\nandP\n65\nZ50\n'),
            (
                emit_zandp('a"b\\c\td\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\td\nZ\n',
            ),
        ],
        [
            'print(10 / 0)\n',
            'if 1:\n  print(1)\n',
            'def f():\n    return x\nprint(f())\n',
            'print(f())\ndef f():\n    return 1\n',
            'print("bad\\q")\n',
            'abcdefghijklmnop = 1\nprint(1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88028a.py', k], tests, ref)
