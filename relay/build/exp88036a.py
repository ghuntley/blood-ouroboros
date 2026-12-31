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


def emit_bridge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '@Import(Console)\n'
        'func Main(args string[]) {\n'
        '    Console::Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'bridge88036')


def emit_novacore(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Novacore wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'novacore88036')


def emit_platter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'start() {\n'
        '    bill("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'platter88036')


wrap = {
    'bridge88036': emit_bridge,
    'novacore88036': emit_novacore,
    'platter88036': emit_platter,
}


# --- Positive controls & negative checks ---

_BRIDGE_CTRL_1 = """\
// Variables, const, typeof, Print and Printf
@Import(Console)

func Main(args string[]) {
    set x int
    let y = 9
    const z int = 33
    x = y + z
    let arr = [1, 2, 3]
    Console::Print("hello ")
    Console::Printf("%d %s %s\\n", x, typeof y, typeof arr)
}
"""

_BRIDGE_CTRL_2 = """\
// Custom obj with self-bound closure method
@Import(Console)

obj MyObject {
    foo int
    bar func(self, int) int
}

func MakeMyObject(a int) MyObject {
    set mobj MyObject
    mobj.foo = a
    mobj.bar = func (s self, c int) int {
        return c + s.foo
    }
    return mobj
}

func Main(args string[]) {
    let o = MakeMyObject(19)
    let res = o.bar(23)
    Console::Printf("obj=%s val=%d\\n", typeof o, res)
}
"""

_BRIDGE_CTRL_3 = """\
// Loops: times, while, each, loop, break, escape
@Import(Console)

func Main(args string[]) {
    let sum = 0
    times 4 {
        sum += 3
    }
    each v [10, 20, 30] {
        sum += v
    }
    let i = 0
    while i < 3 {
        i += 1
        sum += i
    }
    let steps = 0
    loop {
        times 5 {
            steps += 1
            switch steps {
                case 3:
                    escape
            }
        }
    }
    Console::Printf("sum=%d steps=%d\\n", sum, steps)
}
"""

_BRIDGE_CTRL_4 = """\
// Recursion and switch/case/default
@Import(Console)

func Fib(n int) int {
    switch n {
        case 0:
            return 0
        case 1:
            return 1
        default:
            return Fib(n - 1) + Fib(n - 2)
    }
}

func Main(args string[]) {
    Console::Printf("fib8=%d\\n", Fib(8))
}
"""

_NOVACORE_CTRL_1 = """\
recfib = [n]: {
    if( n < 2 {
        return(n)
    } {
        recfib(n - 1) + recfib(n - 2)
    })
}

println(recfib(10))
"""

_NOVACORE_CTRL_2 = """\
add = [x y]: { x + y }
square = [x]: { x * x }

println(add(3 5))
println(5 add(5))
println(5 5 add())
println(2 square())
"""

_NOVACORE_CTRL_3 = """\
x = {
    println("im in x")
}
when( true x )
when( false {
    println("never")
})
if( false {
    println("no")
} {
    println("yes")
})
"""

_NOVACORE_CTRL_4 = """\
mylist = [ 1 2 3 4 ]
total = 0
for( i mylist {
    total = total + i
})
doubled = map([n]: { n * 2 } mylist)
evens = filter([n]: { n % 2 == 0 } mylist)
sum = fold(0 [a b]: { a + b } doubled)
println(total)
println(doubled)
println(evens)
println(sum)
"""

_PLATTER_CTRL_1 = """\
// Recursive recipe, check/alt/instead, and string escapes
prepare piece of fibonacci(piece of n) {
    check (n <= 1) {
        serve n;
    }
    serve fibonacci(n - 1) + fibonacci(n - 2);
}

prepare chars of grade(piece of score) {
    check (score >= 90) {
        serve "A";
    } alt (score >= 80) {
        serve "B";
    } instead {
        serve "C";
    }
}

start() {
    bill("Line1\\nLine2\\t");
    bill(fibonacci(9));
    bill(" ");
    bill(grade(85));
    bill("\\n");
}
"""

_PLATTER_CTRL_2 = """\
// Tables, nested tables, and arrays of tables
table of Point = [
    piece of x;
    piece of y;
];

prepare Point of createPoint(piece of xVal, piece of yVal) {
    serve [
        x = xVal;
        y = yVal;
    ];
}

start() {
    Point[] of pts = [
        createPoint(3, 4),
        [x = 10; y = 20;]
    ];
    pass (piece of i = 0; i < 2; i += 1) {
        bill(pts[i].x);
        bill(",");
        bill(pts[i].y);
        bill(";");
    }
    bill("\\n");
}
"""

