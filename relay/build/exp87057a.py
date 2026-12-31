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


def emit_mfz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'mfz87057')


def emit_titik2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "p('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    return _make_source(raw, prog, 'titik87057')


def emit_bonita(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Bonita PRINT wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'bonita87057')


def emit_bisayapp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'IPAKITA: "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'bisayapp87057')


def emit_lyx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Lyx PrintLn wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main(): int64 {\n'
        '    PrintLn("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lyx87057')


wrap = {
    'mfz87057': emit_mfz,
    'titik87057': emit_titik2,
    'bonita87057': emit_bonita,
    'bisayapp87057': emit_bisayapp,
    'lyx87057': emit_lyx,
}


# --- Positive controls & negative checks ---

_MFZ_CTRL_1 = """\
// Types, string concatenation, print vs println, and block comment
/* multi-line
   comment */
int x = 42;
float pi = 3.25;
print("val=");
println(x);
println("Hello" + ", " + "World!");
println("pi=" + pi);
"""

_MFZ_CTRL_2 = """\
// Recursion and global variable access
int counter = 10;

int factorial(int n) {
    if (n <= 1) { return 1; }
    return n * factorial(n - 1);
}

void bump(int amount) {
    counter = counter + amount;
}

bump(5);
println(factorial(7));
println(counter);
"""

_MFZ_CTRL_3 = """\
// Control flow: if/else, while, for, logical and modulo operators
int acc = 0;
int i = 0;
while (i < 6) {
    if (i % 2 == 0 && i != 0) {
        acc = acc + i;
    } else {
        acc = acc + 1;
    }
    i = i + 1;
}
for (int j = 0; j < 4; j = j + 1) {
    if (j == 2 || !(j < 1)) {
        acc = acc + j;
    }
}
println(acc);
"""

_MFZ_CTRL_4 = """\
// Built-ins: sqrt, abs, int, float
int a = abs(-19);
float r = sqrt(81);
int whole = int(3.9);
float fl = float(7);
println(a);
println(whole);
println(int(r));
println(fl + 0.5);
"""

_TITIK_CTRL_1 = r"""^
    Multiline comment
    Hello World style from README
^
floatVariable = 25.55
strVariable = "Mabuhay " + 'Ka' # concatenation

fd hello_world(var)
    intVariable = 0
    if (var == 'Mabuhay Ka')
        fl (0, 3)
            intVariable = intVariable + 1
            sc(intVariable)
            p(var + '\n')
            zzz(10)
        lf
        sc(0)
    el
        p('Not Mabuhay Ka')
    fi
df

hello_world(strVariable)
p("f=" + floatVariable + '\n')
"""

_TITIK_CTRL_2 = r"""# Else branch, nested loops, arithmetic, and comparisons
fd classify(n)
    if (n >= 10 && n != 15)
        p('big\n')
    el
        p('small\n')
    fi
df

classify(12)
classify(15)
total = 0
fl (0, 3)
    fl (0, 2)
        total = total + 5
    lf
lf
p('total=' + (total - 3) + ' rem=' + (total % 7) + '\n')
"""

_TITIK_CTRL_3 = r"""# Recursive function with return
fd fact(n)
    if (n <= 1)
        return 1
    fi
    return n * fact(n - 1)
df

p("fact=" + fact(6) + "\n")
"""

_TITIK_CTRL_4 = r"""# Escapes and mixed quotes
a = "line1\t\"q\"\n"
b = 'line2\\\'ok\'\n'
p(a + b)
"""

_BONITA_CTRL_1 = """\
# Variables, arithmetic, and string builtins (Examples 1 & 4)
SET x 5
SET y 3
ADD x y total
PRINT total
SUB total 2 diff
MUL diff 4 prod
MOD prod 7 rem
PRINT rem
SET word "wow"
LEN word size
PRINT size
CHAR word 1 middle
PRINT middle
CONCAT "hi-" word joined
PRINT joined
"""

_BONITA_CTRL_2 = """\
# WHILE loop countdown (Example 3)
SET count 3
WHILE count > 0
PRINT count
SUB count 1 count
END
"""

