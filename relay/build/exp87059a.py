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


def _escape_phaze_str(s):
    out = []
    for c in s:
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        else:
            out.append(c)
    return ''.join(out)


def _is_phaze_str_char(c):
    o = ord(c)
    return c == '\n' or c == '\t' or (32 <= o <= 126)


def _split_phaze_runs(s):
    """Split s into ('str', text) and ('byte', ord) segments."""
    runs = []
    buf = []
    for c in s:
        if _is_phaze_str_char(c):
            buf.append(c)
        else:
            if buf:
                runs.append(('str', ''.join(buf)))
                buf = []
            runs.append(('byte', ord(c)))
    if buf:
        runs.append(('str', ''.join(buf)))
    return runs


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


def emit_phaze(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_runs = _split_phaze_runs(left)
    r_runs = _split_phaze_runs(right)

    l_mid = ''
    if l_runs and l_runs[-1][0] == 'str':
        l_mid = _escape_phaze_str(l_runs.pop()[1])
    r_mid = ''
    if r_runs and r_runs[0][0] == 'str':
        r_mid = _escape_phaze_str(r_runs.pop(0)[1])

    stmts = []
    for kind, val in l_runs:
        if kind == 'str':
            stmts.append(f'    print_str("{_escape_phaze_str(val)}");')
        else:
            stmts.append(f'    print_char({val});')
    stmts.append(f'    print_str("{l_mid}{D}{r_mid}");')
    for kind, val in r_runs:
        if kind == 'str':
            stmts.append(f'    print_str("{_escape_phaze_str(val)}");')
        else:
            stmts.append(f'    print_char({val});')

    prog = 'func main() {\n' + '\n'.join(stmts) + '\n}\n'
    return _make_source(raw, prog, 'phaze87059')


wrap = {
    'phaze87059': emit_phaze,
}


# --- Positive controls & negative checks ---

_PHAZE_CTRL_1 = """\
// Structs, by-value struct copy, functions, arithmetic, and main -> i64
struct Point {
    x: i64,
    y: i64
}

func dist2(p: Point) -> i64 {
    return p.x * p.x + p.y * p.y;
}

func shift(p: Point, dx: i64, dy: i64) -> Point {
    p.x = p.x + dx;
    p.y = p.y + dy;
    return p;
}

func main() -> i64 {
    let p: Point = Point { y: 4, x: 3 };
    let q: Point = shift(p, 2, -1);
    print_int(dist2(p));
    print_str(",");
    print_int(dist2(q));
    print_str(",");
    print_int(-7 / 2);
    print_str(",");
    print_int(-7 % 2);
    print_newline();
    return 0;
}
"""

_PHAZE_CTRL_2 = """\
// Arrays, pointers, explicit (*p).field deref, while/break/continue, if/else if/else
struct Box {
    val: i64,
    tag: i64
}

func bump(ptr: *i64, delta: i64) {
    *ptr = *ptr + delta;
}

func main() {
    let arr: [i64; 5] = [10, 20, 30, 40, 50];
    let i: i64 = 0;
    let sum: i64 = 0;
    while i < 5 {
        if i == 1 {
            i = i + 1;
            continue;
        }
        if i == 4 {
            break;
        }
        bump(&arr[i], i + 1);
        sum = sum + arr[i];
        i = i + 1;
    }
    let b: Box = Box { val: sum, tag: 7 };
    let pb: *Box = &b;
    (*pb).val = (*pb).val + (*pb).tag;
    if b.val > 100 {
        print_str("big:");
    } else if b.val == 95 {
        print_str("exact:");
    } else {
        print_str("other:");
    }
    print_int(b.val);
    print_newline();
}
"""

_PHAZE_CTRL_3 = """\
// Strings, indexing, len, itos, print_char, print_bool, logical short-circuiting, escapes
func side_effect(flag: *bool) -> bool {
    *flag = true;
    return true;
}

func main() {
    let s: str = "A\\tB\\n\\\\\\"";
    print_int(len(s));
    print_str(":");
    print_int(s[0]);
    print_str(":");
    print_int(s[len(s)]);
    print_str(":");
    print_str(itos(s[2] + 1));
    print_str(":");
    print_char(s[0] + 1);
    print_str(":");
    let hit: bool = false;
    let sc1: bool = false && side_effect(&hit);
    let sc2: bool = true || side_effect(&hit);
    print_bool(sc1);
    print_str(",");
    print_bool(sc2);
    print_str(",");
    print_bool(!hit);
    print_newline();
}
"""

_PHAZE_CTRL_4 = """\
// Recursion, nested block shadowing, structs containing fixed-size arrays
struct Bag {
    vals: [i64; 3],
    count: i64
}

func fib(n: i64) -> i64 {
    if n <= 1 {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

func main() {
    let x: i64 = 100;
    if x == 100 {
        let x: i64 = fib(7);
        print_int(x);
        print_str(":");
    }
    print_int(x);
    print_str(":");
    let bag: Bag = Bag { count: 3, vals: [4, 5, 6] };
    bag.vals[1] = bag.vals[0] + bag.vals[2];
    print_int(bag.vals[1] * bag.count);
    print_newline();
}
"""


SPECS = {
    'phaze87059': (
        'phaze',
        'phaze statically typed imperative language (i64/bool/str/*T/[T; N]/struct/func/let/if/while/break/continue/return/builtins/escapes) / CPython WASI',
        'https://github.com/cai-nobody/phaze',
        [
            (_PHAZE_CTRL_1, '25,34,-3,-1\n'),
            (_PHAZE_CTRL_2, 'exact:95\n'),
            (_PHAZE_CTRL_3, '6:65:0:67:B:false,true,true\n'),
            (_PHAZE_CTRL_4, '13:100:30\n'),
        ],
        [
            'func main() { let x: i64 = true; }\n',
            'func main() { let x: i64 = 1; let x: i64 = 2; }\n',
            'func f(b: bool) -> i64 { if b { return 1; } }\nfunc main() { print_int(f(true)); }\n',
            'struct P { x: i64, }\nfunc main() {}\n',
            'func take(a: [i64; 2]) {}\nfunc main() {}\n',
            'func main() { break; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87059a.py', k], tests, ref)
