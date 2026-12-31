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


def emit_kuo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kuo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'kuo92010')


def emit_yarara(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Yarara wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "he'i \"" + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'yarara92010')


def emit_bizarre(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    chunks = []
    buf = []
    for ch in raw:
        if ch in '\n\r\t':
            if buf:
                chunks.append(('str', ''.join(buf)))
                buf.clear()
            chunks.append(('ctrl', ch))
        else:
            buf.append(ch)
    if buf:
        chunks.append(('str', ''.join(buf)))

    lines = []
    for kind, val in chunks:
        if kind == 'ctrl':
            if val == '\n':
                lines.append('<default:\\n')
            elif val == '\r':
                lines.append('<default:\\r')
            elif val == '\t':
                lines.append('<default:\\t')
        else:
            if val.startswith(('default:', 'error:', 'errorcode:', 'result:')):
                lines.append('<' + val[0])
                if len(val) > 1:
                    lines.append('<<' + val[1:])
            else:
                lines.append('<<' + val)
    lines.append('.')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'bizarre92010')


wrap = {
    'kuo92010': emit_kuo,
    'yarara92010': emit_yarara,
    'bizarre92010': emit_bizarre,
}


_KUO_CTRL_1 = """\
fn add(a: int, b: int) -> int {
    return a + b;
}

fn greet(name: string) -> string {
    return "Hello, " + name + "!";
}

fn sayHi() {
    print("Hi!");
}

fn factorial(n: int) -> int {
    if (n <= 1) { return 1; }
    return n * factorial(n - 1);
}

sayHi();
print(add(3, 4));
print(greet("Kuo"));
print(factorial(6));
"""

_KUO_CTRL_2 = """\
for (let i = 0; i < 5; i++) {
    print(i);
}

let a = 10 + 5;
let b = 10 - 3;
let e = 17 % 5;
if (a > 5 && b < 10) {
    print("combo");
} else {
    print("skip");
}
print(e);
"""

_KUO_CTRL_3 = """\
let half: float = 2.5;
let total = half * 2.0 + 1.5;
let flag: bool = total > 6.0 && !(false || 3 == 4);
let neg: int = -3;
print(total);
print(flag);
print(3 == 4);
print(neg);
"""

_KUO_CTRL_4 = """\
// Fibonacci loop with block comment
/* Computes 10th Fibonacci number
   and classifies divisibility */
fn fib_iter(n: int) -> int {
    if (n <= 1) { return n; }
    let x0: int = 0;
    let x1: int = 1;
    let k: int = 2;
    while (k <= n) {
        let nxt = x0 + x1;
        x0 = x1;
        x1 = nxt;
        k++;
    }
    return x1;
}

let f10 = fib_iter(10);
print(f10);
if (f10 % 5 == 0) {
    print("mult5");
} else if (f10 % 2 == 0) {
    print("even");
} else {
    print("odd");
}
"""

_YARARA_CTRL_1 = """\
japo fibonacci(n) {
    a = 0
    b = 1
    i = 0
    aja i < n {
        ramo a > 50 {
            mbojevy a
        }
        temp = a + b
        a = b
        b = temp
        i = i + 1
    }
    mbojevy a
}

japo classify(v) {
    ramo v < 0 {
        mbojevy "neg"
    } ambue ramo v == 0 {
        mbojevy "zero"
    } ambue {
        mbojevy "pos"
    }
}

he'i fibonacci(20)
he'i classify(-4)
he'i classify(0)
he'i classify(9)
"""

_YARARA_CTRL_2 = """\
lst = [1, 2, 3]
lst[1] = 99
jehupi(lst, 4)
he'i papapy(lst)
he'i lst
he'i oguereko(lst, 99)
he'i ojuhu(lst, 4)
he'i split("one,two,three", ",")
saludo = "hola mundo"
myengovia(saludo, "mundo", "yarara")
he'i saludo
"""

_YARARA_CTRL_3 = """\
mbo'ehakoty Mymba {
    init(tera) {
        che.tera = tera
    }
    kunumi() {
        he'i che.tera
    }
}

mbo'ehakoty Jagua ha'e Mymba {
    hu_u() {
        he'i "guau"
    }
}

a = pyahu Mymba()
a.init("gato")
a.kunumi()
b = pyahu Jagua()
b.init("firulais")
b.kunumi()
b.hu_u()
"""

