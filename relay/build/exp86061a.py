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


def _escape_coolscript(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '_':
            out.append('\\x5f')
        elif c == '-':
            out.append('\\x2d')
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


def emit_czff(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func void Main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'czfflang86061')


def emit_coolscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if raw.endswith('\n'):
        prog = (
            'speak _'
            + _escape_coolscript(left)
            + D
            + _escape_coolscript(right[:-1])
            + '_\n'
        )
    else:
        prog = (
            'speak _'
            + _escape_coolscript(left)
            + D
            + _escape_coolscript(right)
            + '\\c_\n'
        )
    return _make_source(raw, prog, 'coolscript86061')


def emit_cosmolti(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cosmolti wrapper requires trailing LF')
    left, right = raw.split(D)
    prog = 'print: "' + _escape_c_double(left) + D + _escape_c_double(right[:-1]) + '"\n'
    return _make_source(raw, prog, 'cosmolti86061')


wrap = {
    'czfflang86061': emit_czff,
    'coolscript86061': emit_coolscript,
    'cosmolti86061': emit_cosmolti,
}


# --- Positive controls & negative checks ---

_CZFF_CTRL_1 = """\
=/ Recursive factorial and arithmetic /=
func int64 Factorial(int64 i) {
    if (i <= 1L) {
        return 1L;
    }
    return Factorial(i - 1L) * i;
}

func void Main() {
    var int64 res = Factorial(6L);
    println("fact(6)=", res);
    return;
}
"""

_CZFF_CTRL_2 = """\
// Control flow: if / elif / else, while, for, break, continue
func void Main() {
    var int acc = 0;
    for (var int i = 0; i < 8; i = i + 1) {
        if (i % 2 == 0) {
            continue;
        } elif (i == 7) {
            break;
        } else {
            acc = acc + i;
        }
    }
    var int w = 0;
    while (w < 3 && !(acc < 0)) {
        acc = acc + 10;
        w = w + 1;
    }
    println("acc=", acc);
    return;
}
"""

_CZFF_CTRL_3 = """\
// Arrays and prime sieve
func void Main() {
    var int n = 20;
    var array<bool> prime = new bool(n + 1)[];
    for (var int i = 2; i <= n; i = i + 1) {
        prime[i] = true;
    }
    for (var int p = 2; p * p <= n; p = p + 1) {
        if (prime[p] == true) {
            for (var int i = p * p; i <= n; i = i + p) {
                prime[i] = false;
            }
        }
    }
    var int count = 0;
    for (var int i = 2; i <= n; i = i + 1) {
        if (prime[i] == true) {
            count = count + 1;
        }
    }
    println("primes<=20:", count);
    return;
}
"""

_CZFF_CTRL_4 = """\
// Classes, constructors, fields, and methods
class Counter {
    var int value = 0;
    Counter(int start) {
        value = start;
    }
    func void Add(int delta) {
        value = value + delta;
        return;
    }
    func int Get() {
        return value;
    }
}

func void Main() {
    var Counter c = new Counter(10);
    c.Add(32);
    println("counter=", c.Get());
    return;
}
"""

_COOL_CTRL_1 = """\
# Variables, interpolation, and arithmetic with !math
set _x is 5_
set _sum is !math _-x- + 6 * 7_!_
speak _x=-x- sum=-sum-_
"""

_COOL_CTRL_2 = """\
# Conditionals: is, is not, is greater than, is less than, elif, else
set _score is 85_
if _-score- is greater than 90_
    speak _grade=A_
elif _-score- is less than 70_
    speak _grade=C_
else
    if _-score- is not 0_
        speak _grade=B_
    end
end
"""

_COOL_CTRL_3 = """\
# Case-insensitive matching with solocase and multicase
set _word is Hi_
if solocase _-word- is hi_
    speak _solo=ok_
end
if multicase _-word- is nope_
    speak _bad_
elif _-word- is HI_
    speak _multi=ok_
end
"""

_COOL_CTRL_4 = """\
# Recursive functions with positional arguments and exit
function _countdown_
    if _-1- is 0_
        speak _done_
    else
        speak _n=-1-_
        set _next is !math _-1- - 1_!_
        countdown _-next-_
    end
end

countdown _3_
exit
speak _unreachable_
"""

_COSMO_CTRL_1 = """\
print: 5 + 6 * 4 - 5 / 2 ^ 5
"""

_COSMO_CTRL_2 = """\
var: greeting "Hello"
var: world "World!"
var: full greeting + " " + world
print: full
print: 'Hello' - 'lo'
"""

_COSMO_CTRL_3 = """\
var: s "Hello" + "World"
print: strlen s
print: gettype 5
print: gettype s
"""

_COSMO_CTRL_4 = """\
var: a 3
var: b 4
print: (a ^ 2 + b ^ 2) * 2 - 8
"""


SPECS = {
    'czfflang86061': (
        'czff-lang',
        'CZFF-lang statically-typed imperative/OO language (// and =/ /= comments, bool/int/int64/string/array<T>/class, var/func/class/new, if/elif/else/while/for/break/continue/return, print/println, Main) / CPython WASI',
        'https://github.com/annapvasileva/czff-lang',
        [
            (_CZFF_CTRL_1, 'fact(6)=720\n'),
            (_CZFF_CTRL_2, 'acc=39\n'),
            (_CZFF_CTRL_3, 'primes<=20:8\n'),
            (_CZFF_CTRL_4, 'counter=42\n'),
        ],
        [
            'func void Main() { var int x = "bad" + 1; return; }\n',
            'func void Main() { println(missing_var); return; }\n',
            'func int Helper() { return 1; }\n',
        ],
    ),
    'coolscript86061': (
        'CoolScript---Bashed',
        'CoolScript Bash-hosted custom scripting language (# comments, speak _..._, set _x is ..._, !math/!random/!ask, if/elif/else/end, solocase/multicase, recursive function _name_...end, exit) / CPython WASI',
        'https://github.com/JeffyDoo/CoolScript---Bashed',
        [
            (_COOL_CTRL_1, 'x=5 sum=47\n'),
            (_COOL_CTRL_2, 'grade=B\n'),
            (_COOL_CTRL_3, 'solo=ok\nmulti=ok\n'),
            (_COOL_CTRL_4, 'n=3\nn=2\nn=1\ndone\n'),
        ],
        [
            'speak _unterminated\n',
            'if _5 is 5_\n    speak _missing_end_\n',
            'unknowncmd _abc_\n',
        ],
    ),
    'cosmolti86061': (
        'Cosmolti',
        'Cosmolti interpreted expression and statement language (print:, immutable var:, +-*/^ arithmetic, string concat/subtraction, rand/strlen/gettype) / CPython WASI',
        'https://github.com/AwesomeMc101/Cosmolti',
        [
            (_COSMO_CTRL_1, '28.84375\n'),
            (_COSMO_CTRL_2, 'Hello World!\nHel\n'),
            (_COSMO_CTRL_3, '10\nNUMBER\nSTRING\n'),
            (_COSMO_CTRL_4, '42\n'),
        ],
        [
            'var: x 5\nvar: x 6\n',
            'print: 5 + "abc"\n',
            'print: missing_var\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86061a.py', k], tests, ref)
