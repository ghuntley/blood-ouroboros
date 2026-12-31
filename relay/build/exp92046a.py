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


def _escape_demonic_dq(s):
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
            out.append('\\%03o' % o)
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


def emit_demonic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Demonic-C println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() -> int {\n'
        '    println("'
        + _escape_demonic_dq(left)
        + D
        + _escape_demonic_dq(right)
        + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'demonic92046')


wrap = {
    'demonic92046': emit_demonic,
}


_DEMONIC_CTRL_1 = """\
// Tagged unions, match with arm guards, and enum payload inspection
enum Result {
    Ok(int),
    Err(string)
}

fn check_val(n: int) -> Result {
    if (n < 0) {
        return Result_Err("negative");
    }
    return Result_Ok(n * 3);
}

fn describe(r: Result) -> string {
    match (r) {
        Ok(v) if v > 10 => {
            return "big:" + text_from_int(v);
        }
        Ok(v) => {
            return "small:" + text_from_int(v);
        }
        Err(msg) => {
            return "err:" + msg;
        }
        _ => {
            return "other";
        }
    }
}

fn main() -> int {
    let r1 = check_val(5);
    let r2 = check_val(2);
    let r3 = check_val(-1);
    if (r1.tag == Result_Ok) {
        println(text_from_int(r1.data.Ok));
    }
    println(describe(r1) + "|" + describe(r2) + "|" + describe(r3));
    return 0;
}
"""

_DEMONIC_CTRL_2 = """\
/* Structs, zero-cost methods, vectors, and LIFO defer */
struct Point {
    x: int;
    y: int;
}

fn Point_length(p: Point) -> int {
    return p.x * p.x + p.y * p.y;
}

fn run_defer(v: int) -> int {
    defer println("outer-first");
    defer println("outer-second:" + text_from_int(v));
    if (v > 0) {
        defer println("inner-branch");
        return v + 1;
    }
    return 0;
}

fn main() -> int {
    let p = Point { x: 3, y: 4 };
    println(p.length());
    let vec = vec_new();
    vec.push(11);
    vec.push(29);
    println(vec.get(0) + vec.get(1));
    vec.free();
    let ans = run_defer(9);
    println(ans);
    return 0;
}
"""

_DEMONIC_CTRL_3 = """\
// Generic structs, tuples with destructuring, lambdas, and arenas
struct Pair<T, U> {
    first: T,
    second: U
}

fn apply_twice(f: fn, x: int) -> int {
    return f(f(x));
}

fn main() -> int {
    let p: Pair<int, string> = Pair<int, string>{ first: 42, second: "hello" };
    let tup = (10, 25);
    let (a, b) = tup;
    let inc = |n: int| -> int { return n + 3; };
    let arena = arena_new();
    arena.alloc_bytes(64);
    arena.alloc_bytes(128);
    println(text_from_int(p.first) + ":" + p.second);
    println(text_from_int(tup.0 + tup.1) + "|" + text_from_int(a * b));
    println(text_from_int(apply_twice(inc, 4)) + "|" + text_from_int(arena.used()));
    arena.reset();
    println(arena.used());
    arena.free();
    return 0;
}
"""

_DEMONIC_CTRL_4 = r"""// String slicing, text helpers, atomics, loops, and JSON escape
fn main() -> int {
    let text: string = "Demonic C Systems";
    let sub1 = text[0..7];
    let sub2 = text.slice(10, 17);
    var counter: int = 100;
    atomic_add(&counter, 50);
    var acc: int = 0;
    var i: int = 1;
    while (i <= 4) {
        acc = acc + (i << 1);
        i = i + 1;
    }
    let json: string = "{\"status\":\"operational\"}";
    println(text_upper(sub1) + "|" + sub2 + "|" + text_from_int(text.len()));
    println(text_from_int(atomic_load(&counter)) + "|" + text_from_int(acc) + "|" + text_from_int(text_cmp("a", "b")));
    println(json);
    return 0;
}
"""


SPECS = {
    'demonic92046': (
        'Demonic-C',
        'Demonic C (DMC) self-hosting systems language compiling to C99/C11 (fn, let/var, struct + zero-cost methods, payload enum + match, defer, tuples, lambdas, generics, vec_*, string slicing, println stdout) / CPython WASI',
        'https://github.com/ak495867/Demonic-C',
        [
            (_DEMONIC_CTRL_1, '15\nbig:15|small:6|err:negative\n'),
            (_DEMONIC_CTRL_2, '25\n40\ninner-branch\nouter-second:9\nouter-first\n10\n'),
            (_DEMONIC_CTRL_3, '42:hello\n35|250\n10|192\n0\n'),
            (_DEMONIC_CTRL_4, 'DEMONIC|Systems|17\n150|20|-1\n{"status":"operational"}\n'),
        ],
        [
            'fn main() -> int { let x = 1; x = 2; return 0; }\n',
            'fn main() -> int { let p: ?*int = null; println(p.x); return 0; }\n',
            'fn main() -> int { println(10 / 0); return 0; }\n',
            'fn main() -> int { println("unterminated); return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp920_a46_exp92046a.py', k], tests, ref)
