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


def _escape_ti_double(s):
    return _escape_c_double(s).replace('{', '\\{').replace('}', '\\}')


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


def emit_zark(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zark wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '!void main() {\n'
        '    const str s = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '    println("{s}");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'zark82025')


def emit_spacec(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SpaceC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'spacec82025')


def emit_ti(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('TITAN wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_ti_double(left) + D + _escape_ti_double(right) + '"\n'
    return _make_source(raw, prog, 'ti82025')


def _encode_dfunge_seg(s):
    out = []
    run = []

    def flush():
        if run:
            out.append('o"' + ''.join(run) + '"o')
            run.clear()

    for c in s:
        o = ord(c)
        if 32 <= o < 127 and o != 34:
            run.append(c)
        else:
            flush()
            if o == 10:
                out.append('t,')
            elif o <= 9:
                out.append(f'{o},')
            else:
                out.append(f"'{o},")
    flush()
    return ''.join(out)


def emit_dfunge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = _encode_dfunge_seg(left) + 'o"' + D + '"o' + _encode_dfunge_seg(right) + 'E'
    return _make_source(raw, prog, 'dfunge82025')


wrap = {
    'zark82025': emit_zark,
    'spacec82025': emit_spacec,
    'ti82025': emit_ti,
    'dfunge82025': emit_dfunge,
}


# --- Positive controls ---

_ZARK_CTRL_1 = """\
struct Point {
    f64 x;
    f64 y;

    f64 len() { return sqrt(x * x + y * y); }
}

!i64 div(i64 a, i64 b) {
    if (b == 0) { return error.DivByZero; }
    return a / b;
}

!void main() {
    defer println("bye!");
    const auto p = Point{ .x = 3.0, .y = 4.0 };
    println("p = {p}, len = {p.len()}");

    const auto q = div(10, 2)?;
    const auto r = div(1, 0) catch |e| { println("caught {e}"); -1 };
    println("q = {q}, r = {r}");

    auto xs = List<i64>::init(c_allocator());
    defer xs.deinit();
    for (auto i : 0..5) { xs.push(i * i)?; }
    println("xs = {xs.slice()}");
}
"""

_ZARK_CTRL_2 = """\
enum Dir { North, East, West, South }

!i64 step(bool fail) {
    errdefer println("errcleanup");
    if (fail) { return error.BadStep; }
    return 7;
}

void main() {
    const auto d = Dir::East;
    match (d) {
        Dir::North => println("up");
        Dir::East, Dir::West => println("sideways");
        _ => {}
    }
    const auto a = step(false) catch 0;
    const auto b = step(true) catch 99;
    println("{a}:{b}");
}
"""

_ZARK_CTRL_3 = """\
i64 fib(i64 n) {
    if (n <= 1) { return n; }
    return fib(n - 1) + fib(n - 2);
}

!void main() {
    u8[64] line;
    const auto f = fib(8);
    const auto s = bprint(line[..], "fib8={f}")?;
    println("{s}");
}
"""

_SPACEC_CTRL_1 = """\
// Basic arithmetic and single-assignment variables
numberOfLines: 5;
lines;
print numberOfLines;
print lines;
print plus 1 2;
print substract 10 3;
print multiply 3 4;
print divide 9 2;
print concat "Space" "C";
print 1 = 1;
print 1 = "1";
print (false and true);
print ("ok" or false);
print not false;
"""

_SPACEC_CTRL_2 = """\
function returnFunction() {
    outside: "outside";
    function inner() {
        print outside;
    }
    return inner;
}

var fn = returnFunction();
fn();

var acc = 0;
foreach (n, [2, 4, 6]) {
    acc = acc + n;
}
print acc;

var k = 3;
while (k > 0) {
    print k;
    k = k - 1;
}
"""

_SPACEC_CTRL_3 = """\
class Breakfast {
    constructor(meat, bread) {
        meat, bread: this;
    }
    cook() {
        print "Eggs a-fryin'!";
    }
    serve(who) {
        print "Enjoy your breakfast, " + who + ".";
    }
}

class Brunch inherits Breakfast {
    constructor(meat, bread, time) {
        super(meat, bread);
        time: this;
    }
    drink() {
        print "Juice at " + this.time;
    }
}

var b = Brunch("bacon", "buns", "11am");
print b;
b.cook();
b.serve("Ada");
b.drink();
b.yoghurt = "yoghurt";
print b.yoghurt;
"""

_TI_CTRL_1 = """\
fn make_adder(base) {
    return x => base + x
}

tita add10 = make_adder(10)
tita nums = [1, 2, 3, 4, 5]
tita total = nums
    | filter(x => x % 2 == 1)
    | map(x => add10(x))
    | reduce((acc, x) => acc + x, 0)

tita user = "titan"
print `total=${total} user=${user | upper}`
"""

_TI_CTRL_2 = """\
tita score = 85
if score >= 90 {
    print "A"
} elif score >= 80 {
    print "B"
} else {
    print "C"
}

each i, c in ["red", "blue"] {
    print `${pad_left(i + 1, 2, "0")}:${c}`
}

try {
    assert(false, "bad input")
} catch err {
    print `caught:${err.message}`
}
"""

_TI_CTRL_3 = """\
tita [head, ...tail] = [10, 20, 30]
tita rows = [{d: "a", v: 1}, {d: "b", v: 2}, {d: "a", v: 3}]
print rows | group_by(r => r.d) | to_json

tita s = "foo_1_2"
tita r = s | replace /[0-9]+/ with "X"
tita cfg = { host: "local" }
tita port = cfg?.port ?? 8080
print `${head}:${len(tail)}:${r}:${port}`
"""

_DFUNGE_CTRL_1 = (
    ">23+4*.\n"
    "v     <\n"
    ">t,o\"OK\"ot,E\n"
)

# Check control 1 carefully:
# Row 0: > 2 3 + 4 * . ->Wait: row 0 goes right off the edge if there's no v at the end of row 0!
# Let's make row 0 turn down at the end with `v`, row 1 go left `<` to col 0, and row 2 go right!
_DFUNGE_CTRL_1 = (
    ">23+4*.v\n"
    "v      <\n"
    ">t,o\"OK\"ot,E"
)

_DFUNGE_CTRL_2 = (
    ">5#n@n@n*.:sq@@*R\n"
    " >4;sq.t,E"
)
# Wait: in row 0, `(0,0)` goes right through `:sq`! So let's put main on row 0 jumping to row 1, or define `:sq` after `E`!
_DFUNGE_CTRL_2 = (
    ">5#n;sq.t,2t%mod.t,3 4%pow.t,E :sq @n@n*R"
)

_DFUNGE_CTRL_3 = (
    ">$+43$X.t, '99 1p 1g.t, o\"done\"ot,E"
)


SPECS = {
    'zark82025': (
        'zark',
        'Zark self-hosted systems language (struct/methods/!T/?/catch/defer/List/for/match/println) / CPython WASI',
        'https://github.com/zark-lang/zark',
        [
            (
                _ZARK_CTRL_1,
                'p = Point{ x: 3, y: 4 }, len = 5\n'
                'caught DivByZero\n'
                'q = 5, r = -1\n'
                'xs = [0, 1, 4, 9, 16]\n'
                'bye!\n',
            ),
            (
                _ZARK_CTRL_2,
                'sideways\n'
                'errcleanup\n'
                '7:99\n',
            ),
            (
                _ZARK_CTRL_3,
                'fib8=21\n',
            ),
        ],
        [
            'void main() {\n    const auto x = 1;\n    x = 2;\n}\n',
            '!i64 fail() { return error.Oops; }\nvoid main() {\n    const auto v = fail()?;\n}\n',
        ],
    ),
    'spacec82025': (
        'SpaceC',
        'SpaceC dynamic language (single-assign var:, plus/substract/multiply/divide/concat, =, closures, classes) / CPython WASI',
        'https://github.com/ArttuOll/SpaceC',
        [
            (
                _SPACEC_CTRL_1,
                '5\nnil\n3\n7\n12\n4.5\nSpaceC\ntrue\nfalse\nfalse\nok\ntrue\n',
            ),
            (
                _SPACEC_CTRL_2,
                'outside\n12\n3\n2\n1\n',
            ),
            (
                _SPACEC_CTRL_3,
                "Brunch instance\nEggs a-fryin'!\nEnjoy your breakfast, Ada.\nJuice at 11am\nyoghurt\n",
            ),
        ],
        [
            'x: 5;\nx: 2;\n',
            'print 1 / 0;\n',
        ],
    ),
    'ti82025': (
        'ti',
        'TITAN (.ti) scripting language (tita, destructuring, 4 string forms, if/elif, each, match, try/catch, pipes, regex) / CPython WASI',
        'https://github.com/titanlanguage/ti',
        [
            (_TI_CTRL_1, 'total=39 user=TITAN\n'),
            (_TI_CTRL_2, 'B\n01:red\n02:blue\ncaught:bad input\n'),
            (_TI_CTRL_3, '{"a":[{"d":"a","v":1},{"d":"a","v":3}],"b":[{"d":"b","v":2}]}\n10:2:foo_X_X:8080\n'),
        ],
        [
            'assert(false, "boom")\n',
            'undeclared_var = 42\n',
        ],
    ),
    'dfunge82025': (
        'Dfunge',
        'Dfunge 2D Befunge-93 successor (grid, stack/defer stack/vars/regs, labels :/; /R, o string output, %func, E) / CPython WASI',
        'https://github.com/Acerx-AMJ/Dfunge',
        [
            (_DFUNGE_CTRL_1, '20\nOK\n'),
            (_DFUNGE_CTRL_2, '25\n2\n81\n'),
            (_DFUNGE_CTRL_3, '7\n99\ndone\n'),
        ],
        [
            '+E',
            '>12+',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82025a.py', k], tests, ref)
