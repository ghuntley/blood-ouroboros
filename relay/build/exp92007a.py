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


def _encode_tec_segment(seg: str):
    """Encode an ASCII single-line segment without backslash escapes using std:Casting Character()."""
    parts = []
    buf = []
    used_casting = False

    def flush():
        if buf:
            parts.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in seg:
        o = ord(ch)
        if 32 <= o <= 126 and ch not in ('"', "'", '\\'):
            buf.append(ch)
        else:
            flush()
            parts.append(f'Character({o})')
            used_casting = True
    flush()
    return parts, used_casting


def emit_tec(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tec1.0 wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    stmts = []
    need_casting = False
    for line in lines:
        if D in line:
            left, right = line.split(D)
            lparts, lc = _encode_tec_segment(left)
            rparts, rc = _encode_tec_segment(right)
            need_casting = need_casting or lc or rc
            parts = lparts + [f'"{D}"'] + rparts
        else:
            parts, used_c = _encode_tec_segment(line)
            need_casting = need_casting or used_c
            if not parts:
                parts = ['""']
        if not parts[0].startswith('"'):
            parts = ['""'] + parts
        stmts.append('print ' + ' + '.join(parts))
    header = 'import std:Casting\n' if need_casting else ''
    prog = header + '\n'.join(stmts) + '\n'
    return _make_source(raw, prog, 'tec92007')


wrap = {
    'tec92007': emit_tec,
}


_TEC_CTRL_1 = """\
// Variables, hex, and compound operators
var i = 0
let base = ##A
print i
i++
print i
i--
print i
i += base
print i
i -= 5
print i
i *= 6
print i
i /= 3
print i
i ^= 2
print i
i %= 2
print i
/*Done*/
print "ok:" + (base + 2)
"""

_TEC_CTRL_2 = """\
// Hoisted recursive & overloaded functions
print intReturn(2)
print intReturn(3)
print intReturn(4)
overloaded(7)
overloaded("seven")
print anyReturn(-1)
print anyReturn(5)
print anyReturn(20)

func intReturn(*int i) -> *int {
    return i^i
}

func overloaded(*int i) {
    print "int:" + i
}

func overloaded(*str s) {
    print "str:" + s
}

func anyReturn(*int i) -> *any {
    if (i < 0) {
        return i + ""
    }
    if (i < 10) {
        return i + 0.0
    }
    return i
}
"""

_TEC_CTRL_3 = """\
// Conditionals, while, logic ops, string predicates, typeof/canbe
var b1 = true
var b2 = false
print b1 || b2
print b1 && b2
print !! b1
print b1 !& b2
print b1 x| b2
print b1 n| b2
print b1 xn b2
print << b1 || b2 >> && true

var s = "TecLang"
print s equals "teclang"
print s equalsIgnoreCase "teclang"
print s startsWith "Tec"
print s endsWith "Lang"
print s contains "cL"
print s typeof *str
print "42" canbe *int

var n = 0
var acc = 0
while (n < 5) {
    if (n == 0) {
        acc += 1
    } else if (n == 1) {
        acc += 2
    } else {
        acc += n
    }
    n++
}
print acc
"""

_TEC_CTRL_4 = """\
import std:Casting
import std:Math
import std:String

var raw = "  Hello Tec  "
print raw.trim()
print raw.trim().length()
print "AbC".toUpperCase()
print "AbC".toLowerCase()
print Character(65)
print isPrime(17)
print isPrime(18)
print clamp(15, 0, 10)
print max(4, 9)
return
print "unreachable"
"""


SPECS = {
    'tec92007': (
        'tec1.0',
        'tec1.0 imperative/functional language (var/let, *int/*num/*chr/*bol/*str/*any, ##hex, logic/string ops, if/while, overloaded/recursive func, std:Casting/Math/String, print) / CPython WASI',
        'https://github.com/yoyosource/tec1.0',
        [
            (_TEC_CTRL_1, '0\n1\n0\n10\n5\n30\n10\n100\n0\nok:12\n'),
            (_TEC_CTRL_2, '4\n27\n256\nint:7\nstr:seven\n-1\n5.0\n20\n'),
            (_TEC_CTRL_3, 'true\nfalse\nfalse\ntrue\ntrue\nfalse\nfalse\ntrue\nfalse\ntrue\ntrue\ntrue\ntrue\ntrue\ntrue\n12\n'),
            (_TEC_CTRL_4, 'Hello Tec\n9\nABC\nabc\nA\ntrue\nfalse\n10\n9\n'),
        ],
        [
            'let c = 5\nc = 6\nprint c\n',
            'print missing_var\n',
            'if ("not_bool") {\n    print 1\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92007a.py', k], tests, ref)
