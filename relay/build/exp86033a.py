import re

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


def _escape_yarelang(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\q')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif c == '\f':
            out.append('\\f')
        elif c == '\b':
            out.append('\\b')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported control byte {o:#x} in yarelang string')
        else:
            out.append(c)
    return ''.join(out)


def emit_yarelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'puts("' + _escape_yarelang(left) + D + _escape_yarelang(right) + '");\n'
    return _make_source(raw, prog, 'yarelang86033')


def _cmod_tag_not_in(raw):
    tag = 'CMODWRAP'
    while (tag + '>>%') in raw or ('%<<' + tag) in raw:
        tag += 'A'
    return tag


def emit_cmod(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    m = re.match(r'[A-Z]+', left)
    if '%<<' not in raw and '>>%' not in raw:
        if m:
            head = m.group(0)
            tail = raw[len(head) :]
            prog = (
                '%snippet __w = (a, b) %{${a}${b}%}%dnl\n'
                '%recall __w (`' + head + '`, %<<' + tail + '>>%)%dnl\n'
            )
        else:
            prog = (
                '%snippet __w = (s) %{${s}%}%dnl\n'
                '%recall __w (%<<' + raw + '>>%)%dnl\n'
            )
        return _make_source(raw, prog, 'cmod86033')

    # Fallback when raw itself contains %<< or >>%: use %strsub with unused ASCII tokens
    tok_o = '__CMOD_OPEN__'
    while tok_o in raw:
        tok_o += '_'
    tok_c = '__CMOD_CLOSE__'
    while tok_c in raw:
        tok_c += '_'
    safe_left = left.replace('%<<', tok_o).replace('>>%', tok_c)
    safe_right = right.replace('%<<', tok_o).replace('>>%', tok_c)
    safe_raw = safe_left + D + safe_right
    tag = _cmod_tag_not_in(safe_raw)
    if m and len(m.group(0)) <= len(safe_left):
        head = m.group(0)
        tail = safe_raw[len(head) :]
        body_expr = (
            '%strsub(%strsub(${a}${b}, `' + tok_o + '`, `%<<`), `' + tok_c + '`, `>>%`)'
        )
        prog = (
            '%snippet __w = (a, b) %{' + body_expr + '%}%dnl\n'
            '%recall __w (`' + head + '`, %<<' + tag + tail + tag + '>>%)%dnl\n'
        )
    else:
        body_expr = (
            '%strsub(%strsub(${s}, `' + tok_o + '`, `%<<`), `' + tok_c + '`, `>>%`)'
        )
        prog = (
            '%snippet __w = (s) %{' + body_expr + '%}%dnl\n'
            '%recall __w (%<<' + tag + safe_raw + tag + '>>%)%dnl\n'
        )
    return _make_source(raw, prog, 'cmod86033')


wrap = {
    'yarelang86033': emit_yarelang,
    'cmod86033': emit_cmod,
}


# --- Positive controls ---

_YARE_CTRL_1 = """\
# foreach, declare, :ID: delimited identifier, and printn
declare(:total:, 0);
foreach(1...5, k) {
    :total: += k * k;
}
printn(:total:);
: _Hola mundo # 1 : = 2^4;
printn(: _Hola mundo # 1 :);
"""

_YARE_CTRL_2 = """\
// proc $...$, call $...$, assignment forms, and +@ / -@
a = 10;
b = 7;
proc $suma$ {
    a += b;
}
printn(call $suma$);
let c to 2 + 3;
set d to c * 4;
move d - 1 to e;
mov f, e + 2;
g <- f - 3;
h := g * 2;
h+@;
h-@;
printn(h);
"""

_YARE_CTRL_3 = """\
/* Variable operator _@_, unless, ^, and const.pi */
_@_ = *;
x = 1 + 2 _@_ 3;
_@_ = -;
y = 10 _@_ x;
unless(y < 0) {
    printn(y);
}
printn(cos(const.pi^0 - 1));
"""

_YARE_CTRL_4 = """\
rem while, do-while, && guard, and puts escape codes
-- double-dash comment
:: double-colon comment
i = 1;
s = 0;
while(i <= 4) {
    s += i;
    i+@;
}
do {
    s += 10;
} while(s < 20);
printn(s);
1 == 1 && "Ok\\s";
puts("\\qhi\\q\\1");
"""

_CMOD_CTRL_1 = """\
%# Block comment
   spanning lines %#
%comment Line comment
%// Another line comment
%snippet greet = (who) %{Hello, ${who}!%}
%recall greet (`C%`)
"""

_CMOD_CTRL_2 = """\
%table items = (name, val) %tsv{
alpha 10
beta  20
gamma 30
%}
%snippet row = (n, v) %{[%NR:${n}=${v}]%}
%map [sep = ", ", rev, add1 = 1] items | row
"""

_CMOD_CTRL_3 = """\
%snippet mydsl:set = (x, y) %{${x} = ${y};%}
%snippet mydsl:mul = (x, y) %{${x} *= ${y};%}
%snippet mydsl:add = (x, y) %{${x} += ${y};%}
%snippet mydsl:div = (x, y) %{${x} /= ${y};%}
%dsl-def [syntax = asm] mydsl = (keyword, snippet) %tsv{
set mydsl:set
mul mydsl:mul
add mydsl:add
div mydsl:div
%}
%dsl mydsl %<<
set n, 1
mul n, 3
add n, 1
div n, 2
>>%%dnl
"""

_CMOD_CTRL_4 = """\
%snippet tmp = %{val%}%dnl
def=%defined(`tmp`) len=%strlen(`hello`) cnt=%strstr(`banana`, `na`) sub=%strsub(`foo-bar`, `-`, `_`) math=%intop(6 * 7 + 1) cmp=%strcmp(`ab`, `ab`, `EQ`, `NE`)%dnl
%delete [strict] tmp
 after_del=%defined(`tmp`)%dnl
%decl int add2(int a, int b);
%def add2 { return a + b; }
"""


SPECS = {
    'yarelang86033': (
        'yarelang',
        'Yarelang structured scripting language (a..z & :ID: vars, 9 assignment forms, _@_ var-op, proc/call, foreach/while/do-while/unless, puts/printn) / CPython WASI',
        'https://github.com/leogtzr/yarelang',
        [
            (_YARE_CTRL_1, '55\n16\n'),
            (_YARE_CTRL_2, '17\n36\n'),
            (_YARE_CTRL_3, '3\n1\n'),
            (_YARE_CTRL_4, '20\nOk "hi"\n'),
        ],
        [
            'printn(:undeclared_var:);\n',
            'call $missing_proc$;\n',
            'a = 10 / 0; printn(a);\n',
            'puts("unterminated);\n',
        ],
    ),
    'cmod86033': (
        'cmod',
        'C% (cmod) meta-programming preprocessor (%snippet/%recall, %table/%map, %dsl-def/%dsl, %intop/%strlen/%strsub, %decl/%def, %<<...>>%) / CPython WASI',
        'https://gitlab.com/seirios/cmod',
        [
            (_CMOD_CTRL_1, 'Hello, C%!'),
            (_CMOD_CTRL_2, '[3:gamma=30], [2:beta=20], [1:alpha=10]'),
            (_CMOD_CTRL_3, 'n = 1;\nn *= 3;\nn += 1;\nn /= 2;'),
            (_CMOD_CTRL_4, 'def=1 len=5 cnt=2 sub=foo_bar math=43 cmp=EQ after_del=0int add2(int a, int b) { return a + b; }\n'),
        ],
        [
            '%recall nonexistent_snippet\n',
            '%intop (10 / 0)\n',
            '%# unterminated block comment\n',
            '%bogus_directive foo\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86033a.py', k], tests, ref)
