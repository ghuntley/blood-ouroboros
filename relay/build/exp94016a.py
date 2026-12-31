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


def _escape_sl_str(s):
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
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_sageleaf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'fn main() {{\n    print("{_escape_sl_str(left)}{D}{_escape_sl_str(right)}");\n}}\n'
    return _make_source(raw, prog, 'sageleaf94016')


wrap = {
    'sageleaf94016': emit_sageleaf,
}


_SL_CTRL_1 = """\
// Tagged unions, structs, pattern matching with guards & list slicing
struct RGB {
    red: u8,
    green: u8,
    blue: u8
}

union Color {
    rgb: RGB,
    named: str
}

fn describe_code(code: u16) -> str {
    match code {
        case 200: return "OK";
        case 500..=599: return "ERR";
        case _: return "OTHER";
    }
}

fn describe_color(c: Color) -> str {
    match c {
        case .rgb{r, g, b} if r == g and g == b:
            return "gray";
        case .rgb{red: 255, green: 0, blue: 0}:
            return "red";
        case .named{s}:
            return s;
        case _:
            return "rgb";
    }
}

fn summarize(nums: List i32) -> str {
    match nums {
        case []: return "empty";
        case [first, ..middle.., last] if first == last:
            return "loop";
        case [0, 90, 180, 270]:
            return "quad";
        case [head, ..tail]:
            return "seq";
    }
}

fn main() {
    c1: Color = .rgb{{12, 12, 12}};
    c2: Color = .rgb{red: 255, green: 0, blue: 0};
    c3: Color = .named{"teal"};
    print(describe_code(200));
    print("|");
    print(describe_code(503));
    print("|");
    print(describe_color(c1));
    print(",");
    print(describe_color(c2));
    print(",");
    print(describe_color(c3));
    print("|");
    xs: List i32 = [5, 1, 2, 5];
    ys: List i32 = [0, 90, 180, 270];
    print(summarize(xs));
    print(",");
    print(summarize(ys));
    print("\\n");
}
"""

_SL_CTRL_2 = """\
// Function overloading, method syntax with auto-deref, pointers, const, and range loops
fn combine(a: i32, b: i32) -> i32 {
    return a + b;
}

fn combine(a: str, b: str) -> str {
    return a + ":" + b;
}

fn main() {
    const base: i32 = 40;
    x: i32 = base;
    y: i32 = 2;
    xp: *i32 = &x;
    *xp = 10;
    sum1: i32 = x.combine(y);
    sum2: i32 = xp.combine(base);
    print(sum1);
    print("/");
    print(sum2);
    print("/");
    print(combine("A", "B"));
    print("/");
    for i: i32 in 0..<5 {
        if i == 2 {
            continue;
        }
        print(i);
    }
    print("/");
    for j: i32 in 3..=1 {
        print(j);
        if j == 2 {
            break;
        }
    }
    print("\\n");
}
"""

_SL_CTRL_3 = """\
// Generics, Maps, Sets, while loops, and string escapes
struct Vec2 'T {
    x: T,
    y: T
}

fn add_vec(a: Vec2 'T, b: Vec2 T) -> Vec2 T {
    res: Vec2 T = {a.x + b.x, a.y + b.y};
    return res;
}

fn main() {
    v1: Vec2 i32 = {3, 4};
    v2: Vec2 i32 = {5, 6};
    v3: Vec2 i32 = add_vec(v1, v2);
    print(v3.x);
    print(",");
    print(v3.y);
    print("|");

    scores: Map str i32 = {"a": 1, "b": 2};
    scores = scores + {"c": 3};
    total: i32 = 0;
    for k, v in scores {
        total = total + v;
    }
    print(total);
    print("|");

    s1: Set str = {"r", "g"};
    s2: Set str = {"g", "b"};
    s3: Set str = (s1 + s2) - {"r"};
    if s2 <= s3 and not (s3 < s2) {
        print(len(s3));
    }
    print("|");

    n: i32 = 3;
    while n > 0 {
        print(n);
        n = n - 1;
    }
    print("|\\x41\\102\\"\\\\\\n");
}
"""


SPECS = {
    'sageleaf94016': (
        'sageleaf',
        'Sageleaf statically-typed C99-targeted language (primitives/pointers/List/Map/Set/struct/union, overloading, methods, generics, pattern matching, loops, escapes, print) / CPython WASI',
        'https://github.com/PetarPeychev/sageleaf',
        [
            (_SL_CTRL_1, 'OK|ERR|gray,red,teal|loop,quad\n'),
            (_SL_CTRL_2, '12/50/A:B/0134/32\n'),
            (_SL_CTRL_3, '8,10|6|2|321|AB"\\\n'),
        ],
        [
            'fn main() {\n    x: i32 = 1;\n    x: i32 = 2;\n}\n',
            'fn main() {\n    const x: i32 = 1;\n    x = 2;\n}\n',
            'fn helper() -> i32 {\n    return 42;\n}\n',
            'fn main() {\n    x: i32 = 10 / 0;\n}\n',
            'fn main() {\n    x: i32 = 012;\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp94016a.py', k], tests, ref)
