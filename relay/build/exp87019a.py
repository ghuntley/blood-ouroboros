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


def emit_palan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'cinclude <stdio.h>;\n'
        'printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'palan87019')


wrap = {
    'palan87019': emit_palan,
}


# --- Positive controls & negative checks ---

_PALAN_CTRL_1 = """\
// Multi-return functions and left-to-right flow
cinclude <stdio.h>;

func divmod(int32 a, int32 b) -> int32 q, int32 r {
    a / b -> q;
    a % b -> r;
}

(int32 q, r) = divmod(17, 5);
printf("%d %d\\n", q, r);
q * 2 -> q;
printf("%d\\n", q);
"""

_PALAN_CTRL_2 = """\
// Structs, dynamic arrays, copy vs move ownership, and borrows
cinclude <stdio.h>;

type Team { [+]int32 scores; };

func total(@Team t) -> int32 s {
    for copy x in t.scores { s + x -> s }
}

Team a;
a.scores.push(70);
a.scores.push(85);
Team b = a;
b.scores.push(90);
printf("%d %d\\n", total(@a), total(@b));

Team c;
a ->> c;
printf("%d\\n", total(@c));
"""

_PALAN_CTRL_3 = """\
// Dicts, conditionals, loop index/continue/break, and tagged unions
cinclude <stdio.h>;

type Val union {
    int32 num;
    cstr txt;
};

[""]int32 d = {"a": 10, "b": 20, "c": 30};
int32 sum = 0;
for copy v, k in d {
    if k == "b" { continue }
    sum + v -> sum;
}

[+]int32 xs = [1, 2, 3, 4];
int32 acc = 0;
for copy x, i in xs {
    if i >= 3 { break }
    acc + x -> acc;
}

Val u = 42;
if u is @num {
    printf("sum=%d acc=%d len=%d union=num\\n", sum, acc, len(xs));
} else {
    printf("other\\n");
}
"""

_PALAN_CTRL_4 = """\
// std/utf8 concatenation, codepoint iteration, startsWith, and cstr
cinclude <stdio.h>;
import <std/utf8>;

utf8 s = "h\\u{E9}llo";
s << ", " << "w\\u{F6}rld";
for copy c in s { printf("U+%04X ", c) }
if s -> startsWith("h\\u{E9}", "H\\u{E9}") { printf("\\n%s\\n", s -> cstr()) }
"""


SPECS = {
    'palan87019': (
        'palan',
        'Palan ownership-based systems language (cinclude/func/->/->>/@/@!/type/[+]T/[""]T/utf8/for/if/printf) / CPython WASI',
        'https://github.com/tosyama/palan',
        [
            (_PALAN_CTRL_1, '3 2\n6\n'),
            (_PALAN_CTRL_2, '155 245\n155\n'),
            (_PALAN_CTRL_3, 'sum=40 acc=6 len=4 union=num\n'),
            (_PALAN_CTRL_4, 'U+0068 U+00E9 U+006C U+006C U+006F U+002C U+0020 U+0077 U+00F6 U+0072 U+006C U+0064 \nh\u00e9llo, w\u00f6rld\n'),
        ],
        [
            'cinclude <stdio.h>;\ntype Team { [+]int32 scores; };\nfunc total(@Team t) -> int32 s { for copy x in t.scores { s + x -> s } }\nTeam a;\na.scores.push(70);\nTeam c;\na ->> c;\ntotal(@a);\n',
            'printf("missing cinclude\\n");\n',
            'cinclude <stdio.h>;\nprintf("unterminated\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87019a.py', k], tests, ref)
