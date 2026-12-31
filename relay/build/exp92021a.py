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


def _escape_stang_double(s):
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


def emit_stang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Stang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_stang_double(left) + D + _escape_stang_double(right) + '")\n'
    return _make_source(raw, prog, 'stang92021')


wrap = {
    'stang92021': emit_stang,
}


_STANG_CTRL_1 = """\
let a = 1
let b = 0.5
let c = true
let d = "hello"
let f = [1, 2, 3]
let g = {name:'stan'}
let h = function(x,y) { return x+y }
print(typeof a, typeof b, typeof c, typeof d, typeof e, typeof f, typeof g, typeof h)
print(1+2.5)
print("stan"+"marsh"+1)
print(1||false)
print(!0&&true)
"""

_STANG_CTRL_2 = """\
let f = function(x,f){
    return f(f(x))
}
f(2, function(x){return x*x})
"""

_STANG_CTRL_3 = """\
let f = function(x) {
    if (x>0) {
        return true
    } else {
        return false
    }
}
for (let i=-5;i<=5;i+=2) {
    print(f(i))
}
let i = -5
while (true) {
    print(f(i))
    i += 2
    if (i>5) {
        break
    }
}
"""

_STANG_CTRL_4 = """\
let a = 2
print(--a)
print(a++)
print(a)
let h = {name:'stan', arr:[1,2,3]}
h['age'] = 8
delete h['arr'][0]
delete h['name']
print(h)
print("stan,kyle".split(','))
print("stan".toUpper().toLower())
print(typeof string(0))
print(number("1.5")+2)
let arr = [1,2,3]
arr.push(4)
print(arr.pop())
print(arr)
"""


SPECS = {
    'stang92021': (
        'stang',
        'Stang dynamically-typed interpreted language (INTEGER/FLOAT/BOOLEAN/STRING/ARRAY/HASH/FUNCTION/NULL/ERROR, let/delete/typeof, closures, for/while/break, string/array methods, print) / CPython WASI',
        'https://github.com/yzbmz5913/stang',
        [
            (
                _STANG_CTRL_1,
                'INTEGER, FLOAT, BOOLEAN, STRING, ERROR, ARRAY, HASH, FUNCTION\n'
                '3.5\n'
                'stanmarsh1\n'
                'true\n'
                'true\n',
            ),
            (
                _STANG_CTRL_2,
                '16\n',
            ),
            (
                _STANG_CTRL_3,
                'false\nfalse\nfalse\ntrue\ntrue\ntrue\n'
                'false\nfalse\nfalse\ntrue\ntrue\ntrue\n',
            ),
            (
                _STANG_CTRL_4,
                '1\n1\n2\n'
                '{arr:[null, 2, 3], age:8}\n'
                '[stan, kyle]\n'
                'stan\n'
                'STRING\n'
                '3.5\n'
                '4\n'
                '[1, 2, 3]\n',
            ),
        ],
        [
            'let = 1\n',
            'print("unterminated)\n',
            'let a = 1\ndelete a\nprint(a)\n',
            'print(10 / 0)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92021a.py', k], tests, ref)
