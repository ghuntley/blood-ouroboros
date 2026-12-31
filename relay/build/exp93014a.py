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


def _escape_abbr_dstr(s):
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


def emit_abbr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import System as sys\n'
        'start {\n'
        f'    sys.print("{_escape_abbr_dstr(left)}{D}{_escape_abbr_dstr(right)}")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'abbr93014')


wrap = {
    'abbr93014': emit_abbr,
}


_ABBR_CTRL_1 = r"""// Namespaces, classes, visibility, overloaded constructors/methods, formatted strings
import System as sys

namespace flarp {
    public
    class Counter {
        public
        construct(int n)
        construct(string s)
        nothing show()
        int get_val()

        private
        int num = 0
        string label = "init"
    }

    Counter.construct(int n) {
        num = n
        label = "int"
    }

    Counter.construct(string s) {
        num = sys.len(s)
        label = s
    }

    public nothing Counter.show() {
        sys.print("Counter({}: {})\n"(label, num))
    }

    public int Counter.get_val() {
        return (num)
    }

    public nothing Counter.show(int mult) {
        sys.print("Scaled={}\n"(num * mult))
    }
}

start {
    flarp.Counter c1(12)
    flarp.Counter c2("alpha")
    c1.show()
    c2.show()
    c1.show(3)
    sys.print("sum={}\n"(c1.get_val() + c2.get_val()))
}
"""

_ABBR_CTRL_2 = r"""; Control flow: if / else (cond) / else, while, do..while, for..as, break, continue, casts
import System as sys

start {
    list nums = [1, 2, 3, 4, 5, 6]
    int acc = 0
    for (nums as int n) {
        if (n == 2) {
            continue
        }
        else (n == 6) {
            break
        }
        else {
            acc = acc + n ^ 2
        }
    }

    int w = 3
    int fact = 1
    while (w gt 0) {
        fact = fact * w
        w = w - 1
    }

    int d = 0
    do {
        d = d + 10
    } while (d lt 20)

    float ratio = (float)acc / 2.0
    bool ok = (acc equ 51) and (fact gte 6) and not (d neq 20)
    sys.print("acc={} fact={} d={} ratio={:.1f} ok={}\n"(acc, fact, d, ratio, ok))
}
"""

_ABBR_CTRL_3 = r"""/* Exceptions (try / except / finally / raise), dict/list indexing, unsigned hex, recursion */
import System as sys

namespace math {
    public
    int fib(int n) {
        if (n <= 1) {
            return (n)
        }
        return (fib(n - 1) + fib(n - 2))
    }
}

START {
    unsigned mask = 0x2a
    dict scores = ["ada": 10, "bob": 25]
    scores["ada"] = scores["ada"] + (int)mask
    sys.print("fib7={} ada={}\n"(math.fib(7), scores["ada"]))

    try {
        sys.print("try:")
        raise (SystemError)
        sys.print("never")
    }
    except (SystemError as err) {
        sys.print("caught({}):"(err))
    }
    finally {
        sys.print("done\n")
    }
}
"""

_ABBR_CTRL_4 = r"""// Raw single-quoted strings, nested block scoping, case-insensitive keywords, exit(0)
IMPORT System AS sys

START {
    INT x = 100
    {
        INT x = 7
        sys.print("inner={}|"(x))
    }
    STRING raw = 'a\b"c'
    sys.print("outer={}|raw={}\n"(x, raw))
    EXIT(0)
    sys.print("unreachable\n")
}
"""


SPECS = {
    'abbr93014': (
        'abbr_project',
        'Simple (abbr_project) abbreviated OOP language (namespaces, classes, construct/destroy, overloaded methods, try/except/finally, C++-escaped & {} formatted strings, start block, sys.print) / CPython WASI',
        'https://github.com/chucktilbury/abbr_project',
        [
            (
                _ABBR_CTRL_1,
                'Counter(int: 12)\n'
                'Counter(alpha: 5)\n'
                'Scaled=36\n'
                'sum=17\n',
            ),
            (
                _ABBR_CTRL_2,
                'acc=51 fact=6 d=20 ratio=25.5 ok=true\n',
            ),
            (
                _ABBR_CTRL_3,
                'fib7=13 ada=52\n'
                'try:caught(SystemError):done\n',
            ),
            (
                _ABBR_CTRL_4,
                'inner=7|outer=100|raw=a\\b"c\n',
            ),
        ],
        [
            'import System as sys\nint x = 1\nsys.print("no start block")\n',
            'import System as sys\nclass Box { private int secret = 42 }\nstart { Box b\nsys.print("{}"(b.secret)) }\n',
            'import System as sys\nstart { int x = 5 + "bad" }\n',
            'import System as sys\nstart { sys.print("stray semicolon"); }\n',
            'start { sys.print("unimported sys") }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93014a.py', k], tests, ref)
