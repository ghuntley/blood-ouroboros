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
        elif c == '\a':
            out.append('\\a')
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


def emit_crafting(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Crafting wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'std::Println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'crafting82004')


def emit_rrl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RRL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'display("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rrl82004')


def emit_laping(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Laping wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'laping82004')


def emit_effectscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('EffectScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'console.log("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'effectscript82004')


wrap = {
    'crafting82004': emit_crafting,
    'rrl82004': emit_rrl,
    'laping82004': emit_laping,
    'effectscript82004': emit_effectscript,
}


_CRAFTING_CTRL_1 = """\
// Loop, arithmetic, and string concatenation
var i = 1;
var sum = 0;
while (i <= 5) {
    if (i != 3 and i < 6) {
        sum = sum + i;
    }
    i = i + 1;
}
std::Println("sum=" + sum);
"""

_CRAFTING_CTRL_2 = """\
// Bytearray, GetType, and BytearrayToString
var raw = std::StringToBytearray("craft");
var tag = std::GetType(raw);
if (tag == "Bytearray") {
    std::Println(tag + ":" + std::BytearrayToString(raw));
}
var nums = [10, 20, 30];
std::Println(std::GetType(nums) + ":" + nums.len());
std::Exit(0);
std::Println("unreachable");
"""

_CRAFTING_CTRL_3 = """\
// Recursive function and boolean logic
fn fact(n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}
var ok = true and not false;
std::Println("fact=" + fact(6) + " ok=" + ok);
"""

_RRL_CTRL_1 = """\
# OOP with inheritance and string formatting
class Vehicle
  def __init__(name)
    self.name = name
  enddef

  def label()
    return "Vehicle: " + self.name
  enddef
endclass

class Robot(Vehicle)
  def __init__(name, speed)
    self.name = name
    self.speed = speed
  enddef

  def label()
    return "Robot: " + self.name + " @ " + str(self.speed)
  enddef
endclass

r = Robot("Atlas", 5)
display(r.label())
"""

_RRL_CTRL_2 = """\
# Loops: repeat, while, do while, for, and math import
import math
total = 0
for n in range(1, 5)
  total = total + n
endfor
c = 0
repeat 3
  c = c + 1
endrepeat
k = 0
do while k < 2
  k = k + 1
endwhile
display("sum:", total, "rep:", c, "do:", k, "root:", int(math.sqrt(25)))
"""

_RRL_CTRL_3 = """\
# Functions, conditionals, and robot simulator
def clamp_step(v)
  if v > 10
    return 10
  elif v > 0
    return v
  else
    return 0
  endif
enddef

robot.move(clamp_step(4))
robot.rotate(90)
robot.move(clamp_step(3))
robot.stop()
display(robot)
"""

_LAPING_CTRL_1 = """\
# Records, methods, pipelines, and formatted interpolation
record Sale(shop, price, qty)
fn Sale.total(s) => s.price * s.qty

sales = [Sale("East", 120, 3), Sale("West", 110, 4), Sale("East", 40, 2)]
east = sales -> filter(fn s => s.shop == "East") -> map(fn s => s.total()) -> sum()
print("east={east:>4}")
"""

_LAPING_CTRL_2 = """\
# Postfix modifiers, comprehensions, chained comparisons, defaults, and ternary
config = {server: {host: "example.com"}}
port = config.server.port else 8080
x = 5
tag = 1 < x < 10 then "in" else "out"
xs = [n * 2 for n in 1..5 if n % 2 == 1]
print(port, tag, xs, xs is list)
"""

_LAPING_CTRL_3 = """\
# Match, try/catch/finally, and tests skipped on normal run
test "skipped test" {
    expect 1 == 2
}

fn classify(n) {
    return match n {
        0 => "zero",
        1 => "one",
        _ => "many",
    }
}

out = ""
try {
    throw "boom"
} catch err {
    out = classify(2) + ":" + err
} finally {
    print(out)
}
"""

_ES_CTRL_1 = """\
// ADTs, exhaustive match, and expression-oriented if
type Shape = Circle(radius: number) | Rectangle(width: number, height: number)

let area = (shape: Shape): number =>
  match shape {
    Circle(r) => 3 * r * r
    Rectangle(w, h) => w * h
  }

let s = Circle(4)
let kind = if (area(s) > 40) "big" else "small"
console.log("${kind}:${area(s)}")
"""

_ES_CTRL_2 = """\
// Null safety, extension functions, tuples, and named arguments
fun number.double(): number => this * 2

let greet = (name: string, title: string = "Dr"): string => "${title} ${name}"
let user: string? = null
let name = user?.toUpperCase() ?? "Anon"
let pair = (10, greet(title: "Prof", name: "Ada"))
console.log(pair.0.double(), pair.1, name)
"""

_ES_CTRL_3 = """\
// Ranges, arrays, Set, Map, BigInt, and try/catch expression
var total = 0
for (i in 0..<5) {
  total = total + i
}
let sq = [1, 2, 3].map(x => x * x).join("-")
let big = 40n + 2n
let recovered = try {
  throw "err"
} catch (e) {
  "ok:" + e
}
let s = Set([1, 2, 2, 3])
console.log(total, sq, big, recovered, s.size)
"""


SPECS = {
    'crafting82004': (
        'crafting',
        'Crafting C-like imperative language (var/while/if/fn/Bytearray/std::Println/GetType/Exit) / CPython WASI',
        'https://github.com/agrawal-d/crafting',
        [
            (_CRAFTING_CTRL_1, 'sum=12\n'),
            (_CRAFTING_CTRL_2, 'Bytearray:craft\narray:3\n'),
            (_CRAFTING_CTRL_3, 'fact=720 ok=true\n'),
        ],
        [
            'std::Println(missing_var);\n',
            'std::Exit(1);\n',
        ],
    ),
    'rrl82004': (
        'RRL_OpenSource',
        'RRL Python-transpiled scripting/robotics language (display/if-endif/repeat/while/for/def/class/robot) / CPython WASI',
        'https://github.com/PriyanshuRaut/RRL_OpenSource',
        [
            (_RRL_CTRL_1, 'Robot: Atlas @ 5\n'),
            (_RRL_CTRL_2, 'sum: 10 rep: 3 do: 2 root: 5\n'),
            (_RRL_CTRL_3, 'Robot(x=4, y=3, angle=90)\n'),
        ],
        [
            'import os\ndisplay("disallowed")\n',
            'if 1 > 0\n  display("unclosed")\n',
        ],
    ),
    'laping82004': (
        'laping-lang',
        'Laping pipeline-oriented language (record/fn/->/else/then/postfix/comprehensions/is/match/try) / CPython WASI',
        'https://github.com/Lapius7/laping-lang',
        [
            (_LAPING_CTRL_1, 'east= 440\n'),
            (_LAPING_CTRL_2, '8080 in [2, 6, 10] true\n'),
            (_LAPING_CTRL_3, 'many:boom\n'),
        ],
        [
            'MAX_VAL = 10\nMAX_VAL = 20\n',
            'x = [1, 2]\nprint(x is lsit)\n',
        ],
    ),
    'effectscript82004': (
        'effectscript',
        'EffectScript typed JS-interop language (let/var/?./??/ADTs/match/tuples/ranges/Set/Map/console.log) / CPython WASI',
        'https://github.com/EffectScript/effectscript',
        [
            (_ES_CTRL_1, 'big:48\n'),
            (_ES_CTRL_2, '20 Prof Ada Anon\n'),
            (_ES_CTRL_3, '10 1-4-9 42 ok:err 3\n'),
        ],
        [
            'let x = 1\nx = 2\nconsole.log(x)\n',
            'let u = null\nconsole.log(u.name)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82004a.py', k], tests, ref)
