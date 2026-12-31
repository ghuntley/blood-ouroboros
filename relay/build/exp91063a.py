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


def emit_mcn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('.mcn wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'mcn91063')


wrap = {
    'mcn91063': emit_mcn,
}


_MCN_CTRL_1 = """\
let total = 0
fn fib(n) {
  if (n < 2) { return n }
  return fib(n - 1) + fib(n - 2)
}

for (let i = 1; i <= 10; i++) {
  total += fib(i)
}
print("fib sum:", total)   // fib sum: 143
print("done")
"""

_MCN_CTRL_2 = """\
# Loop control, compound assignment, and block comment
/* accumulate non-skipped values */
let acc = 100
let k = 0
while (k < 10) {
  ++k
  if (k == 4) {
    continue
  }
  if (k == 8) {
    break
  }
  acc -= k
}
let rem = acc % 7
let dbl = rem * 3
dbl /= 2
print("acc=" + acc, "rem=" + rem, "dbl=" + dbl)
let p = 5
let old = p--
print(old, p)
"""

_MCN_CTRL_3 = """\
let x = 10
{
  let x = 25
  if (x > 30) {
    print("gt30")
  } else if (x >= 20 && !(x == 99)) {
    print("mid", x)
  } else {
    print("low")
  }
}
let ok = (x == 10) || (1 / 0 == 1)
print(x, ok, false != true)
"""

_MCN_CTRL_4 = """\
fn make_val(a, b) {
  let c = -a + b * 3
  fn inner(d) {
    if (d <= 0) {
      return
    }
    return c + d
  }
  let r0 = inner(0)
  let r1 = inner(4)
  print("r0=" + r0, "r1=" + r1)
}
make_val(2, 5)
print((1 + 2) * 4, "end")
"""


SPECS = {
    'mcn91063': (
        '.mcn',
        '.mcn imperative/functional language (let, fn/return, if/else, while, for, break/continue, compound/inc/dec ops, block scoping, print) / CPython WASI',
        'https://github.com/ApexDN/.mcn',
        [
            (_MCN_CTRL_1, 'fib sum: 143\ndone\n'),
            (_MCN_CTRL_2, 'acc=76 rem=6 dbl=9\n5 4\n'),
            (_MCN_CTRL_3, 'mid 25\n10 true true\n'),
            (_MCN_CTRL_4, 'r0=null r1=17\n12 end\n'),
        ],
        [
            'let x = 10 / 0\nprint(x)\n',
            'print(undefined_var)\n',
            'print("unterminated)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91063a.py', k], tests, ref)
