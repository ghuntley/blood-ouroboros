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


def emit_entropia(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'use bof;\n\n'
        'fn go(args: char*, len: int) -> void {\n'
        '    BeaconPrintf(CALLBACK_OUTPUT, str.format("{s}", "'
        + _escape_c_double(left) + D + _escape_c_double(right)
        + '"));\n'
        '    ret;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'entropia84012')


def emit_packl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'proc main() {\n'
        '    write(0, "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    exit(0);\n'
        '}\n'
    )
    return _make_source(raw, prog, 'packl84012')


def emit_banter(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Banter wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'banter84012')


def emit_less(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func main() {\n'
        '    let s = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '    syscall(1, 1, s.chars[0], s.len);\n'
        '}\n'
    )
    return _make_source(raw, prog, 'less84012')


wrap = {
    'entropia84012': emit_entropia,
    'packl84012': emit_packl,
    'banter84012': emit_banter,
    'less84012': emit_less,
}


# --- Positive controls & negative checks ---

_ENTROPIA_CTRL_1 = """\
use bof;

struct Item {
    pid: u32;
    name: char*;
}

fn go(args: char*, len: int) -> void {
    var it: Item;
    it.pid = (u32)40;
    it.name = "alpha";
    var i: int = 0;
    while i < 3 {
        BeaconPrintf(CALLBACK_OUTPUT, str.format("[+] {d}:{s}\\n", (int)it.pid + i, it.name));
        i = i + 1;
    }
    ret;
}
"""

_ENTROPIA_CTRL_2 = """\
use bof;

[Stage(Init)]
fn preflight() -> void {
    BeaconPrintf(CALLBACK_OUTPUT, "init:");
    ret;
}

fn fib(n: int) -> int {
    if n <= 1 {
        ret n;
    }
    ret fib(n - 1) + fib(n - 2);
}

fn main() -> int {
    var x: u32 = (u32)0x07;
    BeaconPrintf(CALLBACK_OUTPUT, str.format("{d}\\n", fib((int)x)));
    ret 0;
}
"""

_ENTROPIA_CTRL_3 = """\
use bof;

struct Pair {
    a: u32;
    b: u64;
}

fn bump(p: int*, delta: int) -> void {
    *p = *p + delta;
    ret;
}

fn go(args: char*, len: int) -> void {
    var v: int = 10;
    bump(&v, 5);
    var mask: int = (v << 2) | 3;
    BeaconPrintf(CALLBACK_OUTPUT, str.format("{d}:{x}:{d}\\n", v, mask, sizeof(Pair)));
    ret;
}
"""

_ENTROPIA_CTRL_4 = """\
use bof;

fn go(args: char*, len: int) -> void {
    var parser: datap;
    BeaconDataParse(&parser, args, len);
    var target: char* = BeaconDataExtract(&parser, 0);
    var code: int = 0x2A;
    BeaconPrintf(CALLBACK_OUTPUT, str.format("ok:{s}:{X}\\n", target, code));
    ret;
}
"""

_PACKL_CTRL_1 = """\
func sub(a: int, b: int): int {
    sub = a - b;
}

func add(a: int, b: int): int {
    add = a + b;
}

proc main() {
    var i: int = add(10, 5) - sub(8, 5);
    write(0, "sum=", i, "\\n");
    exit(0);
}
"""

_PACKL_CTRL_2 = """\
use "std/io.packl" as io
use "std/string.packl" as string

proc main() {
    var nums: array(int, 3) = {4, 9, 15};
    nums[1] = 12;
    var s: str = "packl";
    if (nums[1] < 10) {
        io:println("low");
    } else if (nums[1] == 12) {
        io:println(string:toupper(s), ":", nums[1]);
    } else {
        io:println("high");
    }
    exit(0);
}
"""

_PACKL_CTRL_3 = """\
class Point {
    x: int;
    y: int;
};

proc main() {
    var p: Point = new Point;
    p.x = 3;
    p.y = 7;
    var acc: int = 0;
    var k: int = 0;
    while (k < 4) {
        acc = acc + p.x;
        k++;
    }
    write(0, acc, ",", p.y, "\\n");
    exit(0);
}
"""

_PACKL_CTRL_4 = """\
proc main() {
    var total: int = 0;
    for i: int in (1, 6) {
        if ((i <= 4) and (i != 2)) {
            total = total + i;
        }
    }
    var bits: int = total xor 3;
    write(0, total, ":", bits, "\\n");
    exit(0);
}
"""

_BANTER_CTRL_1 = """\
# Fibonacci loop via @ marker and goto instruction
let x be 0
let n be 6
let a be 0
let b be 1

@1
if x < n, then
    print a
    let temp be a + b
    let a be b
    let b be temp
    let x be x + 1
    goto instruction 1
"""

_BANTER_CTRL_2 = """\
# Even numbers with nested marker @ 1.1
let x be 1

@1
if x < 9, then
    let even be False
    goto instruction 2

    @ 1.1
    if even == True, then
        print x

    let x be x + 1
    goto instruction 1
else return "END"

@2
let y be x

@2.1
if y > 0, then
    let y be y - 2
    goto instruction 2.1

if y == 0, then
    let even be True

goto instruction 1.1
"""

_BANTER_CTRL_3 = """\
let tag be "banter" + "-ok"
let score be 73
If tag != "bad", then
    if score >= 70, then
        let score be 100
else
    let score be 0

print tag
print
print score
return score
print "never"
"""

_BANTER_CTRL_4 = """\
let base be 12
let rate be 0.5
let total be (base + 8) * rate
print total
return total
"""

_LESS_CTRL_1 = """\
const stdout = 1;

func print_str(str: string) {
    syscall(stdout, 1, str.chars[0], str.len);
}

func main() {
    let msg = "less-ok\\n";
    let mut n = 42;
    n = n + 8;
    print_str(msg);
    dump n;
}
"""

_LESS_CTRL_2 = """\
struct Foo {
    bar: i32;
    baz: i16;
}

func fooFunc(foo: Foo) {
    let sum = foo.bar + foo.baz;
    dump sum;
}

func main() {
    let foo = Foo { bar: 42, baz: 69 };
    fooFunc(foo);
}
"""

_LESS_CTRL_3 = """\
// Byte array and string escape test
func main() {
    let bytes = i8[4];
    bytes[0] = 65;
    bytes[1] = 66;
    bytes[2] = 67;
    bytes[3] = 10;
    syscall(1, 1, bytes, bytes.len);
    let q = "\\t\\"hi\\"\\n";
    syscall(1, 1, q.chars[0], q.len);
}
"""

_LESS_CTRL_4 = """\
/* Right-to-left flat arithmetic precedence */
func main() {
    let wrong = 2 * 10 + 22;
    let grouped = (2 * 10) + 22;
    dump wrong;
    dump grouped;
}
"""


SPECS = {
    'entropia84012': (
        'entropia',
        'Entropia BOF/shellcode systems language (use/fn/var/if/while/ret/structs/casts/str.format/BeaconPrintf) / CPython WASI',
        'https://github.com/entropykit/entropia',
        [
            (_ENTROPIA_CTRL_1, '[+] 40:alpha\n[+] 41:alpha\n[+] 42:alpha\n'),
            (_ENTROPIA_CTRL_2, 'init:13\n'),
            (_ENTROPIA_CTRL_3, '15:3f:12\n'),
            (_ENTROPIA_CTRL_4, 'ok::2A\n'),
        ],
        [
            'fn main() -> int { BeaconPrintf(0, "no bof"); ret 0; }\n',
            'use bof;\nfn go(args: char*, len: int) -> void { ret 5; }\n',
            'use bof;\nfn go(args: char*, len: int) -> void { var x: int = 1; var x: int = 2; ret; }\n',
        ],
    ),
    'packl84012': (
        'packl',
        'PACKL VM language (proc/func/var/class/array/if-else/while/for-in/write/exit/use) / CPython WASI',
        'https://github.com/DjoCoding/packl',
        [
            (_PACKL_CTRL_1, 'sum=12\n'),
            (_PACKL_CTRL_2, 'PACKL:12\n'),
            (_PACKL_CTRL_3, '12,7\n'),
            (_PACKL_CTRL_4, '8:11\n'),
        ],
        [
            'proc main() { write(0, missing); exit(0); }\n',
            'proc main() { exit(2); }\n',
            'proc main() { io:println("unimported"); exit(0); }\n',
        ],
    ),
    'banter84012': (
        'banter-lang',
        'Banter-Lang pseudocode language (let..be/if..then..else/return/@marker/goto instruction/print/typed ops) / CPython WASI',
        'https://github.com/CBaier33/banter-lang',
        [
            (_BANTER_CTRL_1, '0\n1\n1\n2\n3\n5\n'),
            (_BANTER_CTRL_2, '2\n4\n6\n8\n'),
            (_BANTER_CTRL_3, 'banter-ok\n\n100\n'),
            (_BANTER_CTRL_4, '10.0\n'),
        ],
        [
            'let x be "Hello" * 100\nprint x\n',
            'return\n',
            'goto instruction 99\n',
        ],
    ),
    'less84012': (
        'less-lang',
        'less-lang toy systems language (let/let mut/const/struct/func/arrays/string .len/.chars/syscall/dump) / CPython WASI',
        'https://github.com/TobiasTheDanish/less-lang',
        [
            (_LESS_CTRL_1, 'less-ok\n50\n'),
            (_LESS_CTRL_2, '111\n'),
            (_LESS_CTRL_3, 'ABC\n\t"hi"\n'),
            (_LESS_CTRL_4, '64\n42\n'),
        ],
        [
            'func main() { let num = 42; num = 43; }\n',
            'func main() { let x = 5; const bad = x; dump bad; }\n',
            'func main() { helper(); }\nfunc helper() { dump 1; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84012a.py', k], tests, ref)
