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


def _vibe_expr_parts(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 and c not in ('"', '\\'):
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf.clear()
            parts.append(f'chr({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_vibe(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Vibe wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = _vibe_expr_parts(left) + ['"' + D + '"'] + _vibe_expr_parts(right)
    prog = 'print(' + ' + '.join(parts) + ');\n'
    return _make_source(raw, prog, 'vibe94022')


wrap = {
    'vibe94022': emit_vibe,
}


_VIBE_CTRL_1 = """\
// Functions, recursion, arrow lambdas, closures, and functional pipelines
fn fibonacci(n) {
  if n <= 1 { return n; }
  return fibonacci(n - 1) + fibonacci(n - 2);
}

fn counter() {
  var n = 0;
  return () => { n = n + 1; return n; };
}

var numbers = [1, 2, 3, 4, 5, 6];
var result = numbers
  .filter((x) => x % 2 == 0)
  .map((x) => x ** 2);
var total = numbers.reduce((a, b) => a + b, 0);

var c = counter();
print(str(fibonacci(7)) + "|" + str(result) + "|" + str(total) + "|" + str(c()) + "," + str(c()));
"""

_VIBE_CTRL_2 = """\
// Classes, inheritance, super(), methods, and for..in loops
class Animal {
  var name = "";
  var sound = "";

  init(name, sound) {
    self.name = name;
    self.sound = sound;
  }

  fn speak() {
    print(self.name + " says " + self.sound);
  }
}

class Dog extends Animal {
  init(name) { super(name, "Woof!"); }
}

var pets = [Animal("Cat", "Meow"), Dog("Rex")];
for p in pets {
  p.speak();
}
"""

_VIBE_CTRL_3 = """\
// Match expressions, try/catch/finally, throw, and maps
fn classify(code) {
  match code {
    200 => print("OK"),
    404 => print("Not Found"),
    _   => print("Unknown"),
  }
}

classify(200);
classify(404);
classify(503);

var cfg = {"host": "localhost", "port": 8080};
try {
  print(cfg["host"] + ":" + str(cfg["port"]));
  throw "bad packet";
} catch e {
  print("Error: " + e);
} finally {
  print("Cleanup done");
}
"""

_VIBE_CTRL_4 = """\
// Modules (math, string), const, chr/ord, and built-ins
import math;
import string;

const TAG = "VIBE";
let vals = range(1, 5);
let sq = math.sqrt(16);
let g = math.gcd(42, 30);
let p = math.isPrime(17);
let ch = chr(65);
let code = ord("Z");
print(TAG + "|" + str(vals) + "|" + str(int(sq)) + "|" + str(g) + "|" + str(p) + "|" + ch + ":" + str(code) + "|" + str(len(string.digits)));
"""


SPECS = {
    'vibe94022': (
        'Vibe',
        'Vibe C++17-transpiled language (var/let/const, fn, => lambdas/closures, class/extends/init/super/self, if/for..in, match..=>, try/catch/finally, import math/string/json, .map/.filter/.reduce, chr/ord/print) / CPython WASI',
        'https://github.com/Vibe-Programming-Language/Vibe',
        [
            (_VIBE_CTRL_1, '13|[4, 16, 36]|21|1,2\n'),
            (_VIBE_CTRL_2, 'Cat says Meow\nRex says Woof!\n'),
            (_VIBE_CTRL_3, 'OK\nNot Found\nUnknown\nlocalhost:8080\nError: bad packet\nCleanup done\n'),
            (_VIBE_CTRL_4, 'VIBE|[1, 2, 3, 4]|4|6|true|A:90|10\n'),
        ],
        [
            'const PI = 3;\nPI = 4;\n',
            'print(10 / 0);\n',
            'print(undefined_var);\n',
            'assert(false, "boom");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp94022a.py', k], tests, ref)
