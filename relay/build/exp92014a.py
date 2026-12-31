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


def _escape_jdx_dq(s):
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
            raise ValueError(f'Unsupported control byte 0x{o:02x} in jdx-lang string')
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


def emit_jdx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jdx-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'System.Output("' + _escape_jdx_dq(left) + D + _escape_jdx_dq(right) + '");\n'
    return _make_source(raw, prog, 'jdx92014')


wrap = {
    'jdx92014': emit_jdx,
}


# --- Positive controls & negative checks ---

_JDX_CTRL_1 = """\
// Module imports, let/const, closures, and class methods (spec-grounded)
import { add, double } from "jdx:math";
import Mul from "jdx:math";

const base = 10;
let label = "JDX";

fname makeAdder(x) {
    fname inner(y) {
        return x + y;
    }
    return inner;
}

class Point {
    fname init(x, y) {
        this.x = x;
        this.y = y;
    }
    fname move(dx, dy) {
        this.x = this.x + dx;
        this.y = this.y + dy;
    }
}

let add5 = makeAdder(5);
let p = Point(add(base, 2), double(3));
p.move(add5(1), Mul(2, 3));
System.Output(label + ":" + p.x + "," + p.y);
"""

_JDX_CTRL_2 = """\
/* Control flow: if/elif/else, while, for, break, continue */
let acc = "";
for (let i = 0; i < 8; i = i + 1) {
    if (i == 2) {
        continue;
    }
    if (i == 6) {
        break;
    }
    if (i < 2) {
        acc = acc + "L";
    } elif (i == 4) {
        acc = acc + "M";
    } else {
        acc = acc + "R";
    }
}
let n = 3;
let sum = 0;
while (n > 0) {
    sum = sum + n;
    n = n - 1;
}
System.Output(acc + ":" + sum);
"""

_JDX_CTRL_3 = """\
// Try/catch, throw, Develoment.Test, SafeExec, and string escapes
fname boom(flag) {
    if (flag) {
        throw "bad-input";
    }
    return 42;
}

try {
    boom(true);
} catch (err) {
    System.Output("caught=" + err.message);
}

Develoment.Test.Assert(1 + 2 * 3 == 7 && !(false || false), "prec");
Develoment.Test.Equal(10 % 3, 1, "mod");
let res = System.SafeExec(boom, false);
System.Output('ok=' + res.ok + '\\tval=' + res.value + '\\"quote\\"');
"""

_JDX_CTRL_4 = """\
// String concatenation, unary minus, comparisons, and jdx:utils
import * as U from "jdx:utils";

let msg = U.Upper("ab") + ":" + U.Lower("XY");
let neg = -5 + 8;
let cmp = (neg >= 3) && (neg != 0) && (2 < 3);
U.Print(msg + ":" + neg + ":" + cmp + ":" + U.Length(msg));
"""


SPECS = {
    'jdx92014': (
        'jdx-lang',
        'Lightweight interpreted language (let/const, fname closures, class/init/this, if/elif/else, while/for, try/catch, modules, System.Output) / CPython WASI',
        'https://github.com/msobrialias-ai/jdx-lang',
        [
            (_JDX_CTRL_1, 'JDX:18,12\n'),
            (_JDX_CTRL_2, 'LLRMR:6\n'),
            (_JDX_CTRL_3, 'caught=bad-input\nok=true\tval=42"quote"\n'),
            (_JDX_CTRL_4, 'AB:xy:3:true:5\n'),
        ],
        [
            'const x;\nSystem.Output(x);\n',
            'const x = 1;\nx = 2;\nSystem.Output(x);\n',
            'return 1;\n',
            'System.Output(10 / 0);\n',
            'fname f(a, b) { return a + b; }\nSystem.Output(f(1));\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92014a.py', k], tests, ref)
