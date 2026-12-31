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


def _escape_dosh_str(s):
    return _escape_c_double(s).replace('{', '{{').replace('}', '}}')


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


# --- Wrappers ---

def emit_doshlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DoshLang-SNC print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main() {\n    print("' + _escape_dosh_str(left) + D + _escape_dosh_str(right) + '")\n}\n'
    return _make_source(raw, prog, 'doshlang85019')


def emit_langcomp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('language_and_compiler print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'langcomp85019')


wrap = {
    'doshlang85019': emit_doshlang,
    'langcomp85019': emit_langcomp,
}


# --- Positive & Negative Controls ---

_DOSHLANG_CTRL_1 = """\
fn main() {
    str name = "Ada"
    print("hello {name}")
    list<int> xs = [1, 2, 3]
    for (x in xs) {
        print(x)
    }
}
"""

_DOSHLANG_CTRL_2 = """\
use std.arena

verified fn clamp(int x) -> int
    requires(0 <= x <= 100)
    ensures(0 <= result <= 100)
{
    return x
}

fn safe_lookup(list<int> xs, int i) -> int
    requires(0 <= i < xs.length())
{
    return xs[i]
}

fn main() {
    list<int> xs = [10, 20, 30]
    int v = safe_lookup(xs, 2) + clamp(12)
    region {
        ptr scratch = lane_alloc(0, 4096)
    }
    print(v)
}
"""

_DOSHLANG_CTRL_3 = """\
fn main() {
    morton list<int, dims=[16, 16]> grid = morton_new(16, 16)
    morton_set(grid, 4, 8, 42)
    int val = morton_get(grid, 4, 8)
    hilbert map<int, int> spatial = hilbert_new(3)
    hilbert_set(spatial, 2, 3, 99)
    int cursor = hilbert_box_first(spatial, 1, 1, 5, 5)
    int? maybe = null
    int fb = maybe otherwise 7
    print("{val}:{cursor}:{fb}")
}
"""

_DOSHLANG_CTRL_4 = """\
fn main() {
    ptr peak = lcell_new(5)
    wave {
        int base = read_W(peak)
        contrib(peak, base * 3, 0)
        contrib(peak, base + 4, 1)
    }
    int final_peak = read_J(peak)
    print(final_peak)
}
"""

_LANGCOMP_CTRL_1 = """\
func int add(int a, int b) {
    return a + b;
}

int s = add(3, 4);
print(s);
"""

_LANGCOMP_CTRL_2 = """\
struct Box {
    int w;
    int h;
};

func int area(Box b) {
    return b.w * b.h;
}

Box bx = Box(6, 7);
print(area(bx));
"""

_LANGCOMP_CTRL_3 = """\
int[1..2][1..3] m = [[1, 2, 3], [4, 5, 6]];
int[1..3] r2 = row(m, 2);
int[1..2] c3 = col(m, 3);
print(r2[1] + c3[1] + m[2][2]);
"""

_LANGCOMP_CTRL_4 = """\
func int sum_even(int limit) {
    int i = 1;
    int acc = 0;
    while (i <= limit) {
        if ((i % 2 == 0) and neg (i == 6)) {
            acc = acc + i;
        } else {
            if (false xor (i == 6)) {
                acc = acc + 100;
            }
        }
        i = i + 1;
    }
    return acc;
}

print(sum_even(6));
"""


SPECS = {
    'doshlang85019': (
        'DoshLang-SNC',
        'SNlang (snc) systems language (fn/verified fn/irq fn, int/str/list/morton list/hilbert map/T?/otherwise, region arenas, lcell/wave, requires/ensures, print) / CPython WASI',
        'https://github.com/asish231/DoshLang-SNC',
        [
            (_DOSHLANG_CTRL_1, 'hello Ada\n1\n2\n3\n'),
            (_DOSHLANG_CTRL_2, '42\n'),
            (_DOSHLANG_CTRL_3, '42:11:7\n'),
            (_DOSHLANG_CTRL_4, '15\n'),
        ],
        [
            'fn main() {\n    int x = "not_an_int"\n    print(x)\n}\n',
            'verified fn bad(int x) -> int ensures(0 <= result <= 100) {\n    return x\n}\nfn main() {\n    print(bad(5))\n}\n',
            'irq fn isr() {\n    ptr p = lane_alloc(0, 64)\n}\nfn main() {\n    print(1)\n}\n',
            'fn main() {\n    ptr escaped = null\n    region {\n        escaped = lane_alloc(0, 64)\n    }\n    print(1)\n}\n',
        ],
    ),
    'langcomp85019': (
        'language_and_compiler',
        'Custom statically-typed language (int/real/bool/string/struct/class, Pascal-range 1D-2D arrays int[1..5], row/col, short-circuit and/or/xor/neg, func, if/else, while, print) / CPython WASI',
        'https://github.com/izabelakolodziejska/language_and_compiler',
        [
            (_LANGCOMP_CTRL_1, '7\n'),
            (_LANGCOMP_CTRL_2, '42\n'),
            (_LANGCOMP_CTRL_3, '12\n'),
            (_LANGCOMP_CTRL_4, '106\n'),
        ],
        [
            'int x = "bad";\nprint(x);\n',
            'func int f(int x) {\n    int y = x + 1;\n}\nprint(f(2));\n',
            'int x;\nprint(x);\n',
            'int[1..3] a = [10, 20, 30];\nprint(a[0]);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85019a.py', k], tests, ref)