_PLATTER_CTRL_3 = """\
// menu/choice/usual fallthrough, order/repeat, stop/next
start() {
    piece of acc = 0;
    menu (1) {
        choice 1:
            acc += 10;
        choice 2:
            acc += 20;
            stop;
        usual:
            acc += 100;
    }
    piece of k = 0;
    order {
        k += 1;
        check (k == 2) {
            next;
        }
        check (k == 5) {
            stop;
        }
        acc += k;
    } repeat (k < 10);
    bill(acc);
    bill("\\n");
}
"""

_PLATTER_CTRL_4 = """\
// 2D array, bubble sort, and sip mixed arithmetic
prepare piece[] of bubbleSort(piece[] of arr) {
    piece of length = 5;
    pass (piece of i = 0; i < length; i += 1) {
        pass (piece of j = 0; j < length - i - 1; j += 1) {
            check (arr[j] > arr[j + 1]) {
                piece of temp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = temp;
            }
        }
    }
    serve arr;
}

start() {
    piece[] of sorted = bubbleSort([64, 34, 25, 12, 22]);
    pass (piece of i = 0; i < 5; i += 1) {
        bill(sorted[i]);
        bill(" ");
    }
    sip of c = sorted[0] + 0.5;
    bill(c);
    bill("\\n");
}
"""


SPECS = {
    'bridge88036': (
        'BridgeToolchain',
        'Bridge statically-typed language (@Import(Console), func Main, set/let/const, obj/self methods, loop/times/while/each/escape/break, switch/case/default, typeof, Console::Print/Printf) / CPython WASI',
        'https://github.com/The-Bridge-Foundation/BridgeToolchain',
        [
            (_BRIDGE_CTRL_1, 'hello 42 int array\n'),
            (_BRIDGE_CTRL_2, 'obj=MyObject val=42\n'),
            (_BRIDGE_CTRL_3, 'sum=78 steps=3\n'),
            (_BRIDGE_CTRL_4, 'fib8=21\n'),
        ],
        [
            '@Import(Console)\nfunc Main(args string[]) {\n    Console::Print("unterminated\n}\n',
            'func Main(args string[]) {\n    Console::Print("missing import")\n}\n',
            '@Import(Console)\nfunc Main(args string[]) {\n    const x int = 1\n    x = 2\n}\n',
            '@Import(Console)\nfunc Helper() {}\n',
        ],
    ),
    'novacore88036': (
        'Novacore',
        'Novacore functional language with shunting-yard prefix/infix/postfix calls ([params]: { ... } functions, { ... } blocks, when/if/for, [ ... ] lists, map/filter/fold, println) / CPython WASI',
        'https://github.com/pyrotek45/Novacore',
        [
            (_NOVACORE_CTRL_1, '55\n'),
            (_NOVACORE_CTRL_2, '8\n10\n10\n4\n'),
            (_NOVACORE_CTRL_3, 'im in x\nyes\n'),
            (_NOVACORE_CTRL_4, '10\n[2 4 6 8]\n[2 4]\n20\n'),
        ],
        [
            'println("unterminated\n',
            'println(undefined_sym)\n',
            'add = [x y]: { x + y }\nprintln(add(1))\n',
            'println(1 + )\n',
        ],
    ),
    'platter88036': (
        'platter-compiler-webapp',
        'Platter culinary-themed statically-typed procedural language (piece/sip/chars/flag, up/down, prepare/of/serve, start(), bill(), check/alt/instead, menu/choice/usual/stop, pass, order/repeat, next, table structs, arrays) / CPython WASI',
        'https://github.com/IJMPLM/platter-compiler-webapp',
        [
            (_PLATTER_CTRL_1, 'Line1\nLine2\t34 B\n'),
            (_PLATTER_CTRL_2, '3,4;10,20;\n'),
            (_PLATTER_CTRL_3, '38\n'),
            (_PLATTER_CTRL_4, '12 22 25 34 64 12.5\n'),
        ],
        [
            'start() {\n    bill("unterminated\n}\n',
            'piece of g = 1;\nstart() {\n    piece of g = 2;\n}\n',
            'start() {\n    check (5) {\n        bill("non-flag condition");\n    }\n}\n',
            'start() {\n    stop;\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88036a.py', k], tests, ref)
