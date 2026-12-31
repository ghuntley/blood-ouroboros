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


_BEEBO_TRANS = {
    ord('\\'): '\\\\',
    ord('"'): '\\"',
    ord('\n'): '\\n',
    ord('\t'): '\\t',
}
_BEEBO_TABLE = str.maketrans(_BEEBO_TRANS)
_UNSUPPORTED_CTRL = frozenset(chr(i) for i in range(32) if chr(i) not in ('\n', '\t')) | {chr(127)}


def _escape_beebo_str(s):
    if any(c in s for c in _UNSUPPORTED_CTRL):
        raise ValueError('Beebo string literals support only printable ASCII, \\n, and \\t')
    return s.translate(_BEEBO_TABLE)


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


def emit_beebo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'output "' + _escape_beebo_str(left) + D + _escape_beebo_str(right) + '"\n'
    return _make_source(raw, prog, 'beebo88045')


wrap = {
    'beebo88045': emit_beebo,
}


# --- Positive controls & negative checks ---

_BEEBO_CTRL_1 = """\
// Variables, arithmetic precedence, real division, string concat, and if/else
x = 10;
y = 4;
res = (x + 2) * (y - 1) / 8;
neg = -2 * 3 + 1;
if (x >= 10 && !(y == 0)) {
  output "res=" + res + " neg=" + neg + "\\n"
} else {
  output "fail\\n"
}
"""

_BEEBO_CTRL_2 = """\
/* Arrays, 2D matrices, while loop, and for loops */
arr[4];
i = 0;
while (i < 4) {
  arr[i] = i * 3;
  i = i + 1
};
for (j = 0; j < 4; j = j + 1) {
  output arr[j] + " "
};
output "|";
mat[2][2];
mat[0][1] = 7;
mat[1][0] = 9;
output mat[0][1] + mat[1][0];
output "\\n"
"""

_BEEBO_CTRL_3 = """\
// Recursive functions, statement calls, math & type conversion built-ins
func factorial(n) {
  if (n <= 1) {
    return 1
  }
  return n * factorial(n - 1)
}

func greet(tag) {
  output "hi " + tag + ":"
}

greet("beebo");
f5 = factorial(5);
s = sqrt(25.0);
a = abs(-7);
w = integer(3.9);
r = real("2.5");
output string(f5) + "," + s + "," + a + "," + w + "," + r + "\\n"
"""

_BEEBO_CTRL_4 = """\
// Schemas, field access/mutation, and string escapes
schema Point {
  x;
  y
};

p = Point{x: 10, y: 20};
p.x = p.x + 32;
output "P(" + p.x + "," + p.y + ")\\t\\"ok\\"\\\\done\\n"
"""


SPECS = {
    'beebo88045': (
        'Beebo',
        'Beebo dynamic procedural language (int/real/str/1D-arr/2D-mat/schema, + string concat, output/input, ; separators, if/else, while/for, &&/||/!, recursive func/return, math & conversion built-ins, // and /* */ comments) / CPython WASI',
        'https://github.com/FakeCoder01/Beebo',
        [
            (_BEEBO_CTRL_1, 'res=4.5 neg=-5\n'),
            (_BEEBO_CTRL_2, '0 3 6 9 |16\n'),
            (_BEEBO_CTRL_3, 'hi beebo:120,5.0,7,3,2.5\n'),
            (_BEEBO_CTRL_4, 'P(42,20)\t"ok"\\done\n'),
        ],
        [
            'output "unterminated\n',
            'output "bad\\q"\n',
            '/* unterminated comment\n',
            'if (1 == 1 { output "missing paren" }\n',
            'x = 1 y = 2\n',
            'output 10 / 0\n',
            'output undefined_var\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88045a.py', k], tests, ref)
