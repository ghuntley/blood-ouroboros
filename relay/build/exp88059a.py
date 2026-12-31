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


def emit_etcetera(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('etcetera wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'etcetera88059')


wrap = {
    'etcetera88059': emit_etcetera,
}


# --- Positive controls & negative checks ---

_ETCETERA_CTRL_1 = """\
! Single line comment
!! Multiline comment
   from Etcetera README !!

a: int = 5
b = 10.5
b = 1.5
sum = $a + $b
print "Sum: " + sum

if a > b then
    print a + " is bigger than " + b
else
    print b + " is bigger than " + a
end if
"""

_ETCETERA_CTRL_2 = """\
! Inclusive loop, arithmetic precedence, floor division, modulo, and comparisons
acc: int = 0
loop from 1 to 5 in i
    if i % 2 == 0 then
        acc = $acc + $i * 10
    else
        acc = $acc + $i
    end if
end loop
q = 17 // 5
r = 17 % 5
print "acc=" + acc + " q=" + q + " r=" + r
"""

_ETCETERA_CTRL_3 = """\
!! Flexible whitespace, char/bool types, float coercion, and nested conditionals !!
ok: bool = true
tag: char = 'E'
x: float = 2
y = x * 3 + 1.5
if y >= 7.5 then if ok != false then print tag + ":" + y end if else print "nope" end if
"""

_ETCETERA_CTRL_4 = """\
! Nested loops and string concatenation
total: int = 0
loop from 1 to 3 in i
    loop from 1 to $i in j
        total = $total + $i * $j
    end loop
end loop
print "nested=" + total
"""


SPECS = {
    'etcetera88059': (
        'etcetera',
        'Etcetera statically/inferred-typed Rust+LLVM language (! and !!..!! comments, int/float/char/string/bool, $var and bare vars, +/concat/-/*///%, ==/!=/</<=/>/>=, if..then..else..end if, inclusive loop..from..to..in..end loop, print) / CPython WASI',
        'https://github.com/nomander17/etcetera',
        [
            (_ETCETERA_CTRL_1, 'Sum: 6.5\n5 is bigger than 1.5\n'),
            (_ETCETERA_CTRL_2, 'acc=69 q=3 r=2\n'),
            (_ETCETERA_CTRL_3, 'E:7.5\n'),
            (_ETCETERA_CTRL_4, 'nested=25\n'),
        ],
        [
            'a: int = "wrong"\nprint a\n',
            'print unknown_var\n',
            'if 1 < 2 then\n    print "missing end if"\n',
            'print "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88059a.py', k], tests, ref)
