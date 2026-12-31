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


def _escape_truk_str(s):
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


def _escape_lowc_str(s):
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
            raise ValueError(f'Unsupported control byte {o} in lowC string literal')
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


def emit_truk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'cimport <stdio.h>;\n'
        'extern fn printf(fmt: *i8, ...args): i32;\n'
        'fn main() : i32 {\n'
        '    printf("%s", "' + _escape_truk_str(left) + D + _escape_truk_str(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'truk91026')


def emit_lowc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import public/print.lowc : print;\n'
        'void entrypoint(void) {\n'
        '    print("' + _escape_lowc_str(left) + D + _escape_lowc_str(right) + '");\n'
        '    return;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lowc91026')


wrap = {
    'truk91026': emit_truk,
    'lowc91026': emit_lowc,
}


_TRUK_CTRL_1 = """\
cimport <stdio.h>;
extern fn printf(fmt: *i8, ...args): i32;

enum Status : i32 {
    SUCCESS = 0,
    NOT_FOUND = 1,
    ERROR = 2
}

struct Point {
    x: i32,
    y: i32
}

fn distance_squared(p1: Point, p2: Point) : i32 {
    var dx: i32 = p2.x - p1.x;
    var dy: i32 = p2.y - p1.y;
    return dx * dx + dy * dy;
}

fn find_point(points: []Point, target_x: i32) : (Status, Point) {
    var i: u64 = 0;
    var n: u64 = len(points);
    while i < n {
        if points[i].x == target_x {
            return Status.SUCCESS, points[i];
        }
        i = i + 1;
    }
    return Status.NOT_FOUND, Point{x: 0, y: 0};
}

fn main() : i32 {
    var count: u64 = 3;
    var points: []Point = make(@Point, count);
    defer delete(points);

    points[0] = Point{x: 0, y: 0};
    points[1] = Point{x: 3, y: 4};
    points[2] = Point{x: 6, y: 8};

    var cache: map[*u8, i32] = make(@map[*u8, i32]);
    defer delete(cache);

    cache["first"] = distance_squared(points[0], points[1]);
    cache["second"] = distance_squared(points[1], points[2]);

    let status, pt = find_point(points, 3);
    match status {
        case Status.SUCCESS => {
            var ptr: *i32 = cache["first"];
            if ptr != nil {
                printf("found=(%d,%d) d2=%d\\n", pt.x, pt.y, *ptr);
            }
        },
        case Status.NOT_FOUND => printf("not_found\\n"),
        _ => printf("err\\n"),
    }
    return 0;
}
"""

_TRUK_CTRL_2 = """\
cimport <stdio.h>;
extern fn printf(fmt: *i8, ...args): i32;

fn map_array(arr: []i32, f: fn(i32) : i32) : void {
    var i: u64 = 0;
    var n: u64 = len(arr);
    while i < n {
        arr[i] = f(arr[i]);
        i = i + 1;
    }
    return;
}

fn main() : i32 {
    var arr: []i32 = make(@i32, 3);
    defer delete(arr);
    arr[0] = 2;
    arr[1] = 5;
    arr[2] = 7;

    map_array(arr, fn(x: i32) : i32 {
        return x * 3;
    });

    var counts: map[*u8, i32] = make(@map[*u8, i32]);
    defer delete(counts);
    counts["a"] = 10;
    counts["b"] = 15;
    counts["c"] = 99;
    delete(counts["c"]);

    var total: i32 = 0;
    each(counts, &total, fn(key: *u8, val: *i32, ctx: *i32) : bool {
        *ctx = *ctx + *val;
        return true;
    });

    var box: *i32 = make(@i32);
    defer delete(box);
    *box = arr[0] + arr[1] + arr[2];

    printf("arr=%d map=%d sz=%d\\n", *box, total, sizeof(@i32));
    return 0;
}
"""

_TRUK_CTRL_3 = """\
cimport <stdio.h>;
extern fn printf(fmt: *i8, ...args): i32;

fn classify_char(c: i8) : i32 {
    match c {
        case 'a' => return 1,
        case '\\n' => return 10,
        case '\\t' => return 9,
        case '\\x48' => return 72,
        _ => return -1,
    }
}

fn main() : i32 {
    var a: i32 = classify_char('a');
    var b: i32 = classify_char('\\n');
    var c: i32 = classify_char('\\x48');
    var d: i32 = classify_char('z');

    var acc: i32 = 0;
    for var i: i32 = 0; i < 6; i = i + 1 {
        if i == 2 {
            continue;
        }
        if i == 5 {
            break;
        }
        acc = acc + i;
    }

    printf("cls=%d,%d,%d,%d acc=%d\\n", a, b, c, d, acc);
    return 0;
}
"""

_TRUK_CTRL_4 = """\
cimport <stdio.h>;
extern fn printf(fmt: *i8, ...args): i32;

fn run_defer() : void {
    defer printf("third\\n");
    defer printf("second\\n");
    printf("first\\n");
    return;
}

fn main() : i32 {
    run_defer();
    var m: map[*u8, i32] = make(@map[*u8, i32]);
    defer delete(m);
    if m["missing"] == nil {
        printf("nil_ok\\n");
    }
    return 0;
}
"""

