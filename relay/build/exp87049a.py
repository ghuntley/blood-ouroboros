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


def _escape_bodhi_str(s):
    for ch in s:
        o = ord(ch)
        if ch not in ('\n', '\t') and (o < 32 or o == 127):
            raise ValueError(f'Unsupported control char 0x{o:02x} in Bodhi string')
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\t', '\\t')
    )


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


def emit_bodhi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bodhi-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_bodhi_str(left) + D + _escape_bodhi_str(right) + '")\n'
    return _make_source(raw, prog, 'bodhi87049')


wrap = {
    'bodhi87049': emit_bodhi,
}


# --- Positive controls & negative checks ---

_BODHI_CTRL_1 = """\
let name = "Bodhi"
let sum = 1 + 2
let product = 3 * 4
let result = (10 - 5) / 2
let rem = 17 % 5
let half = .5
let five = 5.
print("Hello, " + name + "!")
print(sum)
print(product)
print(result)
print(rem)
print(half + five)
print("line1\\n\\t\\"quote\\"\\\\end")
"""

_BODHI_CTRL_2 = """\
let x = 42
let flag = true
let empty = nil
let is_valid = x > 0 and x < 100
let ready = not false
if x < 0:
    print("negative")
elif x == 0:
    print("zero")
else:
    if is_valid and ready:
        print("positive-valid")
    else:
        print("invalid")
if empty == nil and flag != false:
    print(empty)
    print(flag)
"""

_BODHI_CTRL_3 = """\
for i in 1..6:
    if i % 2 == 0:
        print("even")
    else:
        print(i)
"""

_BODHI_CTRL_4 = """\
let a = 10
let b = 3
if a <= 10 and (b >= 4 or not (a == b)):
    for k in 0..3:
        let a = k * 10 + b
        print(a)
print(a)
"""


SPECS = {
    'bodhi87049': (
        'bodhi-lang',
        'Python-indentation educational language (let, int/float .5/5., strings with escapes, true/false/nil, arithmetic/comparisons/and/or/not, .. range, if/elif/else, for..in, print) / CPython WASI',
        'https://github.com/teddyaryono/bodhi-lang',
        [
            (
                _BODHI_CTRL_1,
                'Hello, Bodhi!\n3\n12\n2.5\n2\n5.5\nline1\n\t"quote"\\end\n',
            ),
            (
                _BODHI_CTRL_2,
                'positive-valid\nnil\ntrue\n',
            ),
            (
                _BODHI_CTRL_3,
                '1\neven\n3\neven\n5\n',
            ),
            (
                _BODHI_CTRL_4,
                '3\n13\n23\n10\n',
            ),
        ],
        [
            'if true:\nprint("missing indent")\n',
            'let x = 5\nprint(missing_var)\n',
            'let s = "unterminated\n',
            'let x = 5\nx = 6\n',
            'print(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87049a.py', k], tests, ref)
