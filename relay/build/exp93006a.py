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


def _escape_lexico(s):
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
        elif c == '\0':
            out.append('\\0')
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\v':
            out.append('\\v')
        elif c == '\f':
            out.append('\\f')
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


def emit_lexico(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'create string _tbl set value "'
        + _escape_lexico(left)
        + D
        + _escape_lexico(right)
        + '";\nprint _tbl;\n'
    )
    return _make_source(raw, prog, 'lexico93006')


wrap = {
    'lexico93006': emit_lexico,
}


_LEXICO_CTRL_1 = """\
# Arithmetic, layout blocks, loops, convert to char, and recursive routine
define routine fib with args in take int n returns int do
> if n is less than or equal to 1 then
>> giveback n;
> giveback (outcome of fib with args in take n minus 1) plus (outcome of fib with args in take n minus 2);

create int a set value 20;
set a to a plus 1;
create int avg set value (a plus 3) divided by 2;
create int code set value 65;
convert code to char;
print "a=", a, " avg=", avg, " ch=", code, "\\n";
for k from 0 to 8 step plus 2 do
> print k, ":", outcome of fib with args in take k, " ";
print "\\n";
"""

_LEXICO_CTRL_2 = """\
# Meshes, bounded attempt up to N while .. on failure
create int mesh nums set values 12, 32, 7, 54, 25;
create int total set value 0;
for i in nums from 0 to size of nums minus 1 do
> set total to total plus nums at i;
print "sum=", total, " len=", size of nums, "\\n";

create int guess set value 1;
create int secret set value 7;
attempt up to 3 while guess is not equal to secret do
> set guess to guess plus 3;
on failure
> print "failed1\\n";
print "guess1=", guess, "\\n";

create int tries set value 0;
attempt up to 2 while tries is less than 5 do
> set tries to tries plus 1;
on failure
> print "gave_up:", tries, "\\n";
"""

_LEXICO_CTRL_3 = """\
# Classes, inheritance, profiles, override routines
define class Shape include
> create string label;
> profile base do
>> set label to "generic-shape";
> routine show do
>> print "Shape:", label, "\\n";

define class Circle inherits Shape include
> create int radius;
> profile default do
>> set label to "circle";
>> set radius to 5;
> override routine show do
>> print "Circle:", label, ":", radius, "\\n";

create Shape s using base;
create Circle c using default;
emit s_show;
emit c_show;
"""

_LEXICO_CTRL_4 = """\
# Multi-declarations, defaults, floats, booleans, while, mod, nested blocks
create int d_i;
create float d_f;
create bool d_b;
create string d_s;
create int x, y, z set value 10, 20, 3;
create float ratio set value (x plus y) divided by 4.0;
print d_i, "|", d_f, "|", d_b, "|[", d_s, "]|", ratio, "|", y mod z, "\\n";

create int i set value 1;
while i is less than 6 do
> if i mod 2 is equal to 0 then
>> print "E", i;
> else
>> print "O", i;
> set i to i plus 1;
print "\\n";
"""


SPECS = {
    'lexico93006': (
        'LEXICO',
        'LEXICO human-oriented word-based language (>-indented layout blocks, int/float/char/string/bool, convert, mesh collections, attempt up to N while..on failure, define routine/giveback/emit/outcome of, classes with inherits/override, print stdout) / CPython WASI',
        'https://github.com/haythemgharbi01/LEXICO',
        [
            (_LEXICO_CTRL_1, 'a=21 avg=12 ch=A\n0:0 2:1 4:3 6:8 8:21 \n'),
            (_LEXICO_CTRL_2, 'sum=130 len=5\nguess1=7\ngave_up:2\n'),
            (_LEXICO_CTRL_3, 'Shape:generic-shape\nCircle:circle:5\n'),
            (_LEXICO_CTRL_4, '0|0.0|false|[]|7.5|2\nO1E2O3E4O5\n'),
        ],
        [
            'create int a set value 10\nprint a;\n',
            'create int a set value 5;\nif a is greater than 2 then\nprint a;\n',
            'print missing_var;\n',
            'create int a set value 5;\nset a to "bad";\n',
            'define routine add with args in take int a, int b returns int do\n> giveback a plus b;\nprint outcome of add with args in take 1;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'lexico93006': ['/tools/exp93006a.py', '/tools/lang_lexico.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93006a.py', k], tests, ref)
