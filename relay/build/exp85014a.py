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


def emit_dock(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Dock wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'dock85014')


wrap = {
    'dock85014': emit_dock,
}


_DOCK_CTRL_1 = """\
def factorial(n){
    if(n <= 1){
        return 1
    }
    return n * factorial(n - 1)
}

for(i=1, 6){
    print(factorial(i))
}
"""

_DOCK_CTRL_2 = """\
print(-3 + 2 * 2^2)
print("ab" * 3)
print(not (1 == 2) and true)
x = 2
if(x == 1){
    print("one")
}
elif(x == 2){
    print("two")
}
else{
    print("many")
}
"""

_DOCK_CTRL_3 = """\
i = 0
while(i < 3){
    print(i)
    i = i + 1
}
for(c=0, "abc"){ print(c) }
for(x=1, [10, 20, 30]){ print(x) }
bias = 5
def addbias(v){
    res = v + bias
    bias = 99
    return res
}
print(addbias(10))
print(bias)
"""

_DOCK_CTRL_4 = """\
name = 'dock'
print(name + "!")
print(9 / 2)
print((3.5 > 2) or false)
"""


SPECS = {
    'dock85014': (
        'Dock',
        'Dock dynamically-scoped scripting language (def/return, if/elif/else, while/for, ^, string * int, lists, print) / CPython WASI',
        'https://github.com/Limpsss/Dock',
        [
            (_DOCK_CTRL_1, '1\n2\n6\n24\n120\n'),
            (_DOCK_CTRL_2, '5\nababab\ntrue\ntwo\n'),
            (_DOCK_CTRL_3, '0\n1\n2\na\nb\nc\n20\n30\n15\n5\n'),
            (_DOCK_CTRL_4, 'dock!\n4.5\ntrue\n'),
        ],
        [
            'print(1 == "1")\n',
            'x = 1 # comments are unsupported\nprint(x)\n',
            'x = 1;\nprint(x)\n',
            'my_var = 5\nprint(my_var)\n',
            'print(10 / 0)\n',
            'print(missing)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85014a.py', k], tests, ref)
