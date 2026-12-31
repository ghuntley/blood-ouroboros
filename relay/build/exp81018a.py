D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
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


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


def emit_juxlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('juxlang wrapper requires trailing LF')
    parts = ['public void main() {\n']
    for ln in raw[:-1].split('\n'):
        if D in ln:
            a, b = ln.split(D)
            parts.append(f'    print("{_escape_c_double(a)}{D}{_escape_c_double(b)}");\n')
        else:
            parts.append(f'    print("{_escape_c_double(ln)}");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'juxlang81018')


_FASML_SPECIAL = {
    '\n': '$ENDL',
    '\t': '$TAB',
    ' ': '$SPC',
    '!': '$EXL',
    '$': '$DOL',
    '&': '$AMP',
    '[': '$LBR',
    ']': '$RBR',
}


def _fasml_emit_chunk(s, out_lines):
    buf = []
    for ch in s:
        o = ord(ch)
        if ch in _FASML_SPECIAL:
            if buf:
                out_lines.append('PRT ' + ''.join(buf) + '\n')
                buf.clear()
            out_lines.append('PRT ' + _FASML_SPECIAL[ch] + '\n')
        elif o < 32 or o == 127:
            if buf:
                out_lines.append('PRT ' + ''.join(buf) + '\n')
                buf.clear()
            out_lines.append(f'MOV $_c {o}\nCHAR $_c $_c\nPRT $_c\n')
        else:
            buf.append(ch)
    if buf:
        out_lines.append('PRT ' + ''.join(buf) + '\n')


def emit_fasml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    _fasml_emit_chunk(left, lines)
    lines.append('PRT ' + D + '\n')
    _fasml_emit_chunk(right, lines)
    lines.append('BYE 0\n')
    return _make_source(raw, ''.join(lines), 'fasml81018')


def emit_izel(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('izel wrapper requires trailing LF')
    parts = ['draw std/io\n\nforge main() -> int {\n']
    for ln in raw[:-1].split('\n'):
        if D in ln:
            a, b = ln.split(D)
            parts.append(f'    println("{_escape_c_double(a)}{D}{_escape_c_double(b)}")\n')
        else:
            parts.append(f'    println("{_escape_c_double(ln)}")\n')
    parts.append('    give 0\n}\n')
    return _make_source(raw, ''.join(parts), 'izel81018')


def emit_easypt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    text = f'console.write("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
    return _make_source(raw, text, 'easypt81018')


wrap = {
    'juxlang81018': emit_juxlang,
    'fasml81018': emit_fasml,
    'izel81018': emit_izel,
    'easypt81018': emit_easypt,
}


# ----------------------------------------------------------------------------
# Positive & negative tests per language
# ----------------------------------------------------------------------------

_JUX_CTRL1 = """\
public enum Expr {
    Num(int),
    Add(Expr, Expr),
    Mul(Expr, Expr)
}

public int eval(Expr e) {
    switch (e) {
        case Expr.Num(var n) -> { return n; }
        case Expr.Add(var a, var b) -> { return eval(a) + eval(b); }
        case Expr.Mul(var a, var b) -> { return eval(a) * eval(b); }
    }
}

public void main() {
    var tree = Expr.Mul(Expr.Add(Expr.Num(2), Expr.Num(3)), Expr.Num(4));
    print(eval(tree));
}
"""

_JUX_CTRL2 = """\
record Range(int lo, int hi) {
    Range {
        if (lo > hi) { int t = lo; lo = hi; hi = t; }
    }
    public int length() { return hi - lo; }
}

String describe(int v, int? bonus) {
    var b = bonus ?? 5;
    return switch (v) {
        case 0 -> "zero";
        case var n when n > 5 -> $"len=${n}|${b}";
        default -> "small";
    };
}

public void main() {
    var r = new Range(9, 2);
    print(describe(r.length(), null));
}
"""

_JUX_CTRL3 = """\
public abstract class Animal {
    public String name;
    public Animal(String name) { this.name = name; }
    public abstract String sound();
}

public class Dog extends Animal {
    public Dog(String name) { super(name); }
    public String sound() { return "Woof"; }
}

public void main() {
    Animal a = new Dog("Rex");
    var tag = (a => Dog) ? a.sound() : "Other";
    var total = 0;
    for (var i : 1..=5) { total += i; }
    print($"${tag}|${total}");
}
"""

_FASML_CTRL1 = """\
! Factorial via FCALL / FRET
MOV $n 5
FCALL $fact
PRT $f
PRT $ENDL
BYE 0

> $fact
MOV $f 1
MOV $i 1
> $loop1
IF LEQ $i $n
[
    MUL $f $f $i
    ADD $i $i 1
    JMP $loop1
]
FRET
"""

_FASML_CTRL2 = """\
MOV $a 2
MOV $b 2
EXPR $out ( $a + 5 ) * -10 / $b
ARRI $arr 10 20 30
ARRV $v $arr 1
PRT $out $v $arr(2)
PRT $ENDL
BYE 0
"""

_FASML_CTRL3 = """\
MOV $s Hi
STR $s
MOV $i 0
> $loop
ARRV $c $s $i
IF SNEQ $c NULL
[
    PRT $c
    ADD $i $i 1
    JMP $loop
]
MOV $ptr n
MOV $n 3
PRT :
PRT &ptr
PRT $EXL
PRT $ENDL
BYE 0
"""

_IZEL_CTRL1 = """\
draw std/io

shape DemoWitness {}

@proof forge prove_shape() -> Witness<DemoWitness> {
    Witness::<DemoWitness>::new()
}

forge verified_metric(n: i32, _w: Witness<DemoWitness>) -> i32 {
    give n - 3
}

forge main() -> int {
    let w = prove_shape()
    println_int(verified_metric(103, w))
    give 0
}
"""

_IZEL_CTRL2 = """\
draw std/io

shape Pt {
    x: int,
    y: int
}

forge main() -> int {
    let p = Pt { x: 0x10, y: 1_000 }
    let sum = p.x + p.y
    for i in 1..=5 {
        given i % 2 == 0 {
            sum += i * 2
        } else given i == 5 {
            sum += 3
        } else {
            sum += 0
        }
    }
    println_int(sum)
    give 0
}
"""

_IZEL_CTRL3 = """\
draw std/io

forge fib(n: int) -> int {
    branch n {
        0 => { give 0 }
        1 => { give 1 }
        _ => { give fib(n - 1) + fib(n - 2) }
    }
}

forge main() -> int {
    let arr = [10, 20, 30]
    zone scratch {
        println_int(fib(10))
        println_int(arr[2])
    }
    give 0
}
"""

_EASYPT_CTRL1 = """\
function sum {
    let s = args[0]
    for (let i = 1; i < args.length(); i++)
        s = s + args[i]
    return s
}
let mul = (a, b) => a * b
console.log(sum(1, 3, 5, 7))
console.log(mul(2, 3))
"""

_EASYPT_CTRL2 = """\
class MyClass {
    constructor: function (sth) {
        this.sth = sth
        console.writeLine("constructor")
    },
    writeSth: () => console.writeLine(this.sth)
}
let a <- MyClass("hi")
a.writeSth()
let obj = { arr: [1, 2, 3] }
try {
    console.writeLine(obj.arr[10])
} catch {
    console.writeLine("caught")
}
let math = { add2: (x, y) => x + y }
...math
console.writeLine(add2(1, 2))
"""

_EASYPT_CTRL3 = """\
function gcd {
    let a = args[0]
    let b = args[1]
    while (a != b) {
        if (a < b)
            b <- b - a
        else
            a <- a - b
    }
    return a
}
console.writeLine(gcd(48, 18))
let parts = "ab c de".split(" ")
parts.forEach((el, idx, arr) => console.writeLine(el))
"""


SPECS = {
    'juxlang81018': (
        'juxlang',
        'Java/C#-flavored compiled language with records, enums, pattern matching, and null safety / CPython WASI',
        'https://github.com/xdsswar/juxlang',
        [
            (_JUX_CTRL1, '20\n'),
            (_JUX_CTRL2, 'len=7|5\n'),
            (_JUX_CTRL3, 'Woof|15\n'),
            (emit_juxlang('a"b\\c\n$x\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\n$x\nZ\n'),
        ],
        [
            'var x = 1;',
            'public void main() { print("unterminated); }',
            'public void main() { int? x = null; print(x!!); }',
        ],
    ),
    'fasml81018': (
        'Fun-Assembly',
        'Token-based procedural assembly language with PRT, EXPR, IF blocks, FCALL, and & indirection / CPython WASI',
        'https://github.com/SohamMalakar/Fun-Assembly',
        [
            (_FASML_CTRL1, '120\n'),
            (_FASML_CTRL2, '-35 20 30\n'),
            (_FASML_CTRL3, 'Hi:3!\n'),
            (emit_fasml('a"b\\c\t !$&[]\n__INSERT_TABLE__\nZ').replace(D, 'OK'), 'a"b\\c\t !$&[]\nOK\nZ'),
        ],
        [
            'BOGUS $x 1\n',
            'IF EQL 1 1\n[\nPRT hi\n',
            'MOV $a 10\nMOV $b 0\nDIV $c $a $b\n',
        ],
    ),
    'izel81018': (
        'izel',
        'Systems language with forge, shape, @proof Witness, given/branch, and zone arenas / CPython WASI',
        'https://github.com/VoxDroid/izel',
        [
            (_IZEL_CTRL1, '100\n'),
            (_IZEL_CTRL2, '1031\n'),
            (_IZEL_CTRL3, '55\n30\n'),
            (emit_izel('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nZ\n'),
        ],
        [
            'draw std/io\nforge helper() -> int { give 1 }\n',
            'forge main() -> int { let x = ; give 0 }\n',
            'forge main() -> int { println_int(missing_var) give 0 }\n',
        ],
    ),
    'easypt81018': (
        'Easypt2',
        'Prototype OO scripting language with <- refs, paren-free args, class, try/catch, and spread / CPython WASI',
        'https://github.com/Antollo/Easypt2',
        [
            (_EASYPT_CTRL1, '16\n6\n'),
            (_EASYPT_CTRL2, 'constructor\nhi\ncaught\n3\n'),
            (_EASYPT_CTRL3, '6\nab\nc\nde\n'),
            (emit_easypt('a"b\\c\n__INSERT_TABLE__\nZ').replace(D, 'OK'), 'a"b\\c\nOK\nZ'),
        ],
        [
            'let arr = [1, 2, 3]\nconsole.writeLine(arr[10])\n',
            'let x = ;\n',
            'console.writeLine(not_defined)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81018a.py', k], tests, ref)