_YARARA_CTRL_4 = """\
edad = 25
he'i 2 ** 10
he'i 17 % 5
he'i edad >= 18 ? "adulto" : "menor"
ramo edad >= 18 ha edad < 65 {
    he'i "trabaja"
} ambue {
    he'i "otro"
}
"""

_BIZARRE_CTRL_1 = """\
<<Hello, World!
<default:\\n
.
|Integer:num2
|Integer:num
<5
<1
:loop
?<
$done
>num2
<num2:1
+num2
>num2:num
$loop
:done
.num
<default:\\n
.default
"""

_BIZARRE_CTRL_2 = """\
|Integer:num
<7
_
+
.
<default:\\n
.default
|Integer:num2
|Integer:num1
<10<5<6<7
>num2
>num2
*num2
.num2
<default:\\n
.default
|Integer:calc
<20<4
/
.
<default:\\n
.default
<17<5
%
.
<default:\\n
.default
<2<5
^
.
<default:\\n
.default
"""

_BIZARRE_CTRL_3 = """\
@sumPlusOne:mystack
<1
+mystack
@@mystack

|Integer:num
<10
<5
|Integer:res
$sumPlusOne:num>res
.res
<default:\\n
.default
|Integer:items
<5<10<9<2<6<1
|Integer:sz
~items:sz
.sz
<default:\\n
.default
|Integer:check
<33
??check
.result
<default:\\n
.default
.check
<default:\\n
.default
??check
.result
<default:\\n
.default
"""

_BIZARRE_CTRL_4 = """\
|Integer:bits
<12<10
0&
.
<default:\\n
.default
<12<10
0|
.
<default:\\n
.default
<12<10
0^
.
<default:\\n
.default
|Double:flt
<2.5<5.0
+
.
<default:\\n
.default
|
<A<B<C
+
.
<default:\\n
.default
"""


SPECS = {
    'kuo92010': (
        'kuo',
        'Kuo statically-typed/inferred imperative language (let, int/float/bool/string/void, if/else, while, for, fn->return, print) / CPython WASI',
        'https://github.com/xRookieFight/kuo',
        [
            (_KUO_CTRL_1, 'Hi!\n7\nHello, Kuo!\n720\n'),
            (_KUO_CTRL_2, '0\n1\n2\n3\n4\ncombo\n2\n'),
            (_KUO_CTRL_3, '6.5\ntrue\nfalse\n-3\n'),
            (_KUO_CTRL_4, '55\nmult5\n'),
        ],
        [
            'let x: int = "bad";\n',
            'print(missing_var);\n',
            'let a = 10 / 0;\nprint(a);\n',
        ],
    ),
    'yarara92010': (
        'Yarara',
        "Yarara Guarani-keyword imperative/OOP language (variables, lists, ternary, ramo/ambue/aja, japo/mbojevy, mbo'ehakoty/pyahu/che/ha'e, he'i) / CPython WASI",
        'https://github.com/RandomGuy4114/Yarara',
        [
            (_YARARA_CTRL_1, '55\nneg\nzero\npos\n'),
            (_YARARA_CTRL_2, "4\n[1, 99, 3, 4]\nTrue\n3\n['one', 'two', 'three']\nhola yarara\n"),
            (_YARARA_CTRL_3, 'gato\nfirulais\nguau\n'),
            (_YARARA_CTRL_4, '1024\n2\nadulto\ntrabaja\n'),
        ],
        [
            "he'i missing_var\n",
            "he'i 10 / 0\n",
            "x = [1, 2]\nhe'i x[9]\n",
        ],
    ),
    'bizarre92010': (
        'bizarre',
        'Bizarre multi-typed stack esolang (Unicode/Integer/Unsigned/Double/Byte/Boolean stacks, |/</>/+/-/*///%/^/0&/0|/0^/_/./??/?<, :label/$goto, @method/@@) / CPython WASI',
        'https://github.com/jroivas/bizarre',
        [
            (_BIZARRE_CTRL_1, 'Hello, World!\n56\n'),
            (_BIZARRE_CTRL_2, '14\n42\n5\n2\n32\n'),
            (_BIZARRE_CTRL_3, '16\n6\ntrue\n33\nfalse\n'),
            (_BIZARRE_CTRL_4, '8\n14\n6\n7.5\nABC\n'),
        ],
        [
            '|missingStack\n',
            '$noSuchLabel\n',
            '|Integer:n\n<10\n<0\n/\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92010a.py', k], tests, ref)
