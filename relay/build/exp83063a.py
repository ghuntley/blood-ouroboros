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


def emit_reborujado(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'disir("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'reborujado83063')


def emit_klox(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('KLox wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'klox83063')


wrap = {
    'reborujado83063': emit_reborujado,
    'klox83063': emit_klox,
}


# --- Positive controls & negative checks ---

_REB_CTRL_1 = """\
// Functions, dizque/perosi/pasino conditionals, and disir output
chamba acabalado fib(acabalado n) {
    dizque (n <= 1) tonces {
        tornachile n;
    } perosi (n == 2) tonces {
        tornachile 1;
    } pasino {
        tornachile fib(n - 1) + fib(n - 2);
    }
}

chamba nomas saludar(mecate quien, acabalado val) {
    disir("hola ", quien, "=", val, "\\n");
}

fonear saludar("plebada", fib(7));
"""

_REB_CTRL_2 = """\
/* Loops: ondes, hacer..ondes, and patodos */
acabalado sum = 0;
acabalado k = 1;
ondes (k <= 5) {
    sum += k;
    k++;
}

acabalado dw = 0;
hacer {
    dw += 3;
} ondes (dw < 6);

acabalado i = 0;
acabalado prod = 1;
patodos (i = 1, i <= 4, i++) {
    prod *= i;
}
disir("sum=", sum, ";dw=", dw, ";prod=", prod, "\\n");
"""

_REB_CTRL_3 = """\
// patodos with predeclared variable, floats, booleans, and string concat
acabalado j = 0;
mecate acc = "";
patodos (j, j < 4, j++) {
    dizque (j % 2 == 0) tonces {
        acc = acc + "E";
    } pasino {
        acc = acc + "O";
    }
}
mochao mitad = 7.0 / 2.0;
siono ok = (j == 4) && !(mitad < 3.0);
disir(acc, ":", mitad, ":", ok, "\\n");
"""

_REB_CTRL_4 = """\
// Prefix/postfix increment, unary minus, and nested lexical block
acabalado x = 10;
acabalado pre = ++x;
acabalado post = x--;
{
    acabalado x = -5;
    disir("inner=", x, ",");
}
disir("pre=", pre, ",post=", post, ",x=", x, "\\n");
"""

_KLOX_CTRL_1 = """\
// First-class closures, const, substr, and print
fun makeAdder(n) {
    const base = n;
    return fun (x) {
        return base + x;
    };
}

const add5 = makeAdder(5);
var total = add5(12);
const msg = substr("alpha-beta-gamma", 6, 10);
if (total == 17) {
    print(msg + ":17");
} else {
    print("fail");
}
"""

_KLOX_CTRL_2 = """\
/* loop, while, for, break, continue, compound ops, and between-and */
var hits = "";
for (var i = 0; i < 8; i += 1) {
    if (i == 1) continue;
    if (i between 2 and 4) {
        hits += "B";
    } else if (i == 6) {
        break;
    } else {
        hits += "X";
    }
}

var c = 0;
loop {
    c += 2;
    if (c >= 6) break;
}
var m = 19;
m %= 5;
if (c == 6 && m == 4) {
    print(hits + ":ok");
}
"""

_KLOX_CTRL_3 = """\
// Null-coalescing ??, ??=, ternary ? :, debug, and logical operators
var maybe = nil;
maybe ??= "resolved";
const fallback = nil ?? "second";
var flag = (10 > 3) && !(false || false);
debug maybe;
const chosen = flag ? (maybe + "/" + fallback) : "nope";
print(chosen);
"""

_KLOX_CTRL_4 = """\
// Recursive function and block shadowing
fun fact(n) {
    if (n <= 1) return 1;
    return n * fact(n - 1);
}

const a = fact(5);
var out = "init";
{
    const a = 99;
    if (a != 99) {
        out = "bad";
    } else {
        out = "inner99";
    }
}
if (a == 120) {
    print(out + "+fact5=120");
}
"""


SPECS = {
    'reborujado83063': (
        'Reborujado',
        'Typed C++-style imperative language with Durango Spanish keywords (acabalado/mochao/mecate/siono/nomas, dizque..tonces/perosi..tonces/pasino, ondes, hacer..ondes, patodos, chamba, fonear, tornachile, disir) / CPython WASI',
        'https://github.com/Vanadium-Milk/Reborujado',
        [
            (_REB_CTRL_1, 'hola plebada=13\n'),
            (_REB_CTRL_2, 'sum=15;dw=6;prod=24\n'),
            (_REB_CTRL_3, 'EOEO:3.5:true\n'),
            (_REB_CTRL_4, 'inner=-5,pre=11,post=11,x=10\n'),
        ],
        [
            'disir(unknown_var);\n',
            'acabalado x = "not_an_int";\n',
            'dizque (1) { disir("no tonces"); }\n',
            'acabalado z = 10 / 0;\n',
        ],
    ),
    'klox83063': (
        'klox',
        'Statically-typed Lox-derived language with type inference, var/const, loop/break/continue, ??, ??=, ?:, between-and, first-class fun, and print/substr/clock/readLine/sleep / CPython WASI',
        'https://github.com/JeftavanderHorst/klox',
        [
            (_KLOX_CTRL_1, 'beta:17\n'),
            (_KLOX_CTRL_2, 'XBBBX:ok\n'),
            (_KLOX_CTRL_3, 'resolved/second\n'),
            (_KLOX_CTRL_4, 'inner99+fact5=120\n'),
        ],
        [
            'var x;\nprint(x);\n',
            'const c = 1;\nc = 2;\n',
            'var a = 1;\nvar a = 2;\n',
            'print(42);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83063a.py', k], tests, ref)
