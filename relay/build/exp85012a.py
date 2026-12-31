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


def emit_voidknee(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'inteirao principal() {\n'
        '    mostraAi("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    retorna 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'voidknee85012')


def emit_xscripth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('XScripTH wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'xscripth85012')


def emit_treason(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Treason wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'announce "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'treason85012')


def emit_blub(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    lines = []
    ln = 10
    buf = []
    for ch in raw:
        if ch == '"':
            if buf:
                lines.append(f'{ln} PR "' + ''.join(buf) + '"')
                ln += 10
                buf.clear()
            lines.append(f'{ln} PC 34')
            ln += 10
        elif ch == '\n':
            if buf:
                lines.append(f'{ln} PR "' + ''.join(buf) + '"')
                ln += 10
                buf.clear()
            lines.append(f'{ln} PC 10')
            ln += 10
        elif ch == '\r':
            if buf:
                lines.append(f'{ln} PR "' + ''.join(buf) + '"')
                ln += 10
                buf.clear()
            lines.append(f'{ln} PC 13')
            ln += 10
        else:
            buf.append(ch)
    if buf:
        lines.append(f'{ln} PR "' + ''.join(buf) + '"')
        ln += 10
    lines.append(f'{ln} EN')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'blub85012')


wrap = {
    'voidknee85012': emit_voidknee,
    'xscripth85012': emit_xscripth,
    'treason85012': emit_treason,
    'blub85012': emit_blub,
}


# --- Positive controls & negative checks ---

_VOIDKNEE_CTRL_1 = """\
// V3 recursion, sejoelho/outracoisa, and principal()
inteirao fatorial(inteirao n) {
    sejoelho (n <= 1) {
        retorna 1;
    } outracoisa {
        retorna n * fatorial(n - 1);
    }
}

inteirao principal() {
    inteirao x;
    x = 2 + 3 * 4;
    mostraAi("Resultado = ", x, "|fat=", fatorial(5), "\\n");
    retorna 0;
}
"""

_VOIDKNEE_CTRL_2 = """\
/* V2/V3 casting, loops (enquantoDoi / praCada), and booleans */
inteirao principal() {
    flutuante y = 3.5;
    dobradura z = (dobradura) y * 2;
    inteirao x = (inteirao) z;
    verdadeQueDoi ok = verdadeiro && !(falso);
    inteirao soma = 0;
    praCada (inteirao i = 1; i <= x; i = i + 1) {
        soma = soma + i;
    }
    inteirao c = 3;
    enquantoDoi (c > 0) {
        mostraAi(c);
        c = c - 1;
    }
    mostraAi("|soma=" + soma + "|ok=" + ok + "\\n");
    retorna 0;
}
"""

_VOIDKNEE_CTRL_3 = """\
/// Arrays, dorzinha char, and nested conditionals
inteirao principal() {
    inteirao v[4];
    v[0] = 10;
    v[1] = 25;
    v[2] = 40;
    v[3] = 5;
    inteirao total = 0;
    praCada (inteirao k = 0; k < 4; k++) {
        sejoelho (v[k] >= 20) {
            total = total + v[k];
        } outracoisa {
            total = total + 1;
        }
    }
    dorzinha tag = 'K';
    mostraAi(tag, ":", total, "\\n");
    retorna 0;
}
"""

_VOIDKNEE_CTRL_4 = """\
inteirao fib(inteirao n) {
    sejoelho (n < 2) {
        retorna n;
    }
    retorna fib(n - 1) + fib(n - 2);
}

inteirao principal() {
    mostraAi(fib(6), ",", fib(7), ",", fib(8), "\\n");
    retorna 0;
}
"""

_XSCRIPTH_CTRL_1 = """\
// Variables, command nesting, and explicit casts
var $message, "Hello";
var $size, length $message; ;
print $message;
set $message, "Goodbye";
print $message;
print (string ($size + 5));
"""

_XSCRIPTH_CTRL_2 = """\
/* Functions with typed params, recursion/loops, and blocks */
func "greet_user", {
    param $name, "string";
    param $count, "int";
    print ($name + ":" + (string $count));
};

@greet_user "Alice", (2 + 3 * 4);

if (1 == 1), {
    print "Condition met!";
};

if { return true; }, print "Inline block ok"; ;
"""

_XSCRIPTH_CTRL_3 = """\
// While loop, typed numeric literals, and boolean logic
var $n, 4;
var $acc, 1;
while ($n > 1), {
    set $acc, ($acc * $n);
    set $n, ($n - 1);
};
print (string $acc);

var $flag, true;
if ($flag && !false), {
    var $d, 3.5d;
    print (string ($d + 1.5d));
};
"""

_XSCRIPTH_CTRL_4 = """\
// Char, long, decimal literals and explicit conversions
var $ch, 'Z';
var $lg, 100L;
var $dec, 2.25m;
print $ch;
print (string ($lg + (long 25)));
print (string ($dec + 1.75m));
"""

_TREASON_CTRL_1 = """\
[ Basic arithmetic, conditionals, and comments ]
treasury = 5000;
tax = 700;
remaining = treasury - tax;
announce remaining;

whether remaining > 1000:
\tannounce "The kingdom survives.";
only under extreme circumstances:
\tannounce "We're doomed.";
"""

_TREASON_CTRL_2 = """\
[ Schemes, recursion, and tab-indented blocks ]
scheme fact(n):
\twhether n <= 1:
\t\tyield 1;
\tonly under extreme circumstances:
\t\tyield n * fact(n - 1);

announce fact(5);
announce fact(6);
"""

_TREASON_CTRL_3 = """\
[ Collections, iterate through, and enclosing-scope assignment ]
suspects = {"Alice", "Bob", "Carol"};
count = 0;

iterate through suspects as suspect:
\tcount = count + 1;
\tannounce suspect;

announce count;
"""

_TREASON_CTRL_4 = """\
[ While loop (as long as) and comparisons ]
k = 1;
total = 0;
as long as k <= 5:
\ttotal = total + k * 2;
\tk = k + 1;

announce total;
announce 5 > 3;
announce 5 == 4;
"""

_BLUB_CTRL_1 = """\
10 RE Fibonacci sequence in BLuB
20LEa1
30 LE b 2
40 LE g 0
50 M+cab
60 PRa
61 PR" "
70 LE ab
80 LE bc
90 MI g
91 G< 50 g 7
100 PL
110 EN
"""

_BLUB_CTRL_2 = """\
10 RE Subroutines via C<, C>, C=, and CR
20 LE a 8
30 PR "Value "
40 PR a
50 C< 1000 a 10
60 C> 2000 a 10
70 C= 3000 a 10
80 MI a
90 G< 30 a 12
100 PL "Done."
110 EN
1000 PL " is less than 10"
1010 CR
2000 PL " is greater than 10"
2010 CR
3000 PL " is, in fact, 10"
3010 CR
"""

_BLUB_CTRL_3 = """\
10 RE Bitwise ops, ASCII conversion, and ON..CA dispatch
20 LE a 5
30 M< a 2
40 M| a 3
50 M& a 15
60 PL a
70 LE n 55
80 AS m n
90 PL m
100 LE g 1
110 ON g CA 500 600 700
120 EN
500 PL "Zero"
510 CR
600 PL "One"
610 CR
700 PL "Two"
710 CR
"""

_BLUB_CTRL_4 = """\
10 RE EEPROM/RAM peek-poke and IF..GO conditionals
20 EO 100 66 76 65
30 EE a 100
40 EE b 101
50 EE c 102
60 PC a
70 PC b
80 PC c
90 PC 10
100 LE g 0
110 MI g
120 IF g < 4 GO 110
130 PL g
140 EN
"""


SPECS = {
    'voidknee85012': (
        'voidknee',
        'VoidKnee statically-typed Portuguese-keyword language (inteirao/flutuante/dobradura/verdadeQueDoi/dorzinha/dorzona, sejoelho/outracoisa, enquantoDoi, praCada, casts, principal/retorna, mostraAi) / CPython WASI',
        'https://github.com/Igorpcferreira/voidknee',
        [
            (_VOIDKNEE_CTRL_1, 'Resultado = 14|fat=120\n'),
            (_VOIDKNEE_CTRL_2, '321|soma=28|ok=1\n'),
            (_VOIDKNEE_CTRL_3, 'K:67\n'),
            (_VOIDKNEE_CTRL_4, '8,13,21\n'),
        ],
        [
            'inteirao helper() { retorna 1; }\n',
            'inteirao principal() { inteirao x = "oops"; mostraAi(x); retorna 0; }\n',
            'inteirao principal() { mostraAi(nao_existe); retorna 0; }\n',
        ],
    ),
    'xscripth85012': (
        'XScripTH',
        'XScripTH command-based strongly-typed scripting language (var/set/$x, typed literals, explicit casts, nested command args, func/@call/param, if/while, print) / CPython WASI',
        'https://github.com/XSilverTH/XScripTH',
        [
            (_XSCRIPTH_CTRL_1, 'Hello\nGoodbye\n10\n'),
            (_XSCRIPTH_CTRL_2, 'Alice:14\nCondition met!\nInline block ok\n'),
            (_XSCRIPTH_CTRL_3, '24\n5\n'),
            (_XSCRIPTH_CTRL_4, 'Z\n125\n4.00\n'),
        ],
        [
            'print ("a" + 5);\n',
            'if 123, { print "bad"; };\n',
            'print $missing;\n',
        ],
    ),
    'treason85012': (
        'Treason',
        'Treason imperative language (.tr, tab-only indentation, [...] comments, announce, whether/only under extreme circumstances, as long as, iterate through..as, scheme/yield) / CPython WASI',
        'https://github.com/avaniiiiiii/Treason',
        [
            (_TREASON_CTRL_1, '4300\nThe kingdom survives.\n'),
            (_TREASON_CTRL_2, '120\n720\n'),
            (_TREASON_CTRL_3, 'Alice\nBob\nCarol\n3\n'),
            (_TREASON_CTRL_4, '30\ntrue\nfalse\n'),
        ],
        [
            'announce 5 + true;\n',
            'whether true:\n    announce "spaces not allowed";\n',
            'announce undefined_treasury;\n',
        ],
    ),
    'blub85012': (
        'BLuB',
        'BLuB line-numbered BASIC/ASM-inspired language (RE/EN/PR/PL/PC/LE/AS/PE/PO/EE/EO/M+-*/MI/MD/M<>&|!/IF-GO|CA/ON-GO|CA/GO/G<>=/CA/C<>=/CR, 26 vars a..z, compact syntax) / CPython WASI',
        'https://github.com/BleuLlama/BLuB',
        [
            (_BLUB_CTRL_1, '1 2 3 5 8 13 21 \n'),
            (_BLUB_CTRL_2, 'Value 8 is less than 10\nValue 9 is less than 10\nValue 10 is, in fact, 10\nValue 11 is greater than 10\nDone.\n'),
            (_BLUB_CTRL_3, '7\n7\nOne\n'),
            (_BLUB_CTRL_4, 'BLA\n4\n'),
        ],
        [
            '10 GO 9999\n20 EN\n',
            '10 ZZ 42\n20 EN\n',
            '10 M/ a 10 0\n20 EN\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85012a.py', k], tests, ref)
