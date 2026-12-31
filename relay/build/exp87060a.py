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


def _escape_c_str(s):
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


def emit_fumo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn printf(format: char*, ...) -> i32;\n'
        'fn main() -> i32 {\n'
        '    printf("%s", "' + _escape_c_str(left) + D + _escape_c_str(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'fumo87060')


def emit_pgcd(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_str(left) + D + _escape_c_str(right) + '");\n'
    return _make_source(raw, prog, 'pgcd87060')


wrap = {
    'fumo87060': emit_fumo,
    'pgcd87060': emit_pgcd,
}


# --- Positive controls & negative checks ---

_FUMO_CTRL_1 = """\
fn printf(format: char*, ...) -> i32;

namespace math {
    struct Point {
        let x: f64;
        let y: f64;

        fn distance_from_origin() -> f64 {
            return x * x + y * y;
        }

        fn static new(x: f64, y: f64) -> Point {
            return Point {x, y};
        }

        fn static origin() -> Point {
            return Point {0.0, 0.0};
        }
    }

    namespace utils {
        struct Stats {
            let count: i32;
            let sum: f64;

            fn add_value(val: f64) -> void {
                count = count + 1;
                sum = sum + val;
            }

            fn average() -> f64 {
                if count > 0 {
                    return sum / count;
                }
                return 0.0;
            }

            fn static new() -> Stats {
                return Stats {0, 0.0};
            }
        }
    }
}

let global_counter: i32 = 100;

fn process_point(pt: math::Point*) -> void {
    printf("Point: (%.2f, %.2f)\\n", pt->x, pt->y);

    if (let dist: f64 = pt->distance_from_origin()) {
        if dist > 25.0 {
            printf("Point is far from origin: %.2f\\n", dist);
        } else {
            printf("Point is close to origin: %.2f\\n", dist);
        }
    }
}

fn main() -> i32 {
    printf("Fumo language demonstration\\n");

    let point1 = math::Point::new(3.0, 4.0);
    let point2 = math::Point {1.5, 2.5};
    let origin = math::Point::origin();

    let stats = math::utils::Stats::new();

    let i: i32 = 0;
    while i < 3 {
        if i == 0 {
            stats.add_value(point1.x);
        } else if i == 1 {
            stats.add_value(point1.y);
        } else {
            stats.add_value(point2.y);
        }
        i = i + 1;
    }

    process_point(&point1);
    process_point(&origin);

    printf("Stats average: %.2f\\n", stats.average());
    printf("Global counter: %d\\n", global_counter);

    return 0;
}
"""

_FUMO_CTRL_2 = """\
fn printf(format: char*, ...) -> i32;

struct Container[T] {
    let value: T;
    fn get() -> T { return value; }
    fn static make(v: T) -> Container[T];
}

fn static Container[T]::make(v: T) -> Container[T] {
    return Container[T]{v};
}

fn fib(n: i32) -> i32 {
    if n <= 1 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

fn main() -> i32 {
    let int_container = Container[i32]::make(42);
    let float_container = Container[f64]{3.5};
    let nested = Container[Container[i32]]::make(int_container);
    printf("c=%d f=%.1f n=%d fib=%d\\n",
        int_container.get(), float_container.get(), nested.get().get(), fib(7));
    return 0;
}
"""

_FUMO_CTRL_3 = """\
// Pointer mutation, char literals, and boolean logic
fn printf(format: char*, ...) -> i32;

fn bump(p: i32*, delta: i32) -> void {
    *p = *p + delta;
}

fn main() -> i32 {
    /* initialize values */
    let x: i32 = 17;
    bump(&x, 25);
    let ch: char = 'Z';
    let ok: bool = (x == 42) && !(x % 2 != 0);
    if ok || false {
        printf("x=%d ch=%c ok=1\\n", x, ch);
    } else {
        printf("fail\\n");
    }
    return 0;
}
"""

_PGCD_CTRL_1 = """\
# Arithmetic, global variables, and print statements
a = 7;
b = 5;
c = (a + b) * 3 - (a % b);
d = 2 ** 4;
print("c=");
print(c);
print(" d=");
print(d);
print("\\n");
"""

_PGCD_CTRL_2 = """\
// While loop and mandatory else with skip;
n = 6;
fact = 1;
i = 1;
while (i <= n) {
    fact = fact * i;
    if (i == 3) {
        print("mid=");
        print(fact);
        print(" ");
    } else skip;
    i = i + 1;
}
print("fact=");
print(fact);
print("\\n");
"""

_PGCD_CTRL_3 = """\
# Nested conditionals, logic operators, math builtins, and exit(0)
x = -12;
y = 9;
if (abs(x) > y && !(y == 0)) {
    if (min(x, y) < 0 || max(x, y) == 100) {
        print("branch=");
        print(max(abs(x), y));
        print("\\n");
        exit(0);
    } else {
        print("inner_else\\n");
    }
} else {
    print("outer_else\\n");
}
print("unreachable\\n");
"""


SPECS = {
    'fumo87060': (
        'fumo-compiler',
        'Fumo statically-typed C++23/LLVM systems language (fn/namespace/struct/static & instance methods/let/if-else/if-let/while/return/pointers/generics/printf) / CPython WASI',
        'https://github.com/riogu/fumo-compiler',
        [
            (
                _FUMO_CTRL_1,
                'Fumo language demonstration\n'
                'Point: (3.00, 4.00)\n'
                'Point is close to origin: 25.00\n'
                'Point: (0.00, 0.00)\n'
                'Stats average: 3.17\n'
                'Global counter: 100\n',
            ),
            (_FUMO_CTRL_2, 'c=42 f=3.5 n=42 fib=13\n'),
            (_FUMO_CTRL_3, 'x=42 ch=Z ok=1\n'),
        ],
        [
            'fn helper() -> i32 { return 1; }\n',
            'fn main() -> i32 { printf("undeclared\\n"); return 0; }\n',
            'fn printf(format: char*, ...) -> i32;\nfn main() -> i32 { printf("%d", nope); return 0; }\n',
            'fn main() -> i32 { let x: i32 = 1 return 0; }\n',
            'fn printf(format: char*, ...) -> i32;\nfn main() -> i32 { printf("unterminated); return 0; }\n',
        ],
    ),
    'pgcd87060': (
        'pgcd',
        'PGCD imperative robotic choreography language (global vars/if-else with mandatory else/skip;/while/blocks/exit/print) / CPython WASI',
        'https://github.com/MPI-SWS/pgcd',
        [
            (_PGCD_CTRL_1, 'c=34 d=16\n'),
            (_PGCD_CTRL_2, 'mid=6 fact=720\n'),
            (_PGCD_CTRL_3, 'branch=12\n'),
        ],
        [
            'if (1 == 1) print("missing else");\n',
            'print(undefined_var);\n',
            'x = 1\n',
            'while (1) { print("unclosed");\n',
            'print("unterminated);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87060a.py', k], tests, ref)
