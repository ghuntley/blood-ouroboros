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


def emit_tinder(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tinder wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'external {\n'
        '  void print(string text)\n'
        '}\n'
        'void main() {\n'
        '  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'tinder86016')


def emit_blah(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Blah wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "writeLine('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'blah86016')


wrap = {
    'tinder86016': emit_tinder,
    'blah86016': emit_blah,
}


# --- Positive controls ---

_TINDER_CTRL_1 = """\
// README example: external, list<int>, while, print, toString
external {
  void print(string text)
  string toString(int num)
}

void main() {
  list<int> nums = [1, 2, 3]
  int i = 0
  while i < 3 {
    print("hello, " + toString(nums[i]))
    i = i + 1
  }
}
"""

_TINDER_CTRL_2 = """\
/* Recursive Fibonacci and conditional branching */
external {
  void print(string text)
  string toString(int num)
}

int fib(int n) {
  if n <= 1 {
    return n
  }
  return fib(n - 1) + fib(n - 2)
}

void main() {
  print("fib7=" + toString(fib(7)))
}
"""

_TINDER_CTRL_3 = """\
// Nullable types, list element assignment, and modulo
external {
  void print(string text)
  string toString(int num)
}

void main() {
  int? maybe = null
  list<int> vals = [10, 20, 30]
  vals[1] = 42
  if maybe == null {
    maybe = vals[1] % 5
  }
  print("val=" + toString(vals[1]) + ",rem=" + toString(maybe))
}
"""

_TINDER_CTRL_4 = """\
// Short-circuit boolean operators and nested loop accumulation
external {
  void print(string text)
  string toString(int num)
}

void main() {
  bool ok = true
  int acc = 0
  int k = 1
  while k <= 5 {
    if ok && !(k == 3) || k == 3 {
      acc = acc + k
    }
    k = k + 1
  }
  print("sum=" + toString(acc))
}
"""

_BLAH_CTRL_1 = """\
# README FizzBuzz sample (1..15)
to check_a_divides_b with a, b do
    return a = 0 or (b / a) * a = b
done

num: 1
while num < 16 then
    if check_a_divides_b(15, num) then
        writeLine('FizzBuzz')
    else if check_a_divides_b(3, num) then
        writeLine('Fizz')
    else if check_a_divides_b(5, num) then
        writeLine('Buzz')
    otherwise
        writeLine(num)
    fi
    num: num + 1
repeat
"""

_BLAH_CTRL_2 = """\
# README recursive factorial sample
to calcFactorial with n do
    if n = 0 then
        return 1
    otherwise
        return n * calcFactorial(n - 1)
    fi
done

writeLine(calcFactorial(10))
"""

_BLAH_CTRL_3 = """\
# Iterative Euclidean GCD using integer division remainder
to mod with a, b do
    return a - (a / b) * b
done

to gcd with a, b do
    while b != 0 then
        t: b
        b: mod(a, b)
        a: t
    repeat
    return a
done

writeLine(gcd(84, 30))
"""

_BLAH_CTRL_4 = """\
# Boolean logic, string concatenation, and string escapes
a: 7
b: 3
if a > b and not (b = 0) then
    writeLine('x\\'y\\\\z' + ':' + 'ok')
otherwise
    writeLine('fail')
fi
"""


SPECS = {
    'tinder86016': (
        'tinder',
        'Tinder curly-braced statically-typed language (external/void/int/string/bool/list<T>/nullable/while/if-else/print/toString) / CPython WASI',
        'https://github.com/dineshkummarc/tinder',
        [
            (_TINDER_CTRL_1, 'hello, 1\nhello, 2\nhello, 3\n'),
            (_TINDER_CTRL_2, 'fib7=13\n'),
            (_TINDER_CTRL_3, 'val=42,rem=2\n'),
            (_TINDER_CTRL_4, 'sum=15\n'),
        ],
        [
            'external { void print(string text) }\nvoid main() { print(123) }\n',
            'external { void print(string text) }\nvoid main() { int x = "wrong" }\n',
            'external { void print(string text) }\nvoid main() { print(missing_var) }\n',
        ],
    ),
    'blah86016': (
        'Blah',
        'Blah imperative language (to..with..do..done, var: expr, while..then..repeat, if..then..else if..otherwise..fi, writeLine) / CPython WASI',
        'https://github.com/MatiasNAmendola/Blah',
        [
            (
                _BLAH_CTRL_1,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
            ),
            (_BLAH_CTRL_2, '3628800\n'),
            (_BLAH_CTRL_3, '6\n'),
            (_BLAH_CTRL_4, "x'y\\z:ok\n"),
        ],
        [
            'writeLine(undeclared_var)\n',
            'if 1 = 1 then\n    writeLine(1)\n',
            'to f with x do\n    return x / 0\ndone\nwriteLine(f(5))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86016a.py', k], tests, ref)
