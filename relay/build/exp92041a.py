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


def _is_c5_safe(ch):
    o = ord(ch)
    return 32 <= o < 127 and ch not in ('"', '\\')


def emit_c5(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    li = len(left)
    while li > 0 and _is_c5_safe(left[li - 1]):
        li -= 1
    ri = 0
    while ri < len(right) and _is_c5_safe(right[ri]):
        ri += 1

    fmt_parts = []
    args = []

    def add_seg(s):
        i = 0
        n = len(s)
        while i < n:
            if _is_c5_safe(s[i]):
                j = i + 1
                while j < n and _is_c5_safe(s[j]):
                    j += 1
                fmt_parts.append('%s')
                args.append('"' + s[i:j] + '"')
                i = j
            else:
                fmt_parts.append('%c')
                args.append(str(ord(s[i])))
                i += 1

    add_seg(left[:li])
    fmt_parts.append('%s')
    args.append('"' + left[li:] + D + right[:ri] + '"')
    add_seg(right[ri:])

    prog = (
        'include <std.c5h>\n'
        'void main() {\n'
        '    std::printf("' + ''.join(fmt_parts) + '", ' + ', '.join(args) + ');\n'
        '}\n'
    )
    return _make_source(raw, prog, 'c592041')


wrap = {
    'c592041': emit_c5,
}


_C5_CTRL_1 = """\
include <std.c5h>

struct Person {
    string name;
    int<32> age;
};

void show_any(any msg) {
    if (gettype(msg) == c5core::types::INT) {
        std::printf("int:%d\\n", (int)msg);
    } else if (gettype(msg) == c5core::types::FLOAT) {
        std::printf("flt:%.2f\\n", (float)msg);
    } else if (gettype(msg) == c5core::types::STRING) {
        std::printf("str:%s\\n", (string)msg);
    }
}

void main() {
    show_any(10);
    show_any(10.5);
    show_any("hello");

    Person p = {"John", 30};
    forstruct (field, fname in p) {
        if (gettype(field) == c5core::types::STRING) {
            std::printf("%s=%s\\n", fname, (string)field);
        } else if (gettype(field) == c5core::types::INT) {
            std::printf("%s=%d\\n", fname, (int)field);
        }
    }

    array<int<32>> arr = {10, 20, 30};
    arr.push(40);
    arr.insert(0, 5);
    arr.insertItems(2, {11, 12});
    int<32> popped = arr.pop();
    std::printf("pop=%d len=%d\\n", popped, arr.length());
    foreach (i, val in arr) {
        unless (i == 0) {
            std::printf(",");
        }
        std::printf("%d", val);
    }
    std::printf("\\n");
}
"""

_C5_CTRL_2 = """\
include <std.c5h>

let const int<32> BASE = 100;

enum Color { RED, GREEN, BLUE };

struct Point {
    int<32> x;
    int<32> y;
};

void main() {
    int<32> a;
    int<32> b;
    int<32> c;
    a = b = c = 7;
    int<32> local_c := 15;

    Point pt = {0, 0};
    Point* ptr = &pt;
    ptr->x = 42;
    ptr->y = 99;

    Color col = Color::GREEN;
    switch (col) {
        case Color::RED:
            std::printf("R\\n");
            break;
        case Color::GREEN:
            std::printf("G\\n");
            break;
        default:
            std::printf("O\\n");
            break;
    }

    with (a + b + c + local_c + BASE as int<32> total) {
        std::printf("total=%d pt=(%d,%d)\\n", total, pt.x, pt.y);
    }

    int<32> k = 0;
    forever {
        if (k >= 3) {
            break;
        }
        std::printf("k=%d ", k);
        k++;
    }
    std::printf("\\n");
}
"""

_C5_CTRL_3 = """\
#namespaces 0;
include <std.c5h>

void main() {
    string s = "Hello";
    s = s + " World";
    s = s - "Hello";
    string rep = s.replace("World", "C5");
    char* cs = c_str(rep);
    char ch = s[1];
    printf("s=%s|rep=%s|len=%d|ch=%c|cs2=%c\\n", s, rep, rep.length(), ch, cs[2]);

    unsigned int<32> u = 4294967295;
    signed char sc = 'b';
    int<32> x = 10;
    int<32> y = ++x;
    int<32> z = x++;
    x += 5;
    x *= 2;
    x >>= 2;
    printf("u=%u|sc=%c|y=%d|z=%d|x=%d\\n", u, sc, y, z, x);

    int* p = NULL;
    if (gettype(p) == c5core::types::POINTER) {
        if (gettype(*p) == c5core::ptrtypes::INT) {
            printf("ptr-int\\n");
        }
    }
}
"""

_C5_CTRL_4 = """\
#nomain;
include <std.c5h>

/* Recursive factorial, bitwise ops, loops, and unless chains */
int<32> fact(int<32> n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

void main() {
    int<32> sum = 0;
    for (int<32> i = 1; i <= 5; i += 1) {
        sum += i;
    }

    int<32> dw = 0;
    int<32> j = 3;
    do {
        dw = dw + j;
        j--;
    } while (j > 0);

    int<32> bits = (0x0f & 0b1010) | (1 << 4);
    std::printf("fact=%d sum=%d dw=%d bits=%d\\n", fact(5), sum, dw, bits);

    int<32> v = 10;
    unless (v == 10) {
        std::printf("neq\\n");
    } else unless (v == 20) {
        std::printf("ten\\n");
    } else {
        std::printf("other\\n");
    }
}
"""


SPECS = {
    'c592041': (
        'c5',
        'C5 statically-typed C-ABI systems language (int<N>/char/float<N>/string/any, const/:=/let const, struct/enum/array<T>/pointers, gettype()/c5core, if/unless/while/do-while/for/foreach/forstruct/with/forever/switch, #nomain;/#namespaces, std::printf) / CPython WASI',
        'https://github.com/foksiny/c5',
        [
            (
                _C5_CTRL_1,
                'int:10\n'
                'flt:10.50\n'
                'str:hello\n'
                'name=John\n'
                'age=30\n'
                'pop=40 len=6\n'
                '5,10,11,12,20,30\n',
            ),
            (
                _C5_CTRL_2,
                'G\n'
                'total=136 pt=(42,99)\n'
                'k=0 k=1 k=2 \n',
            ),
            (
                _C5_CTRL_3,
                's= World|rep= C5|len=3|ch=W|cs2=5\n'
                'u=4294967295|sc=b|y=11|z=11|x=8\n'
                'ptr-int\n',
            ),
            (
                _C5_CTRL_4,
                'fact=120 sum=15 dw=6 bits=26\n'
                'ten\n',
            ),
        ],
        [
            'include <std.c5h>\nvoid main() { int<32> x := 10; x = 20; std::printf("%d\\n", x); }\n',
            'include <std.c5h>\nint add(int a, int b) { return a + b; }\n',
            'include <std.c5h>\nvoid main() { printf("hi\\n"); }\n',
            'include <std.c5h>\nvoid main() { int x = 10 / 0; std::printf("%d\\n", x); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'c592041': 'lang_c5.py'}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92041a.py', k], tests, ref)