_LOWC_CTRL_1 = """\
import public/print.lowc : print, print_s8;

s8, s8 divide(s8 numerator, s8 denominator) {
    return numerator / denominator, numerator % denominator;
}

void entrypoint(void) {
    s8 values[5] = 0;
    s8 total = 0;
    s8 index = 0;
    s8 q = 0;
    s8 r = 0;

    values[0] = 3;
    values[1] = 6;
    values[2] = 9;
    values[3] = 12;
    values[4] = 15;

    for (index = 0; index < 5; index = index + 1) {
        total = total + values[index];
    }

    (q, r) = divide(total, 7);
    print("sum=");
    print_s8(total);
    print(" q=");
    print_s8(q);
    print(" r=");
    print_s8(r);
    print("\\n");
    return;
}
"""

_LOWC_CTRL_2 = """\
import public/hashmap.lowc : HashMap, hashmap_init, hashmap_set, hashmap_get, hashmap_remove, hashmap_deinit;
import public/string.lowc : strlen, parse_u8, strcmp;
import public/print.lowc : print, print_u8, print_s4;

void entrypoint(void) {
    struct HashMap inv = 0;
    u1 found = 0;
    u8 qty = 0;
    u1 parsed = 0;
    u8 num = 0;

    hashmap_init(&inv, 8);
    hashmap_set(&inv, 1001, 42);
    hashmap_set(&inv, 1002, 99);
    hashmap_remove(&inv, 1002);

    (found, qty) = hashmap_get(&inv, 1001);
    (parsed, num) = parse_u8("0075");

    if (found && parsed && strcmp("alpha", "alpha") == 0) {
        print("qty=");
        print_u8(qty);
        print(" parsed=");
        print_u8(num);
        print(" len=");
        print_u8(strlen("lowC"));
        print("\\n");
    }

    hashmap_deinit(&inv);
    return;
}
"""

_LOWC_CTRL_3 = """\
import public/print.lowc : print, print_s8, print_u1;
foreign c s4 puts(u1 *text);

struct Point {
    s8 x;
    s8 y;
};

s8 step(s8 a, s8 b) {
    return a * 10 + b;
}

s8 emit_and_ret(s8 v) {
    print_s8(v);
    print(",");
    return v;
}

void entrypoint(void) {
    struct Point pt = 0;
    struct Point *p = 0;
    p = &pt;
    p->x = 14;
    p->y = 28;

    u1 byte_val = 260;
    s8 res = step(emit_and_ret(1), emit_and_ret(2));
    print("res=");
    print_s8(res);
    print(" u1=");
    print_u1(byte_val);
    print(" pt=");
    print_s8(pt.x + pt.y);
    print("\\n");
    puts("done_puts");
    return;
}
"""

_LOWC_CTRL_4 = """\
import public/memory.lowc : alloc, dealloc;
import public/string.lowc : strcpy, strcat, strdup;
import public/print.lowc : print;

void entrypoint(void) {
    u1 *buf = alloc(64);
    strcpy(buf, "hi\\t");
    strcat(buf, "\\"lowC\\"\\\\ok\\n");
    u1 *dup = strdup(buf);
    print(dup);
    dealloc(dup);
    dealloc(buf);
    return;
}
"""


SPECS = {
    'truk91026': (
        'truk',
        'truk statically-typed systems language (fn/var/let tuples, enum/struct/match/defer, make/delete/each, map[K,V], lambdas, cimport/printf) / CPython WASI',
        'https://github.com/bosley/truk',
        [
            (_TRUK_CTRL_1, 'found=(3,4) d2=25\n'),
            (_TRUK_CTRL_2, 'arr=42 map=25 sz=4\n'),
            (_TRUK_CTRL_3, 'cls=1,10,72,-1 acc=8\n'),
            (_TRUK_CTRL_4, 'first\nsecond\nthird\nnil_ok\n'),
        ],
        [
            'fn main() : i32 { var x: i32 = 1; match x { case 1 => return 0 } }\n',
            'fn main() : i32 { var a: []i32 = make(@i32, 2); return a[5]; }\n',
            'fn main() : i32 { return missing_ident; }\n',
        ],
    ),
    'lowc91026': (
        'lowC',
        'lowC systems language (u1..u8/s1..s8, entrypoint, mandatory initializers/returns, multi-return tuples, no array decay, public/* imports) / CPython WASI',
        'https://github.com/KrzysztofMarciniak/lowC',
        [
            (_LOWC_CTRL_1, 'sum=45 q=6 r=3\n'),
            (_LOWC_CTRL_2, 'qty=42 parsed=75 len=4\n'),
            (_LOWC_CTRL_3, '2,1,res=12 u1=4 pt=42\ndone_puts\n'),
            (_LOWC_CTRL_4, 'hi\t"lowC"\\ok\n'),
        ],
        [
            'void entrypoint(void) { s8 x; return; }\n',
            'void entrypoint(void) { s8 a[3] = 0; s8 *p = 0; p = a; return; }\n',
            'void entrypoint(void) { s8 x = 1; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91026a.py', k], tests, ref)
