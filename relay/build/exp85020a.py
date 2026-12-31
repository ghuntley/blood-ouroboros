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
        elif c == '\0':
            out.append('\\0')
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


def emit_auctan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'auctan85020')


def emit_unicorn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" prints\n'
    return _make_source(raw, prog, 'unicorn85020')


def emit_meros(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('meros-minilang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'meros85020')


def emit_chlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'i64 main() {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'chlang85020')


wrap = {
    'auctan85020': emit_auctan,
    'unicorn85020': emit_unicorn,
    'meros85020': emit_meros,
    'chlang85020': emit_chlang,
}


# --- Positive controls ---

_AUCTAN_CTRL_1 = """\
// Basic Auctan example from README
favorite_food = "Biryani";
proc print_hello {
    print "Hello";
}
call print_hello;
print " " + favorite_food + " eater!\\n";
age = 18;
if (age > 17) {
    print "yes\\n";
} else {
    print "no\\n";
}
"""

_AUCTAN_CTRL_2 = """\
// Arithmetic, 1/0 boolean semantics, and else branch
a = 6 * 7 - 2;
b = (a == 40);
c = (a < 10);
print a + ":" + b + ":" + c + "\\n";
if (0) {
    print "fail\\n";
} else {
    print "ok\\n";
}
"""

_AUCTAN_CTRL_3 = """\
// Recursive proc computation (5! = 120)
n = 5;
acc = 1;
proc fact {
    if (n > 1) {
        acc = acc * n;
        n = n - 1;
        call fact;
    }
}
call fact;
print acc + "\\n";
"""

_UNICORN_CTRL_1 = """\
// Arithmetic auto-promotion, comparisons, and value-producing if/else
1 2.5 + printf
"\\n" prints
10 3 > if { 42 } else { 99 } printi
"\\n" prints
"""

_UNICORN_CTRL_2 = """\
// Mutable globals, word definition, and while loop (sum 1..5 = 15)
let mut i: int
let mut acc: int
1 ->i
0 ->acc
def step {
    acc i + ->acc
    i 1 + ->i
}
while { i 6 < } {
    step
}
acc printi
"\\n" prints
"""

_UNICORN_CTRL_3 = """\
// Multi-return function and polymorphic def word
def drop2 { drop drop }
func divmod(a: int, b: int): int, int {
    a b /
    a a b / b * -
}
17 5 divmod swap printi
":" prints
printi
"\\n" prints
1 2 3 drop2 printi
"\\n" prints
"""

_MEROS_CTRL_1 = """\
# Recursive factorial from README
FUNCTION factorial(n)
    IF n <= 1 THEN
        RETURN 1
    ENDIF
    RETURN n * factorial(n - 1)
ENDFUNCTION

PRINT "5! = " + STR(factorial(5))
"""

_MEROS_CTRL_2 = """\
# FOR..TO..STEP, CONTINUE, BREAK, ELSEIF, JOIN
SET items = []
FOR i = 10 TO 0 STEP -2
    IF i == 6 THEN
        CONTINUE
    ENDIF
    IF i == 2 THEN
        BREAK
    ENDIF
    PUSH(items, STR(i))
ENDFOR
PRINT JOIN(items, ",")
"""

_MEROS_CTRL_3 = """\
# Reference-shared lists, 1-based SUBSTR, banker's ROUND, case insensitivity
set a = [10, 20]
set b = a
set b[1] = 99
print STR(a[1]) + ":" + SUBSTR(UPPER("abcdef"), 2, 3) + ":" + STR(ROUND(2.5))
"""

_CHLANG_CTRL_1 = """\
// Fibonacci recursion from README
i64 fib(i64 n) {
    if (n <= 1)
        return n;
    return fib(n - 1) + fib(n - 2);
}

i64 main() {
    printf("fib(10) = %d\\n", fib(10));
    return 0;
}
"""

_CHLANG_CTRL_2 = """\
// Factorial while-loop from README
i64 fact(i64 n) {
    if (n <= 0)
        return 0;
    i64 result = 1;
    i64 i = 2;
    while (i <= n) {
        result = result * i;
        i = i + 1;
    }
    return result;
}

i64 main() {
    printf("fact(10) = %d\\n", fact(10));
    return 0;
}
"""

_CHLANG_CTRL_3 = """\
/* Block comments, bool type, else branch, and modulo */
i64 main() {
    bool ok = (17 % 5) == 2;
    if (ok && !false) {
        printf("ok:%d\\n", 17 / 5);
    } else {
        printf("bad\\n");
    }
    return 0;
}
"""


SPECS = {
    'auctan85020': (
        'Auctan',
        'Imperative hobby language (print, vars, string/int +, proc/call, if/else, 1/0 truthiness) / CPython WASI',
        'https://github.com/vs-123/Auctan',
        [
            (_AUCTAN_CTRL_1, 'Hello Biryani eater!\nyes\n'),
            (_AUCTAN_CTRL_2, '40:1:0\nok\n'),
            (_AUCTAN_CTRL_3, '120\n'),
            (emit_auctan('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            'print missing_var;\n',
            'call undefined_proc;\n',
            'x = 1\n',
            'print "unterminated;\n',
        ],
    ),
    'unicorn85020': (
        'Unicorn',
        'Statically stack-effect type-checked concatenative language (int/float/string, dup/drop/swap/over, printi/printf/prints, if/else, while, def, let/mut, multi-return func) / CPython WASI',
        'https://github.com/DSparksUni/Unicorn',
        [
            (_UNICORN_CTRL_1, '3.5\n42\n'),
            (_UNICORN_CTRL_2, '15\n'),
            (_UNICORN_CTRL_3, '3:2\n1\n'),
            (emit_unicorn('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            'let x: int 5 ->x\n',
            '42 prints\n',
            '1 if { 42 }\n',
            'def outer { def inner { 1 } }\n',
        ],
    ),
    'meros85020': (
        'meros-minilang',
        'merOS MiniLang case-insensitive imperative/functional language (SET/=, reference lists, PRINT/INPUT, IF/ELSEIF/ELSE, WHILE, FOR/STEP, BREAK/CONTINUE, FUNCTION/RETURN, built-ins) / CPython WASI',
        'https://github.com/merOSDevelopers/meros-minilang',
        [
            (_MEROS_CTRL_1, '5! = 120\n'),
            (_MEROS_CTRL_2, '10,8,4\n'),
            (_MEROS_CTRL_3, '99:BCD:2\n'),
            (emit_meros('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'PRINT "x=" + 5\n',
            'IF 1 == 1 THEN\nPRINT "unclosed"\n',
            'BREAK\n',
            'PRINT undefined_var\n',
        ],
    ),
    'chlang85020': (
        'chlang',
        'Statically-typed C-style language (i64/f64/bool/void, strict type checking, functions/recursion, if/else, while, return, printf) / CPython WASI',
        'https://github.com/VukGr/chlang',
        [
            (_CHLANG_CTRL_1, 'fib(10) = 55\n'),
            (_CHLANG_CTRL_2, 'fact(10) = 3628800\n'),
            (_CHLANG_CTRL_3, 'ok:3\n'),
            (emit_chlang('a"b\\c%d\ne\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c%d\ne\nZ'),
        ],
        [
            'i64 main() { i64 x = "hello"; return 0; }\n',
            'i64 f() { return 1; }\n',
            'i64 add(i64 a, i64 b) { return a + b; } i64 main() { return add(1); }\n',
            'i64 main() { printf("%d\\n", nope); return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85020a.py', k], tests, ref)
