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


def emit_jfm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    prog = (
        'fn main() -> i32 {\n'
        '    print("' + _escape_c_double(raw) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'jfm91014')


def emit_dinterp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    prog = 'print "' + _escape_c_double(raw) + '"\n'
    return _make_source(raw, prog, 'dinterp91014')


wrap = {
    'jfm91014': emit_jfm,
    'dinterp91014': emit_dinterp,
}


_JFM_CTRL_1 = """\
fn fibonacci(n: i32) -> i32 {
    if n <= 1 {
        return n;
    }
    return fibonacci(n - 1) + fibonacci(n - 2);
}

fn main() -> i32 {
    let result: i32 = fibonacci(10);
    println(result);
    return 0;
}
"""

_JFM_CTRL_2 = """\
struct Vec2 {
    x: f32,
    y: f32,
}

impl Vec2 {
    fn new(x: f32, y: f32) -> Vec2 {
        return Vec2 { x: x, y: y };
    }

    fn magnitude(self: Vec2) -> f32 {
        return sqrt(self.x * self.x + self.y * self.y);
    }

    fn dot(self: Vec2, other: Vec2) -> f32 {
        return self.x * other.x + self.y * other.y;
    }
}

fn main() -> i32 {
    let v1: Vec2 = Vec2::new(3.0, 4.0);
    let v2: Vec2 = Vec2::new(1.0, 2.0);
    println(v1.magnitude());
    println(v1.dot(v2));
    return 0;
}
"""

_JFM_CTRL_3 = """\
fn main() -> i32 {
    let mut data: [i32; 5] = [5, 3, 4, 1, 2];
    let mut i: i32 = 0;
    while i < 5 {
        let mut j: i32 = 1;
        while j < 5 - i {
            if data[j - 1] > data[j] {
                let tmp: i32 = data[j - 1];
                data[j - 1] = data[j];
                data[j] = tmp;
            }
            j = j + 1;
        }
        i = i + 1;
    }
    for k in 0..5 {
        print(data[k]);
        if k < 4 {
            print(",");
        }
    }
    println("");
    return 0;
}
"""

_JFM_CTRL_4 = """\
fn main() -> i32 {
    let mut y: i32 = 10;
    let r: &mut i32 = &mut y;
    *r = 25;
    let f: f64 = 3.9;
    let truncated: i32 = f as i32;
    let ch: char = 'Z';
    let mut acc: i32 = 0;
    loop {
        acc = acc + 1;
        if acc == 2 {
            continue;
        }
        if acc >= 4 {
            break;
        }
        println(acc);
    }
    println(y);
    println(truncated);
    println(ch);
    return 0;
}
"""

_DINTERP_CTRL_1 = r"""var factorial
factorial := func (n) is
    if n < 2 => return 1
    return n * factorial(n - 1)
end

for i in 1..5 loop
    print i, ":", factorial(i), "\n"
end
"""

_DINTERP_CTRL_2 = r"""var arr := ["a", "b", "c"]
print arr[1], "\n"
arr[10] := "d"
print arr, "\n"
arr := arr + arr
print arr, "\n"
"""

_DINTERP_CTRL_3 = r"""var t := {
    username := "coolguy",
    password := "123",
    80
}
print t.username, "\n"
print t.1, ":", t.3, "\n"
t.username := "admin"
print t.username, "\n"
"""

_DINTERP_CTRL_4 = r"""var s := "a;b;c"
var parts := s.Split(";")
print s.Length, "|", "-".Join(parts), "|", s.Slice(3, 5), "\n"
var x := 0
while x < 5 loop
    x := x + 1
    if x = 3 => print "three;"
end
print "\n", 42 is int, " ", ("hi" is string and not false), "\n"
"""


SPECS = {
    'jfm91014': (
        'jfm',
        'JFM statically-typed Rust-like language (let/mut, fn, struct/impl, arrays, pointers/refs, as casts, for/while/loop, print/println/sqrt) / CPython WASI',
        'https://github.com/christopherzimmerman/jfm',
        [
            (_JFM_CTRL_1, '55\n'),
            (_JFM_CTRL_2, '5\n11\n'),
            (_JFM_CTRL_3, '1,2,3,4,5\n'),
            (_JFM_CTRL_4, '1\n3\n25\n3\nZ\n'),
        ],
        [
            'fn main() -> i32 { let x: i32 = "hello"; return 0; }\n',
            'fn main() -> i32 { let x: i32 = 42; x = 10; return 0; }\n',
            'fn main() -> i32 { let y: i32 = count + 1; return 0; }\n',
        ],
    ),
    'dinterp91014': (
        'd-interpreter',
        'Project D dynamic language (var :=, func() is..end, 1-indexed sparse arrays, named/positional tuples, if/for/while/loop/exit, is typecheck, print) / CPython WASI',
        'https://github.com/Error10556/d-interpreter',
        [
            (_DINTERP_CTRL_1, '1:1\n2:2\n3:6\n4:24\n5:120\n'),
            (_DINTERP_CTRL_2, 'a\n[ [1] a, [2] b, [3] c, [10] d ]\n[ [1] a, [2] b, [3] c, [10] d, [11] a, [12] b, [13] c, [20] d ]\n'),
            (_DINTERP_CTRL_3, 'coolguy\ncoolguy:80\nadmin\n'),
            (_DINTERP_CTRL_4, '5|a-b-c|b;c\nthree;\ntrue true\n'),
        ],
        [
            'print undefined_var\n',
            'exit\n',
            'var x := 10 / 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91014a.py', k], tests, ref)
