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


def emit_rcompiler(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Rcompiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'show("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rcompiler85001')


def emit_iowa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Iowa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'console_out("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'iowa85001')


wrap = {
    'rcompiler85001': emit_rcompiler,
    'iowa85001': emit_iowa,
}


# --- Positive controls & negative checks ---

_RCOMPILER_CTRL_1 = """\
// Variables, constants, arithmetic, and comments
/c multiline
   comment /c
set score to 100
const BONUS = 25
set player_name to "Alex"
show(player_name + ":" + "ok")
show(score + BONUS)
show(20 / 3)
show(20 % 3)
"""

_RCOMPILER_CTRL_2 = """\
// Functions, recursion, conditionals, and boolean logic
function fact(n) {
    if n <= 1 {
        return 1
    } else {
        return n * fact(n - 1)
    }
}

set res to fact(5)
set ready to true
if res >= 100 and ready and not false {
    show(res)
} else {
    show(0)
}
"""

_RCOMPILER_CTRL_3 = """\
// Repeat loops, while loops, and arrays
set scores to [10, 20, 30]
push(scores, 40)
remove(scores, 1)
set total to 0
set i to 0
while i < length(scores) {
    set total to total + scores[i]
    set i to i + 1
}
repeat 3 {
    set total to total + 1
}
show(scores)
show(total)
"""

_RCOMPILER_CTRL_4 = """\
// Movement events, else-if chain, and string length
set x to 7
move(right, 3)
move(up, 1)
if x < 0 {
    show("neg")
} else if x == 7 {
    show(length("Sema"))
} else {
    show("other")
}
"""

_IOWA_CTRL_1 = """\
set number = 0;
console_out(number);
loop (number <= 3) {
    console_out(number);
    set number = number + 1;
}
console_out((((2 + (5 * (3 - 1))) + 1) + (4 - 3) + 3) + (3 + 3) + (4 / 2) / (9 * 2));
"""

_IOWA_CTRL_2 = """\
set number = 3;
console_out(number == 5);
if (number == 5) {
    console_out("number is 5");
} else if (number < 5 && number > 0) {
    console_out("number is 1..4");
} else {
    console_out("other");
}
console_out(false && (false || true) || (false && false));
"""

_IOWA_CTRL_3 = """\
set x = 5;
set y = 2;
console_out(x * y);
{
    set x = 2;
    set z = 9;
    console_out(x * y);
    if (x * y == 4) {
        console_out("Hello " + "World!");
    } else {
        console_out("Goodbye World!");
    }
}
console_out(x);
"""

_IOWA_CTRL_4 = """\
// Line comment
/* Block
   comment */
set a = 17;
set b = 5;
console_out(a % b);
console_out(-a + 20);
console_out(!(a < b));
"""


SPECS = {
    'rcompiler85001': (
        'Rcompiler',
        'Sema beginner-friendly imperative language (set..to, const, show, if/else, repeat, while, function/return, move, arrays) / CPython WASI',
        'https://github.com/DtronicE/Rcompiler',
        [
            (_RCOMPILER_CTRL_1, 'Alex:ok\n125\n6\n2\n'),
            (_RCOMPILER_CTRL_2, '120\n'),
            (_RCOMPILER_CTRL_3, '[10, 30, 40]\n83\n'),
            (_RCOMPILER_CTRL_4, '4\n'),
        ],
        [
            'show(missing_var)\n',
            'const MAX = 10\nset MAX to 20\n',
            'return 42\n',
        ],
    ),
    'iowa85001': (
        'Iowa',
        'Iowa dynamically-typed imperative language (set..=, console_out, if/else, loop, lexical blocks, &&/||/!) / CPython WASI',
        'https://github.com/frigtear/Iowa',
        [
            (_IOWA_CTRL_1, '0\n0\n1\n2\n3\n23\n'),
            (_IOWA_CTRL_2, 'false\nnumber is 1..4\nfalse\n'),
            (_IOWA_CTRL_3, '10\n4\nHello World!\n2\n'),
            (_IOWA_CTRL_4, '2\n3\ntrue\n'),
        ],
        [
            'console_out(missing_var);\n',
            'set x = 5\nconsole_out(x);\n',
            'if (123) { console_out("bad"); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85001a.py', k], tests, ref)
