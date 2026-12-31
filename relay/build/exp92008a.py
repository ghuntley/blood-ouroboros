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


def _escape_xper(s):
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
        elif c == '\r':
            out.append('\\r')
        elif o < 32 or o == 127:
            raise ValueError(f'Xper string cannot encode control byte 0x{o:02x}')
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


def emit_xper(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Xper wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_xper(left) + D + _escape_xper(right) + '")\n'
    return _make_source(raw, prog, 'xper92008')


wrap = {
    'xper92008': emit_xper,
}


_XPER_CTRL_1 = """\
~ lifetimes, refs, shifting, number names, and math
a = 3
a{2} = 2
a{1} = 1
print(&a)
print(a; a; a; a; a; a)

x = 10
y &= x
x++
print(x; y)

p = 1
q = 2
p -> q -> p
print(p; q)

c := one + two
print(c; math("abs"; -7))
"""

_XPER_CTRL_2 = """\
~ closures, recursion, blocks, ranges, and list ops
fib = (n) => n < 2 ? n : fib(n - 1) + fib(n - 2)
print(8 * {2 + 3}; fib(7))

r = ..5
3 >> r
head = <<r
print(head)
log(r)

acc = 0
for (num of ..=4) {
    acc = acc + num
}
print(acc)
"""

_XPER_CTRL_3 = """\
~ control carry break#, while break, continue, and unsign
k = 3
for (,,) {
    k <= 0 ? break# : k--
    print(k)
}

w = 2
while (true) {
    w <= 0 ? break : {
        print(w)
        w--
    }
}

res = {
    print("before")
    break
    print("after")
}
print(res)

t = 42;
*t
print({ 1 + 1; })
"""

_XPER_CTRL_4 = """\
~ characters, char-list strings, comma floats, and classic for loop
s = "hi" + [@!; @\t]
print(s[0]; s[2]; s)
print(0,5 + 1,25)

sum = 0
for (i = 1; i <= 4; i++) {
    sum = sum + i
}
print(sum)
"""


SPECS = {
    'xper92008': (
        'Xper',
        'Xper expression-based esoteric language (~ comments, {} blocks, ;/null, comma floats, number names, =/:=/&=/*a, 10-var limit, {N} lifetimes, -> shifting, @c chars & "..." char-list strings, .. ranges, >>/<< list push/pop, ?:, while/for loops, break#/continue, => closures, print/log) / CPython WASI',
        'https://github.com/Mouthless-Stoat/Xper',
        [
            (_XPER_CTRL_1, '1\n1 2 2 3 3 3\n11 11\n2 1\n3 7\n'),
            (_XPER_CTRL_2, '40 13\n0\n[1; 2; 3; 4; 3]\n10\n'),
            (_XPER_CTRL_3, '2\n1\n0\n2\n1\nbefore\nnull\nnull\n'),
            (_XPER_CTRL_4, 'h ! hi!\t\n1,75\n10\n'),
        ],
        [
            'a := 10\na = 11\nprint(a)\n',
            'a = 1; b = 2; c = 3; d = 4; e = 5; f = 6; g = 7; h = 8; i = 9; j = 10; k = 11\nprint(k)\n',
            'print(missing_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92008a.py', k], tests, ref)