_BONITA_CTRL_3 = """\
# Nested IF inside WHILE loop computing sum of odds
SET i 1
SET sum 0
WHILE i <= 6
MOD i 2 r
IF r != 0
ADD sum i sum
END
ADD i 1 i
END
PRINT sum
"""

_BONITA_CTRL_4 = r"""# String equality and escape sequences
SET tag "alpha"
IF tag == "alpha"
PRINT "matched:\"ok\"\tend"
END
IF tag != "beta"
PRINT "not-beta"
END
"""

_BISAYAPP_CTRL_1 = """\
// Variable declaration, IPAKITA, &, $, and [] char literals
mugna x = 1, y = 2;
mugna msg = "sum=" & (x + y) & " ch=" & [Z];
IPAKITA: msg & $;
IPAKITA: "Hello World" & $;
"""

_BISAYAPP_CTRL_2 = """\
// KUNG / KUNG DILI / KUNG WALA PUNDOK conditionals and OO/DILI booleans
mugna score = 75;
mugna pass = OO;
mugna fail = DILI;
KUNG (pass && !fail && score >= 90) PUNDOK {
    IPAKITA: "A" & $;
} KUNG DILI (score >= 70) PUNDOK {
    IPAKITA: "B" & $;
} KUNG WALA PUNDOK {
    IPAKITA: "C" & $;
}
"""

_BISAYAPP_CTRL_3 = """\
// MINTRAS while loop and ALANG SA for loop
mugna total = 0;
mugna k = 1;
MINTRAS (k <= 4) PUNDOK {
    total = total + k;
    k++;
}
ALANG SA (mugna i = 0; i < 3; i++) PUNDOK {
    total = total + i;
}
IPAKITA: "total=" & total & $;
"""

_BISAYAPP_CTRL_4 = """\
// Lexical block scoping, unary minus, and division
mugna a = 10;
{
    mugna a = 99;
    IPAKITA: "inner=" & a & $;
}
IPAKITA: "outer=" & (-a + 25 / 5) & $;
"""

_LYX_CTRL_1 = """\
// Hello World, variables, constants, and comments
con MaxValue: int64 := 100;

fn main(): int64 {
    var counter: int64 := 42;
    PrintLn("Hello, World!");
    PrintLn(counter + MaxValue);
    return 0;
}
"""

_LYX_CTRL_2 = """\
// Nullable coalescing, pipe-forward operator, and dim/utype
dim Length;
utype Meter : f64 [Length];

fn appendTag(s: pchar, tag: pchar): pchar {
    return s + ":" + tag;
}

fn main(): int64 {
    var ptr: pchar?;
    var fallback := ptr ?? "  LyX Lang  ";
    var cleaned := fallback |> trim() |> toLower() |> appendTag("ok");
    PrintLn(cleaned);
    return 0;
}
"""

_LYX_CTRL_3 = """\
// Match arms and recursive function
fn fib(n: int64): int64 {
    match n {
        0 => return 0;
        1 => return 1;
        _ => return fib(n - 1) + fib(n - 2);
    }
}

fn main(): int64 {
    var status: int64 := 200;
    match status {
        200 => PrintLn("OK");
        404 => PrintLn("Not found");
        _ => PrintLn("Other");
    }
    PrintLn(fib(8));
    return 0;
}
"""

_LYX_CTRL_4 = """\
// Classes, inheritance, structs, and @capabilities annotation
type Animal = class {
    virtual fn Speak(): void;
};

type Dog = class : Animal {
    override fn Speak(): void {
        PrintLn("Woof");
    }
};

flat struct Packet {
    id: uint32;
    flags: uint16;
}

packed struct Register {
    enabled at(0): bool;
    mode at(1): uint8;
}

@capabilities([fs.read])
fn main(): int64 {
    var d := Dog();
    d.Speak();
    var pkt := Packet(7, 3);
    PrintLn(pkt.id * 10 + pkt.flags);
    return 0;
}
"""


