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


def _escape_spec_double(s, lang_name):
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
            raise ValueError(f'{lang_name} string literals do not support control byte 0x{o:02x}')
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


def emit_femboy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('femboy-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'moan("'
        + _escape_spec_double(left, 'femboy-language')
        + D
        + _escape_spec_double(right, 'femboy-language')
        + '");\n'
    )
    return _make_source(raw, prog, 'femboy91039')


def emit_jaji(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jaji wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'print("'
        + _escape_spec_double(left, 'jaji')
        + D
        + _escape_spec_double(right, 'jaji')
        + '")\n'
    )
    return _make_source(raw, prog, 'jaji91039')


wrap = {
    'femboy91039': emit_femboy,
    'jaji91039': emit_jaji,
}


_FEMBOY_CTRL_1 = """\
// Recursion, arrays, and try_me/catch_me
roleplay fib(n) {
    harder_if (n < 2) { cuming n; }
    cuming fib(n - 1) + fib(n - 2);
}

insert_into numbers = [1, 2, 3];
push(numbers, fib(10));
moan(numbers);

try_me {
    throw_me "oops!";
} catch_me (e) {
    moan("caught: " + e);
}
"""

_FEMBOY_CTRL_2 = """\
/* Loops, break/continue, and maps */
insert_into total = 0;
femboy_hours (insert_into i = 0; i < 10; i++) {
    harder_if (i % 2 == 0) {
        keep_riding;
    }
    harder_if (i > 7) {
        stop_riding;
    }
    total = total + i;
}
moan(total);

insert_into cfg = {"host": "local", "port": 8080};
moan(cfg["host"] + ":" + toString(cfg["port"]));
moan(has(cfg, "port"));
delete(cfg, "port");
moan(keys(cfg));
"""

_FEMBOY_CTRL_3 = """\
// Themed built-ins, string helpers, and array mutation
insert_into words = spread("  beta,alpha,gamma  ", ",");
words[0] = clean_the_edges(words[0]);
words[2] = clean_the_edges(words[2]);
get_in_position(words);
moan(get_together(words, "|"));
moan(shout(swap("a-b-a", "a", "x")));
moan(how_big(words));
moan(pull_out(words));
"""

_FEMBOY_CTRL_4 = """\
// Closures, ride_until, booleans, and empty_balls
roleplay make_acc(start) {
    insert_into v = start;
    roleplay step(d) {
        v = v + d;
        cuming v;
    }
    cuming step;
}

insert_into acc = make_acc(10);
moan(acc(5));
moan(acc(3));

insert_into flag = oh_yes;
insert_into n = 3;
ride_until (n > 0 && flag) {
    n--;
    harder_if (n == 1) {
        flag = not_there;
    }
}
moan(n);
moan(empty_balls);
"""

_JAJI_CTRL_1 = """\
# Operator precedence, arithmetic, and float division
let result1 = 10 + 5 * 2
let result2 = (10 + 5) * 2
let q = 10 / 4
let sci = 2.5e2 + -0.5
print(result1, result2, q, sci)
"""

_JAJI_CTRL_2 = """\
# Conditionals (if / elif / else) and boolean logic
let a = 10
if a > 20 {
    print("big")
} elif a > 5 and not false {
    print("hello!")
} else {
    print("hi!")
}

let b = null
print(b == null, "x" != "y", true or false)
"""

_JAJI_CTRL_3 = """\
# While loop and reassignment
let a = 5
let sum = 0
while a > 0 {
    print("Value:", a)
    sum = sum + a
    a = a - 1
}
print("Sum:", sum)
"""

_JAJI_CTRL_4 = """\
# Block scoping and string escapes
let x = "outer"
if true {
    let x = "inner"
    print(x)
}
print(x)
print("line1\\n\\t\\"quoted\\"\\\\end")
"""


labels = {
    'femboy91039': [
        'femboy-language',
        'Dynamically-typed C-style scripting language / Python WASI',
    ],
    'jaji91039': [
        'jaji',
        'Python/C hybrid scripting language / Python WASI',
    ],
}

bad = {
    'femboy91039': [
        'moan("bad\\d");\n',
        'insert_into x = 1 / 0;\n',
        'insert_into x = ;\n',
    ],
    'jaji91039': [
        'print("bad\\d")\n',
        'x = 10\n',
        'let x = 10 / 0\n',
    ],
}


def register(reg):
    reg(
        'femboy91039',
        'python',
        ['-B', '/tools/exp91039a.py', 'femboy91039'],
        [
            (_FEMBOY_CTRL_1, '[1, 2, 3, 55]\ncaught: oops!\n'),
            (_FEMBOY_CTRL_2, '16\nlocal:8080\noh_yes\n["host"]\n'),
            (_FEMBOY_CTRL_3, 'alpha|beta|gamma\nX-B-X\n3\ngamma\n'),
            (_FEMBOY_CTRL_4, '15\n18\n1\nempty_balls\n'),
        ],
        'https://github.com/no-0-name/femboy-language',
    )
    reg(
        'jaji91039',
        'python',
        ['-B', '/tools/exp91039a.py', 'jaji91039'],
        [
            (_JAJI_CTRL_1, '20 30 2.5 249.5\n'),
            (_JAJI_CTRL_2, 'hello!\ntrue true true\n'),
            (_JAJI_CTRL_3, 'Value: 5\nValue: 4\nValue: 3\nValue: 2\nValue: 1\nSum: 15\n'),
            (_JAJI_CTRL_4, 'inner\nouter\nline1\n\t"quoted"\\end\n'),
        ],
        'https://github.com/rohitshetty/jaji',
    )
