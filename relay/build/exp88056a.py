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


def _escape_patina_str(s):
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
        elif c == '{':
            out.append('{{')
        elif c == '}':
            out.append('}}')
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


def emit_patina(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    print("' + _escape_patina_str(left) + D + _escape_patina_str(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'patina88056')


wrap = {
    'patina88056': emit_patina,
}


# --- Positive controls & negative checks ---

_PATINA_CTRL_1 = """\
# Variables (var/mut), string interpolation, range loop, and ** power
use std.io

fn main() {
    var name = "world"
    println("Hello, {name}!")
    mut acc = 0
    for i in range(5) {
        var sq = i ** 2
        acc += sq
        println("{i}^2={sq}")
    }
    println("sum={acc}")
}
"""

_PATINA_CTRL_2 = """\
# Trait, class, methods for class, self, PI, and match arms
trait Shape {
    fn area(self) -> float
}

class Circle {
    radius: float
}

methods Shape for Circle {
    fn area(self) -> float {
        return PI * self.radius ** 2
    }
}

fn classify(n: int) -> string {
    return match n {
        0 => "zero"
        1 => "one"
        _ => "many"
    }
}

fn main() {
    var c = Circle { radius: 2.0 }
    var a = round(c.area() * 100.0)
    println("area100={a} cls={classify(0)},{classify(1)},{classify(9)}")
}
"""

_PATINA_CTRL_3 = """\
# Nested functions, recursion, while/if/else, string & collection builtins
fn main() {
    fn fib(n: int) -> int {
        if n <= 1 {
            return n
        }
        return fib(n - 1) + fib(n - 2)
    }

    var words = split("alpha,beta,gamma", ",")
    mut upper = []
    mut idx = 0
    while idx < len(words) {
        push(upper, to_upper(words[idx]))
        idx += 1
    }
    var nums = sort([5, 1, 4, 2])
    var rev = reverse(nums)
    println("{join(upper, "-")}|f7={fib(7)}|rev={rev}|c={clamp(42, 0, 10)}")
}
"""

_PATINA_CTRL_4 = """\
# Stepped range, math & conversion builtins, char/bool, print vs println
fn main() {
    for k in range(1, 10, 3) {
        print("{k}:")
    }
    var r = int(sqrt(81.0))
    var ch = char(65 + 2)
    var ok = !false && (10 > 3)
    var mx = max(3, min(9, 7))
    println("{ch}|r={r}|ok={ok}|mx={mx}|ceil={ceil(2.1)}|fl={floor(2.9)}")
}
"""


SPECS = {
    'patina88056': (
        'patina',
        'Patina imperative/OOP language with Python-like syntax and Rust semantics (fn main() entry, var/mut bindings, # comments, ** power, range() for-loops, match => arms, class/trait/methods with self, string interpolation "{expr}", print/println & math/string/collection/conversion builtins) / CPython WASI',
        'https://github.com/ikersl/patina',
        [
            (_PATINA_CTRL_1, 'Hello, world!\n0^2=0\n1^2=1\n2^2=4\n3^2=9\n4^2=16\nsum=30\n'),
            (_PATINA_CTRL_2, 'area100=1257 cls=zero,one,many\n'),
            (_PATINA_CTRL_3, 'ALPHA-BETA-GAMMA|f7=13|rev=[5, 4, 2, 1]|c=10\n'),
            (_PATINA_CTRL_4, '1:4:7:C|r=9|ok=true|mx=7|ceil=3|fl=2\n'),
        ],
        [
            'fn main() {\n    println("unterminated)\n}\n',
            'fn main() {\n    var x = 1\n    x = 2\n}\n',
            'fn helper() -> int {\n    return 42\n}\n',
            'fn main() {\n    println("bad } brace")\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88056a.py', k], tests, ref)
