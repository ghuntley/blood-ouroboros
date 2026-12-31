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


def emit_alephold(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import std.c.stdio\n'
        'proc main {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'alephold86056')


wrap = {
    'alephold86056': emit_alephold,
}


# --- Positive controls & negative checks ---

_ALEPH_CTRL_1 = """\
// Import the C IO library
import std.c.stdio;
// Main procedure definition
proc main() -> int {
    puts("Hello, World!");
    let x: int = 19;
    printf("val=%d\\n", x * 2 + 4);
    0
}
"""

_ALEPH_CTRL_2 = """\
import std.c.stdio

proc hello = "Hello Aleph";   // Semicolon is optional, type inferred as *const char

proc main {       // Parameters and return type optional
    puts(hello())
    0
}
"""

_ALEPH_CTRL_3 = """\
proc add_two(a: int) = a + 2
proc square(a: int) = a * a

proc map_sum(a: int, b: int, fn: (int) -> int) =
    if a == b then fn(b)
    else fn(a) + map_sum(a + 1, b, fn)

import std.c.stdio;

proc main {
    printf("add=%d sq=%d\\n", map_sum(0, 3, add_two), map_sum(1, 4, square))
    0
}
"""

_ALEPH_CTRL_4 = """\
import std.c.stdio

struct Point {
    x: long
    y: long
}

proc sum_point(p: Point) -> long = p.x + p.y

proc main {
    let point = Point { x = 11; y = 31 }
    printf("x: %d, y: %d, sum: %d\\n", point.x, point.y, sum_point(point))
    0
}
"""


SPECS = {
    'alephold86056': (
        'aleph-old',
        'Aleph functional-procedural systems language (import std.c.stdio, proc, struct, let, first-class functions, if-then-else, puts/printf) / CPython WASI',
        'https://github.com/tkaden4/aleph-old',
        [
            (_ALEPH_CTRL_1, 'Hello, World!\nval=42\n'),
            (_ALEPH_CTRL_2, 'Hello Aleph\n'),
            (_ALEPH_CTRL_3, 'add=14 sq=30\n'),
            (_ALEPH_CTRL_4, 'x: 11, y: 31, sum: 42\n'),
        ],
        [
            'proc main { puts("missing import") 0 }\n',
            'import std.c.stdio\nproc main { puts(undefined_var) 0 }\n',
            'import std.c.stdio\nstruct Point { x: long }\nproc main { let p = Point { y = 1 } 0 }\n',
            'import std.c.stdio\nproc helper() -> int { 1 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86056a.py', k], tests, ref)
