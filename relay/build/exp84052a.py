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


def _escape_pascar(s):
    out = []
    n = len(s)
    i = 0
    while i < n:
        c = s[i]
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
        elif c == '#' and i + 1 < n and s[i + 1] == '{':
            out.append('\\#')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
        i += 1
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


def emit_oite(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Oite wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'console.log("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'oite84052')


def emit_pascar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pascar wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "writeln('" + _escape_pascar(left) + D + _escape_pascar(right) + "')\n"
    return _make_source(raw, prog, 'pascar84052')


def emit_ika(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'ika84052')


wrap = {
    'oite84052': emit_oite,
    'pascar84052': emit_pascar,
    'ika84052': emit_ika,
}


_OITE_CTRL_1 = """\
function fib(n) {
  if (n < 2) return n;
  return fib(n - 1) + fib(n - 2);
}

let acc = 0;
for (let i = 0; i < 8; i++) {
  if (i == 3) continue;
  if (i == 6) break;
  acc += i;
}
console.log(fib(8), acc);
"""

_OITE_CTRL_2 = """\
function counter() {
  let count = 0;
  return () => {
    count = count + 1;
    return count;
  };
}

let next = counter();
let add = (a, b) => a + b;
let obj = { x: 10, y: 20 };
obj.z = 30;
let arr = [1, 2, 3];
arr.push(4);
console.log(next(), next(), add(obj["x"], obj.z), arr.length, arr[3]);
"""

_OITE_CTRL_3 = """\
class Animal {
  name: string;
  constructor(name: string) {
    this.name = name;
  }
  speak() {
    console.log(this.name + " makes a sound");
  }
}

class Dog extends Animal {
  breed: string;
  #tricks = 0;
  constructor(name: string, breed: string) {
    super(name);
    this.breed = breed;
  }
  learn() {
    this.#tricks++;
  }
  speak() {
    console.log(this.name + " barks!", this.#tricks);
  }
}

let dog = new Dog("Buddy", "Golden");
dog.learn();
dog.learn();
dog.speak();
console.log(dog["#tricks"]);
"""

_OITE_CTRL_4 = """\
class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

let x = 10;
let y = x;
console.log(x, y);

try {
  throw new HttpError(404, "missing");
} catch (e) {
  console.log("caught", e.status, e.message);
} finally {
  console.log("done");
}
"""


_PASCAR_CTRL_1 = """\
function fact(n)
begin
  if n < 2 then
    1
  else
    n * fact(n - 1)
  end
end

var i = 0
var sum = 0
while i < 5 do
begin
  i := i + 1
  sum := sum + i
end

writeln(fact(6))
writeln(sum)
"""

_PASCAR_CTRL_2 = """\
const nums = [
  1
  2
  3
  4
]
const inc = map(nums){x => x + 1}
const total = foldLeft(inc)(0){x, y => x + y}
writeln(head(inc))
writeln(tail(inc))
writeln(size(cons(9)(nums)))
writeln(isEmpty([]))
writeln(total)
"""

_PASCAR_CTRL_3 = """\
const m = %[
  'A' : 1
  'B' : 2
]
const s = %(1 2 3)
val tag = 'ok'
val msg = 'map=#{m Map#get 'A'} miss=#{m Map#get 'C'} tag=#{tag}'
writeln(msg)
writeln(substring('FOOBAR', 1, 4))
writeln(at('BAR', 2))
writeln(matches('199', '[0-9]+'))
writeln(s Set#contains 2)
"""

_PASCAR_CTRL_4 = """\
(* nested (* comment *) check *)
const b = 127BY
const sh = 100S
const lg = 100L
val d = (100 :> Double)
val sq = sqrt(9.0)
assert(2 == 1 + 1)
assertResult(5)((x => x + 2)(3))
writeln(d)
writeln(sq)
writeln(floor(-1.5))
writeln(ceil(4.4))
writeln(abs(-10.5))
"""


_IKA_CTRL_1 = """\
// Fibonacci sequence using recursion
fn fib(n: i32) i32 {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() void {
    var i: i32 = 0;
    while (i < 8) : (i += 1) {
        "%d\\n", fib(i);
    }
}
"""

_IKA_CTRL_2 = """\
"Hello world!\\n";
"""

_IKA_CTRL_3 = """\
fn gcd(a: i32, b: i32) i32 {
    while (b != 0) {
        var t: i32 = a % b;
        a = b;
        b = t;
    }
    return a;
}

fn main() void {
    var g: i32 = gcd(48, 18);
    "%d %s\\n", g, "ok";
}
"""

_IKA_CTRL_4 = """\
/* sum even numbers */
fn sum_even(n: i32) i32 {
    var acc: i32 = 0;
    var i: i32 = 1;
    while (i <= n) : (i += 1) {
        if (i % 2 == 0) {
            acc += i;
        }
    }
    return acc;
}

fn main() void {
    "%d\\n", sum_even(10);
}
"""


SPECS = {
    'oite84052': (
        'oite',
        'Oite JS-like language with Rust-inspired top-level move/borrow semantics, functions/arrows/closures, classes with extends/super/#private fields, try/catch/finally, console.log / CPython WASI',
        'https://github.com/warpy-ai/oite',
        [
            (_OITE_CTRL_1, '21 12\n'),
            (_OITE_CTRL_2, '1 2 40 4 4\n'),
            (_OITE_CTRL_3, 'Buddy barks! 2\nundefined\n'),
            (_OITE_CTRL_4, '10 10\ncaught 404 missing\ndone\n'),
        ],
        [
            'let a = { value: 42 };\nlet b = a;\nconsole.log(a.value);\n',
            'class C { #n = 1; }\nlet c = new C();\nconsole.log(c.#n);\n',
            'console.log(missing_var);\n',
        ],
    ),
    'pascar84052': (
        'pascar',
        'Pascar statically-typed Pascal-like language with HM/row-polymorphic style syntax, var/const/val, :=, if/then/else/end, while/do/begin/end, lambdas, space-sensitive lists/maps/sets, string interpolation, writeln / CPython WASI',
        'https://github.com/kmizu/pascar',
        [
            (_PASCAR_CTRL_1, '720\n15\n'),
            (_PASCAR_CTRL_2, '2\n[3, 4, 5]\n5\ntrue\n14\n'),
            (_PASCAR_CTRL_3, 'map=1 miss=null tag=ok\nOOB\nR\ntrue\ntrue\n'),
            (_PASCAR_CTRL_4, '100.0\n3.0\n-2\n5\n10.5\n'),
        ],
        [
            'const c = 10\nc := 20\n',
            'assert(3 > 5)\n',
            'ToDo()\n',
        ],
    ),
    'ika84052': (
        'ika',
        'Ika Zig-inspired compiled language (fn/var/i32/void, if/else, while (cond) : (step), arithmetic/modulo, printf-style "..." / "%d" statements, // and /* */ comments) / CPython WASI',
        'https://github.com/evanlin96069/ika',
        [
            (_IKA_CTRL_1, '0\n1\n1\n2\n3\n5\n8\n13\n'),
            (_IKA_CTRL_2, 'Hello world!\n'),
            (_IKA_CTRL_3, '6 ok\n'),
            (_IKA_CTRL_4, '30\n'),
        ],
        [
            'fn main() void {\n  "%d\\n", missing;\n}\n',
            'fn main() void {\n  var x: i32 = 10 / 0;\n}\n',
            'fn main() void {\n  return 1;\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84052a.py', k], tests, ref)
