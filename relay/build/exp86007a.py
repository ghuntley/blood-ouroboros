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


def emit_minipy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MiniPyLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'minipy86007')


wrap = {
    'minipy86007': emit_minipy,
}


# --- Positive controls & negative checks ---

_MINIPY_CTRL_1 = """\
# Basic variables, arithmetic, and string concatenation from README
myVar = 42
name = "Alice"
isReady = true
result = (10 + 5) * 2 - 3
message = "Number: " + str(myVar) + ",res=" + str(result) + ",ready=" + str(isReady)
print name + ":" + message
"""

_MINIPY_CTRL_2 = """\
# Lists, negative indexing, append, remove, len, and while loop
numbers = [1, 2, 3, 4, 5]
numbers[1] = 10
append(numbers, 6)
removed = remove(numbers, 2)
total = 0
i = 0
while (i < len(numbers)) {
    total = total + numbers[i]
    i = i + 1
}
print "removed=" + str(removed) + ",last=" + str(numbers[-1]) + ",total=" + str(total)
"""

_MINIPY_CTRL_3 = """\
# Dictionaries: keys, values, has_key, del_key, and if/else
person = {"name": "Bob", "age": 25, "city": "London"}
person["phone"] = "123-456-7890"
deleted = del_key(person, "age")
if (has_key(person, "city") and not has_key(person, "age")) {
    print person["name"] + "|" + str(deleted) + "|" + str(len(keys(person)))
} else {
    print "bad"
}
"""

_MINIPY_CTRL_4 = """\
# Type conversions, boolean comparisons, and del
a = int("12")
b = float("3.5")
flag = (a >= 10) and (bool(1) == true)
print str(a + b) + ":" + str(flag)
del a
"""


SPECS = {
    'minipy86007': (
        'language_interpreter_MiniPyLang',
        'MiniPyLang dynamic interpreted language (int/float/bool/str/list/dict, if/else, while, # comments, negative indexing, print/str/int/float/bool/len/append/remove/keys/values/has_key/del_key/del) / CPython WASI',
        'https://github.com/m-basar/language_interpreter_MiniPyLang',
        [
            (_MINIPY_CTRL_1, 'Alice:Number: 42,res=27,ready=true\n'),
            (_MINIPY_CTRL_2, 'removed=3,last=6,total=26\n'),
            (_MINIPY_CTRL_3, 'Bob|25|3\n'),
            (_MINIPY_CTRL_4, '15.5:true\n'),
        ],
        [
            'print missing_var\n',
            'print 10 / 0\n',
            'print 1 + "oops"\n',
            'xs = [1, 2]\nprint xs[5]\n',
            'if (true) {\n    print "unclosed"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86007a.py', k], tests, ref)
