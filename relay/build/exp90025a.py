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


def emit_prgm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PRGM wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'prgm90025')


wrap = {
    'prgm90025': emit_prgm,
}


_PRGM_CTRL_1 = """\
class Point {
  x = 0;
  y = 0;

  constructor(x, y) {
    this.x = x;
    this.y = y;
  }

  operator +=(other) {
    this.x += other.x;
    this.y += other.y;
    this;
  }

  toString() {
    "(" + this.x + ", " + this.y + ")";
  }
}

point = Point(10, 5);
println(point.toString());

canMove = true;

function move() {
  point.x += 1;
}

if (canMove) then point.x += 10;
else point.x -= 0;

if (!canMove) {
  println("Error");
} else move();

println(point.toString());
point += Point(3, 4);
println(point.toString());
"""

_PRGM_CTRL_2 = """\
function fact(n) {
  if (n <= 1) then 1;
  else n * fact(n - 1);
}

acc = 0;
i = 1;
while (i <= 6) {
  if (i % 2 == 0) {
    acc += i;
  }
  i += 1;
}

k = 10;
do {
  k -= 3;
} while (k > 2);

side = 0;
function bump(res) {
  side += 1;
  res;
}
both = false && bump(true);

println(fact(5));
println(acc);
println(k);
println(both);
println(side);
"""

_PRGM_CTRL_3 = """\
class Animal {
  kind = "unknown";
  legs = 0;

  constructor(kind, legs) {
    this.kind = kind;
    this.legs = legs;
  }

  describe() {
    this.kind + ":" + this.legs;
  }
}

class Dog extends Animal {
  name = "unnamed";

  constructor(name) {
    this.kind = "Dog";
    this.legs = 4;
    this.name = name;
  }

  describe() {
    this.kind + ":" + this.name + ":" + this.legs;
  }
}

rex = Dog("Rex");
cfg = object { host: "local", port: 8080 };
a = 'A';
b = 'B';
nothing = null;
println(rex.describe());
println(cfg.host + ":" + cfg.port);
println(a + "-" + b);
println((10 / 2 == 5) && (7 >= 7) && (3 != 4));
println(nothing);
"""

_PRGM_CTRL_4 = """\
# Fibonacci and operator + on Vec
class Vec {
  x = 0;
  y = 0;

  constructor(x, y) {
    this.x = x;
    this.y = y;
  }

  operator +(other) {
    Vec(this.x + other.x, this.y + other.y);
  }

  toString() {
    "<" + this.x + "," + this.y + ">";
  }
}

function fib(n) {
  a = 0;
  b = 1;
  step = 0;
  while (step < n) {
    tmp = a + b;
    a = b;
    b = tmp;
    step += 1;
  }
  a;
}

v = Vec(2, 3) + Vec(5, 7);
f = 3.5 * 2 + 1.5;
println(fib(8));
println(v);
println(f);
"""


SPECS = {
    'prgm90025': (
        'PRGM',
        'PRGM-lang OOP/imperative language (classes, extends, constructors, operator overloading, object literals, functions with implicit last-expression return, if/then/else, while, do-while, _while, # comments, println) / CPython WASI',
        'https://github.com/NoobKilla5412/PRGM',
        [
            (_PRGM_CTRL_1, '(10, 5)\n(21, 5)\n(24, 9)\n'),
            (_PRGM_CTRL_2, '120\n12\n1\nfalse\n1\n'),
            (_PRGM_CTRL_3, 'Dog:Rex:4\nlocal:8080\nA-B\ntrue\nnull\n'),
            (_PRGM_CTRL_4, '21\n<7,10>\n8.5\n'),
        ],
        [
            'println(missing_var);\n',
            'x = 10 / 0;\nprintln(x);\n',
            'x = 1 println(x);\n',
            'println("unterminated);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90025a.py', k], tests, ref)
