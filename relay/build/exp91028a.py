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


def _escape_benky(s):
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
            raise ValueError(f'Unsupported control character in Benky string: 0x{o:02x}')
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


def emit_benky(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('benky_programming_language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_benky(left) + D + _escape_benky(right) + '"\n'
    return _make_source(raw, prog, 'benky91028')


wrap = {
    'benky91028': emit_benky,
}


_BENKY_CTRL_1 = """\
# Arithmetic, variables, and if/else if/else
let x = 5
x = x + 1
if x > 4 {
  print "big"
} else if x > 0 {
  print "medium"
} else {
  print "small"
}
let calc = -3 + 10 * 2 - 4 / 2 + 17 % 5
print calc
print (2 + 3) * (4 - 1)
"""

_BENKY_CTRL_2 = """\
# While loop, comparisons, booleans, and string concatenation
let i = 0
let sum = 0
while i < 4 {
  sum = sum + i
  i = i + 1
}
print "sum=" + str(sum)
print true == true
print false != true
print 3 <= 3
print 5 >= 6
"""

_BENKY_CTRL_3 = """\
# Functions, recursion, early return, globals, and builtins
let factor = 2
fun fib(n) {
  if n <= 1 {
    return n
  }
  return fib(n - 1) + fib(n - 2)
}
fun check_pos(v) {
  if v <= 0 {
    return
  }
  print "pos:" + str(v * factor)
}
print fib(7)
check_pos(0)
check_pos(5)
let s = "3.14"
print num(s) + 1
print len("benky")
"""

_BENKY_CTRL_4 = """\
# String escape sequences
print "line1\\nline2\\t\\"quoted\\"\\\\end\\r!"
print ""
"""


SPECS = {
    'benky91028': (
        'benky_programming_language',
        'Benky scripting language (# comments, let/assign, double numbers/bools/strings with \\n/\\t/\\r/\\"/\\\\ escapes, + - * / % == != < > <= >=, if/else if/else, while, fun/return, throw, len/str/num, print stdout) / CPython WASI',
        'https://github.com/Benzzick/benky_programming_language',
        [
            (_BENKY_CTRL_1, 'big\n17\n15\n'),
            (_BENKY_CTRL_2, 'sum=6\ntrue\ntrue\ntrue\nfalse\n'),
            (_BENKY_CTRL_3, '13\npos:10\n4.140000000000001\n5\n'),
            (_BENKY_CTRL_4, 'line1\nline2\t"quoted"\\end\r!\n\n'),
        ],
        [
            'undeclared = 10\nprint undeclared\n',
            'fun divide(a, b) {\n  if b == 0 {\n    throw "cannot divide by zero"\n  }\n  return a / b\n}\ndivide(10, 0)\n',
            'print "bad\\qescape"\n',
            'let s = "unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91028a.py', k], tests, ref)
