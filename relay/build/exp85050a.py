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


def emit_ecem2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ecem2 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'import <io>\nprint("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'ecem285050')


def emit_beni(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('beni_compiler wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'schreibe "' + _escape_c_double(left) + D + _escape_c_double(right) + '"!\n'
    return _make_source(raw, prog, 'beni85050')


def emit_concat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'concat85050')


def emit_aurela(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('aurela wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'module main\n'
        'use io\n\n'
        'fn main()\n'
        '    io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'aurela85050')


wrap = {
    'ecem285050': emit_ecem2,
    'beni85050': emit_beni,
    'concat85050': emit_concat,
    'aurela85050': emit_aurela,
}


# --- Positive controls & negative checks ---

_ECEM2_CTRL_1 = """\
// Functions, block shadowing, and check/fail
import <io>

ft greet(string name) -> void {
    print("Hello, " + name)
}

let x = 10
check x > 5 {
    let x = 20
    print(x)
}
greet("World")
print(x)
"""

_ECEM2_CTRL_2 = """\
// Loops (during + fail) and check/fail-check chain
import <io>

let i = 0
during i < 3 {
    print("Count: ", i)
    i = i + 1
} fail {
    print("never")
}

let score = 85
check score >= 90 {
    print("Grade A")
} fail check score >= 80 {
    print("Grade B")
} fail {
    print("Grade F")
}

during i < 3 {
    print("unreachable")
} fail {
    print("did not run")
}
"""

_ECEM2_CTRL_3 = """\
// <string> and <math> standard library modules + string properties/methods
import <io>
import <string>
import <math>

let text = "Hello World"
print(to_string(text.len) + ":" + text.upper() + ":" + text.lower())
print(starts_with("hello", "he") && ends_with("world", "ld") && contains("test", "es"))
print(sqrt(16) + pow(2, 3) + max(1, 5, 2, 8, 3) + min(4, 2, 9))
"""

_ECEM2_CTRL_4 = """\
// Recursive function and boolean operators
import <io>

ft fact(int n) -> int {
    check n <= 1 {
        return 1
    } fail {
        return n * fact(n - 1)
    }
}

let ok = true
let done = false
check (ok || done) && !done {
    print(fact(6))
}
"""

_BENI_CTRL_1 = """\
# Variables, arithmetic, and output
merke ganzzahl nummer!
setze nummer auf 3!
setze nummer auf 3 * nummer!
merke text bla als "bla"!
merke boolsch ja als wahr!
schreibe bla ":" nummer ":" ja!
"""

_BENI_CTRL_2 = """\
# Fibonacci loop from README
merke ganzzahl nums als 6!
merke ganzzahl a als 0!
merke ganzzahl b als 1!
merke ganzzahl c!

solange nums groesser 0 mach
    schreibe a!
    setze c auf a plus b!
    setze a auf b!
    setze b auf c!
    setze nums auf nums minus 1!
ok
"""

_BENI_CTRL_3 = """\
# Conditional falls / sonst mach and modulo
merke ganzzahl zahl als 7!
falls zahl modulo 2 gleich 0 mach
    schreibe "gerade"!
sonst mach
    schreibe "ungerade"!
ok
"""

_BENI_CTRL_4 = """\
# Function definition and calls with gib 0!
definiere hallo von text name zu nichts als
    schreibe "Hallo. Wie geht's, " name "?"!
ok

hallo von "Peter"!
hallo von "Heinz"!
gib 0!
"""

_CONCAT_CTRL_1 = """\
# Stack operations, arithmetic, and ifelse from README
#| basic stack demo
1 2 3 + swap pop
5 3 > [
  "5>3:" print
] [
  "5<=3:" print
] ifelse
print
"""

_CONCAT_CTRL_2 = """\
# Quotations, eval, sip, and dip
4 [3 +] eval print
"|" print
10 [2 *] sip + print
"|" print
5 6 [1 +] dip + print
"""

_CONCAT_CTRL_3 = """\
# Dictionary definitions (def / getdef) and escaped identifiers
[ dup * ] \\square def
[ 1 + ] \\inc def
5 square inc print
"|" print
7 \\inc getdef eval print
"""

_CONCAT_CTRL_4 = """\
# Looping via dup + eval + ifelse (sum 1..5)
[
  dup 0 > [
    swap over +
    swap 1 -
    \\sumloop eval
  ] [
    pop
  ] ifelse
] \\sumloop def
0 5 sumloop print
"""

_AURELA_CTRL_1 = """\
module main
use io

fn fib(n: int) -> int
    if n < 2
        return n
    return fib(n - 1) + fib(n - 2)

fn main()
    n := 10
    io.print(fib(n))
"""

_AURELA_CTRL_2 = """\
module main
use io

fn double(x: int) -> int
    return x * 2

fn add(a: int, b: int) -> int
    return a + b

fn main()
    res := 5 |> double |> add(3)
    io.print($"val={res} tag={:ok}")
"""

_AURELA_CTRL_3 = """\
module main
use io

fn classify(x: int) -> string
    if x < 0
        return "neg"
    else
        if x == 0
            return "zero"
        else
            return "pos"

fn main()
    io.print(classify(-3))
    io.print(classify(0))
    io.print(classify(7))
"""

_AURELA_CTRL_4 = """\
module main
use io

fn main()
    a := 17
    b := 5
    q := a / b
    r := a % b
    io.print($"q={q},r={r}")
"""


SPECS = {
    'ecem285050': (
        'ecem2',
        'ecem2 statically-typed Python-inspired language (import <io>/<string>/<math>, ft, let, check/fail, during/fail, print) / CPython WASI',
        'https://github.com/XielQs/ecem2',
        [
            (_ECEM2_CTRL_1, '20\nHello, World\n10\n'),
            (_ECEM2_CTRL_2, 'Count: 0\nCount: 1\nCount: 2\nGrade B\ndid not run\n'),
            (_ECEM2_CTRL_3, '11:HELLO WORLD:hello world\ntrue\n22\n'),
            (_ECEM2_CTRL_4, '720\n'),
        ],
        [
            'print("missing import")\n',
            'import <io>\nlet x = 5\nx = "wrong"\n',
            'import <io>\nprint(undefined_var)\n',
        ],
    ),
    'beni85050': (
        'beni_compiler',
        'BENI German-keyword imperative language (merke/als, setze/auf, schreibe, solange/falls/sonst/mach/ok, definiere/von/zu/als, gib) / CPython WASI',
        'https://github.com/no-pizza-hawaii/beni_compiler',
        [
            (_BENI_CTRL_1, 'bla:9:wahr\n'),
            (_BENI_CTRL_2, '0\n1\n1\n2\n3\n5\n'),
            (_BENI_CTRL_3, 'ungerade\n'),
            (_BENI_CTRL_4, "Hallo. Wie geht's, Peter?\nHallo. Wie geht's, Heinz?\n"),
        ],
        [
            'schreibe fehlt!\n',
            'merke ganzzahl x als "text"!\n',
            'schreibe "missing bang"\n',
        ],
    ),
    'concat85050': (
        'concat',
        'concat concatenative 4-stack postfix language ([...] quotations, (...) lists, \\sym, eval, ifelse, sip, dip, def/getdef, print) / CPython WASI',
        'https://github.com/mikeagun/concat',
        [
            (_CONCAT_CTRL_1, '5>3:5'),
            (_CONCAT_CTRL_2, '7|30|12'),
            (_CONCAT_CTRL_3, '26|8'),
            (_CONCAT_CTRL_4, '15'),
        ],
        [
            'undefined_word\n',
            '1 +\n',
            '[ 1 2\n',
        ],
    ),
    'aurela85050': (
        'aurela',
        'Aurela statically-typed indentation-scoped language (module, use io, fn..->, :=, if/else, return, io.print, $"..", |> pipe, :atom) / CPython WASI',
        'https://github.com/niaxinus/aurela',
        [
            (_AURELA_CTRL_1, '55\n'),
            (_AURELA_CTRL_2, 'val=13 tag=:ok\n'),
            (_AURELA_CTRL_3, 'neg\nzero\npos\n'),
            (_AURELA_CTRL_4, 'q=3,r=2\n'),
        ],
        [
            'module main\nfn main()\n    io.print("no use io")\n',
            'module main\nuse io\nfn helper()\n    io.print("no main")\n',
            'module main\nuse io\nfn main()\n    io.print(missing)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85050a.py', k], tests, ref)
