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


def emit_ape(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ape println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'ape88052')


wrap = {
    'ape88052': emit_ape,
}


# --- Positive controls & negative checks ---

_APE_CTRL_1 = """\
// Arrays, for-in loop, template strings, maps, and if/else if/else
fn contains_item(to_find, items) {
    for (item in items) {
        if (item == to_find) {
            return true
        }
    }
    return false
}

const cities = ["Warszawa", 'Rabka', "Szczecin"]
const city = "Warszawa"
const meta = {"lorem": 1, 'ipsum': 2, dolor: 3}
if (contains_item("Krakow", cities)) {
    println("unexpected")
} else if (contains_item(city, cities)) {
    println(`found ${city}! ${meta.lorem + meta["ipsum"] + meta['dolor']}`)
} else {
    println("missing")
}
"""

_APE_CTRL_2 = """\
// C-style for loop, while, break/continue, bitwise & compound ops
var total = 0
for (var i = 0; i < 10; i++) {
    if (i % 2 == 0) {
        continue
    }
    if (i > 7) {
        break
    }
    total += i
}

var bits = 3
bits <<= 3
bits |= 5
bits ^= 1
bits &= 31

var steps = 0
var n = 16
while (n > 1) {
    n /= 2
    steps++
}
println(`total=${total} bits=${bits} steps=${steps} sum=${2 + 2}`)
"""

_APE_CTRL_3 = """\
// Higher-order functions, closures, maps with `this`, error & recover/crash
const add_1 = fn(a, b) { return a + b }

fn map_items(items, map_fn) {
    const res = []
    for (item in items) {
        append(res, map_fn(item))
    }
    return res
}

const mapped = map_items([1, 2, 3], fn(x) { return add_1(x, 10) })

fn make_person(name) {
    return {
        name: name,
        greet: fn() {
            println(`Hello, I'm ${this.name}`)
        },
    }
}

const p = make_person("Ape")
p.greet()

const err = error("soft fail")
const safe_val = fn() {
    recover (e) {
        return `recovered:${is_error(e)}:${is_error(err)}`
    }
    crash("boom")
    return "unreachable"
}()

println(`mapped=${mapped[0]},${mapped[1]},${mapped[2]} ${safe_val}`)
"""

_APE_CTRL_4 = """\
// Operator overloading on maps (vec2)
fn vec2(x, y) {
    return {
        x: x,
        y: y,
        __operator_add__: fn(a, b) { return vec2(a.x + b.x, a.y + b.y) },
        __operator_sub__: fn(a, b) { return vec2(a.x - b.x, a.y - b.y) },
        __operator_minus__: fn(a) { return vec2(-a.x, -a.y) },
        __operator_mul__: fn(a, b) {
            if (is_number(a)) {
                return vec2(b.x * a, b.y * a)
            } else if (is_number(b)) {
                return vec2(a.x * b, a.y * b)
            } else {
                return vec2(a.x * b.x, a.y * b.y)
            }
        },
    }
}

const a = vec2(2, 5)
const b = vec2(4, -1)
const c = -(a + b) * 3 - vec2(1, 2)
println(`vec=(${c.x},${c.y})`)
"""


SPECS = {
    'ape88052': (
        'ape',
        'Ape dynamically-typed procedural/bytecode-VM language (const/var, // comments, double/single/template strings, arrays, maps/this, operator overloading, for-in/C-for/while, fn/closures, recover/crash/error, println) / CPython WASI',
        'https://github.com/kgabis/ape',
        [
            (_APE_CTRL_1, 'found Warszawa! 6\n'),
            (_APE_CTRL_2, 'total=16 bits=28 steps=4 sum=4\n'),
            (_APE_CTRL_3, "Hello, I'm Ape\nmapped=11,12,13 recovered:true:true\n"),
            (_APE_CTRL_4, 'vec=(-19,-14)\n'),
        ],
        [
            'const c = 2\nc = 1\n',
            'println("unterminated\n',
            'crash("unrecovered error")\n',
            'println(1 / 0)\n',
            'if (true) {\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88052a.py', k], tests, ref)
