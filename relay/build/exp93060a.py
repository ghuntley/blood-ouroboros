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


def _escape_canvas_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
        elif c == '\0':
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit_introcanvas(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        '    #print("{}", "'
        + _escape_canvas_str(left)
        + D
        + _escape_canvas_str(right)
        + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'introcanvas93060')


wrap = {
    'introcanvas93060': emit_introcanvas,
}


_CANVAS_CTRL_1 = r"""// Control flow: for-in-to with step, if/elif/else, octal/hex, and #print placeholders
fn fib_step(limit: i32) -> i32 {
    let n1: i32 = 1;
    let n2: i32 = 0;
    let temp: i32 = 0;
    for i in 2 to limit {
        temp = n1 + n2;
        n1 = n2;
        n2 = temp;
    }
    temp
}

fn main() {
    let oct_val: i32 = 017;
    let hex_val: i32 = 0x10;
    let sum: i32 = oct_val + hex_val;
    if (sum < 20) {
        #print("low\n");
    } elif (sum == 31) {
        #print("sum={0} fib={1}\n", sum, fib_step(8));
    } else {
        #print("high\n");
    }
    for num in 0 to 8;2 {
        #print("{} ", num);
    }
    #print("\n");
}
"""

_CANVAS_CTRL_2 = r"""#canvas 800*600
get dot.jpeg dot 2*2

obj Calc {
    a: i32 = 0;
    b: i32 = 0;
    fn add(&self) -> i32 {
        a + b
    }
    fn sub(&self) -> i32 {
        return self.a - self.b;
    }
    fn mul(&self) -> i32 {
        a * b
    }
}

fn main() {
    let c: Calc = Calc{a = 15, b = 4};
    let step: i32 = 0;
    "MenuLoop":loop {
        step += 1;
        if (step > 4) {
            break "MenuLoop";
        }
        select(step) {
            1 => #print("A:{0};", c.add()),
            2 => #print("S:{0};", c.sub()),
            3 => #print("M:{0};", c.mul()),
            default => #print("X:{0},{1}\n", canvas.X, dot.Y),
        }
    }
}
"""

_CANVAS_CTRL_3 = r"""/* Arrays, while loops, tuple destructuring, ternary, and short-circuit logic */
fn main() {
    let arr[6, i32] = [12, 3, 99, 4, 0, 10];
    let i: i32 = 1;
    while (i < 6) {
        let key: i32 = arr[i];
        let j: i32 = i - 1;
        while (j >= 0 && arr[j] > key) {
            arr[j + 1] = arr[j];
            j = j - 1;
        }
        arr[j + 1] = key;
        i += 1;
    }
    let (tag, ch, flag) = (42:i32, 'K', true);
    let label: string = (flag && arr[5] == 99) ? "sorted" : "bad";
    #print("{}|{}|{}|{}\n", label, tag, ch, arr[0]);
}
"""

_CANVAS_CTRL_4 = r"""// Pointers, const, float casts, inf, and ASCII_ESCAPE
fn swap_ptrs(x: *i32, y: *i32) {
    let tmp: i32 = *x;
    *x = *y;
    *y = tmp;
}

fn safe_div(a: i32, b: i32) -> f32 {
    if (b == 0) {
        return 'inf';
    } else {
        return a / b {f32};
    }
}

fn main() {
    const scale: i32 = 10;
    let x: i32 = 7;
    let y: i32 = 25;
    swap_ptrs(&x, &y);
    let d1: f32 = safe_div(x, 2);
    let d2: f32 = safe_div(y, 0);
    #print("x={} y={} s={} d1={} d2={}\t\x22ok\x22\\\n", x, y, scale, d1, d2);
}
"""


SPECS = {
    'introcanvas93060': (
        'An-Introduction-to-Canvas',
        'Canvas imperative/OOP language (#canvas/get, fn main, let/const, obj/methods, scalar/array/tuple/pointer types, if/elif/else, while, for-in-to[;step], labelled loop, select, ASCII_ESCAPE, #print stdout) / CPython WASI',
        'https://github.com/naitik-malav/An-Introduction-to-Canvas',
        [
            (_CANVAS_CTRL_1, 'sum=31 fib=13\n0 2 4 6 8 \n'),
            (_CANVAS_CTRL_2, 'A:19;S:11;M:60;X:800,2\n'),
            (_CANVAS_CTRL_3, 'sorted|42|K|0\n'),
            (_CANVAS_CTRL_4, 'x=25 y=7 s=10 d1=12.5 d2=inf\t"ok"\\\n'),
        ],
        [
            'fn main() {\n    let n1: i32 = 1;\n    temp = n1 + 2;\n    #print("{}", temp);\n}\n',
            'fn divide(a: i32, b: i32) -> i32 {\n    return a / b {f32};\n}\nfn main() { #print("{}", divide(4, 2)); }\n',
            'fn main() {\n    let p: *i32 = null;\n    #print("{}", *p);\n}\n',
            'fn main() {\n    const c: i32 = 5;\n    c = 6;\n    #print("{}", c);\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {k: {'name': name, 'desc': desc, 'ref': ref} for k, (name, desc, ref, _, _) in SPECS.items()}
tools = ['lang_introcanvas.py', 'exp93060a.py']


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93060a.py', k], tests, ref)
