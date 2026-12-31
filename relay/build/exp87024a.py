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


def emit_flavor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'flavor87024')


def emit_sloppy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sloppy-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'sloppy87024')


wrap = {
    'flavor87024': emit_flavor,
    'sloppy87024': emit_sloppy,
}


# --- Positive controls ---

_FLAVOR_CTRL_1 = """\
// Quickstart tour: functions, arrays, loops, lambdas, closures
fn scale_and_sum(values: [int], factor: int) -> int {
    let total: int = 0;
    let idx: int = 0;
    let count: int = 3;
    while idx < count {
        if values[idx] % 2 == 0 {
            total = total + values[idx];
        }
        idx++;
    }
    return total * factor;
}

fn choose(flag: bool) -> (int) -> int {
    if flag {
        return <value: int> -> int {
            return value;
        };
    } else {
        return <value: int> -> int {
            return value * -1;
        };
    }
}

let numbers: [int] = [2, 5, 8];
let scaler = choose(false);
let result = scaler(scale_and_sum(numbers, 2));
print "Result=", result, ", first element=", numbers[0], "\\n";
"""

_FLAVOR_CTRL_2 = """\
/* Floats, booleans, strings, break, and decrement */
let sum: float = 0.0;
let step: int = 5;
while step > 0 {
    if step == 2 {
        break;
    }
    sum = sum + 1.5;
    step--;
}
let ok: bool = (sum == 4.5) && !(step != 2);
let msg: string = "sum=" + "4.5";
if ok || false {
    print msg, " step=", step, " ok=", ok, "\\n";
}
"""

_FLAVOR_CTRL_3 = """\
// Recursive function and nested arrays
fn fib(n: int) -> int {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

let grid: [[int]] = [[1, 2], [3, 4]];
grid[1][0] = fib(7);
print "fib(7)=", grid[1][0], " corner=", grid[0][1], "\\n";
"""

_FLAVOR_CTRL_4 = """\
// Higher-order closure counter
fn make_adder(base: int) -> (int) -> int {
    return <delta: int> -> int {
        return base + delta;
    };
}

let add10 = make_adder(10);
let add25 = make_adder(25);
print "a=", add10(5), " b=", add25(-3), "\\n";
"""

_SLOPPY_CTRL_1 = """\
# Recursion, arrays, UFCS sort/map, and partial application
fib = (n: int) -> int:
    if n < 2: return n
    fib(n - 1) + fib(n - 2)

nums = [5 3 9 1]
nums.sort()
squares = nums.map((x): x * x)
add = (a: int, b: int): a + b
print(squares, add(1, _)(41), fib(10))
"""

_SLOPPY_CTRL_2 = """\
# Elementwise broadcasting, dotted calls, and 2D matrix multiplication
nums = [1.0 2.0 3.0]
scaled = nums .* 2.5 .+ 1.0
roots = sqrt.([4.0 9.0 16.0])
mat = [1 2; 3 4] * [2 0; 1 2]
print(scaled, roots, mat)
"""

_SLOPPY_CTRL_3 = """\
# Structs, vec2, compound assignment, and loops
struct Player:
    name: str
    hp: int

p = Player("hero", 10)
p.hp += 15
pos = vec2(1, 2)
pos += vec2(3, 4) * 2
total = 0
for x in [2, 4, 6]:
    total += x
print(p.name, p.hp, pos.x, pos.y, total)
"""

_SLOPPY_CTRL_4 = """\
# Maps, sets, conditionals, and user UFCS
counts = {"a": 1, "b": 2}
counts["c"] = counts["a"] + counts["b"]
tags = {3, 1, 2, 1}
double_add = (x, y): x * 2 + y
val = 7.double_add(5)
if val > 15:
    print("big", counts["c"], tags.len())
else:
    print("small")
"""


SPECS = {
    'flavor87024': (
        'Flavor',
        'Statically-annotated imperative/functional language (let/fn/closures/arrays/while/if-else/print) / CPython WASI',
        'https://github.com/Mitra98t/Flavor',
        [
            (_FLAVOR_CTRL_1, 'Result=-20, first element=2\n'),
            (_FLAVOR_CTRL_2, 'sum=4.5 step=2 ok=true\n'),
            (_FLAVOR_CTRL_3, 'fib(7)=13 corner=2\n'),
            (_FLAVOR_CTRL_4, 'a=15 b=22\n'),
        ],
        [
            'let x: int = "wrong";\n',
            'print unknown_var;\n',
            'break;\n',
        ],
    ),
    'sloppy87024': (
        'sloppy-lang',
        'Indentation-scoped statically-typed game/scripting language (lambdas/partial _/UFCS/matrices/broadcasting/structs) / CPython WASI',
        'https://github.com/david-andrew/sloppy-lang',
        [
            (_SLOPPY_CTRL_1, '[1, 9, 25, 81] 42 55\n'),
            (_SLOPPY_CTRL_2, '[3.5, 6.0, 8.5] [2.0, 3.0, 4.0] [4 4; 10 8]\n'),
            (_SLOPPY_CTRL_3, 'hero 25 7.0 10.0 12\n'),
            (_SLOPPY_CTRL_4, 'big 3 3\n'),
        ],
        [
            'print(missing_ident)\n',
            'if true:\n    x = 1\n  y = 2\n',
            'x = [1 2] .+ [1 2 3]\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87024a.py', k], tests, ref)
