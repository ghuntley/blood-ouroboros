D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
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


# --- Wrappers ---

def emit_elox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Elox print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'elox88006')


def emit_koboi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'fn main() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'koboi88006')


def emit_scargox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'scargox88006')


wrap = {
    'elox88006': emit_elox,
    'koboi88006': emit_koboi,
    'scargox88006': emit_scargox,
}


# --- Positive & Negative Controls ---

_ELOX_CTRL_1 = """\
class PRNG {
  init(seed = 123) {
    this.a = 17;
    this.c = 5;
    this.m = 100;
    this.seed = seed;
  }

  next() {
    this.seed = (this.a * this.seed + this.c) % this.m;
    return this.seed;
  }
}

var prng = PRNG();
var nums = [];
for (var i = 0; i < 4; i++) {
  nums.push(prng.next());
}
print nums;
"""

_ELOX_CTRL_2 = """\
var makeTag = fun (prefix, ...items) {
  var out = prefix + ":";
  for (var i = 0; i < items.length(); i++) {
    out += items[i];
    if (i + 1 < items.length()) out += ",";
  }
  return out;
};
var x = 5;
x *= 3;
x--;
print makeTag("vals", x, true, 20 % 6);
"""

_ELOX_CTRL_3 = """\
class Base {
  init(name) {
    this.name = name;
  }
  greet() {
    return "hi " + this.name;
  }
}

class Sub < Base {
  greet() {
    return super.greet() + "!";
  }
}

var s = Sub("elox");
var sum = 0;
var i = 0;
while (i < 6) {
  i++;
  if (i == 3) continue;
  if (i == 5) break;
  sum += i;
}
print s.greet() + " " + sum;
"""

_ELOX_CTRL_4 = emit_elox('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z')

_KOBOI_CTRL_1 = """\
using std::io

module Counter {
    export static Count = 0

    export fn Increment() {
        Count += 1
    }
}

fn main() {
    while Counter::Count < 4 {
        pln("Count:", Counter::Count)
        Counter::Increment()
    }
}
"""

_KOBOI_CTRL_2 = """\
using std::io

enum Result {
    OK,
    ERROR,
    OTHER
}

Result __RESULT__ = OK

fn main() {
    Point : [int, 2] = {2, 7}
    match (Point[0], Point[1]) {
        (0, 0) >> pln("Origin"),
        (x, 0) >> pln("X-axis:", x),
        (0, y) >> pln("Y-axis:", y),
        (x, y) >> pln("Point:", x, y)
    }
    match __RESULT__ {
        OK >> print("OK"),
        ERROR >> print("ERR"),
        v >> print("OTHER")
    }
}
"""

_KOBOI_CTRL_3 = """\
env AuthID

fn Verify(x: int) -> int requires env AuthID {
    return x * 2 + 1
}

fn main() {
    provide env AuthID
    print("auth=" + "yes", Verify(20))
}
"""

_SCARGOX_CTRL_1 = """\
set name to "Vihan"
set total to 0
for each number from 1 to 5
    add number to total
end
define double with n
    give back n times 2
end
set doubled to double with total
if doubled is greater than 25 then
    print name and doubled
otherwise
    print "low"
end
"""

_SCARGOX_CTRL_2 = """\
fn fib(n: i64) -> i64 {
    if n < 2 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() {
    let mut total: i64 = 0;
    for i in 0..7 {
        total += fib(i);
    }
    write("sum=" + (total as str));
}
"""

_SCARGOX_CTRL_3 = """\
scores = [10, 20, 30]
push(scores, 40)
fn sq(n) { n * n }
print(len(scores), sum(scores), sq(5), upper("ok"))
"""

_SCARGOX_CTRL_4 = """\
repeat 2 times {
    write("x")
}
write(chr(33) + "done")
"""


SPECS = {
    'elox88006': (
        'Elox',
        'Elox Extended-Lox language (native [] arrays/.push, mixed-type + string concat, %, +=/-=/++/--, default/...rest params, anonymous fun, classes/super) / CPython WASI',
        'https://github.com/nathsou/Elox',
        [
            (_ELOX_CTRL_1, '[96, 37, 34, 83]\n'),
            (_ELOX_CTRL_2, 'vals:14,true,2\n'),
            (_ELOX_CTRL_3, 'hi elox! 7\n'),
            (_ELOX_CTRL_4, 'a"b\\c\nd\nZ\n'),
        ],
        [
            'var x = 10; print missing_var;',
            'fun f(a, b) { return a + b; } print f(1);',
            'print 10 % 0;',
        ],
    ),
    'koboi88006': (
        'Koboi',
        'Koboi safety/capability systems language (module/export/::, env/provide/requires, safety modes, enum, match tuple/enum/binding patterns, [T, N] arrays, fn, print/pln) / CPython WASI',
        'https://github.com/Avery-Personal/Koboi',
        [
            (_KOBOI_CTRL_1, 'Count: 0\nCount: 1\nCount: 2\nCount: 3\n'),
            (_KOBOI_CTRL_2, 'Point: 2 7\nOK'),
            (_KOBOI_CTRL_3, 'auth=yes 41'),
        ],
        [
            'env AuthID\nfn Verify() requires env AuthID { pln("ok") }\nfn main() { Verify() }\n',
            'module M { static secret = 1 }\nfn main() { pln(M::secret) }\n',
            'fn main() { Point : [int, 2] = {1, 2, 3} }\n',
        ],
    ),
    'scargox88006': (
        'scargox',
        'Scargox multi-mode language (Plain English set..to/define/if..then..end, Easy, Compact, Typed let/const/fn/for..in, lists, math/string builtins, write/print) / CPython WASI',
        'https://github.com/vihan-giri/scargox',
        [
            (_SCARGOX_CTRL_1, 'Vihan 30\n'),
            (_SCARGOX_CTRL_2, 'sum=20'),
            (_SCARGOX_CTRL_3, '4 100 25 OK\n'),
            (_SCARGOX_CTRL_4, 'xx!done'),
        ],
        [
            'const MAX = 10\nMAX = 20\nprint(MAX)\n',
            'let x: i64 = "bad"\nprint(x)\n',
            'xs = [1, 2]\nprint(xs[5])\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88006a.py', k], tests, ref)
