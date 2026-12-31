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


def emit_subworld(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'start:\n'
        '    data.4 data.2;\n'
        '    data.2 data.5;\n'
        '    data.3 data.5 -1;\n'
        'loop:\n'
        '    str -1;\n'
        '    data.1 loop;\n'
        '    data.6 data.5 -1;\n'
        '    data.0 data.0 loop;\n'
        'str:\n'
        '    "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'end_str:\n'
        'data:\n'
        '    [0, -1, 0, str, end_str, 0, 1];\n'
    )
    return _make_source(raw, prog, 'subworld85008')


def emit_mass(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'mass85008')


def emit_vilv3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ViLv3 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'vilv385008')


def emit_budega(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'peleja inteirinho abrir_budega() {\n'
        '    berra("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    devolve 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'budega85008')


def emit_chim(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Chimlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'S(t) "' + _escape_c_double(left) + D + _escape_c_double(right) + '".\n'
        'Pr t.\n'
        'Es.\n'
    )
    return _make_source(raw, prog, 'chim85008')


wrap = {
    'subworld85008': emit_subworld,
    'mass85008': emit_mass,
    'vilv385008': emit_vilv3,
    'budega85008': emit_budega,
    'chim85008': emit_chim,
}


# --- Positive controls & negative checks ---

_SUBWORLD_CTRL_1 = """\
# Hello World using length-counted SUBLEQ loop
start:
    data.4 data.2;
    data.2 data.5;
    data.3 data.5 -1;
loop:
    helloString -1;
    data.1 loop;
    data.6 data.5 -1;
    data.0 data.0 loop;
helloString:
    "Hello World!\\n";
endStr:
data:
    [0, -1, 0, helloString, endStr, 0, 1];
"""

_SUBWORLD_CTRL_2 = """\
# Arithmetic subtraction and ASCII digit output (10 - 3 = 7)
start:
    cells.1 cells.0;
    cells.2 cells.0;
    cells.0 cells.3;
    cells.3 -1;
    cells.4 -1;
    cells.3 cells.3 -1;
cells:
    [10, 3, -48, 0, -10];
"""

_SUBWORLD_CTRL_3 = """\
# Countdown loop printing 54321
loop:
    vars.0 -1;
    vars.2 vars.0;
    vars.3 vars.1 done;
    vars.4 vars.4 loop;
done:
    vars.5 -1;
    vars.4 vars.4 -1;
vars:
    [-53, 5, -1, 1, 0, -10];
"""

_SUBWORLD_CTRL_4 = """\
# Conditional branch on <= 0
start:
    vals.1 vals.0 le_branch;
    gt_msg -1;
    vals.2 vals.2 -1;
le_branch:
    le_msg.0 -1;
    le_msg.1 -1;
    le_msg.2 -1;
    vals.2 vals.2 -1;
gt_msg:
    "GT\\n";
le_msg:
    "LE\\n";
vals:
    [5, 8, 0];
"""

_MASS_CTRL_1 = """\
# Scoping rules: file scope, var local scope, and global
a = 1
global.g = 10

define foo()
    var a
    a = 4
    a + 1
end

define bar()
    a + global.g
end

print("foo=", foo(), "|bar=", bar(), "|")
println("done")
"""

_MASS_CTRL_2 = """\
# Classes, inheritance, and super()
class Rectangle
    define initialize(width, height)
        self.width = width
        self.height = height
    end

    define area()
        self.width * self.height
    end
end

class Square extends Rectangle
    define initialize(side)
        super(side, side)
    end
end

r = new Rectangle(3, 4)
s = new Square(5)
println(r.area(), s.area())
"""

_MASS_CTRL_3 = """\
# Loops (for in, for to step, while with continue/break) and objects/arrays
items = [1, 2, 3, 4]
sum = 0
for k in items
    sum = sum + k
end

odd_sum = 0
for k = 1 to 7 step 2
    odd_sum = odd_sum + k
end

i = 0
acc = 0
while i < 10
    i = i + 1
    if i == 3
        continue
    end
    if i == 6
        break
    end
    acc = acc + i
end

obj = { name = "Mass", score = sum + odd_sum + acc }
println(obj["name"] + ":" + obj.score)
"""

_MASS_CTRL_4 = """\
# First-class anonymous functions and recursion
make_mul = function(f)
    function(x)
        f * x
    end
end

define fact(n)
    if n <= 1
        return 1
    end
    n * fact(n - 1)
end

triple = make_mul(3)
println(triple(fact(4)))
"""

_VILV3_CTRL_1 = """\
// Complex types, constructors, and __print__ from README
func ReturnPlusOne(value::int): int {
    return value + 1;
}

type Player:{
    var Nom;

    ::Player(nom::str){
        Nom = nom
    }

    func __print__():{
        println("Player Name : ", Nom);
    }
}

func New_Player():{
    return new Player("Yxnn" + ReturnPlusOne(0))
}

func main(<args>): int{
    var player1 = New_Player()
    println(player1)
    return 0;
}
"""

_VILV3_CTRL_2 = """\
/* Conditionals and loops (while, for-c, for-in Vals) */
var nbr = 18;
if nbr < 18 :{
    println("under");
}
else if nbr == 18:{
    println("adult");
}
else:{
    println("older");
}

var out = "";
for i in Vals(0, 10, 2):
    out = out + i;
println(out);
"""

_VILV3_CTRL_3 = """\
// Lists, dictionaries, and lambda functions (lfunc)
var liste = [];
liste.append(1, 2, "ViL");
var d = {
    "chocolat": 1,
    "burger": 12,
};
lfunc doubleIt(x): x * 2;
println(liste[2], ":", d{"burger"}, ":", doubleIt(7));
"""

_VILV3_CTRL_4 = """\
// Recursion and type casts
func fib(n::int): int {
    if n <= 1 :{
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}

var x = @int(7);
println("fib=", fib(x));
"""

_BUDEGA_CTRL_1 = """\
// Funcoes, condicionais e escolha do README
peleja inteirinho maior_valor(um inteirinho de a, um inteirinho de b) {
    se_der (a > b) {
        devolve a;
    } se_num_der {
        devolve b;
    }
}

peleja inteirinho abrir_budega() {
    um inteirinho de maior = maior_valor(12, 27);
    escolhe_ai (maior) {
        causo 0:
            berra("zero\\n");
            desmantela;
        se_num_tiver:
            berra("maior=%d\\n", maior);
    }
    devolve 0;
}
"""

_BUDEGA_CTRL_2 = """\
/* Repeticoes: arrudeia, faz_ai, pra, arrocha, desmantela */
peleja inteirinho abrir_budega() {
    um inteirinho de s = 0;
    pra (um inteirinho de i = 0; i < 8; i = i + 1) {
        se_der (i == 3) {
            arrocha;
        }
        se_der (i == 6) {
            desmantela;
        }
        s = s + i;
    }
    um inteirinho de t = 0;
    faz_ai {
        t = t + 1;
    } arrudeia (t < 3);
    berra("s=%d,t=%d\\n", s, t);
    devolve 0;
}
"""

_BUDEGA_CTRL_3 = """\
// Vetores (ruma de), pra_cada e constantes (num_mexe)
peleja inteirinho abrir_budega() {
    num_mexe um inteirinho de base = 10;
    uma ruma de [3] inteirinho de notas = {7, 8, 10};
    um inteirinho de total = base;
    pra_cada (um inteirinho de nota em notas) {
        total = total + nota;
    }
    berra("total=%d\\n", total);
    devolve 0;
}
"""

_BUDEGA_CTRL_4 = """\
// Operadores logicos (emenda, implica, fresca, ai_dentro) e recursao
peleja inteirinho fat(um inteirinho de n) {
    se_der (n <= 1) {
        devolve 1;
    }
    devolve n * fat(n - 1);
}

peleja inteirinho abrir_budega() {
    uma apois de p = valendo;
    uma apois de q = nem;
    se_der ((p emenda (ai_dentro q)) emenda (q implica p) emenda (p fresca valendo)) {
        berra("ok:%d\\n", fat(5));
    }
    devolve 0;
}
"""

_CHIM_CTRL_1 = """\
// Basic types and string interpolation from README
S(name) "Alice".
I(age) 30.
F(pi) 3_14.
C(grade) 'A'.
Pr "Name: {name}, Age: {age}, Pi: {pi}, Grade: {grade}".
Es.
"""

_CHIM_CTRL_2 = """\
// Lists and conditional indexing
Li(nums) I(10, 20, 30).
Li(words) S("hello", "world").
Co(nums(1)=20) (Pr words(1)) (Pr "nope").
Es.
"""

_CHIM_CTRL_3 = """\
// Functions (Fe, Ru, Rn) with and without parens
Fe(greet, name) (Pr "Hello, {name}!").
Fe(getVersion) (Rn "1.0").
Ru greet "Alice".
Ru greet ("Bob").
Pr Ru getVersion.
Es.
"""

_CHIM_CTRL_4 = """\
// Multiple AND conditions and error branch not taken
I(a) 1.
I(b) 2.
Co(a=1,b=2) (Pr "both match") (Er(LogicError) "should not run").
Es.
"""


SPECS = {
    'subworld85008': (
        'subworld',
        'Subworld SUBLEQ-based esolang (.sw labels, A B C instructions, -1 I/O, negative strings, [data]) / QuickJS WASI',
        'https://github.com/andymac-2/subworld',
        [
            (_SUBWORLD_CTRL_1, 'Hello World!\n'),
            (_SUBWORLD_CTRL_2, '7\n'),
            (_SUBWORLD_CTRL_3, '54321\n'),
            (_SUBWORLD_CTRL_4, 'LE\n'),
        ],
        [
            'missing_label -1 -1;\n',
            '[1, 2]\n',
            '1;\n',
        ],
    ),
    'mass85008': (
        'Mass',
        'Mass dynamically-typed imperative & OOP language (define/function/end, var/global, class/extends/super, print/println) / CPython WASI',
        'https://github.com/ajlopez/Mass',
        [
            (_MASS_CTRL_1, 'foo=5|bar=11|done\n'),
            (_MASS_CTRL_2, '12\n25\n'),
            (_MASS_CTRL_3, 'Mass:38\n'),
            (_MASS_CTRL_4, '72\n'),
        ],
        [
            'if 1\nprintln("unclosed")\n',
            'println(no_such_var)\n',
            'x = 5\nx()\n',
        ],
    ),
    'vilv385008': (
        'ViLv3',
        'ViL imperative/OOP language (var ::type, @casts, func/lfunc/main, type/new/__print__, list/dict, println) / CPython WASI',
        'https://github.com/YxnnXriel/ViLv3',
        [
            (_VILV3_CTRL_1, 'Player Name : Yxnn1\n'),
            (_VILV3_CTRL_2, 'adult\n02468\n'),
            (_VILV3_CTRL_3, 'ViL:12:14\n'),
            (_VILV3_CTRL_4, 'fib=13\n'),
        ],
        [
            'println(missing_var);\n',
            'if 1 < 2 :{\n    println("unclosed");\n',
            'var p = new MissingType();\n',
        ],
    ),
    'budega85008': (
        'Budega-Esolang',
        'Budega Cearense-dialect C-inspired esolang (peleja/abrir_budega, inteirinho/apois/ruma de, se_der/escolhe_ai/pra/arrudeia, berra) / CPython WASI',
        'https://github.com/joaopb-dev/Budega-Esolang',
        [
            (_BUDEGA_CTRL_1, 'maior=27\n'),
            (_BUDEGA_CTRL_2, 's=12,t=3\n'),
            (_BUDEGA_CTRL_3, 'total=35\n'),
            (_BUDEGA_CTRL_4, 'ok:120\n'),
        ],
        [
            'peleja inteirinho abrir_budega() { num_mexe um inteirinho de x = 5; x = 6; devolve 0; }\n',
            'peleja inteirinho outro() { devolve 0; }\n',
            'peleja inteirinho abrir_budega() { berra("missing semi")\n devolve 0; }\n',
        ],
    ),
    'chim85008': (
        'Chimlang',
        'Chim periodic-table esolang (S/I/F/C, Li, Fe/Ru/Rn, Co, Er, Es, Pr with {var} interpolation, . terminator) / CPython WASI',
        'https://github.com/XdartMc/Chimlang',
        [
            (_CHIM_CTRL_1, 'Name: Alice, Age: 30, Pi: 3.14, Grade: A\n'),
            (_CHIM_CTRL_2, 'world\n'),
            (_CHIM_CTRL_3, 'Hello, Alice!\nHello, Bob!\n1.0\n'),
            (_CHIM_CTRL_4, 'both match\n'),
        ],
        [
            'Er(TypeError) "boom".\n',
            'Pr undefined_var.\n',
            'Pr "missing dot"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        if k == 'subworld85008':
            reg(k, 'qjs', ['--std', '--script', f'/tools/exp85008a_{k}.js'], tests, ref)
        else:
            reg(k, 'python', ['-B', '/tools/exp85008a.py', k], tests, ref)
