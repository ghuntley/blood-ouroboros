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


def _escape_cozy_double(s):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and all(32 <= ord(c) < 127 for c in s)
    ):
        return s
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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


def emit_cozy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cozy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'import cozy.std;\nprint("' + _escape_cozy_double(left) + D + _escape_cozy_double(right) + '");\n'
    return _make_source(raw, prog, 'cozy83046')


wrap = {
    'cozy83046': emit_cozy,
}


# --- Positive controls & negative checks ---

_COZY_FIZZBUZZ = """\
/// FizzBuzz (adapted from Cozy README)
/// Also yes comments are triple-slashes, not double, sorry.
import cozy.std;
import cozy.string;

local count = 16;

for (local i = 1; i <= count; i++) {
    local out = "";

    if (i % 3 == 0) {
        out += "Fizz";
    }
    if (i % 5 == 0) {
        out += "Buzz";
    }
    if (string.IsEmpty(out)) {
        out = string.ToString(i);
    }

    print(out);
}
"""

_COZY_FIB_GCD = """\
/// Iterative Fibonacci and Euclidean GCD with while loops
import cozy.std;
import cozy.string;

local a = 0;
local b = 1;
local idx = 0;
while (idx < 8) {
    local nxt = a + b;
    a = b;
    b = nxt;
    idx++;
}

local p = 84;
local q = 30;
while (q != 0) {
    local rem = p % q;
    p = q;
    q = rem;
}

print("fib8=" + string.ToString(a) + ",gcd=" + string.ToString(p));
"""

_COZY_OPS_SCOPE = """\
/// Precedence, logical operators, string.Length, and lexical scoping
import cozy.std;
import cozy.string;

local v = (2 + 3) * 4 - 6 / 2;
local flag = (v >= 17 && !(v < 10)) || false;
local outer = 100;
if (flag) {
    local inner = 25;
    outer += inner;
    if (true) {
        local outer = 7;
        print("inner=" + string.ToString(outer) + ",len=" + string.ToString(string.Length("cozy")));
    }
}
print("outer=" + string.ToString(outer) + ",neg=" + string.ToString(-v + 20));
"""


SPECS = {
    'cozy83046': (
        'cozy-lang',
        'Cozy GameMaker DSL (/// comments, import cozy.std/cozy.string, local, for/while/if-else, +=/++, string.*, print) / CPython WASI',
        'https://github.com/RetroManb/cozy-lang',
        [
            (
                _COZY_FIZZBUZZ,
                '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n16\n',
            ),
            (_COZY_FIB_GCD, 'fib8=21,gcd=6\n'),
            (_COZY_OPS_SCOPE, 'inner=7,len=4\nouter=125,neg=3\n'),
            (
                emit_cozy('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'),
                'a"b\\c\n\tOK\nZ\n',
            ),
        ],
        [
            '// double-slash comments are not valid in Cozy\nimport cozy.std;\nprint("hi");\n',
            'print("missing import");\n',
            'import cozy.std;\nx = 5;\nprint(x);\n',
            'import cozy.std;\nlocal a = 10 % 0;\nprint(a);\n',
            'import cozy.std;\nprint("unterminated);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83046a.py', k], tests, ref)
