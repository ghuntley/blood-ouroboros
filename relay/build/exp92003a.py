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


def _escape_stackc_seg(s, parts, out_buf):
    for c in s:
        o = ord(c)
        if c == '\\':
            out_buf.append('\\\\')
        elif c == '"':
            out_buf.append('\\"')
        elif c == "'":
            out_buf.append("\\'")
        elif c == '\n':
            out_buf.append('\\n')
        elif c == '\r':
            out_buf.append('\\r')
        elif c == '\t':
            out_buf.append('\\t')
        elif 32 <= o < 127:
            out_buf.append(c)
        else:
            if out_buf:
                parts.append('"' + ''.join(out_buf) + '" .')
                out_buf.clear()
            parts.append(f'{o} emit')


def emit_stackc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    buf = []
    _escape_stackc_seg(left, parts, buf)
    buf.append(D)
    _escape_stackc_seg(right, parts, buf)
    if buf:
        parts.append('"' + ''.join(buf) + '" .')
    prog = '\n'.join(parts) + '\n'
    return _make_source(raw, prog, 'stackc92003')


wrap = {
    'stackc92003': emit_stackc,
}


_STACKC_CTRL_1 = """\
// Fibonacci and basic output
def dup2 // A, B -> A, B, A, B
  over over
end

def fib // int -> int
  1 -
  0 1 rot
  while dup 0 > then
    rot rot
    dup2 + rot drop
    rot 1 -
  end
  drop drop
end

29 fib .
"\\n" .
"Hello World\\n" .
"This is\\t tabbed!\\n" .
65 emit
"""

_STACKC_CTRL_2 = """\
// FizzBuzz 1..16
1
while dup 16 <= then
  if dup 15 % 0 = then
    "FizzBuzz\\n" print
  elseif dup 3 % 0 = then
    "Fizz\\n" print
  elseif dup 5 % 0 = then
    "Buzz\\n" print
  elseif 1 then
    dup . "\\n" print
  end
  1 +
end
drop
"""

_STACKC_CTRL_3 = """\
// Chars, casts, comparisons, stack manipulation, and .s
'a' 1 + .
'z' 5 - .
'A' (int) .
66 (char) .
'A' 65 = .
65 'a' != .
"ABC" "ABC" = .
"Hello" "Hello " = .
19 19 >= .
19 5 <= .
"\\n" .
1 2 3 rot . . .
10 20 swap . drop
"\\n" .
'A' 1 2 3 "String"
.s
"|" .
. . . . .
"""

_STACKC_CTRL_4 = """\
// Nested conditionals, negative div/mod, escapes, and stack pops
if 0 then
  12 .
elseif 1 then
  if 2 1 - then
    23 .
  elseif 1 then
    34 .
  end
elseif 1 then
  45 .
end
"\\n" .
-13 4 / . " " .
-13 4 % . "\\n" .
"q:\\"a\\" s:\\'b\\' b:\\\\" . "\\n" .
"C" "B" "A" . . .
"""


SPECS = {
    'stackc92003': (
        'StackC',
        'StackC type-tagged stack-oriented language (int/char/string, casts, arithmetic/comparisons, stack ops, if/elseif/end, while/end, def/end, ./print/emit/.s) / CPython WASI',
        'https://github.com/seetohjinwei/StackC',
        [
            (_STACKC_CTRL_1, '317811\nHello World\nThis is\t tabbed!\nA'),
            (
                _STACKC_CTRL_2,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n16\n',
            ),
            (_STACKC_CTRL_3, 'bu65B111010\n13210\n17|String321A'),
            (_STACKC_CTRL_4, '23\n-3 -1\nq:"a" s:\'b\' b:\\\nABC'),
        ],
        [
            "'a' 'b' + .\n",
            "2 'c' - .\n",
            '"A" "B" < .\n',
            '1 drop drop\n',
            '"unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92003a.py', k], tests, ref)
