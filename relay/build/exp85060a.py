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


def _escape_neplang(s):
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
            raise ValueError(f'Unsupported control byte 0x{o:02x} in NepLang string')
        else:
            out.append(c)
    return ''.join(out).replace('${', '\\${')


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


def emit_neplang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import io\n'
        'io.write("' + _escape_neplang(left) + D + _escape_neplang(right) + '")\n'
    )
    return _make_source(raw, prog, 'neplang85060')


def emit_suvi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'nothing main() {\n'
        '    show("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    give 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'suvi85060')


wrap = {
    'neplang85060': emit_neplang,
    'suvi85060': emit_suvi,
}


# --- Positive controls & negative checks ---

_NEPLANG_CTRL_1 = """\
# Recursion, ko_lagi range loop, string interpolation, and math module
import math

kaam factorial(int n) int {
    yedi n <= 1 {
        farkau 1
    }
    farkau n * factorial(n - 1)
}

ko_lagi i in 1..6 {
    vana("${i}! = ${factorial(i)}")
}

ank = [72, 45, 91]
vana("ausat: " + math.round(float(ank.sum()) / ank.length(), 1))
"""

_NEPLANG_CTRL_2 = """\
# Classes, inheritance, interfaces, super, and private fields
interface Bolne {
    kaam bolau() string
}

class Janawar {
    string naam
    kaam banau(string n) {
        naam = n
    }
    kaam bolau() string {
        farkau "..."
    }
}

class Kukur(Janawar, Bolne) {
    _count = 0
    kaam banau(string n) {
        super(n)
        _count = 2
    }
    kaam bolau() string {
        farkau "${naam}: Bhau (${_count})"
    }
}

vana(Kukur("Tommy").bolau())
"""

_NEPLANG_CTRL_3 = """\
# Conditionals (yedi/natara yedi/natara), jabasamma, ruk/agadi, and logic (ra/wa/hoina)
int total = 0
int i = 0
jabasamma i < 10 {
    i += 1
    yedi i == 3 {
        agadi
    } natara yedi i == 8 {
        ruk
    } natara {
        yedi (i % 2 == 0) ra hoina (i == 6) {
            total += i * 2
        } natara {
            total += i
        }
    }
}
vana("total=" + total)
"""

_NEPLANG_CTRL_4 = """\
# Arrays, strings, lambai/thapa/hata, and io.write
import io

nums = [3, 1, 2]
thapa(nums, 5)
last = hata(nums)
nums.sort()
s = "namaste"
io.write(s.upper() + ":" + nums.join("-") + ":" + last + ":" + lambai(s) + "\\n")
"""

_SUVI_CTRL_1 = """\
## README-style sample with check/otherwise, loop, and repeat
nothing main() {
    num x = 10;
    num y = 20;
    num sum = x + y;

    show("Sum = %d\\n", sum);

    check (sum > 25) {
        show("Sum is large!\\n", 0);
    } otherwise {
        show("Sum is small!\\n", 0);
    }

    num i = 1;
    loop (i <= 3) {
        show("Count: %d\\n", i);
        i = i + 1;
    }

    repeat (num k = 1; k <= 3; k = k + 1) {
        show("k = %d\\n", k);
    }

    give 0;
}
"""

_SUVI_CTRL_2 = """\
#* Recursive Fibonacci and helper function *#
num fib(num n) {
    check (n <= 1) {
        give n;
    }
    give fib(n - 1) + fib(n - 2);
}

nothing main() {
    num r = fib(8);
    display("fib(8)=%d\\n", r);
    give 0;
}
"""

_SUVI_CTRL_3 = """\
## Boolean literals (yes/no), otherwise check, stop, skip, and modulo
nothing main() {
    bool active = yes;
    num acc = 0;
    repeat (num i = 1; i <= 10; i = i + 1) {
        check (i % 2 == 0) {
            skip;
        }
        check (i > 7) {
            stop;
        }
        acc = acc + i;
    }
    check (active && acc == 16) {
        show("ok:%d\\n", acc);
    } otherwise check (no) {
        show("never\\n", 0);
    } otherwise {
        show("bad\\n", 0);
    }
    give 0;
}
"""

_SUVI_CTRL_4 = """\
## Floating-point dec arithmetic and multiple show format specifiers
dec avg2(dec a, dec b) {
    give (a + b) / 2.0;
}

nothing main() {
    dec m = avg2(3.5, 6.5);
    text tag = "avg";
    show("%s=%.2f\\n", tag, m);
    give 0;
}
"""


SPECS = {
    'neplang85060': (
        'NepLang',
        'NepLang imperative/OOP language with romanized Nepali keywords (vana/yedi/natara/jabasamma/ko_lagi/kaam/farkau/class/interface) / CPython WASI',
        'https://github.com/charitraa/NepLang',
        [
            (_NEPLANG_CTRL_1, '1! = 1\n2! = 2\n3! = 6\n4! = 24\n5! = 120\nausat: 69.3\n'),
            (_NEPLANG_CTRL_2, 'Tommy: Bhau (2)\n'),
            (_NEPLANG_CTRL_3, 'total=31\n'),
            (_NEPLANG_CTRL_4, 'NAMASTE:1-2-3:5:7\n'),
        ],
        [
            'int umar = "hello"\n',
            'const int MAX = 10\nMAX = 20\n',
            'vana(bhitra)\n',
        ],
    ),
    'suvi85060': (
        'SUVI-Customized-compiler-',
        'SUVI custom typed imperative language (num/dec/text/bool/nothing, check/otherwise, loop/repeat, give/stop/skip, show/display) / CPython WASI',
        'https://github.com/sumitpk2305/SUVI-Customized-compiler-',
        [
            (_SUVI_CTRL_1, 'Sum = 30\nSum is large!\nCount: 1\nCount: 2\nCount: 3\nk = 1\nk = 2\nk = 3\n'),
            (_SUVI_CTRL_2, 'fib(8)=21\n'),
            (_SUVI_CTRL_3, 'ok:16\n'),
            (_SUVI_CTRL_4, 'avg=5.00\n'),
        ],
        [
            'nothing main() { num x = "bad"; show("%d", x); give 0; }\n',
            'nothing main() { show("%d", missing_var); give 0; }\n',
            'num helper() { give 1; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85060a.py', k], tests, ref)
