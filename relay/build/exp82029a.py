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


def _escape_milsi_double(s):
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
            out.append('\\u{%04x}' % o)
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


def emit_lovax(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lovax wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = 'say "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'lovax82029')


def emit_milsi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Milsi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_milsi_double(left)
    er = _escape_milsi_double(right)
    prog = 'print("{}", "' + el + D + er + '")\n'
    return _make_source(raw, prog, 'milsi82029')


def emit_voltz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Voltz wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print("' + el + D + er + '");\n'
    return _make_source(raw, prog, 'voltz82029')


wrap = {
    'lovax82029': emit_lovax,
    'milsi82029': emit_milsi,
    'voltz82029': emit_voltz,
}


# --- Positive controls & negative checks ---

_LOVAX_CTRL_1 = """\
struct Player:
    hp = 100
    name = "hero"
    target = null
    fn hurt(amount):
        this.hp -= amount
    fn status():
        return "{this.name}: {this.hp} hp"

enum State: IDLE, WALK, ATTACK

set p = Player(80, "Aria", null)
p.hurt(30)
say p.status()
say State.ATTACK
set label = p.target?.name ?? "no target"
set double = fn(x) -> x * 2
say label, double(7)
"""

_LOVAX_CTRL_2 = """\
use math as m
use game: signal, connect, emit

set player = {"name": "Kai", "hp": 100}
set damaged = signal()
fn on_damage(amount):
    player.hp -= amount
connect(damaged, on_damage)
emit(damaged, 25)
say "HP: {player.hp}, lerp: {m.lerp(0, 10, 0.5)}"

fn counter():
    set n = 0
    fn bump():
        n += 1
        return n
    return bump

set c = counter()
say c(), c(), filter([1, 2, 3, 4], fn(x) -> x % 2 == 0)
"""

_LOVAX_CTRL_3 = """\
for i in range(10, 0, -3):
    say i

set state = "paused"
match state:
    "running":
        say "active"
    "paused", "waiting":
        say "idle"
    _:
        say "unknown"

try:
    check(false, "bad state")
catch e:
    say "caught: {e}"
finally:
    say "done"
"""

_MILSI_CTRL_1 = """\
let price = 100
let discount = 10
let total = price - discount
print("Price: {} {}", total, "USD")
print("Total: " + total)

let mut counter = 0
while counter < 3 {
    counter += 1
    print("Step {}", counter)
}
"""

_MILSI_CTRL_2 = """\
fn factorial(n) {
    if n <= 1 {
        return 1
    }
    return n * factorial(n - 1)
}

fn main() {
    let numbers = [3, 8, 1, 6]
    let more = push(numbers, 10)
    print("5! = {}", factorial(5))
    print("last={} len={} max={}", more[-1], len(more), max(more))
}
"""

_MILSI_CTRL_3 = """\
let greeting = "Hi"
fn greet(who) {
    if len(who) > 3 {
        return "Hello, " + who + "!"
    } else {
        return greeting + " " + who
    }
}
print(greet("Ada"))
print(greet("Milsi"))
"""

_VOLTZ_CTRL_1 = """\
fn greet(name) {
  return "hello, ${name}!";
}

let people = ["Ada", "Grace"];
for person in people {
  print(greet(person));
}
print(7 / 2, 7 % 3, 2 ** 10);
print(!nil, !false, !0, nil || "default");
"""

_VOLTZ_CTRL_2 = """\
fn makeCounter() {
  let n = 0;
  return fn() => n += 1;
}

let next = makeCounter();
print(next(), next());

let result = [1, 2, 3, 4]
  .map(fn(x) => x * x)
  .filter(fn(x) => x % 2 == 0)
  .reduce(fn(acc, x) => acc + x, 0);
print(result);
"""

_VOLTZ_CTRL_3 = """\
let person = {name: "Ada", age: 36};
person.age += 1;
person.city = "London";
print(person.name, person["age"], person.missing, person.keys().join(","));

let s = "  hello  ";
print(s.trim().upper(), "ab" * 3);
"""


SPECS = {
    'lovax82029': (
        'lovax',
        'Lovax indentation-scoped language (set/fn/struct/enum/match/try-catch/?. /??/say/use modules) / CPython WASI',
        'https://github.com/uixova/lovax',
        [
            (_LOVAX_CTRL_1, 'Aria: 50 hp\n2\nno target 14\n'),
            (_LOVAX_CTRL_2, 'HP: 75, lerp: 5.0\n1 2 [2, 4]\n'),
            (_LOVAX_CTRL_3, '10\n7\n4\n1\nidle\ncaught: bad state\ndone\n'),
        ],
        [
            'score = 1\n',
            'fn f(a):\n    return a\nsay f(1, 2)\n',
        ],
    ),
    'milsi82029': (
        'milsi',
        'Milsi Rust-inspired scripting language (let/let mut/fn/if-else/while/arrays/format print/fn main) / CPython WASI',
        'https://github.com/MilsiOS/milsi',
        [
            (_MILSI_CTRL_1, 'Price: 90 USD\nTotal: 90\nStep 1\nStep 2\nStep 3\n'),
            (_MILSI_CTRL_2, '5! = 120\nlast=10 len=5 max=10\n'),
            (_MILSI_CTRL_3, 'Hi Ada\nHello, Milsi!\n'),
        ],
        [
            'let x = 1\nx = 2\n',
            'fn add(a, b) {\n    return a + b\n}\nprint(add(1))\n',
        ],
    ),
    'voltz82029': (
        'voltz',
        'Voltz brace-scoped scripting language (let/const/fn/closures/arrays/maps/methods/${...}/print) / CPython WASI',
        'https://github.com/CodeMan924/voltz',
        [
            (_VOLTZ_CTRL_1, 'hello, Ada!\nhello, Grace!\n3.5 1 1024\ntrue true false default\n'),
            (_VOLTZ_CTRL_2, '1 2\n20\n'),
            (_VOLTZ_CTRL_3, 'Ada 37 nil name,age,city\nHELLO ababab\n'),
        ],
        [
            'const greeting = "hi";\ngreeting = "bye";\n',
            'print(1 + "2");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82029a.py', k], tests, ref)
