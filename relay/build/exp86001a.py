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


def _escape_nugget(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif o == 0x1B:
            out.append('\\e')
        elif c == '\f':
            out.append('\\f')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x[%x]' % o)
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


def emit_nugget(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Nugget wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_nugget(left) + D + _escape_nugget(right) + '";\n'
    return _make_source(raw, prog, 'nugget86001')


wrap = {
    'nugget86001': emit_nugget,
}


# --- Positive controls & negative checks ---

_NUGGET_CTRL_1 = """\
# Literals, escapes, operators, and comments
def hex_val = 0x1_0;
let bin_val = 0b1010;
var msg : Str = 'AB\\x[43]\\t$raw';
say msg ~ ":" ~ (hex_val + bin_val);
say "ha" x 3;
say (12 %% 4), " ", (10 <=> 20);
say (true ?? "yes" !! "no");
say;
"""

_NUGGET_CTRL_2 = """\
# Functions, call rules 1/2/3, closures, mutual recursion, conditionals
def four = fun { return 4 };
def add = fun(x, y) { return x + y };
def is_even = fun(n) {
    if n == 0 { return true; }
    return is_odd(n - 1);
};
def is_odd = fun(n) {
    if n == 0 { return false; }
    return is_even(n - 1);
};

var count = 10;
let bump = fun { count += 5; say count; };
bump;
say add 40, 2;
say four(), " ", is_even(6);
unless false {
    say "ok";
}
"""

_NUGGET_CTRL_3 = """\
# Loops, labels, loop control, repeat, and statement modifiers
var total = 0;
OUTER: for [1, 2, 3] -> i {
    var j = 0;
    while j < 4 {
        j++;
        next if j == 2;
        last OUTER if i == 3 && j == 3;
        total += i * 10 + j;
    }
}
var r = 0;
repeat {
    r++;
} while r < 3;
say total, ":", r;
"""

_NUGGET_CTRL_4 = """\
# Classes, traits, new, clone, anonymous objects, and exceptions
def Point = class {
    has x (required) : Int;
    has y (frozen) : Int = 0;
    has sum (computed) = x + y;
    def shift = meth(dx) {
        return clone self { x = self.x + dx };
    };
};

let p1 = new Point { x = 3; y = 4 };
let p2 = p1.shift(5);
let anon = new { has tag = "pt" };
say anon.tag, "=", p1.sum, "->", p2.x, ",", p2.y;

{
    handle -> e {
        say "caught:" ~ e;
    }
    throw "boom";
}
"""


SPECS = {
    'nugget86001': (
        'nugget',
        'Nugget lexically-scoped imperative/OO language (def/let/var, fun/meth, class/has/new/clone, for/while/until/repeat/loop, next/last/redo, say) / CPython WASI',
        'https://github.com/masak/nugget',
        [
            (_NUGGET_CTRL_1, 'AB\x43\t$raw:26\nhahaha\ntrue -1\nyes\n\n'),
            (_NUGGET_CTRL_2, '15\n42\n4 true\nok\n'),
            (_NUGGET_CTRL_3, '137:3\n'),
            (_NUGGET_CTRL_4, 'pt=7->8,4\ncaught:boom\n'),
        ],
        [
            'say missing_var;\n',
            'def x = 1; x = 2;\n',
            'var x = 1; def f = fun { say x };\n',
            'next;\n',
            'if 1 < 2 < 3 { say "bad"; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86001a.py', k], tests, ref)
