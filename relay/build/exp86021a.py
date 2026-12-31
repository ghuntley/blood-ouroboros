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


def _parseeval_expr_parts(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 and c != '"':
            buf.append(c)
        else:
            if buf:
                parts.append('"' + ''.join(buf) + '"')
                buf = []
            parts.append(f'CHR$({o})')
    if buf:
        parts.append('"' + ''.join(buf) + '"')
    return parts


def emit_parseeval(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    left_parts = _parseeval_expr_parts(left)
    if left_parts:
        lines.append('PRINT ' + ' + '.join(left_parts) + ';')
    lines.append('PRINT "' + D + '";')
    right_parts = _parseeval_expr_parts(right)
    if right_parts:
        lines.append('PRINT ' + ' + '.join(right_parts) + ';')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'parseeval86021')


def _bread_ops(s):
    ops = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 and c != '~':
            buf.append(c)
        else:
            if buf:
                ops.append('~' + ''.join(buf) + '~ | printstr')
                buf = []
            ops.append(f'{o} | emit')
    if buf:
        ops.append('~' + ''.join(buf) + '~ | printstr')
    return ops


def emit_bread(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    ops = []
    ops.extend(_bread_ops(left))
    ops.append('~' + D + '~ | printstr')
    ops.extend(_bread_ops(right))
    prog = '[\n    ' + '\n    '.join(ops) + '\n]\n'
    return _make_source(raw, prog, 'bread86021')


def emit_openscripting(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('openscripting println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import { println } from "core:io";\n'
        'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'openscripting86021')


wrap = {
    'parseeval86021': emit_parseeval,
    'bread86021': emit_bread,
    'openscripting86021': emit_openscripting,
}


# --- Positive controls & negative checks ---

_PARSEEVAL_CTRL_1 = """\
// Variables, FOR-NEXT loop, and MID$ string reversal from README
var a$ : String = "pBasic"
var rev$ : String = ""
for n = len(a$) - 1 to 0 step -1
    rev$ = rev$ + mid$(a$, n, 1)
next n
print "rev=" + rev$ + " len=" + str$(len(a$))
"""

_PARSEEVAL_CTRL_2 = """\
// Recursive function, multi-line IF, and single-line IF-THEN
func fact(n) {
    if (n <= 1) {
        return 1
    }
    return n * fact(n - 1)
}
var res : Int = fact(6)
if res == 720 && !(res < 0) then print "fact6=" + str$(res)
"""

_PARSEEVAL_CTRL_3 = """\
// WHILE loop, 2D array, boolean XOR, and math functions
var grid[3, 2] : Float
var r : Int = 0
while (r < 3) {
    grid[r, 0] = r + 1
    grid[r, 1] = sqr(r + 1)
    r = r + 1
}
var total : Float = grid[0, 1] + grid[1, 1] + grid[2, 1]
var ok : Bool = (1 ^^ 0)
print "sum=" + str$(total) + " ok=" + str$(ok) + " sqrt=" + str$(sqrt(81))
"""

_PARSEEVAL_CTRL_4 = """\
// Line numbers, CHR$, ASC, and power operator
10 var code : Int = asc("A")
20 var ch$ : String = chr$(code + 2)
30 print ch$ + ":" + str$(2 ^ 5)
40 end
50 print "unreachable"
"""

_BREAD_CTRL_1 = """\
-- Function definition, pipe chaining, and string output from README
fn square
    Hc | mul
end

[
    ~BREAD:~ | printstr
    5 | call square | print
]
"""

_BREAD_CTRL_2 = """\
-- Counting while loop from README
[
    1
    while Hc | 6 | sso
        Hc | print
        inc
    end
    | drop
]
"""

_BREAD_CTRL_3 = """\
-- Stack manipulation (Transfer, HTH, HS) and arithmetic/logic ops
[
    10 | 3 | sub | print
    2 | 5 | Transfer | sub | print
    4 | 7 | HTH | add | add | print
    1 | 2 | 3 | HS | drop | drop | print
    8 | 8 | eq | 1 | and | print
]
"""

_BREAD_CTRL_4 = """\
-- Memory store/fetch, emit, div, mod, dec, not
fn emit_pair
    65 | emit
    66 | emit
    10 | emit
end

[
    call emit_pair
    42 | 100 | store
    100 | fetch | dec | print
    29 | 5 | div | print
    29 | 5 | mod | print
    0 | not | print
]
"""

_OPENSCRIPTING_CTRL_1 = """\
import { println } from "core:io";

var add::fn(left, right) {
    return left + right;
};

var collect::fn(prefix, values...) {
    println(prefix);
    println(values);
};

println(add(2, 3));
collect("items", 2, 3, 4);
"""

_OPENSCRIPTING_CTRL_2 = """\
import { println } from "core:io";

const person = { name: "Ada", role: "engineer" };
const { name, role: jobTitle } = person;
const values = [3, 8, 11];
const doubled = values->map(fn(value, index) {
    return value * 2 + index;
});

println(name + ":" + jobTitle);
println(doubled);
"""

_OPENSCRIPTING_CTRL_3 = """\
import { println } from "core:io";

var Animal::class {
    constructor: fn(name) {
        this->name = name;
    },
    speak: fn() {
        return "...";
    }
};

var Dog::class(Animal) {
    constructor: fn(name) {
        super(name);
        this->kind = "dog";
    },
    speak: fn() {
        return this->name + ":woof";
    }
};

var pet = Dog("Milo");
println(pet->speak());
"""

_OPENSCRIPTING_CTRL_4 = """\
import { println } from "core:io";

var fetchValue = fn() async {
    return 42;
};

var status = 404;
var label = switch (status) {
    200, 201 => "success",
    404 => "missing",
    default => "other"
};

var main = fn() async {
    var result = await fetchValue();
    println(label + ":" + result);
};

main();
loop (let i = 0; i < 3; i++) {
    println(i);
}
try {
    throw "cfg_err";
} catch (err) {
    println(err);
}
"""


SPECS = {
    'parseeval86021': (
        'parseEval',
        'pBasic/pScript modern BASIC (var:Type, 1D/2D arrays, func/return, if-then/if{}, for-to-step-next, while{}, PRINT/CHR$/MID$) / CPython WASI',
        'https://github.com/johnrpenner/parseEval',
        [
            (_PARSEEVAL_CTRL_1, 'rev=cisaBp len=6\n'),
            (_PARSEEVAL_CTRL_2, 'fact6=720\n'),
            (_PARSEEVAL_CTRL_3, 'sum=14 ok=1 sqrt=9\n'),
            (_PARSEEVAL_CTRL_4, 'C:32\n'),
        ],
        [
            'print undefined_var\n',
            'var x : Int = "not_an_int"\n',
            'for i = 1 to 5\n    print i\n',
        ],
    ),
    'bread86021': (
        'BREAD-programming-language',
        'BREAD v5.2 stack-based language (| pipe, Hc/Transfer/HTH/HS/drop, add..mod/inc/dec, eq/bso/sso, fn..end/call, while..end, ~str~) / CPython WASI',
        'https://github.com/mermerheba1234848494-hue/BREAD-programming-language',
        [
            (_BREAD_CTRL_1, 'BREAD:25\n'),
            (_BREAD_CTRL_2, '1\n2\n3\n4\n5\n'),
            (_BREAD_CTRL_3, '7\n3\n15\n2\n1\n'),
            (_BREAD_CTRL_4, 'AB\n41\n5\n4\n1\n'),
        ],
        [
            '[ 10 | 0 | div | print ]\n',
            '[ call missing_fn ]\n',
            '[ drop ]\n',
        ],
    ),
    'openscripting86021': (
        'openscripting',
        'OpenScript (.os) coroutine-VM language (import core:io, var/const/let, ::, fn closures/variadics, class/->, loop, switch =>, async/await) / CPython WASI',
        'https://github.com/HolliShake/openscripting',
        [
            (_OPENSCRIPTING_CTRL_1, '5\nitems\n[2, 3, 4]\n'),
            (_OPENSCRIPTING_CTRL_2, 'Ada:engineer\n[6, 17, 24]\n'),
            (_OPENSCRIPTING_CTRL_3, 'Milo:woof\n'),
            (_OPENSCRIPTING_CTRL_4, 'missing:42\n0\n1\n2\ncfg_err\n'),
        ],
        [
            'import { println } from "core:io";\nprintln(missing_var);\n',
            'import { println } from "core:io";\nconst x = 1; x = 2;\n',
            'import { println } from "core:io";\nprintln(1 / 0);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86021a.py', k], tests, ref)
