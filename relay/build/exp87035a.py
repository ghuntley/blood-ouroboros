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


def emit_pycp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        prog = 'import io\nio.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    else:
        left, right = raw.split(D)
        prog = 'import io\nio.stdout.write("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'pycp87035')


def emit_rapscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rapscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'cypher {\n    flow "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n}\n'
    return _make_source(raw, prog, 'rapscript87035')


def emit_airplane(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('airplanelanguage wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'airplane87035')


wrap = {
    'pycp87035': emit_pycp,
    'rapscript87035': emit_rapscript,
    'airplane87035': emit_airplane,
}


# --- Positive controls & negative checks ---

_PYCP_CTRL_1 = """\
// Variables, arithmetic, shifts, and containers
import io
import pycp

let a = 23 - 5 * 7
let b = 2 ** 3
let c = 1 << 4
let xs = [10, 20] + [30]
let fl = #[1, 2, 3]
let mp = #{"k": 9}
io.print(a, b, c, xs[-1], fl.length(), mp["k"])
"""

_PYCP_CTRL_2 = """\
/* Control flow: loop, for..in pycp.range, match expression */
import io
import pycp

let total = 0
for i in pycp.range(1, 6, 1) {
    if i == 3 {
        continue
    }
    total += i
}
let found = loop {
    let n = 7
    if n > 5 {
        break n * 2
    }
}
let tag = match found {
    10 or 12 => "even-mid",
    x if x > 12 => "high",
    _ => "other"
}
io.print(total, found, tag)
"""

_PYCP_CTRL_3 = """\
// Functions, closures, default/variadic args, and classes with inheritance
import io

func make_adder(base, *rest, scale = 1) {
    let extra = 0
    for r in rest {
        extra += r
    }
    return func(x) {
        return (base + extra + x) * scale
    }
}

class Base {
    func __initialize__(self, v) {
        self.v = v
    }
}

class Child inherits Base {
    func __initialize__(self, v, k) {
        self.v = v + k
    }
    func __string__(self) {
        return "Child"
    }
}

let add10 = make_adder(4, 1, 2, scale = 2)
let obj = Child(5, 3)
io.print(add10(3), obj, obj.v)
"""

_PYCP_CTRL_4 = """\
// Exceptions (try/catch/throw/try?), maths, and sstream
import io
import pycp
import maths
from sstream import StringStream

let ss = StringStream()
ss << "floor=" << maths.floor(4.9) << " gcd=" << maths.gcd(24, 18)

try {
    throw pycp.exceptions.ValueError("boom")
} catch pycp.exceptions.ValueError as e {
    ss << " caught:" << e.message
} catch {
    ss << " other"
}

func fail_fn() {
    throw pycp.exceptions.ValueError("x")
}

let safe = try? fail_fn()
io.print(ss.str(), safe)
"""

_RAPSCRIPT_CTRL_1 = """\
// Variables, strings, booleans, void, and flow
cypher {
    spit artist = "Eminem"
    spit age = 51
    spit is_goat = real
    spit is_fake = fake
    spit nothing = void
    flow "Artist:", artist, age, is_goat, is_fake, nothing
}
"""

_RAPSCRIPT_CTRL_2 = """\
/* Conditionals (battle/defeat) and comparisons */
verse classify(score) {
    battle (score >= 90) {
        return "platinum"
    } defeat {
        battle (score > 50) {
            return "gold"
        } defeat {
            return "rookie"
        }
    }
}

cypher {
    flow classify(95), classify(70), classify(20)
}
"""

_RAPSCRIPT_CTRL_3 = """\
// Recursion, arithmetic precedence, and string concatenation
verse fact(n) {
    battle (n <= 1) {
        return 1
    } defeat {
        return n * fact(n - 1)
    }
}

cypher {
    spit v = 2 + 3 * 4
    flow "v=" + v + " fact=" + fact(5)
}
"""

_RAPSCRIPT_CTRL_4 = """\
// Lexical scoping and multi-argument verse calls
verse battle_round(r1, r2, rnd) {
    spit s1 = rnd * 2
    spit s2 = rnd * 3
    battle (s1 > s2) {
        return r1
    } defeat {
        return r2
    }
}

cypher {
    spit winner = battle_round("Alpha", "Beta", 3)
    flow "Winner:", winner
}
"""

_AIRPLANE_CTRL_1 = """\
// Typed declarations, flight_level, waypoint, and arithmetic
speed -> int = 250
altitude -> int = 35000
fl -> flight_level = 350
ratio -> float = 7.5
wpt -> waypoint = "BUXEV"
msg -> string = "Cruise " + wpt
print(msg)
print(speed + fl)
print(ratio * 2)
"""

_AIRPLANE_CTRL_2 = """\
// While loop, += mutation, and conditional check
current_altitude -> int = 1000
target_altitude -> int = 3500
vertical_speed -> int = 1000
steps -> int = 0
while (current_altitude < target_altitude) {
    current_altitude += vertical_speed
    steps += 1
    if (current_altitude >= 3000) {
        print("Near cruise")
    }
}
print(steps)
print(current_altitude)
"""

_AIRPLANE_CTRL_3 = """\
// Function definition, group parameter typing, recursion, and return
function fact(n -> int) {
    if (n <= 1) {
        return 1
    }
    return n * fact(n - 1)
}

function total_climb(a, b, c -> int) {
    return a + b * c
}

print(fact(6))
print(total_climb(100, 20, 5))
"""

_AIRPLANE_CTRL_4 = """\
// Built-in MATHFUNC and logical operators
val -> float = sqrt(144) + pow(2, 5) - abs(-4)
print(round(val))
flag -> int = 10
if (!(flag == 5) && (flag < 5 || flag > 8)) {
    print(ceil(3.2) + floor(4.8))
}
"""


SPECS = {
    'pycp87035': (
        'Pycp',
        'Pycp C++17 brace-delimited Python-like bytecode/AOT language (let, func, loop/match, class/inherits, try/catch, #[ ]/#{}, io/pycp/maths/sstream) / CPython WASI',
        'https://github.com/Cheryhole/Pycp',
        [
            (_PYCP_CTRL_1, '-12 8 16 30 3 9\n'),
            (_PYCP_CTRL_2, '12 14 high\n'),
            (_PYCP_CTRL_3, '20 Child 8\n'),
            (_PYCP_CTRL_4, 'floor=4 gcd=6 caught:boom None\n'),
        ],
        [
            '# Python comment rejected as preprocessor directive\nimport io\nio.print("bad")\n',
            'import io\nx = 10\nio.print(x)\n',
            'import io\nio.print(10 // 3)\n',
            'import io\nif True {\n    io.print("unclosed")\n',
        ],
    ),
    'rapscript87035': (
        'rapscript',
        'RapScript hip-hop-themed imperative/functional language (cypher, spit, verse, battle/defeat, flow, real/fake/void, // and /* */) / CPython WASI',
        'https://github.com/RahulBhalley/rapscript',
        [
            (_RAPSCRIPT_CTRL_1, 'Artist: Eminem 51 real fake void\n'),
            (_RAPSCRIPT_CTRL_2, 'platinum gold rookie\n'),
            (_RAPSCRIPT_CTRL_3, 'v=14 fact=120\n'),
            (_RAPSCRIPT_CTRL_4, 'Winner: Beta\n'),
        ],
        [
            'flow "missing cypher block"\n',
            'cypher {\n    flow undefined_var\n}\n',
            'cypher {\n    spit x = 10 / 0\n}\n',
            'cypher {\n    battle (1 == 1) {\n        flow "unclosed"\n}\n',
        ],
    ),
    'airplane87035': (
        'airplanelanguage',
        'Airplane Code Language statically-annotated imperative/functional language (var -> type = expr, while, if, function, MATHFUNC, waypoint/flight_level, print) / CPython WASI',
        'https://github.com/andrebrito16/airplanelanguage',
        [
            (_AIRPLANE_CTRL_1, 'Cruise BUXEV\n600\n15\n'),
            (_AIRPLANE_CTRL_2, 'Near cruise\nNear cruise\n3\n4000\n'),
            (_AIRPLANE_CTRL_3, '720\n200\n'),
            (_AIRPLANE_CTRL_4, '40\n8\n'),
        ],
        [
            'waypoint_bad -> waypoint = "QUALQUER COISA"\n',
            'undeclared = 42\n',
            'x -> int = "not an int"\n',
            'while (1 < 2) {\n    print("unclosed")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87035a.py', k], tests, ref)
