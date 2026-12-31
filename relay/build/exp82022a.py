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
            out.append(f'\\x{o:02x}')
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
            out.append(f'\\x{o:02x}')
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
            out.append(f'\\x{o:02x}')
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
        + "'));\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print(('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_separan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Separan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'SEP:main\n'
        'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'END_SEP:main\n'
    )
    return _make_source(raw, prog, 'separan82022')


def emit_kyn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kyn wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'extern fn puts(s: *const u8) i32;\n\n'
        'fn main() i32 {\n'
        '    puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'kyn82022')


def emit_arkplay(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('arkplay wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'arkplay82022')


wrap = {
    'separan82022': emit_separan,
    'kyn82022': emit_kyn,
    'arkplay82022': emit_arkplay,
}

# --- Separan controls ---
_SEPARAN_CTRL_1 = """\
# Separan label-structured control & EMPTY semantics
SEP:greet(target)
@greeting
if target is not EMPTY :has_name
print "Hello, " + target
else:has_name
print "anonymous"
endif:has_name
END_SEP:greet

SEP:main
@entry
string opt = EMPTY
greet(opt)
name = "Separan"
greet(name)
END_SEP:main
"""

_SEPARAN_CTRL_2 = """\
SEP:square(x)
return x * x
END_SEP:square

SEP:add(acc, x)
return acc + x
END_SEP:add

SEP:is_even(x)
return (x % 2) == 0
END_SEP:is_even

SEP:main
const base = 10
list<number> nums = [1, 2, 3, 4]
sq = map(nums, square)
evens = filter(sq, is_even)
total = reduce(evens, base, add)
number acc = 0
for n in nums :loop_n
acc += n
endfor:loop_n
print to_string(total) + ":" + to_string(acc) + ":" + to_string(sum(nums))
END_SEP:main
"""

_SEPARAN_CTRL_3 = """\
SEP:main
string raw = "  alpha,beta,gamma  "
parts = split(trim(raw), ",")
joined = join(reverse(parts), "|")
string missing = EMPTY
fallback = missing ?? "ok"
try:risky
throw "boom"
catch err:risky
print upper(joined) + ":" + fallback + ":" + err
finally:risky
print "done"
endtry:risky
END_SEP:main
"""

# --- Kyn controls ---
_KYN_CTRL_1 = """\
extern fn puts(s: *const u8) i32;
extern fn printf(fmt: *const u8, ...) i32;

struct Point {
    x: i32,
    y: i32,
}

fn sum(p: *Point) i32 {
    return p->x + p->y;
}

fn main() i32 {
    var p: Point = Point { x: 10, y: 20 };
    let q: *Point = &p;
    q->x += 5;
    puts("explicit, checked, native");
    printf("%d\\n", sum(q));
    return 0;
}
"""

_KYN_CTRL_2 = """\
extern fn printf(fmt: *const u8, ...) i32;

fn trace_defer(n: i32) i32 {
    defer printf("D1 ");
    defer printf("D2 ");
    var acc: i32 = 0;
    for (var i: i32 = 1; i <= n; i += 1) {
        acc += i;
    }
    match acc {
        10 => { printf("TEN "); },
        _ => { printf("OTHER "); },
    }
    return acc;
}

fn main() i32 {
    let r: i32 = trace_defer(4);
    printf("R=%d\\n", r);
    return 0;
}
"""

_KYN_CTRL_3 = """\
extern fn printf(fmt: *const u8, ...) i32;

enum Mode {
    Fast = 2,
    Safe = 5,
}

fn main() i32 {
    let arr: [4]i32 = [10, 20, 30, 40];
    let s: []i32 = &arr as []i32;
    let sub: []i32 = s[1..3];
    let b: u8 = (257 as u8);
    let m: i32 = (Safe as i32) + (Fast as i32);
    printf("%d:%d:%d:%d\\n", sub.len as i32, sub[0] + sub[1], b as i32, m);
    return 0;
}
"""

# --- arkplay controls ---
_ARK_CTRL_1 = """\
name = "Ark"
list = ["Hello", 12, "World"]
dynamic x = 5
x = "switched"
for (item in list) {
    print("item: ${item}")
}
print("${name}:${x}")
"""

_ARK_CTRL_2 = """\
function sum(nums) {
    total = 0
    for (i in nums) {
        total += i
    }
    return total
}

function square(num) {
    return num * num
}

ints = [1, 2, 3, 4]
total = sum(ints)
demo = ints |> sum |> square
print("${total},${demo}")
"""

_ARK_CTRL_3 = """\
function grade_of(marks) {
    return match(marks) {
        (_ > 90) => 'A',
        (_ <= 90 && _ > 80) => 'B',
        (_ <= 80 && _ > 70) => 'C',
        default => 'F',
    }
}

function fact(n) {
    if (n <= 1) { return 1 }
    return n * fact(n - 1)
}

print("${grade_of(95)}:${grade_of(85)}:${grade_of(60)}:${fact(5)}")
"""

SPECS = {
    'separan82022': (
        'Separan',
        'Label-structured scripting language with SEP/END_SEP boundaries, checked block labels, EMPTY sentinel, and strict types / CPython WASI',
        'https://github.com/mocchii2/Separan',
        [
            (_SEPARAN_CTRL_1, 'anonymous\nHello, Separan\n'),
            (_SEPARAN_CTRL_2, '30:10:10\n'),
            (_SEPARAN_CTRL_3, 'GAMMA|BETA|ALPHA:ok:boom\ndone\n'),
            (
                emit_separan('a"b\\c\nd\t\'e\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\t\'e\nZ\n',
            ),
        ],
        [
            'SEP:main\nif true :check\nprint "ok"\nendif:wrong\nEND_SEP:main\n',
            'SEP:main\nprint 1 + "a"\nEND_SEP:main\n',
            'SEP:main\nconst c = 1\nc = 2\nEND_SEP:main\n',
            'SEP:main\nstring s = EMPTY\nprint s + "x"\nEND_SEP:main\n',
        ],
    ),
    'kyn82022': (
        'Kyn',
        'Explicit systems programming language with pointers, slices, structs, defer, match, and safety traps / CPython WASI',
        'https://github.com/Hardion-Labs/Kyn',
        [
            (_KYN_CTRL_1, 'explicit, checked, native\n35\n'),
            (_KYN_CTRL_2, 'TEN D2 D1 R=10\n'),
            (_KYN_CTRL_3, '2:50:1:7\n'),
            (
                emit_kyn('a"b\\c\nd\t\'e\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\t\'e\nZ\n',
            ),
        ],
        [
            'fn main() i32 { let x: i32 = 1; x = 2; return 0; }',
            'fn main() i32 { if (1) { return 0; } return 0; }',
            'fn main() i32 { let p: *i32 = null; return *p; }',
            'fn main() i32 { defer { return 1; } return 0; }',
        ],
    ),
    'arkplay82022': (
        'arkplay',
        'Multi-paradigm language with static/dynamic bindings, |> pipelines, predicate match, and ${...} interpolation / CPython WASI',
        'https://github.com/nabeelalihashmi/arkplay',
        [
            (_ARK_CTRL_1, 'item: Hello\nitem: 12\nitem: World\nArk:switched\n'),
            (_ARK_CTRL_2, '10,100\n'),
            (_ARK_CTRL_3, 'A:B:F:120\n'),
            (
                emit_arkplay('a"b\\c\n$x ${y} \t\'e\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n$x ${y} \t\'e\nZ\n',
            ),
        ],
        [
            'x = 5\nx = "nope"\nprint(x)\n',
            'print(10 / 0)\n',
            'print(undefined_name)\n',
            'if (1) { print("bad") }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82022a.py', k], tests, ref)
