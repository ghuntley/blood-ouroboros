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


def _escape_c_like(s):
    out = []
    for c in s:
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
        elif c == '\0':
            out.append('\\0')
        else:
            out.append(c)
    return ''.join(out)


def _has_other_ctrl(s):
    return any((ord(c) < 32 and c not in '\n\r\t\0') or ord(c) == 127 for c in s)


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


def _fling_parts(s):
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if (o < 32 and c not in '\n\r\t') or o == 127:
            if buf:
                parts.append('"' + _escape_c_like(''.join(buf)) + '"')
                buf.clear()
            parts.append(f'chr({o})')
        else:
            buf.append(c)
    if buf:
        parts.append('"' + _escape_c_like(''.join(buf)) + '"')
    return parts


def emit_flinglang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Flinglang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    if not _has_other_ctrl(left) and not _has_other_ctrl(right) and '\0' not in left and '\0' not in right:
        prog = 'hurle("' + _escape_c_like(left) + D + _escape_c_like(right) + '");\n'
    else:
        expr_parts = _fling_parts(left) + ['"' + D + '"'] + _fling_parts(right)
        prog = 'hurle(' + ' + '.join(expr_parts) + ');\n'
    return _make_source(raw, prog, 'flinglang87012')


def _bz_print_stmts(s):
    stmts = []
    buf = []
    for c in s:
        o = ord(c)
        if (o < 32 and c not in '\n\r\t\0') or o == 127:
            if buf:
                stmts.append('    print("' + _escape_c_like(''.join(buf)) + '");')
                buf.clear()
            stmts.append(f'    print({o});')
        else:
            buf.append(c)
    if buf:
        stmts.append('    print("' + _escape_c_like(''.join(buf)) + '");')
    return stmts


def emit_brainzen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if not _has_other_ctrl(left) and not _has_other_ctrl(right):
        prog = 'func main() {\n    print("' + _escape_c_like(left) + D + _escape_c_like(right) + '");\n}\n'
    else:
        stmts = _bz_print_stmts(left) + ['    print("' + D + '");'] + _bz_print_stmts(right)
        prog = 'func main() {\n' + '\n'.join(stmts) + '\n}\n'
    return _make_source(raw, prog, 'brainzen87012')


wrap = {
    'flinglang87012': emit_flinglang,
    'brainzen87012': emit_brainzen,
}


# --- Positive controls & negative checks ---

_FLING_CTRL_1 = """\
// Variables, shadowing, loops with andana/miala, and recursion
function fib(n) {
    if (n <= 1) {
        omeo n;
    }
    omeo fib(n - 1) + fib(n - 2);
}

ty sum = 0;
for (ty i = 1; i <= 10; i++;) {
    if (i % 2 == 0) {
        andana;
    }
    sum += i;
}
ty x = 1;
if (true) {
    ty x = 2;
    hurle("inner=" + x, "outer_fib=" + fib(7), "odd_sum=" + sum);
}
hurle("outer=" + x);
"""

_FLING_CTRL_2 = """\
/* Structs, enums, and dynamic arrays */
struct Rect {
    width,
    height
}

enum Status {
    Ok = 0,
    Warning = 1,
    Error
}

function area(r) {
    omeo r.width * r.height;
}

ty r = new Rect { width: 5, height: 3 };
r.width += 2;
ty arr = [1, 2, 3];
push(arr, 4);
ty popped = pop(arr);
ty st = Status::Error;
if (st != Status::Ok) {
    hurle("area=" + area(r), "pop=" + popped, "has2=" + contains(arr, 2), "arr=" + arr);
}
"""

_FLING_CTRL_3 = """\
// Bitwise, casting, chars, strings, and IEEE754 hex
const FLAG_A = 0b1010;
const FLAG_B = 0x0C;
ty mask = FLAG_A & FLAG_B;
ty msg = "Hello, Flinglang!";
ty ch = chr(ord('A') + 2);
hurle(substring(msg, 0, 5), to_i8(300), to_hex(255), to_hex(3.14), ch, mask | 1);
"""