SPECS = {
    'mfz87057': (
        'mfz-lang',
        'MFZ C-like interpreted language (int/float/void/strings, + concat, if/else/while/for, recursive functions, globals, print/println/sqrt/abs/int/float, // and /* */) / CPython WASI',
        'https://github.com/mfzorlu/mfz-lang',
        [
            (_MFZ_CTRL_1, 'val=42\nHello, World!\npi=3.25\n'),
            (_MFZ_CTRL_2, '5040\n15\n'),
            (_MFZ_CTRL_3, '16\n'),
            (_MFZ_CTRL_4, '19\n3\n9\n7.5\n'),
        ],
        [
            'println(missing_var);\n',
            'int x = 10 / 0;\n',
            'println("unterminated\n',
        ],
    ),
    'titik87057': (
        'titik2',
        'Titik Go-hosted interpreted language (int/float/str, + concat, fd..df functions, if..el..fi, fl..lf loops, p/sc/zzz, # and ^..^ comments) / CPython WASI',
        'https://github.com/six519/titik2',
        [
            (_TITIK_CTRL_1, 'Mabuhay Ka\nMabuhay Ka\nMabuhay Ka\nf=25.55\n'),
            (_TITIK_CTRL_2, 'big\nsmall\ntotal=27 rem=2\n'),
            (_TITIK_CTRL_3, 'fact=720\n'),
            (_TITIK_CTRL_4, 'line1\t"q"\nline2\\\'ok\'\n'),
        ],
        [
            'p(undefined_var)\n',
            'if (1 == 1)\np("unclosed")\n',
            'p("unterminated)\n',
        ],
    ),
    'bonita87057': (
        'Bonita',
        'Bonita line-oriented interpreted language (SET/PRINT/INPUT/ADD/SUB/MUL/MOD/LEN/CHAR/CONCAT/IF/WHILE/END, # comments) / CPython WASI',
        'https://github.com/BonheurM/Bonita',
        [
            (_BONITA_CTRL_1, '8\n3\n3\no\nhi-wow\n'),
            (_BONITA_CTRL_2, '3\n2\n1\n'),
            (_BONITA_CTRL_3, '9\n'),
            (_BONITA_CTRL_4, 'matched:"ok"\tend\nnot-beta\n'),
        ],
        [
            'UNKNOWN 1 2\n',
            'MOD 5 0 x\n',
            'IF 1 == 1\nPRINT 42\n',
        ],
    ),
    'bisayapp87057': (
        'BisayaPlusPlus-CS322',
        'Bisaya++ interpreted language (mugna, IPAKITA:, &, $, [] char literals, OO/DILI, KUNG/KUNG DILI/KUNG WALA PUNDOK, MINTRAS, ALANG SA, {} scopes, // comments) / CPython WASI',
        'https://github.com/MeepMe3p/BisayaPlusPlus-CS322',
        [
            (_BISAYAPP_CTRL_1, 'sum=3 ch=Z\nHello World\n'),
            (_BISAYAPP_CTRL_2, 'B\n'),
            (_BISAYAPP_CTRL_3, 'total=13\n'),
            (_BISAYAPP_CTRL_4, 'inner=99\nouter=-5\n'),
        ],
        [
            'IPAKITA: unknown_ident;\n',
            'mugna x = 5 / 0;\n',
            'KUNG (OO) PUNDOK {\nIPAKITA: "unclosed";\n',
        ],
    ),
    'lyx87057': (
        'LyX-Compiler',
        'Lyx statically-typed systems language (fn/return, var/con :=, ?? coalescing, |> pipe, match arms, class/virtual/override, flat/packed struct, dim/utype, @capabilities, PrintLn) / CPython WASI',
        'https://github.com/SEOLizer/LyX-Compiler',
        [
            (_LYX_CTRL_1, 'Hello, World!\n142\n'),
            (_LYX_CTRL_2, 'lyx lang:ok\n'),
            (_LYX_CTRL_3, 'OK\n21\n'),
            (_LYX_CTRL_4, 'Woof\n73\n'),
        ],
        [
            'fn helper(): void { PrintLn("no main"); }\n',
            'fn main(): int64 { PrintLn(missing); return 0; }\n',
            'fn main(): int64 { return 1; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87057a.py', k], tests, ref)
