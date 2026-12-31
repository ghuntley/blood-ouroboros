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


def emit_rivetlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'include print\n\n'
        'fn int main()\n'
        '    print.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        'endfn\n'
    )
    return _make_source(raw, prog, 'rivetlang82053')


def emit_reciolang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RecioLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'MAYORISTA NO LIMPIA PESCADO "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'reciolang82053')


def emit_o5script(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('O5Script wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = (
        'con Io = @("std.io");\n'
        'Io.out("' + el + D + er + '");\n'
    )
    return _make_source(raw, prog, 'o5script82053')


def emit_notlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'using Print from "~/os";\n'
        'Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '", end = "");\n'
    )
    return _make_source(raw, prog, 'notlang82053')


def emit_netl2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('netl2 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'p("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'netl282053')


def emit_gelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('gelang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main() -> None:\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'gelang82053')


def emit_rbplz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rbplz wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'pr("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'rbplz82053')


def emit_saynaalang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('saynaa-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'saynaalang82053')


def emit_entis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Entis wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'Main {\n'
        '    Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'entis82053')


wrap = {
    'rivetlang82053': emit_rivetlang,
    'reciolang82053': emit_reciolang,
    'o5script82053': emit_o5script,
    'notlang82053': emit_notlang,
    'netl282053': emit_netl2,
    'gelang82053': emit_gelang,
    'rbplz82053': emit_rbplz,
    'saynaalang82053': emit_saynaalang,
    'entis82053': emit_entis,
}


# --- Positive controls ---

_RIVET_CTRL_1 = """\
include print

enum State
    Idle
    Walk = 3
endenum

fn int add(int a, int b)
    int total = a + b
    return total
endfn

fn int main()
    int count = add(4, 5)
    float ratio = count as float
    print.println(State::Walk)
    print.println(ratio)
    return 0
endfn
"""

_RIVET_CTRL_2 = """\
include print

class Player
    private
    int secret = 10
    public
    int hp = 50
    fn int total()
        return self.hp + self.secret
    endfn
endclass

fn int main()
    Player p
    int^ ptr = &p.hp
    ptr^ = 75
    int bits = (3 SHL 2) XOR 5
    print.println(p.total())
    print.println(bits)
    return 0
endfn
"""

_RIVET_CTRL_3 = """\
include print

fn int main()
    int sum = 0
    for int i = 0; i < 6; i = i + 1
        if i == 3
            continue
        elif i == 5
            break
        endif
        sum = sum + i
    endfor
    print.print("sum=")
    print.println(sum)
    return 0
endfn
"""

_RECIO_CTRL_1 = """\
UNA COSILLA QUE SE ME VIENE A LA MENTE vida = 10

MERENGUE MERENGUE vida > 15:
    MAYORISTA NO LIMPIA PESCADO "alta"
AQUI HAY TEMA PERO VAMOS vida > 5:
    MAYORISTA NO LIMPIA PESCADO "media"
QUE ATAQUE MAS GRATUITO:
    MAYORISTA NO LIMPIA PESCADO "baja"
"""

_RECIO_CTRL_2 = """\
MENTE FRIA PENSEMOS saluda(nombre):
    NO VENDAS LA MIEL DEL OSO ANTES DE CAZARLA len(nombre) > 0 || "Sin nombre"
    ALEHOP "Hola, " + nombre

MAYORISTA NO LIMPIA PESCADO saluda("")
MAYORISTA NO LIMPIA PESCADO saluda("Amador")

UNA COSILLA QUE SE ME VIENE A LA MENTE vecinos = ["Antonio", "Berta"]
DERRAMA DERRAMA ANADE(vecinos, "Maxi")
DERRAMA DERRAMA SACA(ultimo, vecinos)
MAYORISTA NO LIMPIA PESCADO ultimo
"""

_RECIO_CTRL_3 = """\
UNA COSILLA QUE SE ME VIENE A LA MENTE intento = 0

AJA YA HAS ABIERTO EL CAJON DE MIERDA:
    AVE FELIX 3:
        UNA COSILLA QUE SE ME VIENE A LA MENTE intento = intento + 1
        MERENGUE MERENGUE intento < 3:
            ME MINAS LA MORAL "fallo"
        MAYORISTA NO LIMPIA PESCADO "ok:" + str(intento)
DIENTES DIENTES err:
    MAYORISTA NO LIMPIA PESCADO err
ME DEBEN DINERO Y YO SOY UN EMPRESARIO SERIO:
    UNA COSILLA QUE SE ME VIENE A LA MENTE frase = "  mariscos   recio  "
    AGHH QUE GUARRILLA frase = frase
    CUCHUFLETA MAYUS(grande, frase)
    MAYORISTA NO LIMPIA PESCADO grande
"""

_O5_CTRL_1 = """\
con Io = @("std.io");

stu Song {
    title: str,
    bpm: f64,
    plays: i64 = 0,

    fn pace(): str => jmp $bpm {
        0..100 => "slow",
        100..160 => "steady",
        _ => "fast",
    },
}

let songs = [
    Song { "Glass", 92.5, 3 },
    Song { "Rush", 187, 12 },
    Song { title: "Tide", bpm: 128 },
];
songs.sort_by(fn(a, b) => a.plays > b.plays);
lop |s, i| songs {
    Io.out("{i + 1}. {s.title:<6} {s.bpm:6.1} bpm, {s.pace()}");
}
"""

_O5_CTRL_2 = """\
con Io = @("std.io");

fn fib(n: i64): i64 => n < 2 ? n : fib(n - 1) + fib(n - 2);

let large = asy fib(10);
let small = wat [5, 6, 7].map(fn(n) => asy fib(n));
Io.out("{small} {wat large}");
"""

_O5_CTRL_3 = """\
con Io = @("std.io");

mem {
    let xs = [1, 2, 3, 4, 5].keep(fn(x) => x % 2 == 1);
    let sum = 0;
    lop |v| xs {
        sum += v;
    }
    Io.out("odd_sum={sum}");
}
"""

_NOT_CTRL_1 = """\
using Print from "~/os";

readonly var add = fun(*args:int) {
    var result = 0;
    for (var num in args) {
        result += num;
    }
    return result;
};

readonly var greet = fun(**kwargs:string) {
    if (kwargs.Contain("name")) {
        Print("Hello, " + kwargs["name"]);
    } else {
        Print("Hello, stranger!");
    }
};

Print("sum:" + add(1, 2, 3, 4));
greet(name = "Alice");
greet(type = "string");
"""

_NOT_CTRL_2 = """\
using Print from "~/os";

class B {
    export c = 0;
    export fun constructor(p1:int) {
        c = p1;
    }
}

class A<T> extends (b1:B) {
    export b:T = 10;
    export fun constructor(p1:int) {
        b1.constructor(5);
        b = b * p1;
    }
    export fun *(p1:int) {
        return b * p1;
    }
    export fun ToString() {
        return "A(" + b + "," + b1.c + ")";
    }
}

var obj = A<int>(3);
Print(obj);
Print(obj * 2);
Print(obj instanceof A<int>);
"""

_NOT_CTRL_3 = """\
using Print from "~/os";

var a9 = "   Hello world   ";
Print(a9.Trim().Replace("world", "not").Upper());
var seq = [10, 20, 30, 40];
Print(seq[1, 2]);
try {
    throw "boom";
} catch (ex) {
    Print("caught:" + ex);
}
"""

_NETL2_CTRL_1 = """\
f test_fn {
    v test = 4
    w test > 0 {
        i test == 2 {
            p("two")
        }
        p(test)
        test = test - 1
    }
}
f nested_fn {
    v k = 9
    p(k)
    test_fn!
}
nested_fn!
"""

_NETL2_CTRL_2 = """\
f fact(n) {
    i n <= 1 {
        r 1
    }
    r n * fact!(n - 1)
}
p(fact!(6))
"""

_NETL2_CTRL_3 = """\
v a = 7
v b = 3
i a > b && b != 0 {
    p((a + b) * 2)
} e {
    p(0)
}
"""

_GELANG_CTRL_1 = """\
<factorial:typescript>
export function factorial(n: number): number {
    if (n <= 1) {
        return 1;
    }
    let result: number = 1;
    let i: number = 2;
    while (i <= n) {
        result = result * i;
        i = i + 1;
    }
    return result;
}
</factorial>

<greet>
def greet(n: int) -> int:
    return n * 7
</greet>

def main() -> None:
    print(@factorial(5))
    print(@greet(6))
"""

_GELANG_CTRL_2 = """\
@rust
def checksum(data: list) -> int:
    total: int = 0
    for x in data:
        total = total + x
    return total

def main() -> None:
    print(checksum([10, 20, 30, 4]))
"""

_GELANG_CTRL_3 = """\
# ge:typescript
const SCALE: number = 3;
function clamp(v: number): number {
    if (v > 10) {
        return 10;
    }
    return v * SCALE;
}
console.log(Math.floor(clamp(7)));
"""

_RBPLZ_CTRL_1 = """\
counter = 0
name = "Jimmy"
name -- rightHalf
pr(name, rightHalf)

numbers = [1, 2, 3]
copied = numbers
numbers[0] = 99

calculate(left, right) <
    global counter
    counter = counter + 1
    ret left + right
>

pr(calculate(20, 22))
pr(numbers)
pr(copied)
pr(counter)
"""

_RBPLZ_CTRL_2 = """\
a = "hello"
b = " rbplz"
pr(a ++ b)
x = 10
y = 5
pr(x + y, x * y)
"""

_RBPLZ_CTRL_3 = """\
fact(n) <
    if n <= 1 <
        ret 1
    >
    ret n * fact(n - 1)
>
pr(fact(5))
"""

_SAYNAA_CTRL_1 = """\
class Vector
  function _init(x, y)
    this.x = x; this.y = y
  end
  function _str
    return "<${this.x}, ${this.y}>"
  end
  function +(other)
    return Vector(this.x + other.x,
                  this.y + other.y)
  end
end

if _name == "@main"
  v1 = Vector(1, 2);
  v2 = Vector(3, 4);
  v3 = v1 + v2
  print(str(v3))
end
"""

_SAYNAA_CTRL_2 = """\
class DatabaseError(Exception)
end

class ConnectionError(DatabaseError)
end

try
  raise ConnectionError("Connection failed")
catch DatabaseError as err
  print("Database error: ${err}")
finally
  print("Cleanup complete")
end
"""

_SAYNAA_CTRL_3 = """\
function sum_list(xs)
  total = 0
  for x in xs
    total += x
  end
  return total
end

print(sum_list([2, 4, 6, 8]))
"""

_ENTIS_CTRL_1 = """\
var PI : float;
var raza : float;
var rezultat : float;

Main {
    PI := 3.14;
    raza := 10.0;
    rezultat := PI * raza * raza;
    Print("Circle area:");
    Print(rezultat);
}
"""

_ENTIS_CTRL_2 = """\
var i : int;
var suma : int;
var v[5] : int;

Main {
    for (i := 0; i < 5; i++) {
        v[i] := i + 1;
    }
    suma := 0;
    i := 0;
    loop (i < 5) {
        suma := suma + v[i];
        i++;
    }
    check (suma > 10) {
        Print(suma);
    }
}
"""

_ENTIS_CTRL_3 = """\
entity Point {
    var x : int;
    var y : int;

    action sumXY() -> int {
        return self.x + self.y;
    }
}

action mul2(n : int) -> int {
    return n * 2;
}

var p : Point;

Main {
    p.x := 7;
    p.y := 8;
    Print(mul2(p.sumXY()));
}
"""


SPECS = {
    'rivetlang82053': (
        'Rivet_Language',
        'Rivet statically-typed block-end language (fn/endfn/enum/class/pointers/bitwise/include print) / CPython WASI',
        'https://github.com/SynoCantCode/Rivet_Language',
        [
            (_RIVET_CTRL_1, '3\n9\n'),
            (_RIVET_CTRL_2, '85\n9\n'),
            (_RIVET_CTRL_3, 'sum=7\n'),
        ],
        [
            'include print\nfn int main()\n    char c = 500\n    return 0\nendfn\n',
            'include print\nfn int helper()\n    return 1\nendfn\n',
        ],
    ),
    'reciolang82053': (
        'RecioLang',
        'RecioLang Spanish phrase-based indentation language (MAYORISTA NO LIMPIA PESCADO/MERENGUE/DERRAMA/CUCHUFLETA) / CPython WASI',
        'https://github.com/ryju78/RecioLang',
        [
            (_RECIO_CTRL_1, 'media\n'),
            (_RECIO_CTRL_2, 'Sin nombre\nHola, Amador\nMaxi\n'),
            (_RECIO_CTRL_3, 'ok:3\nMARISCOS RECIO\n'),
        ],
        [
            'OJO QUE NO ES MOCO DE PATO x = 1\nUNA COSILLA QUE SE ME VIENE A LA MENTE x = 2\n',
            'MERENGUE MERENGUE LEONES:\n  MAYORISTA NO LIMPIA PESCADO "bad indent"\n',
        ],
    ),
    'o5script82053': (
        'O5Script',
        'O5Script typed language (con/let/stu/fn/jmp/lop/asy/wat/mem/{expr} interpolation/Io.out) / CPython WASI',
        'https://github.com/modlist-org/O5Script',
        [
            (
                _O5_CTRL_1,
                '1. Rush    187.0 bpm, fast\n2. Glass    92.5 bpm, slow\n3. Tide    128.0 bpm, steady\n',
            ),
            (_O5_CTRL_2, '[5, 8, 13] 55\n'),
            (_O5_CTRL_3, 'odd_sum=9\n'),
        ],
        [
            'con x = 1;\nx = 2;\n',
            'con Io = @("std.io");\nIo.out("unterminated);\n',
        ],
    ),
    'notlang82053': (
        'not',
        'Not dynamically/gradually typed OOP language (using Print/var/readonly/fun/*args/**kwargs/class<T>/try-catch) / CPython WASI',
        'https://github.com/systbs/not',
        [
            (_NOT_CTRL_1, 'sum:10\nHello, Alice\nHello, stranger!\n'),
            (_NOT_CTRL_2, 'A(30,5)\n60\ntrue\n'),
            (_NOT_CTRL_3, 'HELLO NOT\n[20, 30]\ncaught:boom\n'),
        ],
        [
            'using Print from "~/os";\nreadonly var x = 1;\nx = 2;\n',
            'Print("missing import");\n',
        ],
    ),
    'netl282053': (
        'netl2',
        'NETL2 concise no-boilerplate scripting language (f/v/w/i/p/fn!) / CPython WASI',
        'https://github.com/crnvl/netl2',
        [
            (_NETL2_CTRL_1, '9\n4\n3\ntwo\n2\n1\n'),
            (_NETL2_CTRL_2, '720\n'),
            (_NETL2_CTRL_3, '20\n'),
        ],
        [
            'x = 5\np(x)\n',
            'missing_fn!\n',
        ],
    ),
    'gelang82053': (
        'gelang',
        'GE hybrid Python/TypeScript multi-target typed language (<name>/@call/def/export function/print) / CPython WASI',
        'https://github.com/Zrald1/gelang',
        [
            (_GELANG_CTRL_1, '120\n42\n'),
            (_GELANG_CTRL_2, '64\n'),
            (_GELANG_CTRL_3, '21\n'),
        ],
        [
            'const X: number = 1;\nX = 2;\n',
            '<open>\ndef f() -> int:\n    return 1\n</wrong>\n',
        ],
    ),
    'rbplz82053': (
        'rbplz',
        'RBPLZ dynamically-typed C17 language (CoW arrays & strings/+ vs ++/-- split/fn<...>/global/ret/pr) / CPython WASI',
        'https://github.com/Ruby-Booby/rbplz',
        [
            (_RBPLZ_CTRL_1, 'Ji mmy\n42\n[99, 2, 3]\n[1, 2, 3]\n1\n'),
            (_RBPLZ_CTRL_2, 'hello rbplz\n15 50\n'),
            (_RBPLZ_CTRL_3, '120\n'),
        ],
        [
            'pr("a" + 1)\n',
            'pr(1 ++ 2)\n',
        ],
    ),
    'saynaalang82053': (
        'saynaa-lang',
        'Saynaa OOP scripting language (class/operator overloading/this/try-raise-catch-finally/_name/${expr}) / CPython WASI',
        'https://github.com/Mahdiware/saynaa-lang',
        [
            (_SAYNAA_CTRL_1, '<4, 6>\n'),
            (_SAYNAA_CTRL_2, 'Database error: Connection failed\nCleanup complete\n'),
            (_SAYNAA_CTRL_3, '20\n'),
        ],
        [
            'raise Exception("uncaught")\n',
            'if true\n    print("unclosed")\n',
        ],
    ),
    'entis82053': (
        'Entis',
        'Entis Flex/Bison statically-typed AST language (var/const var/arrays/:=/check/loop/for/action/entity/Main/Print) / CPython WASI',
        'https://github.com/raluca-romila/Entis',
        [
            (_ENTIS_CTRL_1, 'Circle area:\n314\n'),
            (_ENTIS_CTRL_2, '15\n'),
            (_ENTIS_CTRL_3, '30\n'),
        ],
        [
            'const var C : int := 5;\nMain {\n    C := 6;\n}\n',
            'var x : int;\nMain {\n    x := "bad";\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82053a.py', k], tests, ref)
