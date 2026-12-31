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


def _escape_lapl_double(s):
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


def emit_lapl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'display "' + _escape_lapl_double(left) + D + _escape_lapl_double(right) + '";\n'
    return _make_source(raw, prog, 'lapl88057')


wrap = {
    'lapl88057': emit_lapl,
}


# --- Positive controls & negative checks ---

_LAPL_CTRL_1 = """\
// Comments, explicit casting, string indexing/slicing, and display with lf/crlf
# Single-line hash comment
/* Multi-line comment */
#* Fancy multi-line comment *#
$value1 = "12";
$value2 = 2 * num $value1;
$text = "The result is " & str $value2;
$slice = "Hello!"[1, 5] & ":" & "LAPL"[0];
$math = (floor (1.7 ** 2) / 2) * 1 - ceil (8 + 7 % 3);
display $text " | " $slice " | " $math lf;
"""

_LAPL_CTRL_2 = """\
// Block scoping, var local declarations, and if/else branching
$a = 100;
{
    $n = 10;
    $a = 50;
    {
        var $a = 999;
        var $b;
        display $a ":" $b ":" $n "|";
    }
}
if $a == 50 and not ($a < 10) {
    display "outer=" $a;
} else {
    display "fail";
}
display lf;
"""

_LAPL_CTRL_3 = """\
// While loops with break and continue
$n = 0;
while $n < 12 {
    $n = $n + 1;
    if $n == 9 break;
    if $n % 2 == 0 continue;
    display $n ",";
}
display "done" lf;
"""

_LAPL_CTRL_4 = """\
// Recursive and single-statement functions using function-name return and break
fun fib($n)
{
    if $n <= 1 {
        $fib = $n;
        break;
    }
    $fib = fib($n - 1) + fib($n - 2);
}

fun triplicate($n) $triplicate = $n * 3;

display "fib7=" fib(7) " tri=" triplicate(14) lf;
exit;
display "unreachable" lf;
"""


SPECS = {
    'lapl88057': (
        'lapl',
        'LAPL dynamically-typed scripting language (// # /* */ #* *#, $var/var, { } block scope, num/str/bool, &/[/]/ceil/floor/num/str, display/lf/crlf, if/else, while/break/continue, fun, exit) / CPython WASI',
        'https://github.com/Lartu/lapl',
        [
            (_LAPL_CTRL_1, 'The result is 24 | ello!:L | -8\n'),
            (_LAPL_CTRL_2, '999:false:10|outer=50\n'),
            (_LAPL_CTRL_3, '1,3,5,7,done\n'),
            (_LAPL_CTRL_4, 'fib7=13 tri=42\n'),
        ],
        [
            'display "unterminated\n',
            '$x = 5 + "mixed";\ndisplay $x lf;\n',
            'display $missing lf;\n',
            'display 10 / 0 lf;\n',
            'exit 1;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88057a.py', k], tests, ref)
