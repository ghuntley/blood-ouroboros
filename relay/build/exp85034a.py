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


def _escape_double(s):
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


def _escape_single(s):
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
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_brash(raw):
    if not raw.endswith('\n'):
        raise ValueError('brash-language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_double(left) + D + _escape_double(right) + '");\n'
    return _make_source(raw, prog, 'brash85034')


def emit_kastellanu(raw):
    if not raw.endswith('\n'):
        raise ValueError('kastellanu wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'imprimir "' + _escape_double(left) + D + _escape_double(right) + '";\n'
    return _make_source(raw, prog, 'kastellanu85034')


def emit_maldives(raw):
    if not raw.endswith('\n'):
        raise ValueError('maldives wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_double(left) + D + _escape_double(right) + '")\n'
    return _make_source(raw, prog, 'maldives85034')


def emit_jimbo(raw):
    if not raw.endswith('\n'):
        raise ValueError('The-Jimpiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println "' + _escape_double(left) + D + _escape_double(right) + '"\n'
    return _make_source(raw, prog, 'jimbo85034')


def emit_blueshell(raw):
    if not raw.endswith('\n'):
        raise ValueError('blueshell wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print '" + _escape_single(left) + D + _escape_single(right) + "'\n"
    return _make_source(raw, prog, 'blueshell85034')


wrap = {
    'brash85034': emit_brash,
    'kastellanu85034': emit_kastellanu,
    'maldives85034': emit_maldives,
    'jimbo85034': emit_jimbo,
    'blueshell85034': emit_blueshell,
}


# --- Positive & negative controls ---

_BRASH_1 = """\
// Complete README sum loop example
sum = 0;
for i = 1; i < 20; i++
do
    if i < 10
    then
        sum += i;
    endif;
endfor;
print(sum);
"""

_BRASH_2 = """\
// Multi-assignment, global, chained comparison, while loop
a, b = 3, 7;
global acc = 1;
while a < b
do
    acc *= 2;
    a++;
endwhile;
ok = 1 < b < 10;
print(a, acc, ok);
"""

_BRASH_3 = """\
// Arrays with append and remove
arr = [10, 2, 30];
print(arr[0]);
append(arr, 40);
remove(arr, 2);
print(arr);
"""

_BRASH_4 = """\
// Recursive function and if/else
function fact(n)
    if n <= 1
    then
        return 1;
    else
        return n * fact(n - 1);
    endif;
endfunction;
print(fact(5));
"""

_KASTELLANU_1 = """\
// Example from Kastellanu README (ASCII)
var nombre = "Mundo";
imprimir "Hola, " + nombre + "!";
var contador = 0;
mientras (contador < 3) {
    imprimir "Contador: " + contador;
    contador = contador + 1;
}
funcion factorial(n) {
    si (n <= 1) {
        retornar 1;
    }
    retornar n * factorial(n - 1);
}
imprimir "El factorial de 5 es: " + factorial(5);
"""

_KASTELLANU_2 = """\
// Lexical closures
funcion hacer_sumador(base) {
    funcion sumar(delta) {
        retornar base + delta;
    }
    retornar sumar;
}
var s10 = hacer_sumador(10);
imprimir s10(5);
"""

_KASTELLANU_3 = """\
// Conditionals, booleans, null, logical ops
var n = 7;
si (n % 2 == 0) {
    imprimir "par";
} sino si (n > 5 && !falso) {
    imprimir verdadero;
    imprimir nulo;
} sino {
    imprimir "otro";
}
"""

_KASTELLANU_4 = """\
// Block lexical scoping
var x = 10;
{
    var x = 99;
    imprimir x;
}
imprimir x;
"""

_MALDIVES_1 = """\
// Fibonacci loop with break and if/else from README
let a = 1;
let b = 1;
println(loop {
    let c = a;
    a = a + b;
    b = c;
    if a > 30 { break a; } else println(a)
})
"""

_MALDIVES_2 = """\
// Expression blocks, shadowing, and closures from README
let a = 10;
let c = { let a = 20; fn b(x: int, y: int) -> int = x + y + a; b };
println(c(10, 20));
println(a)
"""

_MALDIVES_3 = """\
// Operator precedence with ** and == from README
println(77 == 1 + 8**2 + 2 * 6)
"""

_MALDIVES_4 = """\
// Recursive typed function and strings
fn fact(n: int) -> int {
    if n <= 1 { 1 } else { n * fact(n - 1) }
};
println("fact:" + "ok");
println(fact(5))
"""

_JIMBO_1 = """\
// Inline debug print ! and range expressions from README
int temp = 5!
(5 ... 1)!
(1 ... 5 : 2)!
(5 ... 1 : -2)!
(1.0 ... 5.0 : 1.5)!
int x = 5;
(1 ... x+1)!
"""

_JIMBO_2 = """\
// Switch auto break, continue, and case ranges from README
int v = 2
switch auto break v {
    case 0 ... 5:2 {
        println "even"
        continue
    }
    default {
        println "default:", v
        continue
    }
    case 9 {
    }
}
"""

_JIMBO_3 = """\
// Implicit operator catch and throws from README
void operator catch int i {
    println "Caught integer:", i
}
int throwSomething() throws int {
    throw 5
    return 0
}
try {
    int i = throwSomething()
}
println "See mom? No errors!"
"""

_JIMBO_4 = """\
// N-way equivalency and multi-argument equivalency from README
int x = 5
int y = 5
int z = 5
if (x == y == z == 5 > 4) println "nway_ok"
int a = 10
int b = 10
if |a, b| == |5, 10| && a == |5, 10| == b {
    println "multi_ok"
}
"""

_BLUESHELL_1 = """\
# String slicing and methods from README
s := 'hello'
print s[1:-1]
print s.len()
print 'a,b,c'.split(',')
print 'hi world'.replace(' ', '-')
print 'Hello, {}! The number is {}.'.fmt('Cody', 42)
"""

_BLUESHELL_2 = """\
# Mutable string char assignment, list methods, and for loop
s := 'hello'
s[0] = 'H'
print s
xs := [10, 20]
xs.push(99)
print xs.len()
print xs.pop()
total := 0
for x in xs {
    total = total + x
}
print total
"""

_BLUESHELL_3 = """\
# Dict operations and built-ins max/typeof
d := {'a': 1, 'b': 2}
d['c'] = 3
d.del('b')
print d.len()
print d['a']
print max(17, 42)
print typeof('abc')
"""

_BLUESHELL_4 = """\
# Conditionals and argv
ok := true
if ok && 3 < 5 {
    print 'ok'
} else {
    print 'bad'
}
print argv[0]
"""


SPECS = {
    'brash85034': (
        'brash-language',
        'Brash Bash/Python-inspired imperative language (local/global, multi-assign, +=/++/--, chained cmp, arrays, if/while/for/function) / CPython WASI',
        'https://github.com/jordan95v/brash-language',
        [
            (_BRASH_1, '45\n'),
            (_BRASH_2, '7 16 true\n'),
            (_BRASH_3, '10\n[10, 30, 40]\n'),
            (_BRASH_4, '120\n'),
        ],
        [
            'print(missing_var);\n',
            'for i = 0; i < 3; i++ do inner = i; endfor; print(inner);\n',
            'if 1 == 1 print(1); endif;\n',
        ],
    ),
    'kastellanu85034': (
        'kastellanu',
        'Kastellanu Spanish-keyword dynamic language (var/verdadero/falso/nulo, si/sino, mientras, funcion/retornar closures, imprimir) / CPython WASI',
        'https://github.com/narvikd/kastellanu',
        [
            (_KASTELLANU_1, 'Hola, Mundo!\nContador: 0\nContador: 1\nContador: 2\nEl factorial de 5 es: 120\n'),
            (_KASTELLANU_2, '15\n'),
            (_KASTELLANU_3, 'verdadero\nnulo\n'),
            (_KASTELLANU_4, '99\n10\n'),
        ],
        [
            'imprimir no_existe;\n',
            'var x = leer();\n',
            'si (verdadero) { imprimir 1;\n',
        ],
    ),
    'maldives85034': (
        'maldives',
        'Maldives Rust/TS-inspired typed expression language (let, blocks, typed fn closures, loop/break, ** precedence, println) / CPython WASI',
        'https://github.com/doomdavve/maldives',
        [
            (_MALDIVES_1, '2\n3\n5\n8\n13\n21\n34\n'),
            (_MALDIVES_2, '50\n10\n'),
            (_MALDIVES_3, 'true\n'),
            (_MALDIVES_4, 'fact:ok\n120\n'),
        ],
        [
            'fn b(x: int, y: int) -> int = x + y; b()\n',
            'let x: int = "wrong"\n',
            'if 1 { println(2) }\n',
        ],
    ),
    'jimbo85034': (
        'The-Jimpiler',
        'Jimbo compiled/imperative language (! debug print, println, switch [auto break], ranges a...b[:s], operator catch, n-way & |...| eq) / CPython WASI',
        'https://github.com/ChowChowSonic/The-Jimpiler',
        [
            (
                _JIMBO_1,
                'Debug value (Line 2): 5\n'
                'Debug value (Line 3): [5,4,3,2]\n'
                'Debug value (Line 4): [1,3]\n'
                'Debug value (Line 5): [5,3]\n'
                'Debug value (Line 6): [1.0,2.5,4.0]\n'
                'Debug value (Line 8): [1,2,3,4,5]\n',
            ),
            (_JIMBO_2, 'even\ndefault: 2\n'),
            (_JIMBO_3, 'Caught integer: 5\nSee mom? No errors!\n'),
            (_JIMBO_4, 'nway_ok\nmulti_ok\n'),
        ],
        [
            'throw 9\n',
            'println missing_var\n',
            'switch { case 1 {} }\n',
        ],
    ),
    'blueshell85034': (
        'blueshell',
        'Blueshell scripting language (:= / =, strings/lists/dicts, slicing, split/replace/fmt, push/pop/del, max/typeof/argv, if/for/print) / CPython WASI',
        'https://github.com/codygibb/blueshell',
        [
            (_BLUESHELL_1, 'ell\n5\n[a, b, c]\nhi-world\nHello, Cody! The number is 42.\n'),
            (_BLUESHELL_2, 'Hello\n3\n99\n30\n'),
            (_BLUESHELL_3, '2\n1\n42\nstr\n'),
            (_BLUESHELL_4, 'ok\nscript.blu\n'),
        ],
        [
            'undeclared = 1\n',
            '$> ls\n',
            "print '{} {}'.fmt(1)\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85034a.py', k], tests, ref)
