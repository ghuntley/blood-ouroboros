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


def _escape_bishop_dq(s):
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


def emit_bishop(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Bishop wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    parts = []
    if left:
        parts.append('"' + _escape_bishop_dq(left) + '"')
    parts.append('r"' + D + '"')
    if right:
        parts.append('"' + _escape_bishop_dq(right) + '"')
    expr = ' + '.join(parts)
    prog = (
        'fn main() {\n'
        f'    print({expr});\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bishop93063')


wrap = {
    'bishop93063': emit_bishop,
}


_BISHOP_CTRL_1 = """\
// Structs, instance & static methods, pass-by-reference, const, and with-as RAII
const BASE := 10;

Counter :: struct {
    name str,
    value int
}

Counter :: from_value(str name, int val) -> Counter {
    return Counter { name: name, value: val };
}

Counter :: add_pair(int a, int b) -> int {
    return a + b;
}

Counter :: compute(self, int x) -> int {
    return add_pair(self.value, x);
}

Counter :: close(self) {
    print("closed:" + self.name + ":" + str(self.value));
}

fn bump(Counter *c, int delta) {
    c.value = c.value + delta;
}

fn make_counter(str n, int v) -> Counter {
    return Counter.from_value(n, v);
}

fn main() {
    const str TAG = "BISHOP";
    with make_counter("res", BASE) as c {
        bump(&c, 5);
        print(TAG, c.compute(7));
    }
    print("after:" + str(Counter.add_pair(3, 4)));
}
"""

_BISHOP_CTRL_2 = """\
// Lambdas, closures, function references, loops, Pair, Tuple, and braceless if
fn apply_op(int x, int y, fn(int, int) -> int op) -> int {
    return op(x, y);
}

fn divide_pair(int a, int b) -> Pair<int> {
    q := a / b;
    r := a - q * b;
    return Pair<int>(q, r);
}

fn main() {
    factor := 3;
    scale := fn(int x) -> int { return x * factor; };
    sum_fn := fn(int a, int b) -> int { return a + b; };

    acc := 0;
    for i in 0..8 {
        if i == 2 continue;
        if i == 6 break;
        acc = acc + i;
    }

    p := divide_pair(17, 5);
    t := Tuple<str>("alpha", "beta", "gamma");
    idx := 1;
    out_of_bounds := t.get(9) default "fallback";

    w := 0;
    i := 0;
    while i < 4 {
        w = w + scale(i);
        i = i + 1;
    }

    print(apply_op(acc, w, sum_fn), p.first, p.second, p.get(5) default 99);
    print(t.get(idx) default "none", out_of_bounds);
}
"""

_BISHOP_CTRL_3 = """\
// Collections (List, Map, Set, Deque, Stack, Queue, PriorityQueue) and string forms
Task :: struct {
    name str,
    prio int
}

Task :: less_than(self, Task other) -> bool {
    return self.prio < other.prio;
}

fn main() {
    nums := [10, 20, 30];
    nums.append(40);
    nums.set(1, 99);
    words := ["hi", "bishop"];

    ages := {"alice": 30, "bob": 25};
    ages.set("carol", 35);
    ages.remove("bob");

    sa := {1, 2, 3};
    sb := {2, 3, 4};
    sc := sa.union(sb).difference({1});

    dq := Deque<int>();
    dq.push_back(2);
    dq.push_front(1);
    dq.push_back(3);

    st := Stack<str>();
    st.push("a");
    st.push("b");

    qu := Queue<int>();
    qu.push(7);
    qu.push(8);

    pq := PriorityQueue<Task>.min();
    pq.push(Task { name: "low", prio: 10 });
    pq.push(Task { name: "high", prio: 1 });
    top_t := pq.pop();

    raw_s := r"C:\\bin";
    sq_s := '{"k":1}';
    msg := "hello world".replace_all("l", "L").substr(0, 5);

    print(nums.length(), nums.get(1), words.join("-"));
    print(ages.get("alice") default 0, ages.get("bob") default -1, sc.length(), sc.contains(4));
    print(dq.pop_front(), dq.pop_back(), st.pop(), qu.pop(), top_t.name);
    print(raw_s, sq_s, msg, "7".pad_left(3, "0"));
}
"""

_BISHOP_CTRL_4 = """\
// Optionals and error handling (:: err, fail, or, default, match err, error chaining)
ParseError :: err;
IOError :: err {
    code int,
    path str
}

fn load_item(int mode) -> str or err {
    if mode == 0 {
        fail IOError { message: "missing", code: 404, path: "/tmp/x" };
    }
    if mode == 1 {
        fail ParseError;
    }
    return "ok";
}

fn wrap_load(int mode) -> str or err {
    return load_item(mode) or fail IOError { message: "wrapped", code: 500, path: "cfg", cause: err };
}

fn main() {
    int? maybe_num = none;
    int? present = 42;
    is_n := maybe_num is none;
    has_p := ! (present is none);

    r0 := wrap_load(0) or match err {
        IOError => err.message + ":" + err.root_cause.message,
        _ => "other"
    };
    r1 := load_item(1) or match err {
        IOError => "io",
        ParseError => "parsed:" + err.message,
        _ => "unknown"
    };
    r2 := load_item(2) default "empty" or return;

    items := [0, 1, 2];
    seen := List<str>();
    for m in items {
        val := load_item(m) or continue;
        seen.append(val);
    }

    print(is_n, has_p, r0, r1, r2, seen.join(","));
}
"""


SPECS = {
    'bishop93063': (
        'bishop',
        'Bishop statically-typed language transpiling to C++ (structs/methods, * / & ref params, Optionals, List/Pair/Map/Tuple/Deque/Stack/Queue/PriorityQueue/Set, :: err/fail/or/default/match, with..as, lambdas/closures, raw & escaped strings, print stdout) / CPython WASI',
        'https://github.com/chrishayen/bishop',
        [
            (
                _BISHOP_CTRL_1,
                'BISHOP 22\n'
                'closed:res:15\n'
                'after:7\n',
            ),
            (
                _BISHOP_CTRL_2,
                '31 3 2 99\n'
                'beta fallback\n',
            ),
            (
                _BISHOP_CTRL_3,
                '4 99 hi-bishop\n'
                '30 -1 3 true\n'
                '1 3 b 7 high\n'
                'C:\\bin {"k":1} heLLo 007\n',
            ),
            (
                _BISHOP_CTRL_4,
                'true true wrapped:missing parsed:ParseError ok ok\n',
            ),
        ],
        [
            'fn main() {\n    const int X = 42;\n    X = 100;\n}\n',
            'fn main() {\n    int x = 42;\n    x = "hello";\n}\n',
            'fn main() {\n    print(missing_var);\n}\n',
            'fn main() {\n    fail "uncaught";\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}
meta = {k: {'name': name, 'desc': desc, 'ref': ref} for k, (name, desc, ref, _, _) in SPECS.items()}
tools = {k: ['/tools/exp93063a.py', '/tools/lang_bishop.py'] for k in SPECS}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93063a.py', k], tests, ref)
