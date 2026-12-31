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


def _escape_tyche_str(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif c == '\r':
            out.append('\\r')
        else:
            out.append(c)
    return ''.join(out)


def _emit_tyche_text_parts(s, out_lines):
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 or c in ('\n', '\t', '\r'):
            buf.append(c)
        else:
            if buf:
                out_lines.append('print_string("' + _escape_tyche_str(''.join(buf)) + '")')
                buf.clear()
            out_lines.append(f'print_char({o})')
    if buf:
        return ''.join(buf)
    return ''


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


def emit_tyche(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['do']
    left_tail = _emit_tyche_text_parts(left, lines)

    right_clean_prefix = []
    right_rest = ''
    for idx, c in enumerate(right):
        o = ord(c)
        if 32 <= o < 127 or c in ('\n', '\t', '\r'):
            right_clean_prefix.append(c)
        else:
            right_rest = right[idx:]
            break

    lines.append(
        'print_string("'
        + _escape_tyche_str(left_tail)
        + D
        + _escape_tyche_str(''.join(right_clean_prefix))
        + '")'
    )
    if right_rest:
        tail = _emit_tyche_text_parts(right_rest, lines)
        if tail:
            lines.append('print_string("' + _escape_tyche_str(tail) + '")')

    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'tyche87054')


wrap = {
    'tyche87054': emit_tyche,
}


# --- Positive controls & negative checks ---

_TYCHE_CTRL_1 = """\
do
// Static typing, recursion, shadowing, and equality keyword
def x : int = 10

def factorial : int (val n : readonly int) do
  if n < 2 do
    return 1
  return n * factorial(n - 1)

def print_scoped : void (val n : readonly int) do
  if n equals 10 do
    def x : int = n + 5
    print_int(x)
    println()
  return void

print_scoped(x)
print_int(x)
println()
print_int(factorial(6))
println()
print_char(65)
println()
"""

_TYCHE_CTRL_2 = """\
do
/* Parameter modes: var (by-ref alias), val (by-value), inout (copy-in/out) */
def a : int = 0
def b : int = 0
def c : int = 0

def f : void (var p : int, val q : int, inout r : int) do
  p = p + 1
  q = q + 2
  r = r + 3
  return void

f(a, b, c)
print_int(a)
print_string(",")
print_int(b)
print_string(",")
print_int(c)
println()

f(a, a, a)
print_int(a)
println()
"""

_TYCHE_CTRL_3 = """\
do
// Arrays, lists with cons (.), while, for range (up & down), for each, break/continue
def arr : {int} = array 5 times 4 : int
arr[2] = 9
def lst : [int] = [1, 2, 3]
lst = -1 . lst

for i from 0 to 5 do
  if i == 1 do
    continue
  if i == 4 do
    break
  print_int(i)
println()

for i from 3 to 1 do
  print_int(i)
println()

for each item from lst do
  print_int(item)
  print_string(" ")
println()
print_int(arr[2])
println()
"""

_TYCHE_CTRL_4 = """\
do
// Closures, lambdas, static lexical capture, and probability block
def x : int = 1

def make_adder : (var int) -> void () do
  def z : int = x
  return lambda : void (var y : int) do
    y = y + z
    return void

def f1 : (var int) -> void = make_adder()
x = 5
def f2 : (var int) -> void = make_adder()

def acc : int = 10
f1(acc)
print_int(acc)
println()
f2(acc)
print_int(acc)
println()

def certain : float = probability sampled 10 times of
  def p : readonly float = random_float()
satisfying
  p >= 0.0 && p <= 1.0
print_float(certain)
println()
"""


SPECS = {
    'tyche87054': (
        'TycheLang',
        'Tyche statically-typed imperative/functional language (do blocks, def, val/var/inout, readonly, {T}/[T], if/else, while, for, lambda, probability..satisfying) / CPython WASI',
        'https://github.com/lpiekarski/TycheLang',
        [
            (_TYCHE_CTRL_1, '15\n10\n720\nA\n'),
            (_TYCHE_CTRL_2, '1,0,3\n4\n'),
            (_TYCHE_CTRL_3, '023\n321\n-1 1 2 3 \n9\n'),
            (_TYCHE_CTRL_4, '11\n16\n1.0\n'),
        ],
        [
            'print_string("missing top-level do")\n',
            'do\ndef x : string = "asd"\nx = 10\n',
            'do\nfor i from 0 to 5 do\n  i = i - 1\n',
            'do\ndef x : int = 10\ndef y : int = 0\nx = x / y\n',
            'do\nbreak\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87054a.py', k], tests, ref)
