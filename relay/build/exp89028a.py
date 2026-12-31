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


def _escape_vbl_double(s):
    out = []
    n = len(s)
    for i, c in enumerate(s):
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
        elif c == '#' and i + 1 < n and s[i + 1] == '{':
            out.append('\\#')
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


def emit_vbl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('vbl PrintLine wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PrintLine("' + _escape_vbl_double(left) + D + _escape_vbl_double(right) + '")\n'
    return _make_source(raw, prog, 'vbl89028')


wrap = {
    'vbl89028': emit_vbl,
}


_VBL_CTRL_1 = """\
// Dim declarations, While loop, If..Then..Else..End If, recursive Function, PrintLine
Dim title as String = "VBL"
Dim sum = 0
Dim i = 1
While i <= 5
  If i % 2 == 0 Then
    sum = sum + i * 10
  Else
    sum = sum + i
  End If
  i = i + 1
End While

Function fact(n)
  If n < 2 Then
    1
  Else
    n * fact(n - 1)
  End If
End Function

PrintLine("#{title}:#{sum}:#{fact(5)}")
"""

_VBL_CTRL_2 = """\
/* Nested /* block */ comment */
Dim xs = [
  1
  2
  3
  4
]
Dim ys = map(xs){x => x + 1}
val total = foldLeft(ys)(0)((a, b) => a + b)
Dim m = %[
  "A": 10
  "B": 25
]
Dim s = %(1 2 2 3)
Dim ma = m Map#get "A"
Dim mc = m Map#get "C"
println("#{total}:#{ma}:#{mc}:#{size(s)}")
"""

_VBL_CTRL_3 = """\
// Numeric suffixes, builtins, assertions, and dynamic cast
Dim b as Byte = 127BY
Dim sh as Short = 100S
Dim lg as Long = 1000L
Dim fl as Float = 1.5F
Dim d as Double = 2.5
val dyn: * = (100 :> *)
assert(matches("199", "[0-9]+") && !matches("abc", "[0-9]+"))
assertResult("F")(substring("FOO", 0, 1))
assertResult("R")(at("BAR", 2))
PrintLine("#{b}:#{sh}:#{lg}:#{fl}:#{int(3.9)}:#{ceil(4.4)}:#{floor(-1.5)}:#{abs(-7)}:#{dyn}")
"""

_VBL_CTRL_4 = """\
// Currying, row-polymorphic field access, cons/head/tail, and stopwatch
Function fold_left(list)
  (z) => (f) => {
    If isEmpty(list) Then z Else fold_left(tail(list))(f(z, head(list)))(f) End If
  }
End Function

Function addCoords(o)
  o.x + o.y
End Function

Dim pt = %["x": 19, "y": 23]
Dim nums = cons(1)([2 3 4])
Dim acc = fold_left(nums)(0)((a, b) => a + b)
val elapsed = stopwatch( => {
  PrintLine("inner:#{addCoords(pt)}:#{acc}")
})
PrintLine("done:#{elapsed}")
"""


SPECS = {
    'vbl89028': (
        'vbl',
        'VBL statically-typed VB-like language (Dim/as/val, If..Then..Else..End If, While..End While, Function..End Function, => lambdas, space-sensitive lists/maps/sets, BY/S/L/F suffixes, #{...} interpolation, PrintLine) / CPython WASI',
        'https://github.com/kmizu/vbl',
        [
            (_VBL_CTRL_1, 'VBL:69:120\n'),
            (_VBL_CTRL_2, '14:10:null:3\n'),
            (_VBL_CTRL_3, '127:100:1000:1.5:3:5:-2:7:100\n'),
            (_VBL_CTRL_4, 'inner:42:10\ndone:0\n'),
        ],
        [
            'val x = 1\nx = 2\nPrintLine(x)\n',
            'Dim bad as Int = "oops"\nPrintLine(bad)\n',
            'assert(false)\n',
            'ToDo()\n',
            'PrintLine(missing_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89028a.py', k], tests, ref)
