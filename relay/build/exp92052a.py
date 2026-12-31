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


def _escape_fype_dq(s):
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


def emit_fype(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    if left:
        stmts.append('put "' + _escape_fype_dq(left) + '";')
    stmts.append('put "' + D + '";')
    if right:
        stmts.append('put "' + _escape_fype_dq(right) + '";')
    prog = '\n'.join(stmts) + '\n'
    return _make_source(raw, prog, 'fype92052')


wrap = {
    'fype92052': emit_fype,
}


_FYPE_CTRL_1 = """\
# Functions, recursion, multiple return values, if/ifnot, incr/decr
fun answer() {
    ret 42;
}

fun fact(n) {
    if n <= 1 {
        ret 1;
    }
    ret n * fact(n - 1);
}

fun minmax(a, b) {
    if a < b {
        ret a, b;
    }
    ret b, a;
}

say answer();
say fact(5);
say minmax(7, 3);
my k = 0;
ifnot k {
    incr k;
    put "k=";
    say k;
}
decr k;
put k;
ln;
"""

_FYPE_CTRL_2 = """\
#* Arrays, half-open slices, and all 5 loop forms with break/next *#
my nums = [10, 20, 30, 40, 50];
nums[2] = 99;
say len nums;
say nums[1:4];
say nums[:2];
say nums[3:];
my copy = nums[:];
copy[0] = 77;
say nums[0];
say copy[0];

my x = 0;
while x < 4 {
    incr x;
    if x == 2 {
        next;
    }
    put x;
}
ln;

my y = 0;
until y == 3 {
    incr y;
    put y;
}
ln;

my z = 0;
loop {
    incr z;
    if z == 3 {
        break;
    }
    put z;
}
ln;

my d = 0;
do {
    incr d;
} while d < 2;
say d;

do {
    incr d;
} until d == 4;
say d;
"""

_FYPE_CTRL_3 = """\
# Procedures (shared caller scope), lexical block scopes, and synonyms/aliases
my bay;
say bay;

proc setup {
    my from_proc = 1 #* inline *# + 2;
}
setup;
say from_proc;

my outer = 10;
{
    my inner = 20;
    outer = outer + inner;
    say defined inner;
}
say outer;
say defined inner;

my foo = 42;
my bar = \\foo;
foo = 99;
say bar;
say syms foo;
undef foo;
say defined foo;
say defined bar;
say syms bar;
"""

_FYPE_CTRL_4 = """\
# Bitwise ops, shifts, neg, not, integer division, explicit casts, escapes, assert
say 10 / 3;
say neg 5;
say not 0;
say not 5;
say 5 and 3;
say 5 or 2;
say 5 xor 3;
say 2 :< 2;
say 8 :> 2;
say integer 3.9;
say double 4;
say string(12 + 3);
assert 5 == 5;
assert 5 != 4;
put "a\\tb\\n\\"ok\\"\\\\";
ln;
"""


SPECS = {
    'fype92052': (
        'fype',
        'Fype single-pass scripting language (# and #* *# comments, my decls & \\id aliases/syms/undef/defined, integer/double/string/array slices, bitwise and/or/xor/:</:>, if/ifnot, while/until/loop/do-while/do-until, proc & fun with multi-ret, assert/exit, put/say/ln stdout) / CPython WASI',
        'https://github.com/snonux/fype',
        [
            (_FYPE_CTRL_1, '42\n120\n3\n7\nk=1\n0\n'),
            (_FYPE_CTRL_2, '5\n[20, 99, 40]\n[10, 20]\n[40, 50]\n10\n77\n134\n123\n12\n2\n4\n'),
            (_FYPE_CTRL_3, '0\n3\n1\n30\n0\n99\n2\n0\n1\n1\n'),
            (_FYPE_CTRL_4, '3\n-5\n1\n0\n1\n7\n6\n8\n2\n3\n4.0\n15\na\tb\n"ok"\\\n'),
        ],
        [
            'say missing_var;\n',
            'say 10 / 0;\n',
            'assert 0;\n',
            'say "bad\\qescape";\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'fype92052': ['/tools/exp92052a.py', '/tools/exp920_a52_lang_fype.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92052a.py', k], tests, ref)
