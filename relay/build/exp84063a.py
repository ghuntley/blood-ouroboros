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


def emit_techne(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('techne wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main _ = println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'techne84063')


def emit_pscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'para "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'pscript84063')


def emit_serpientela(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Serpientela wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'imprimir("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'serpientela84063')


def emit_raft(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Raft-Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    std.io.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'raft84063')


def emit_orin(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Orin wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'orin84063')


wrap = {
    'techne84063': emit_techne,
    'pscript84063': emit_pscript,
    'serpientela84063': emit_serpientela,
    'raft84063': emit_raft,
    'orin84063': emit_orin,
}


# --- Positive controls ---

_TECHNE_CTRL_1 = """\
# Pattern-matching clauses, UFCS dot calls, and placeholders
my_map [], _ = []
my_map [x, xs@...], f = x.f() :: xs.my_map(f)

main _ = println([1, 2, 3, 4].my_map($1.pow(2)))
"""

_TECHNE_CTRL_2 = """\
# Algebraic data types, auto-generated Type->field accessors, and ?. call operator
data maybe a = Just(it: a) | Nothing

a ?. b = match a with
             Just(x) -> Just(b(x)),
             Nothing -> Nothing
         end

main _ = println((Just(3)?.pow(2)?.plus(5).maybe->it(), Nothing?.pow(2)))
"""

_TECHNE_CTRL_3 = """\
# Custom infix/prefix/postfix operators and tuple-unpacking dot calls
infixr 4 ^
postfix 5 !!
prefix 6 ~

a ^ b = a.pow(b)
x!! = x * 2
~x = x + 1

pair_sum a, b = a + b * 10

main _ = println(((2 ^ 3)!!, ~10, (3, 4).pair_sum()))
"""

_TECHNE_CTRL_4 = """\
# Lambdas, foldr with flipped placeholders, and if/then/else
main _ = println((
    [1, 2, 3, 4].map(fn x -> x * 3),
    [2, 4].foldr(16, $2 / $1),
    if 5 > 2 then "yes" else "no"
))
"""

_PSCRIPT_CTRL_1 = """\
? Odd-question comments, multi-var decl, para/koode, and loops ?
pidi i, sum = 1, 0;
ittuthiri i <= 5 {
    nok i == 3 {
        i = i + 1;
        pinnava;
    };
    sum = sum + i;
    i = i + 1;
}
para "sum=" koode sum koode "\n";
"""

_PSCRIPT_CTRL_2 = """\
??? Closures, arrays (kootam), ASCII & length operators ???
pindi make_adder(pidi base){
    pindi add(pidi x){
        poda base + x;
    }
    poda add;
}

pidi fn_add = make_adder(10);
pidi word = "admin";
pidi nums kootam = {10, 20, 30};
para fn_add(5) koode ":" koode word[0]:THA_ASCII koode ":" koode 65:PO_ASCII koode ":" koode word:kanam koode ":" koode nums:valupam koode "\n";
"""

_PSCRIPT_CTRL_3 = """\
? Type casting, boolean operators um/yo, and jaadi ?
pidi s = "42";
s := INT;
pidi flag = sheri;
nok s > 10 um flag {
    para s:jaadi koode ":" koode (s + 8) koode "\n";
}: umbi {
    para "fail\n";
};
"""

_PSCRIPT_CTRL_4 = """\
? Recursive Fibonacci and if/else-if ladder ?
pindi fib(pidi n){
    nok n <= 1 {
        poda n;
    };
    poda fib(n - 1) + fib(n - 2);
}

pidi v = fib(6);
nok v < 5 {
    para "low\n";
}:nok v == 8 {
    para "fib6=" koode v koode "\n";
}: umbi {
    para "other\n";
};
"""

_SERP_CTRL_1 = """\
# Functions, parameters, and string concatenation
funcion saludar(nombre):
    imprimir("Hola, " + nombre)

saludar("Carlos")
"""

_SERP_CTRL_2 = """\
# Conditionals, loops, and range
si 5 > 3 y no Falso:
    imprimir("ok")
sino:
    imprimir("no")

total = 0
para i en rango(5):
    si i == 2:
        continua
    total += i
imprimir(total)
"""

_SERP_CTRL_3 = """\
# Lists, methods, dicts, and recursion
funcion fact(n):
    si n <= 1:
        retornar 1
    retornar n * fact(n - 1)

xs = [3, 1, 4]
xs.agregar(2)
xs.ordenar()
ultimo = xs.borrar_ultimo()
d = {"clave": fact(5), "ultimo": ultimo}
imprimir(xs, d["clave"], d["ultimo"])
"""

_RAFT_CTRL_1 = """\
// Scoping, shadowing, and import std.io.*
import std.io.*;

fn main() {
    let var a = "Test 1";
    {
        let var a = "Test 2";
        println(a);
    }
    println(a);
}
"""

_RAFT_CTRL_2 = """\
// Functions, static types, and int -> double widening
fn sum(a int, b int) int {
    return a + b;
}

fn scale(x double, k int) double {
    return x * k;
}

fn main() {
    let a = 10;
    let var b = 20;
    b = sum(a, b);
    let c double = 20;
    std.io.println("b=", b, " c=", scale(c, 2));
}
"""

_RAFT_CTRL_3 = """\
// Modules, import Mod.*, if/else, and while loop
mod MyMod {
    fn say_hi(name string) {
        std.io.println("Hi ", name, "!");
    }
}

fn main() {
    MyMod.say_hi("Chaki");
    import MyMod.*;
    let var i = 1;
    let var acc = 0;
    while i <= 4 {
        if i % 2 == 0 {
            acc = acc + i;
        }
        i = i + 1;
    }
    say_hi("Raft");
    std.io.println("acc=", acc);
}
"""

_ORIN_CTRL_1 = """\
// README example: var, arrays, fn, for..in, and print
var name = "Orin";
var items = [1, 2, 3];

fn add(a, b) {
    return a + b;
}

for item in items {
    print name, item, add(item, 10);
}
"""

_ORIN_CTRL_2 = """\
// Reassignment via =>, while loop, and index update
var acc = 0;
var i = 1;
var nums = [10, 20, 30];
nums[1] => 25;

while i <= 4 {
    acc => acc + i;
    i => i + 1;
}

print acc, nums[0] + nums[1] + nums[2];
"""

_ORIN_CTRL_3 = """\
// Recursion, if/else, and break/continue
fn fact(n) {
    if n <= 1 {
        return 1;
    } else {
        return n * fact(n - 1);
    }
}

var sum = 0;
for x in [1, 2, 3, 4, 5, 6] {
    if x == 3 {
        continue;
    }
    if x > 5 {
        break;
    }
    sum => sum + x;
}

print fact(5), sum;
"""


SPECS = {
    'techne84063': (
        'techne',
        'Techne ML/OOP functional language (pattern-matching clauses, UFCS, data ADTs with Type->field, ?. call ops, placeholders) / CPython WASI',
        'https://github.com/isamert/techne',
        [
            (_TECHNE_CTRL_1, '[1, 4, 9, 16]\n'),
            (_TECHNE_CTRL_2, '(14, Nothing)\n'),
            (_TECHNE_CTRL_3, '(16, 11, 43)\n'),
            (_TECHNE_CTRL_4, '([3, 6, 9, 12], 2, yes)\n'),
        ],
        [
            'helper x = println(x)\n',
            'data m = Just(v: int) | Nothing\nmain _ = match Nothing with Just(x) -> println(x) end\n',
            'main _ = println(unknown_var + 1)\n',
        ],
    ),
    'pscript84063': (
        'pscript-v1',
        'PScript Malayalam-keyword imperative/functional language (para/koode, ? comments, pidi/kootam, nok/umbi, ittuthiri, pindi/poda) / CPython WASI',
        'https://github.com/AbHXn/pscript-v1',
        [
            (_PSCRIPT_CTRL_1, 'sum=12\n'),
            (_PSCRIPT_CTRL_2, '15:97:A:5:3\n'),
            (_PSCRIPT_CTRL_3, 'INT:50\n'),
            (_PSCRIPT_CTRL_4, 'fib6=8\n'),
        ],
        [
            '?? even question marks comment ??\npara "bad";\n',
            'pindi bad(){\n    nok sheri {\n        pidi inside = 99;\n        poda inside;\n    };\n}\npara bad();\n',
            'x = 10;\npara x;\n',
        ],
    ),
    'serpientela84063': (
        'Serpientela',
        'Serpientela Spanish-keyword indentation language (imprimir/funcion/retornar/si/pero_si/sino/mientras/para..en rango) / CPython WASI',
        'https://github.com/Bredalis/Serpientela',
        [
            (_SERP_CTRL_1, 'Hola, Carlos\n'),
            (_SERP_CTRL_2, 'ok\n8\n'),
            (_SERP_CTRL_3, '[1, 2, 3] 120 4\n'),
        ],
        [
            'si 1:\n  imprimir("a")\n imprimir("bad indent")\n',
            'imprimir(no_existe)\n',
            'funcion f(a): retornar a\nimprimir(f())\n',
        ],
    ),
    'raft84063': (
        'Raft-Lang',
        'Raft-Lang statically-typed block-scoped language (let/let var, int->double widening, mod/import, std.io.println) / CPython WASI',
        'https://github.com/anirban-chaki/Raft-Lang',
        [
            (_RAFT_CTRL_1, 'Test 2\nTest 1\n'),
            (_RAFT_CTRL_2, 'b=30 c=40.0\n'),
            (_RAFT_CTRL_3, 'Hi Chaki!\nHi Raft!\nacc=6\n'),
        ],
        [
            'fn main() {\n    let a = 10;\n    a = 20;\n}\n',
            'fn main() {\n    let d int = 20.5;\n    std.io.println(d);\n}\n',
            'fn main() {\n    println("missing import");\n}\n',
        ],
    ),
    'orin84063': (
        'Orin',
        'Orin C-style scripting language (var decls, => assignment, fn/return, for..in, while, if/else, arrays, print) / CPython WASI',
        'https://github.com/KernelDotDLL/Orin',
        [
            (_ORIN_CTRL_1, 'Orin 1 11\nOrin 2 12\nOrin 3 13\n'),
            (_ORIN_CTRL_2, '10 65\n'),
            (_ORIN_CTRL_3, '120 12\n'),
        ],
        [
            'x => 10;\nprint x;\n',
            'var x = 1;\nx = 2;\nprint x;\n',
            'var xs = [1, 2];\nprint xs[5];\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84063a.py', k], tests, ref)
