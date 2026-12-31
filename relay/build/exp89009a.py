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


def _escape_fluxis_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            raise ValueError(f'Fluxis string literal does not document escape for control byte {o}')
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


def emit_fluxis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fluxis wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'out("' + _escape_fluxis_double(left) + D + _escape_fluxis_double(right) + '")..\n'
    return _make_source(raw, prog, 'fluxis89009')


def _emit_medusa_chunk(s):
    out = []
    buf = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o == 127:
            if buf:
                out.append('@"' + ''.join(buf) + '";')
                buf.clear()
            out.append(f'@ {o};')
        else:
            buf.append(c)
    if buf:
        out.append('@"' + ''.join(buf) + '";')
    return ''.join(out)


def emit_medusa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '#16;\n' + _emit_medusa_chunk(left) + '@"' + D + '";' + _emit_medusa_chunk(right) + '\n'
    return _make_source(raw, prog, 'medusa89009')


wrap = {
    'fluxis89009': emit_fluxis,
    'medusa89009': emit_medusa,
}


_FLUXIS_CTRL_1 = """\
dotion Enemy {
    health: 100,
    on "damage"(amt) {
        self.health -= amt..
    }
}

start {
    tick { }
    e = dotion Enemy{}..
    send(e, "damage", 30)..
    tick(1)..
    out(e.health)..
}
"""

_FLUXIS_CTRL_2 = """\
fn:num factorial(n) {
    if(n <= 1){ return 1.. }
    return n * factorial(n - 1)..
}

fn:num double(x) { return x * 2.. }
fn:bool is_even(x) { return x % 2 == 0.. }

arr = [3, 1, 4, 2]..
out(factorial(6))..
out(sort_arr(arr))..
out(map_fn(arr, "double"))..
out(filter_fn(arr, "is_even"))..
"""

_FLUXIS_CTRL_3 = """\
dotion Counter {
    count: 0,
    fn inc() { self.count += 1.. }
    fn reset() { self.count = 0.. }
}

color = Color::Green..
match color {
    Color::Red   => { out("red").. }
    Color::Green => { out("green").. }
    _            => { out("other").. }
}

start {
    c = dotion Counter{}..
    c.inc()..
    c.inc()..
    out(format("cnt={}", c.count))..
    c.reset()..
    out(c.count)..
}
"""

_FLUXIS_CTRL_4 = """\
m = {"name": "Dipanshu", "age": 16}..
out(has(m, "name"))..
out(has(m, "city"))..
sum = 0..
for i in range(1, 10, 2) {
    sum += i..
}
out(sum)..
letters = ""..
for ch in "abc" {
    letters += ch + "-"..
}
out(letters)..
"""

_MEDUSA_CTRL_1 = """\
#64
// variables, arithmetic, bitwise precedence, and conditionals
C0 = 6;
C1 = 3;
C2 = C0 + C1 * 2;
@@ C2;
@ 10;
C3 = 1;
C4 = C3 && 1 == 1;
@@ C4;
@ 10;
C0 == 6 [ $1 -> P ]
@"skip";
@"kept";
@ 10;
"""

_MEDUSA_CTRL_2 = """\
#64
// loops, break ?, and memory strings
D = "Hi!";
D : 0;
[ $3 @D; -> D; ]
@ 10;
C0 = 0;
[ $$
    C0 ++;
    @@ C0;
    C0 == 4 ?
]
@ 10;
"""

_MEDUSA_CTRL_3 = """\
#64
// pointers, addresses, dereferencing, and labels
C0 = 42;
C1 = &C0;
C2 = *C1;
@@ C2;
@ 10;
C3 = 0;
loop:
    C3 = C3 + 2;
    @@ C3;
    C3 == 6 [ $1 -> P ]
    P : loop;
@ 10;
"""

_MEDUSA_CTRL_4 = """\
#32
// character literals, bitwise ops, and pointer shifts
C0 = 'A';
@ C0;
C1 = C0 + 1;
@ C1;
C2 = 5 ^ 3;
@@ C2;
C3 = 5 | 2;
@@ C3;
D : 5;
D = 67;
@D;
@ 10;
"""


SPECS = {
    'fluxis89009': (
        'Fluxis',
        'Fluxis Dotion-Oriented Programming language (.. terminators, dotion/on/start/tick/send, fn[:type], if/else, for-in, match, arrays/maps, format/range/HOFs, out) / CPython WASI',
        'https://github.com/fluxis286-tech/Fluxis',
        [
            (_FLUXIS_CTRL_1, '70\n'),
            (_FLUXIS_CTRL_2, '720\n[1, 2, 3, 4]\n[6, 2, 8, 4]\n[4, 2]\n'),
            (_FLUXIS_CTRL_3, 'green\ncnt=2\n0\n'),
            (_FLUXIS_CTRL_4, 'true\nfalse\n25\na-b-c-\n'),
        ],
        [
            'out("unterminated\n',
            'out(unknown_var)..\n',
            'out(1 / 0)..\n',
        ],
    ),
    'medusa89009': (
        'Medusa-Esolang',
        'Medusa stack/self-modifying esolang (#N cell alloc, C0.. vars, :/=/&/*/<-/-> P and D pointers, arithmetic/bitwise/cmp, [$N]/[$$]/cond?/labels, @/@@/\'c\'/@"..."/D="...") / CPython WASI',
        'https://github.com/Nadelio/Medusa-Esolang',
        [
            (_MEDUSA_CTRL_1, '12\n1\nkept\n'),
            (_MEDUSA_CTRL_2, 'Hi!\n1234\n'),
            (_MEDUSA_CTRL_3, '42\n246\n'),
            (_MEDUSA_CTRL_4, 'AB67C\n'),
        ],
        [
            '@"unterminated\n',
            'C0 = 1 / 0;\n',
            'P : missing_label;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89009a.py', k], tests, ref)
