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


def emit_dogesharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('DogeSharp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'many System\n\n'
        'much Program\n'
        '\tvery Main so void much static\n'
        '\t\twow "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    )
    return _make_source(raw, prog, 'dogesharp87016')


def emit_cythonic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'cythonic87016')


def emit_redzone(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'sprint("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'redzone87016')


wrap = {
    'dogesharp87016': emit_dogesharp,
    'cythonic87016': emit_cythonic,
    'redzone87016': emit_redzone,
}


# --- Positive controls & negative checks ---

_DOGE_CTRL_1 = """\
many System

much MyClass
\tvery MyClass many int x much public
\t\tdata so x;

\tsuch data so int much readonly

much Program
\tvery Main so void much static
\t\tsuch instance gimme MyClass many 42;
\t\twow instance.data;
"""

_DOGE_CTRL_2 = """\
// Constructor, mutable field update, and method return values
many System

much Counter
\tsuch val so int much public

\tvery Counter many int start much public
\t\tval so start;

\tvery AddAndGet so int many int delta much public
\t\tval so so maths val + delta;
\t\tamaze val;

much Program
\tvery Main so void much static
\t\tsuch c gimme Counter many 10;
\t\tsuch res plz c.AddAndGet many 7;
\t\twow res;
\t\twow plz c.AddAndGet many 5;
"""

_DOGE_CTRL_3 = """\
/* Multi-arg methods, static calls, and nested so maths */
many System

much MathBox
\tvery Combine so int many int a many int b many int c much static
\t\tamaze so maths (so maths a * b) + (so maths c % 5);

much Program
\tvery Main so void much static
\t\tsuch ans plz MathBox.Combine many 6 many 7 many 13;
\t\twow so maths "ans=" + ans;
"""

_DOGE_CTRL_4 = """\
many System

much Greeter
\tsuch prefix so string much readonly

\tvery Greeter many string p much public
\t\tprefix so p;

\tvery Greet so string many string who much public
\t\tamaze so maths prefix + (so maths " " + who);

much Program
\tvery Main so void much static
\t\tsuch g gimme Greeter many "Hello";
\t\tsuch msg plz g.Greet many "Doge";
\t\twow msg;
"""

_CYTH_CTRL_1 = """\
// Case-insensitive keywords, noise words, and compound operators
CONST int base = 10;
Var total = 0;
If at (base > 5 && total == 0) then {
    total += base * 3;
    total++;
} Else {
    total = -1;
}
PRINT("total=");
print(total);
print("\\n");
"""

_CYTH_CTRL_2 = """\
/* While loop with noise word 'its', lexical block shadowing, and string concat */
var x = 1;
var sum = 0;
while its (x <= 5) {
    sum += x;
    x++;
}
{
    var sum = 999;
    print("inner=" + sum + " ");
}
print("outer=" + sum + "\\n");
"""

_CYTH_CTRL_3 = """\
// For loop with break/continue and postfix decrement
int acc = 0;
for (int i = 1; i <= 8; i++) {
    if (i % 2 == 0) continue;
    if (i > 6) break;
    acc += i;
}
var n = 4;
var prev = n--;
print("acc=" + acc + " prev=" + prev + " n=" + n + "\\n");
"""

_CYTH_CTRL_4 = """\
// Precedence, scientific floats, boolean literals, and logical short-circuit
double f = 1.5e1;
bool ok = (2 + 3 * 4 == 14) && !(false || (f < 10.0));
if (ok) {
    print("ok=true val=");
    print(f - 2.5);
    print("\\n");
}
"""

_RED_CTRL_1 = """\
league nfl;
team nfl.hawks;
team nfl.lions;
player nfl.hawks.wilson;
player nfl.lions.stafford;
(* Trade players between teams and inspect rosters *)
trade {
    hawks.wilson with lions.stafford;
}
sprint("hawks=" + nfl.hawks + " lions=" + nfl.lions + "\\n");
"""

_RED_CTRL_2 = """\
// Conditionals: if / else if / else and arithmetic
let score = 21;
if (score > 28) {
    sprint("blowout\\n");
} else if (score == 21) {
    sprint("three touchdowns: " + (score / 7) + "\\n");
} else {
    sprint("low\\n");
}
"""

_RED_CTRL_3 = """\
// For loop accumulation and compound assignment
let total = 0;
for (let i = 1; i <= 4; i += 1) {
    total += i * i;
}
sprint("sum_sq=" + total + "\\n");
"""

_RED_CTRL_4 = """\
// Scoped player lookup and block scoping
league afc;
team afc.chiefs;
player afc.chiefs.mahomes;
let qb = afc.chiefs.mahomes;
let bonus = 6;
{
    let bonus = 10;
    sprint("qb=" + qb + " b=" + bonus + "\\n");
}
sprint("outer=" + bonus + "\\n");
"""


SPECS = {
    'dogesharp87016': (
        'DogeSharp',
        'D# .NET-inspired OOP/imperative language (many/much/very/such/so/gimme/plz/so maths/wow/amaze) / CPython WASI',
        'https://github.com/returnString/DogeSharp',
        [
            (_DOGE_CTRL_1, '42\n'),
            (_DOGE_CTRL_2, '17\n22\n'),
            (_DOGE_CTRL_3, 'ans=45\n'),
            (_DOGE_CTRL_4, 'Hello Doge\n'),
        ],
        [
            'many System\nmuch Helper\n\tvery Ping so void\n\t\twow "hi";\n',
            'many System\nmuch Box\n\tsuch id so int much readonly\n\tvery Box many int v\n\t\tid so v;\n\tvery Set so void many int v\n\t\tid so v;\nmuch Program\n\tvery Main so void much static\n\t\tsuch b gimme Box many 1;\n\t\tplz b.Set many 2;\n',
            'many System\nmuch Program\n\tvery Main so void much static\n\t\twow missing_var;\n',
        ],
    ),
    'cythonic87016': (
        'Cythonic',
        'Case-insensitive C#-inspired imperative language (var/const/dyn, if [at]..[then]..else, while [its], for, ++/--, print) / CPython WASI',
        'https://github.com/Kaeeyaaah/Cythonic',
        [
            (_CYTH_CTRL_1, 'total=31\n'),
            (_CYTH_CTRL_2, 'inner=999 outer=15\n'),
            (_CYTH_CTRL_3, 'acc=9 prev=4 n=3\n'),
            (_CYTH_CTRL_4, 'ok=true val=12.5\n'),
        ],
        [
            'const int x = 5;\nx = 6;\nprint(x);\n',
            'print(undeclared_ident);\n',
            '/* unterminated comment\nprint("bad");\n',
        ],
    ),
    'redzone87016': (
        'Redzone',
        'Fantasy-football DSL (league/team/player, trade..with, (* *) comments, let, if/else if/else, for, sprint) / CPython WASI',
        'https://github.com/vpr2569/Redzone',
        [
            (_RED_CTRL_1, 'hawks=stafford lions=wilson\n'),
            (_RED_CTRL_2, 'three touchdowns: 3\n'),
            (_RED_CTRL_3, 'sum_sq=30\n'),
            (_RED_CTRL_4, 'qb=chiefs.mahomes b=10\nouter=6\n'),
        ],
        [
            'league nfl;\nteam nfl.a;\ntrade { a.missing with a.other; }\n',
            'sprint(unknown_var);\n',
            '(* unterminated comment\nsprint("bad");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87016a.py', k], tests, ref)
