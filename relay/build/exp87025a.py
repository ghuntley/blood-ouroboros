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


def emit_koko(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('koko wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'koko87025')


def emit_sophonpython(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sophon-python wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'connect to table.xaf\n'
        'surface {\n'
        '    "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '}\n'
    )
    return _make_source(raw, prog, 'sophonpython87025')


wrap = {
    'koko87025': emit_koko,
    'sophonpython87025': emit_sophonpython,
}


# --- Positive controls & negative checks ---

_KOKO_CTRL_1 = """\
// Arithmetic, floats, modulo, strings, and type casts
1 + 2 * 3
1 / 1
type(2 / 2)
5.5 % 2.25
int("3") == 3
"two " + "strings"
1 + "two"
"ha" * 3
bool(0)
"""

_KOKO_CTRL_2 = """\
// Closures, recursion, and higher-order map
let map = fn(arr, f) {
    if (len(arr) > 0) {
        [f(first(arr))] + map(rest(arr), f)
    } else {
        []
    }
}
let multiplier = fn(x) { fn(n) { x * n } }
let triple = multiplier(3)
map([1, 2, 4], triple)
map([1, "", true, {}], bool)
"""

_KOKO_CTRL_3 = """\
// Arrays, hashes, and builtins
let xs = [10, 20, 30, 40]
last(xs)
take(xs, 2) + drop(xs, 3)
array("koko")
{ 1: 1, 2: 2 } + { 1: "second", 3: 3 }
len({ 1: 1, 2: true })
"""

_KOKO_CTRL_4 = """\
// Semicolons, conditionals, early return, and casts
let check = fn(n) {
    if (n == 0) { return "zero" }
    if (n < 0) { return "neg" } else { return "pos" }
}
let a = 1; let b = 2
check(0) + ":" + check(a - b) + ":" + check(a + b) + ":" + string(float(7))
"""

_SOPHON_CTRL_1 = """\
connect to app.xaf
// Typed states, arithmetic, power, sqrt, set, and interpolation
state name: string = "Sophon"
state count: integer = 3
state ratio: float = 0.5
state score: number = (count ^ 2) + sqrt(16) * ratio
set count = count + 4
state summary = "{name} count={count} score={score}"

surface {
    summary
}
"""

_SOPHON_CTRL_2 = """\
connect to calc.xaf
function {
    id = "calculate"
    input {
        value: integer
        multiplier: integer = 2
        label: string?
    }
    execute {
        state res = value * multiplier
    }
    output: integer = res
}

function {
    id = "stats"
    input { left: integer right: integer }
    execute {
        state sum = left + right
        state diff = left - right
    }
    output { sum diff }
}

state a = calculate(21)
state b = calculate(multiplier=3, value=5)
state st = stats(9, 4)
state line = "a={a} b={b} sum={st.sum} diff={st.diff}"

surface {
    line
}
"""

_SOPHON_CTRL_3 = """\
connect to rec.xaf
use { datetime }

state bias: integer = 10
function {
    id = "shifted"
    input { x: integer }
    execute {
        state out = x + bias
    }
    output: integer = out
}

state today = date
state yr = date.year
state val = shifted(7)
state msg = "{today} yr={yr} val={val}"

surface {
    msg
}
"""

_SOPHON_CTRL_4 = """\
connect to ui.xaf
use { component }

component {
    id = "overview"
    note { title = "Status" text = "Ready" }
    list { title = "Items" item = "Policy" item = "Vault" }
    table { title = "Info" row "name" "Ada" row "age" 31 }
}

surface {
    "raw:{not_interpolated}"
}
"""


SPECS = {
    'koko87025': (
        'koko',
        'Monkey-inspired Go language with ints/floats/strings/arrays/hashes, closures, first-class fns, if-else, and builtins / CPython WASI',
        'https://github.com/jemmaissroff/koko',
        [
            (_KOKO_CTRL_1, '7\n1.0\nFLOAT\n1.0\ntrue\ntwo strings\n1two\nhahaha\nfalse\n'),
            (_KOKO_CTRL_2, '[3, 6, 12]\n[true, false, true, false]\n'),
            (_KOKO_CTRL_3, '40\n[10, 20, 40]\n[k, o, k, o]\n{ 1: second, 2: 2, 3: 3 }\n2\n'),
            (_KOKO_CTRL_4, 'zero:neg:pos:7.0\n'),
        ],
        [
            'let s = "unterminated\n',
            'let x = 1\nx + unknown_var\n',
            '10 / 0\n',
        ],
    ),
    'sophonpython87025': (
        'sophon-python',
        'Policy-controlled .sph language (connect, state/set, interpolation, + - * / ^ sqrt, typed functions, datetime, component, surface) / CPython WASI',
        'https://github.com/ardakooza/sophon-python',
        [
            (_SOPHON_CTRL_1, 'summary: Sophon count=7 score=11.0\n'),
            (_SOPHON_CTRL_2, 'line: a=42 b=15 sum=13 diff=5\n'),
            (_SOPHON_CTRL_3, 'msg: 2026-01-01 yr=2026 val=17\n'),
            (
                _SOPHON_CTRL_4,
                '[Status]\nReady\n[Items]\n- Policy\n- Vault\n[Info]\nname | Ada\nage | 31\nraw:{not_interpolated}\n',
            ),
        ],
        [
            'state x = 1\nsurface { x }\n',
            'connect to a.xaf\nstate x: integer = "hello"\n',
            'connect to a.xaf\nstate x = 1\nset x = 1\n',
            'connect to a.xaf\nuse { math }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87025a.py', k], tests, ref)
