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


def _escape_awit(s):
    out = []
    for c in s:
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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
        elif c == '\x1b':
            out.append('\\e')
        else:
            o = ord(c)
            if o < 32 or o == 127:
                raise ValueError(f'Unsupported AWIT control byte 0x{o:02x}')
            out.append(c)
    return ''.join(out)


def _escape_varmint(s):
    out = []
    for c in s:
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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\x1b':
            out.append('\\e')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
        elif c == '\0':
            out.append('\\0')
        else:
            o = ord(c)
            if o < 32 or o == 127:
                raise ValueError(f'Unsupported Varmint control byte 0x{o:02x}')
            out.append(c)
    return ''.join(out)


def _escape_sabaka(s):
    out = []
    for c in s:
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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
        else:
            o = ord(c)
            if o < 32 or o == 127:
                raise ValueError(f'Unsupported SabakaLang control byte 0x{o:02x}')
            out.append(c)
    return ''.join(out)


def emit_awit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('AWIT wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'ipakita "' + _escape_awit(left) + D + _escape_awit(right) + '";\n'
    return _make_source(raw, prog, 'awit84037')


def emit_varmint(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'put("' + _escape_varmint(left) + D + _escape_varmint(right) + '")\n'
    return _make_source(raw, prog, 'varmint84037')


def emit_sabaka(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SabakaLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_sabaka(left) + D + _escape_sabaka(right) + '");\n'
    return _make_source(raw, prog, 'sabaka84037')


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


wrap = {
    'awit84037': emit_awit,
    'varmint84037': emit_varmint,
    'sabaka84037': emit_sabaka,
}


# --- Positive controls ---

_AWIT_CTRL_1 = """\
// Recursion, integer vs float division, and logical short-circuiting
gawain fibonacci(n) {
  kung (n < 2) ibalik n;
  ibalik fibonacci(n - 2) + fibonacci(n - 1);
}
ipakita fibonacci(8);
ipakita 5 \\ 2;
ipakita 5 / 2;
kung (tama at (10 < 20) at !(mali o mali)) {
  ipakita "oo";
} kundiman {
  ipakita "hindi";
}
"""

_AWIT_CTRL_2 = """\
// Loops: kada, habang, gawin-habang, itigil, ituloy, ++/--
kilalanin sum = 0;
kada (kilalanin i = 0; i < 6; i++) {
  kung (i == 2) ituloy;
  kung (i == 5) itigil;
  sum = sum + i;
}
ipakita sum;

kilalanin n = 3;
gawin {
  n--;
} habang (n > 0);
ipakita n;

kilalanin numero = 2;
suriin (numero) {
  kapag 1:
    ipakita "Isa";
  kapag 2:
    ipakita "Dalawa";
  palya:
    ipakita "Wala";
}
"""

_AWIT_CTRL_3 = """\
// Closures and lexical scoping
kilalanin tagapalit;
kilalanin tagatingin;

gawain numero() {
  kilalanin val = 69;
  gawain palitan() {
    val = 420;
  }
  gawain patingin() {
    ipakita val;
  }
  tagapalit = palitan;
  tagatingin = patingin;
}
numero();
tagatingin();
tagapalit();
tagatingin();
"""

_AWIT_CTRL_4 = """\
// Classes, inheritance (mula), dynamic properties, mayKatangian
uri Tao {
  sim(pangalan) {
    ito.pangalan = pangalan;
  }
  bati() {
    ipakita "Kamusta, " + ito.pangalan;
  }
}
uri Estudyante < Tao {
  sim(pangkat, pangalan) {
    mula.sim(pangalan);
    ito.pangkat = pangkat;
  }
  impormasyon() {
    mula.bati();
    ipakita ito.pangkat;
  }
}
kilalanin s = Estudyante("BSCS", "Felix");
s.impormasyon();
s.aktibo = tama;
ipakita mayKatangian(s, "aktibo");
ipakita mayKatangian(s, "wala");
"""


_VARMINT_CTRL_1 = """\
#[ Nestable #[ block ]# comment ]#
var F(n) := if n = 0 then 1
            else n - M F(n - 1),
    M(n) := if n = 0 then 0
            else n - F M(n - 1)

putln F(5)
putln M(5)
putln (var a := 3, b := 4 in a^2 + b^2)
putln ((1 < 2 <= 2 = 2) and (False -> False))
"""

_VARMINT_CTRL_2 = """\
# Closures, compound assignment, lambdas, UFCS, partial application
var create_closure() :=
    var upvalue := 1 in () => upvalue *:= 2

var f := create_closure()
putln f()
putln f()
putln f()

var greet(who, msg) := "\\(who): \\(msg)"
var srv := "server"
var welcome := srv:greet
putln (welcome "ok")
putln (("me" || "ow") |* 2)
"""

_VARMINT_CTRL_3 = """\
# Collections, negative index, ?. / ?[], Maybe/else, factorial, rot
var person := @[
  name := "Antonio",
  ["year"] := 1678,
  hobbies.music := [],
]
person.hobbies["music"]:push "violin"
putln person.hobbies["music"][-1]
putln (person?.missing else "none")

var countdown(x) :=
    () =>
      if x >= 0
      then {
        x -:= 1
        x + 1
      }

for i in countdown(3) do
    put "\\(i),"
putln ""
putln 5!
putln rot(1, "abc")
"""

_VARMINT_CTRL_4 = """\
# Labeled loops, continue/break with values, significant indentation
var friends := ["c", "b", "a"]
while friends:len() > 0 do 'outer {
    loop 'inner {
        put "\\(friends:pop())-"
        continue 'outer
    }
    putln "unreachable"
}
putln "done"

var x := 1
 + 2
 + 3
putln x
"""


_SABAKA_CTRL_1 = """\
import "math";

interface IShape {
    float area();
}

class Circle : IShape {
    float r;
    Circle(float radius) {
        r = radius;
    }
    float area() {
        return PI * r * r;
    }
}

IShape s = new Circle(2);
print($"area = {round(s.area())}");
"""

_SABAKA_CTRL_2 = """\
// Arrays, foreach, push/pop/slice/join, string methods
int[] nums = [1, 2, 3];
nums.push(4);
foreach (int n in nums) {
    if (n == 2) {
        continue;
    }
    print(n);
}
print(nums.slice(1, 3).join("-"));
print("abc".upper().contains("B"));
print(chr(ord("A") + 2));
"""

_SABAKA_CTRL_3 = """\
// Recursion, for loop, while loop, break, compound assignments
int fact(int n) {
    if (n <= 1) {
        return 1;
    }
    return n * fact(n - 1);
}

int acc = 0;
for (int i = 1; i <= 5; i++) {
    acc += i;
}
print(fact(6));
print(acc);
print(parseInt("42") + 8);
"""

_SABAKA_CTRL_4 = """\
// String interpolation, enum, arithmetic & boolean operators
enum Mode { Fast, Safe }
var m = Mode.Safe;
int x = 17 % 5;
bool ok = !(1 > 2) && (3 == 3 || false);
print($"mode={m}, x={x}, ok={ok}");
print(sqrt(81));
print(pow(2, 5));
"""


SPECS = {
    'awit84037': (
        'AWIT',
        'AWIT Tagalog dynamically-typed language (kilalanin/gawain/uri-sim-ito-mula/kung-kundiman/suriin-kapag-palya/habang/gawin-habang/kada/itigil/ituloy/ibalik/ipakita) / CPython WASI',
        'https://github.com/Philiks/AWIT',
        [
            (_AWIT_CTRL_1, '21\n2\n2.5\noo\n'),
            (_AWIT_CTRL_2, '8\n0\nDalawa\n'),
            (_AWIT_CTRL_3, '69\n420\n'),
            (_AWIT_CTRL_4, 'Kamusta, Felix\nBSCS\ntama\nmali\n'),
        ],
        [
            'ipakita "unterminated;\n',
            'ipakita wala;\n',
            'itigil;\n',
            'uri Bad { sim() { ibalik 5; } }\nBad();\n',
        ],
    ),
    'varmint84037': (
        'varmintlang',
        'Varmint dynamically-typed language (significant indentation, var/as/in, => closures, UFCS :, Maybe Some/None/else/?!, tables @[], loop/while/for labels, put/putln) / CPython WASI',
        'https://github.com/leowercase/varmintlang',
        [
            (_VARMINT_CTRL_1, '3\n3\n25\nTrue\n'),
            (_VARMINT_CTRL_2, '2\n4\n8\nserver: ok\nmeowmeow\n'),
            (_VARMINT_CTRL_3, 'violin\nnone\n3,2,1,0,\n120\nbcd\n'),
            (_VARMINT_CTRL_4, 'a-b-c-done\n6\n'),
        ],
        [
            'putln missing_var\n',
            ' 1\n\t2\n',
            'putln "unclosed\n',
            'putln unwrap(None)\n',
        ],
    ),
    'sabaka84037': (
        'SabakaLang',
        'SabakaLang statically-typed scripting language (int/float/string/bool/var/T[], class/interface/new, if/else/while/for/foreach, $\"...\" interpolation, core/math stdlib, print) / CPython WASI',
        'https://github.com/sabaka-chabaka/SabakaLang',
        [
            (_SABAKA_CTRL_1, 'area = 13\n'),
            (_SABAKA_CTRL_2, '1\n3\n4\n2-3\ntrue\nC\n'),
            (_SABAKA_CTRL_3, '720\n15\n50\n'),
            (_SABAKA_CTRL_4, 'mode=1, x=2, ok=true\n9\n32\n'),
        ],
        [
            'print(missingVar);\n',
            'break;\n',
            'print(10 / 0);\n',
            'string s = "unterminated;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84037a.py', k], tests, ref)
