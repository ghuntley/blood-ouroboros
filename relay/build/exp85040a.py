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


def emit_copper(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'write(1, "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'copper85040')


def emit_nov(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nov wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'log("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'nov85040')


def emit_tane(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import io;\n'
        'fn main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'tane85040')


wrap = {
    'copper85040': emit_copper,
    'nov85040': emit_nov,
    'tane85040': emit_tane,
}


# --- Positive controls ---

_COPPER_CTRL_1 = """\
# Functions, implicit/explicit lambdas, braced block return, if-expressions
fn do_action_if(val, cond, action) if cond(val) action(val)
fn do_a_thing() {
    write(1, "hi:")
    1
}
fn if_false() if false 5 else 8

do_action_if(10, \\0 % 2 == 0, \\print(\\0))
do_action_if(7, \\0 % 2 == 0, \\print(\\0))
print(do_a_thing())
print(if_false())
print(if true 1 else 2)
"""

_COPPER_CTRL_2 = """\
# Loops (while/break/continue, for-in), lists (+=, indexing), string indexing
i = 0
sum = 0
while true {
    i += 1
    if i == 3 { continue }
    if i > 6 { break }
    sum += i
}
a = [1, 2, 3]
a += [4]
s = "copper"
print(sum, ",", a[1], ",", a[3], ",", len(a), ",", s[0], s[5])
total = 0
for x in a {
    total += x
}
print(total)
"""

_COPPER_CTRL_3 = """\
# Optionals (T?, null, unary *, nested optionals)
a = if true 42 else null
if a == null print("bad") else print(*a)

i = if true null else 1
j = if false null else i
k = if true null else i
print(j == null, ",", *j == null, ",", k == null)

v = null
v = 99
print(v == 99, ",", *v)
"""

_COPPER_CTRL_4 = """\
# Classes, methods, and custom __iter__ / __next__ protocol
class CounterIter {
    field cur, limit
    fn __init__(self, cur, limit) {
        self.cur = cur
        self.limit = limit
    }
    fn __next__(self) {
        if self.cur >= self.limit {
            return null
        }
        v = self.cur
        self.cur++
        return v
    }
}

class Range {
    field start, stop
    fn __init__(self, start, stop) {
        self.start = start
        self.stop = stop
    }
    fn __iter__(self) {
        return CounterIter(self.start, self.stop)
    }
}

acc = 0
for n in Range(2, 6) {
    acc += n * n
}
print("acc=", acc)
"""

_NOV_CTRL_1 = """\
// Variables (<-, <! ), is/isNot, forever/break/continue
age <- 20;
funny <- 69;
log(age + funny);

name <- "Avery";
name <! "Maciej";
log(name);

i <- 0;
if (i is 0) {
    log("eq0");
}
if (i isNot 1) {
    log("ne1");
}

sum <- 0;
forever {
    i <! i + 1;
    if (i == 3) {
        continue;
    }
    if (i > 5) {
        break;
    }
    sum <! sum + i;
}
log(sum);
"""

_NOV_CTRL_2 = """\
// Functions, recursion, type conversions, and string concatenation
func fib(n) {
    if (n <= 1) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

x <- to_int("12") + 3;
f <- to_float("2.5") * 2;
log("fib=" + to_string(fib(7)) + ",x=" + x + ",f=" + f);
"""

_NOV_CTRL_3 = """\
// Linked list with object literals and first-class function passing
func new_linked_list() {
    return { head: null };
}

func push(ref, val) {
    if (ref.head is null) {
        ref.head <! { value: val, next: null };
        return;
    }
    second_reference <- ref.head;
    forever {
        if (second_reference.next is null) {
            second_reference.next <! { next: null, value: val };
            break;
        }
        second_reference <! second_reference.next;
    }
}

func iterate(ref, f) {
    node <- ref.head;
    forever {
        if (node isNot null) {
            f(node.value);
            node <! node.next;
        } else {
            break;
        }
    }
}

l <- new_linked_list();
push(l, 6);
push(l, 9);
push(l, 420);
iterate(l, log);
"""

_NOV_CTRL_4 = """\
// Arrays, foreach, and anonymous function closures
acc <- 0;
nums <- [10, 20, 30, 40];
foreach(nums, func(v, idx) {
    acc <! acc + v * (idx + 1);
});
log("weighted=" + acc);
"""

_TANE_CTRL_1 = """\
import io;

fn main() {
    print("Hello, World!\\n");
    exit(0);
}
"""

_TANE_CTRL_2 = """\
import io;

fn factorial(n) {
    let mut result;
    result = 1;
    let mut i;
    i = 1;
    while i <= n {
        result = result * i;
        i = i + 1;
    }
    return result;
}

fn main() {
    print(factorial(5));
    print("\\n");
    return 0;
}
"""

_TANE_CTRL_3 = """\
import io;

fn add(a, b) {
    return a + b;
}

fn main() {
    let x;
    x = 2;
    let mut result;
    result = switch x {
        1 => 10,
        2 => 20,
        3 => 30,
    };
    print(add(result, 7));
    print("\\n");
    return 0;
}
"""

_TANE_CTRL_4 = """\
import io;

fn main() {
    let mut a;
    a = 1_000;
    let mut b;
    b = ((3 << 4) | 5) ^ 9;
    let mut c;
    c = (a % 97) + (b >> 1);
    if (c < 100) && (b != 0) {
        print(-c);
    } else {
        print(c);
    }
    print("\\n");
    return 0;
}
"""


SPECS = {
    'copper85040': (
        'copper',
        'Copper toy language (fn/varargs, \\0/\\expr lambdas, optional T?/*, lists, classes/__iter__/__next__, write/print) / CPython WASI',
        'https://github.com/chrisdean258/copper',
        [
            (_COPPER_CTRL_1, '10\nhi:1\n8\n1\n'),
            (_COPPER_CTRL_2, '18,2,4,4,cr\n10\n'),
            (_COPPER_CTRL_3, '42\nfalse,true,true\ntrue,99\n'),
            (_COPPER_CTRL_4, 'acc=54\n'),
        ],
        [
            'print(missing_var)\n',
            'x = null\nprint(*x)\n',
            'fn broken(a, { return a }\n',
        ],
    ),
    'nov85040': (
        'nov',
        'Nov JS-transpiled language (<- decls, <! assign, func/closures, if/else, forever/break, is/isNot, objects, foreach/log) / CPython WASI',
        'https://github.com/maciejoliwa/nov',
        [
            (_NOV_CTRL_1, '89\nMaciej\neq0\nne1\n12\n'),
            (_NOV_CTRL_2, 'fib=13,x=15,f=5\n'),
            (_NOV_CTRL_3, '6\n9\n420\n'),
            (_NOV_CTRL_4, 'weighted=300\n'),
        ],
        [
            'undeclared <! 5;\n',
            'missing_fn(1, 2);\n',
            'log("unterminated);\n',
        ],
    ),
    'tane85040': (
        'tane',
        'Tane self-hosting-oriented language (import io, fn<=6 params, let/mut, if/else, while, switch=>, bitwise/shift/cmp, print/exit) / CPython WASI',
        'https://github.com/r-mutax/tane',
        [
            (_TANE_CTRL_1, 'Hello, World!\n'),
            (_TANE_CTRL_2, '120\n'),
            (_TANE_CTRL_3, '27\n'),
            (_TANE_CTRL_4, '-60\n'),
        ],
        [
            'import io;\nfn main() { let x; x = 1; x = 2; return 0; }\n',
            'fn main() { print("no_io"); return 0; }\n',
            'fn main() { return 42; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85040a.py', k], tests, ref)
