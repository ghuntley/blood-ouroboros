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


def emit_caret(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Caret wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'caretlang82043')


def emit_unifiedmozaic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('UnifiedMozaic wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'export function main(): i32 {\n'
        '  print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '  return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'unifiedmozaic82043')


def emit_pumpkin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pumpkin wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'show "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'pumpkin82043')


wrap = {
    'caretlang82043': emit_caret,
    'unifiedmozaic82043': emit_unifiedmozaic,
    'pumpkin82043': emit_pumpkin,
}


# --- Positive controls & negative checks ---

_CARET_CTRL_1 = """\
add a b = a + b

between low value high =
  value >= low and value <= high

inside = between 0 _ 10
print (inside 7)

makeA n =
  hidden = n * 2
  ^name = "A"
  ^count = hidden

makeB =
  ^name = "B"
  ^enabled = true

source = true & makeA 5 ! makeB
print source.name
print source.count~
print source.enabled~
"""

_CARET_CTRL_2 = """\
inc x = x + 1
dbl x = x * 2
pipe = inc >> dbl

nums = [1, 2, 3, 4]
doubled = map pipe nums
sumFn a b = a + b
total = fold sumFn 0 doubled
print total

d0 = dictPut dictEmpty "k" "caret"
print $ dictGet d0 "k"
print (@d0).kind
print type (@d0)
"""

_CARET_CTRL_3 = """\
box = { (Number) 100 }
print box{}
put box 250
print box{}

fact n = n <= 1 & 1 ! n * (fact (n - 1))
print fact 6
print textSlice "hello caret" 6 11
"""

_UM_CTRL_1 = """\
struct Particle {
  pos: f32;
  vel: f32;
}

kernel function integrate(i: u32, ps: mut Buffer<Particle>, dt: f32): void {
  ps[i].pos = ps[i].pos + ps[i].vel * dt;
}

export function main(): i32 {
  let ps = new Buffer<Particle>(100);
  ps[0].vel = 2;
  dispatch(integrate, ps.length, mut ps, 0.5);
  print(ps[0].pos);
  return 0;
}
"""

_UM_CTRL_2 = """\
enum Op {
  Add(i32, i32),
  Neg(i32),
  Zero
}

function eval_op(op: Op): i32 {
  match op {
    Op.Add(a, b) => return a + b;
    Op.Neg(x) => return -x;
    Op.Zero => return 0;
  }
}

export function main(): i32 {
  let a = Op.Add(19, 23);
  let b = Op.Neg(7);
  print(eval_op(a));
  print(eval_op(b));
  print(eval_op(Op.Zero));
  return 0;
}
"""

_UM_CTRL_3 = """\
function fib(n: i32): i32 {
  if (n <= 1) {
    return n;
  }
  return fib(n - 1) + fib(n - 2);
}

export function main(): i32 {
  let buf = new Buffer<i32>(6);
  for (let i: i32 = 0; i < buf.length; i = i + 1) {
    buf[i] = fib(i + 2);
  }
  let acc: i32 = 0;
  let j: i32 = 0;
  while (j < buf.length) {
    acc += buf[j];
    j += 1;
  }
  print(acc);
  return 0;
}
"""

_PUMPKIN_CTRL_1 = """\
// hello.pumpkin
let name = "Developer"
show "Hello, " + name + "!"

let count = 0
repeat 3 {
    count = count + 1
    show count
}
"""

_PUMPKIN_CTRL_2 = """\
let n = 1
let total = 0
while n <= 6 {
    if n % 2 == 0 and not (n == 4) {
        total = total + n * 10
    } else {
        total = total + n
    }
    n = n + 1
}
show "total=" + total
"""

_PUMPKIN_CTRL_3 = """\
let x = (3 + 5) * 2 - 4
if x > 10 or x == 0 {
    show x / 3
} else {
    show "small"
}
show true and false
"""


SPECS = {
    'caretlang82043': (
        'caret-lang',
        'Caret indentation-based functional language (closures/partials/>>/& !/Collections/@val/containers/print) / CPython WASI',
        'https://github.com/kerabromsmu/caret-lang',
        [
            (_CARET_CTRL_1, 'true\nA\n10\n~\n'),
            (_CARET_CTRL_2, '28\ncaret\nDictionary\nDictionary\n'),
            (_CARET_CTRL_3, '100\n250\n720\ncaret\n'),
        ],
        [
            'print absent\n',
            'd = [^a = 1]\nprint d.b\n',
        ],
    ),
    'unifiedmozaic82043': (
        'UnifiedMozaic',
        'UnifiedMozaic statically-typed CPU/GPU language (struct/enum/match/kernel/Buffer/dispatch/print) / CPython WASI',
        'https://github.com/UnifiedMozaic/UnifiedMozaic',
        [
            (_UM_CTRL_1, '1\n'),
            (_UM_CTRL_2, '42\n-7\n0\n'),
            (_UM_CTRL_3, '32\n'),
        ],
        [
            'function helper(): i32 { return 1; }\n',
            'export function main(): i32 {\n  let b = new Buffer<i32>(3);\n  print(b[5]);\n  return 0;\n}\n',
        ],
    ),
    'pumpkin82043': (
        'pumpkin.',
        'Pumpkin imperative language (let/assignment/math/logic/if-else/while/repeat/show) / CPython WASI',
        'https://github.com/donwolfonline/pumpkin.',
        [
            (_PUMPKIN_CTRL_1, 'Hello, Developer!\n1\n2\n3\n'),
            (_PUMPKIN_CTRL_2, 'total=93\n'),
            (_PUMPKIN_CTRL_3, '4\nfalse\n'),
        ],
        [
            'show undefined_var\n',
            'repeat 2 {\n  show "unclosed"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82043a.py', k], tests, ref)