_FLING_CTRL_4 = """\
// While loop, prefix/postfix increment, and modulo
ty n = 5;
ty acc = 1;
while (n > 0) {
    if (n == 2) {
        n--;
        miala;
    }
    acc *= n--;
}
hurle("acc=" + acc, "n=" + n, to_int("42") + 8);
"""

_BZ_CTRL_1 = """\
// print10, log, and 8-bit char wrapping arithmetic
func print10(n: char) {
    let d2 = n / 100;
    let d1 = (n / 10) % 10;
    let d0 = n % 10;
    if (d2) {
        print('0' + d2);
    }
    if (d1 || d2) {
        print('0' + d1);
    }
    print('0' + d0);
}

func main() {
    let wrapped = 200 + 100;
    print("wrap=");
    print10(wrapped);
    print(" log=");
    log(wrapped);
    println("");
}
"""

_BZ_CTRL_2 = """\
/* Iterative Fibonacci using loop(n) */
func fibonacci(n: char) -> char {
    let a = 0;
    let b = 1;
    loop (n) {
        let c = a + b;
        a = b;
        b = c;
    }
    return b;
}

func main() {
    print("fib7=");
    log(fibonacci(7));
    println("");
}
"""

_BZ_CTRL_3 = """\
// FizzBuzz with loop, else-if, modulo, logical AND, and i++
func fizzbuzz(n: char) {
    let i = 1;
    loop (n) {
        if (i % 3 == 0 && i % 5 == 0) {
            println("FizzBuzz");
        } else if (i % 3 == 0) {
            println("Fizz");
        } else if (i % 5 == 0) {
            println("Buzz");
        } else {
            log(i);
            println("");
        }
        i++;
    }
}

func main() {
    fizzbuzz(6);
}
"""

_BZ_CTRL_4 = """\
// While loop, compound assignments, and char output
func main() {
    let i = 0;
    let sum = 0;
    while (i < 5) {
        i += 1;
        sum += i;
    }
    print("sum=");
    log(sum);
    print(" ch=");
    print('A' + 3);
    println("");
}
"""


SPECS = {
    'flinglang87012': (
        'Flinglang-release',
        'Flinglang dynamically-typed C/Rust/Python-inspired imperative language (ty/const/function/omeo/struct/new/enum/if-else/while/for/miala/andana/hurle/arrays/bitwise/casts) / CPython WASI',
        'https://github.com/Antoniaina/Flinglang-release',
        [
            (_FLING_CTRL_1, 'inner=2 outer_fib=13 odd_sum=25\nouter=1\n'),
            (_FLING_CTRL_2, 'area=21 pop=4 has2=1 arr=[1, 2, 3]\n'),
            (_FLING_CTRL_3, 'Hello 44 0xff 0x40091eb851eb851f C 9\n'),
            (_FLING_CTRL_4, 'acc=60 n=1 50\n'),
        ],
        [
            'const PI = 3;\nPI = 4;\n',
            'hurle(unknown_var);\n',
            'miala;\n',
        ],
    ),
    'brainzen87012': (
        'brainzen',
        'Brainzen C-like structured 8-bit char language compiling to Brainfuck (func/let/if-else/while/loop/return/print/println/log/8-bit wrapping arithmetic) / CPython WASI',
        'https://github.com/MDLC01/brainzen',
        [
            (_BZ_CTRL_1, 'wrap=44 log=44\n'),
            (_BZ_CTRL_2, 'fib7=21\n'),
            (_BZ_CTRL_3, '1\n2\nFizz\n4\nBuzz\nFizz\n'),
            (_BZ_CTRL_4, 'sum=15 ch=D\n'),
        ],
        [
            'func helper() { println("no main"); }\n',
            'func rec(n: char) -> char { return rec(n - 1); }\nfunc main() { log(rec(3)); }\n',
            'func main() { let x = 1 / 0; log(x); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87012a.py', k], tests, ref)
