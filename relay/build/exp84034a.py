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


def emit_atto(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('atto wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main is\n  print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'atto84034')


def emit_ash(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'ash84034')


def emit_tuxlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tuxlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tuxlang84034')


wrap = {
    'atto84034': emit_atto,
    'ash84034': emit_ash,
    'tuxlang84034': emit_tuxlang,
}


_ATTO_CTRL_1 = """\
fn f n is
  if = n 0
    1
  * n f - n 1

fn size l is
  if = null head l
    0
    + 1 size tail l

fn main is
  # print + "fact5=" str f 5
  # print str size fuse 3 fuse 17 9
    print str head tail pair 10 20
"""

_ATTO_CTRL_2 = """\
fn add x y is
  + x y

fn main is
  # print str - * 3 3 add 2 3
  # print str + 7 litr "8.5"
    print str = null litr "null"
"""

_ATTO_CTRL_3 = """\
fn main is
  # assert "ok" ! false
  # assert_eq 4 len fuse pair 3 17 pair 5 8
  # print str nth 2 fuse 10 fuse 20 30
    print str split 2 fuse 1 fuse 2 fuse 3 4
"""

_ATTO_CTRL_4 = """\
fn main is
  # print str in 17 pair 3 17
  # print str is_list wrap 9
    print @ "kept" + 1 2
"""


_ASH_CTRL_1 = """\
// Fibonacci recursion and block lexical scoping
fun fib(int n) -> int {
    if(n == 0)
        return 0
    elif(n == 1)
        return 1
    else
        return fib(n-1) + fib(n-2)
}

int x = 5
{
    double x = 5.5
    println x
}
println x
println fib(7)
"""

_ASH_CTRL_2 = """\
/* String and array arithmetic + Python-style slicing */
string s = "abc" * 2
println s
println -s
int[] arr = [1, 2, 3, 4]
println arr[2:-1]
println arr * -2
println "abcd"[2:1]
"""

_ASH_CTRL_3 = """\
int32 a = 'A'
double d = 2 + 3
uint64 u = (uint64) 10.9
string z = 3.5
println a
println d
println u
println z
"""

_ASH_CTRL_4 = """\
int acc = 0
for (int i = 1; i <= 5; i += 1) {
    if (i % 2 == 1 && !(i == 3)) {
        acc += i ** 2
    }
}
int k = 10
while (k > 7) {
    k -= 1
}
print acc
println ":" + k
"""


_TUX_CTRL_1 = """\
import math

function fact(n)
    if n <= 1 then
        return 1
    end

    return n * fact(n - 1)
end

local values = [10, 20, 30]
print(values[0], fact(5), math.sqrt(81))
"""

_TUX_CTRL_2 = """\
class User
    function init(name)
        this.name = name
    end

    function greet()
        return "hi " + this.name
    end
end

class Admin extends User
    function greet()
        return "admin " + this.name
    end
end

local u = new User("tux")
local a = new Admin("root")
print(u.greet(), a.greet())
"""

_TUX_CTRL_3 = """\
import text
import json

local sum_val = 0
for i = 1, 5 do
    sum_val = sum_val + i
end

local user = {"name": "Tux", true: "yes"}
local arr = push([1, 2], 3)
print(sum_val, text.upper(user["name"]), user[true], user["missing"], arr[9], len(arr))
print(json.stringify({"ok": true, "n": sum(range(1, 4))}))
"""

_TUX_CTRL_4 = """\
local i = 0
local out = []
while i < 5 do
    i = i + 1
    if i == 3 then
        continue
    end
    out = push(out, i)
end
print(coalesce(null, null, "fallback"), type(out), out)
"""


SPECS = {
    'atto84034': (
        'atto',
        'Atto Polish-notation functional language (fn name [args] is expr, recursion, lazy if, pair/fuse/head/tail, str/litr/print, core #/@/!/len/nth/split/assert) / CPython WASI',
        'https://github.com/zesterer/atto',
        [
            (_ATTO_CTRL_1, 'fact5=120\n3\n20\n'),
            (_ATTO_CTRL_2, '4\n15.5\ntrue\n'),
            (_ATTO_CTRL_3, '30\n[[1, 2], [3, 4]]\n'),
            (_ATTO_CTRL_4, 'true\ntrue\nkept\n'),
        ],
        [
            'fn main is + 1 "bad"\n',
            'fn main is / 10 0\n',
            'fn main is assert "fail" false\n',
        ],
    ),
    'ash84034': (
        'ash-language-interpreter',
        'Ash statically-typed statically-scoped procedural language (int32..uint64/char/double/bool/string, 1D arrays, static cast/scope checks, slicing, fun recursion, print/println) / CPython WASI',
        'https://github.com/AshOlogn/ash-language-interpreter',
        [
            (_ASH_CTRL_1, '5.5\n5\n13\n'),
            (_ASH_CTRL_2, 'abcabc\ncbacba\n[3, 4]\n[4, 3, 2, 1, 4, 3, 2, 1]\n\n'),
            (_ASH_CTRL_3, '65\n5.0\n10\n3.5\n'),
            (_ASH_CTRL_4, '26:7\n'),
        ],
        [
            'int x = 5.5\n',
            'int x = 5\ndouble x = 5.0\n',
            'int x = (int) "1234"\n',
            'string x = "abc"\nprintln x[:100]\n',
        ],
    ),
    'tuxlang84034': (
        'Tuxlang',
        'Tuxlang dynamic language (local/let, function/fn, if/then/else/end, while/for, classes/extends/new/this, 0-based arrays/strings, maps, built-ins, stdlib) / CPython WASI',
        'https://github.com/randomthecoolio/Tuxlang',
        [
            (_TUX_CTRL_1, '10 120 9\n'),
            (_TUX_CTRL_2, 'hi tux admin root\n'),
            (_TUX_CTRL_3, '15 TUX yes null null 3\n{"ok": true, "n": 6}\n'),
            (_TUX_CTRL_4, 'fallback array [1, 2, 4, 5]\n'),
        ],
        [
            'print(1 / 0)\n',
            'assert(false, "boom")\n',
            'print(missing_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84034a.py', k], tests, ref)
