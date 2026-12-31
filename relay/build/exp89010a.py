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


def _escape_znc(s):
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


def emit_znc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'puts("' + _escape_znc(left) + D + _escape_znc(right) + '");\n'
    return _make_source(raw, prog, 'znc89010')


wrap = {
    'znc89010': emit_znc,
}


# --- Positive controls & negative checks ---

_ZNC_CTRL_1 = """\
// Spec example: make directive, adjacent string concat, and bank loop
make dot "/dot/hello";
puts("Hel" "lo World\\n");
bank(40) {
    for (char ch = 'A'; ch <= 'F'; ch = ch + 1) {
        putc(ch);
    }
}
putc('\\n');
"""

_ZNC_CTRL_2 = """\
/* /* Nested block comment */ Functions, recursion, and integer printing */
void put_uint(uint n);

void put_uint(uint n) bank 41 {
    if (n >= 10) {
        put_uint(n / 10);
    }
    putc('0' + (n % 10));
}

int fib(int n) {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

puts("fib(8)=");
put_uint(fib(8));
putc('\\n');
"""

_ZNC_CTRL_3 = """\
// Structs, pointer-to-struct '.' access, arrays, and enum
enum Color { RED = 1, GREEN, BLUE = 5 };
struct Point { byte x; byte y; };

struct Point p;
p.x = 65;
p.y = 66;
struct Point* pp = &p;
pp.x = pp.x + Color.GREEN;
putc(p.x);
putc(pp.y);

char[] s = "OK";
puts(s);
putc(48 + Color.BLUE);
putc('\\n');
"""

_ZNC_CTRL_4 = """\
// Switch/case, const scalar, bitwise ops, and string escapes
const int MASK = 0x0F;
int[4] vals = {10, 20, 30, 40};
for (int i = 0; i < 4; i++) {
    switch ((vals[i] / 10) & MASK) {
        case 1: putc('a'); break;
        case 2: putc('b');
        case 3: putc('c'); break;
        default: putc('z'); break;
    }
}
puts("\\x3a\\101\\n");
"""


SPECS = {
    'znc89010': (
        'znc-compiler',
        'ZX Spectrum Next C-modeled language (make/bank/org, top-level stmts, C#-style arrays, struct-ptr ., enum, switch/for/while, putc/puts) / CPython WASI',
        'https://github.com/taylorza/znc-compiler',
        [
            (_ZNC_CTRL_1, 'Hello World\nABCDEF\n'),
            (_ZNC_CTRL_2, 'fib(8)=21\n'),
            (_ZNC_CTRL_3, 'CBOK5\n'),
            (_ZNC_CTRL_4, 'abccz:A\n'),
        ],
        [
            'puts(undeclared_var);\n',
            'int x = 10 / 0;\n',
            'const int C = 5; C = 6;\n',
            'int this_identifier_is_definitely_longer_than_32_characters = 1;\n',
            'puts("missing semicolon")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89010a.py', k], tests, ref)
