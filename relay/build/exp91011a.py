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


def _escape_oumua_double(s):
    return _escape_c_double(s).replace('${', '\\${')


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


def emit_pupsik(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fnc main: void -> int64 {\n'
        '    @printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog, 'pupsik91011')


def emit_oumua(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('oumua wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_oumua_double(left) + D + _escape_oumua_double(right) + '")\n'
    return _make_source(raw, prog, 'oumua91011')


def emit_syla(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('syla wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Output "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'syla91011')


def emit_ysen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ysen wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'ysen91011')


def emit_sollang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Sol-Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'sollang91011')


wrap = {
    'pupsik91011': emit_pupsik,
    'oumua91011': emit_oumua,
    'syla91011': emit_syla,
    'ysen91011': emit_ysen,
    'sollang91011': emit_sollang,
}


_PUPSIK_CTRL_1 = """\
fnc main: void -> int64 {
    @printf("Hello, world!\\n");
    return 0;
}
"""

_PUPSIK_CTRL_2 = """\
fnc fibo: int64 n -> int64 {
    if n <= 1 {
        return n;
    } else {
        return fibo(n-1) + fibo(n-2);
    };
}

fnc main: void -> int64 {
    let result = fibo(12);
    @printf("%d\\n", result);
    return 0;
}
"""

_PUPSIK_CTRL_3 = """\
fnc gcd: int64 a, int64 b -> int64 {
    if b == 0 {
        return a;
    } else {
        return gcd(b, a % b);
    };
}

fnc main: void -> int64 {
    let g = gcd(84, 30);
    let sq = g * g + 3;
    @printf("g=%d sq=%d\\n", g, sq);
    return 0;
}
"""

_PUPSIK_CTRL_4 = """\
fnc clamp: int64 x, int64 lo, int64 hi -> int64 {
    if x < lo {
        return lo;
    } else {
        if x > hi {
            return hi;
        } else {
            return x;
        };
    };
}

fnc main: void -> int64 {
    let a = clamp(2, 5, 10);
    let b = clamp(15, 5, 10);
    let c = clamp(7, 5, 10);
    @printf("%d:%d:%d\\n", a, b, c);
    return 0;
}
"""


_OUMUA_CTRL_1 = """\
-- Nominal interface + class + Result match
interface Shape {
    function area() -> Float
}

class Rect implements Shape {
    let w: Float
    let h: Float
    function area() -> Float { return self.w * self.h }
}

function parse(text: String) -> Result<Float, String> {
    return match text.parseFloat() {
        Some(r) => Ok(r),
        None => Err("not a number: ${text}"),
    }
}

let shapes: List<Shape> = [Rect(parse("2.5").unwrapOr(1.0), 4.0), Rect(3.0, 5.0)]
for s in shapes {
    print("area: ${s.area()}")
}
"""

_OUMUA_CTRL_2 = """\
function fact(n: Integer) -> Integer {
    var acc: Integer = 1
    var k: Integer = 2
    while k <= n {
        acc = acc * k
        k = k + 1
    }
    return acc
}

let v = fact(6)
print("fact(6)=${v}")
"""

_OUMUA_CTRL_3 = """\
class Ticket {
    let title: String
    let priority: Integer
}

function check(raw: String) -> Result<Ticket, String> {
    return match raw.parseFloat() {
        Some(n) => Ok(Ticket("num", 1)),
        None => Err("bad:${raw}"),
    }
}

for item in ["12.5", "xyz"] {
    match check(item) {
        Ok(t) => print("${t.title}:p${t.priority}"),
        Err(msg) => print("err:${msg}"),
    }
}
"""

_OUMUA_CTRL_4 = """\
function fib(n: Integer) -> Integer {
    return match n {
        0 => 0,
        1 => 1,
        _ => fib(n - 1) + fib(n - 2),
    }
}

print("fib=${fib(9)}")
"""


_SYLA_CTRL_1 = """\
Let width be 12.
Let height be 8.
Calculate area as width multiplied by height.
Yield area.
"""

_SYLA_CTRL_2 = """\
width = 7.
height = 9.
area = width * height + 5.
Yield area.
"""

_SYLA_CTRL_3 = """\
let first = 15;
let second = 4;
let total = first * second + 11;
Output total;
"""

_SYLA_CTRL_4 = """\
Edition 2026.
Require capability FileRead.

Let res be Ok("cfg=ok").
Match res:
    case Ok(body) => Yield "read: " + body.
    case Err(msg) => Yield "error: " + msg.
End.
"""


_YSEN_CTRL_1 = """\
fun add(a, b) a + b
fun add_1(a, b) ret a + b;

print(add(5, 5));
print(add("hello ", "world"));
print(add("value: ", 200));
print(add_1(11, 22));
"""

_YSEN_CTRL_2 = """\
fun print_array(arr) {
  for (var e : arr) {
    print("{}", e);
  }
}

print_array([10, 20, 30]);
print_array(1..3);
"""

_YSEN_CTRL_3 = """\
fun call_with_param(lambda, param) ret lambda(param)

var is_10 = call_with_param(fun (x) x + 5, 5);
var my_lambda = fun() ret "Hello!"

print(is_10);
print(my_lambda());
"""

_YSEN_CTRL_4 = """\
var object = [
  'item1': ['a', 'b'],
  'item2': 'contains a string',
  'item3': ['nested': 42]
]

print("item2={} n={}", object.item2, object.item3.nested);
"""


_SOLLANG_CTRL_1 = """\
// Reference args and pointer dereference
function sumFunction(argA, argB)
  return argA + argB;
end

var x = 38
var y = 59
var z = sumFunction(x, y)
print(z)

if z == 38+59 then print("Ok, it is right!!!")

function noReturn(argA, argB, storeResult)
  storeResult = argA * argB
end

noReturn(x, y, &z)

var z_ptr = &z
var z_value = $z_ptr

if z == $z_ptr then if z == z_value then print("Ok, pointers is working.")
"""

_SOLLANG_CTRL_2 = """\
function fact(n)
  if n <= 1 then
    return 1
  end
  return n * fact(n - 1)
end

print(fact(6))
"""

_SOLLANG_CTRL_3 = """\
function swap(aRef, bRef)
  var tmp = $aRef
  aRef = $bRef
  bRef = tmp
end

var p = 17
var q = 91
swap(&p, &q)
print("p=" + p + ",q=" + q)
"""

_SOLLANG_CTRL_4 = """\
function classify(v)
  if v < 0 then
    return "neg"
  else
    if v == 0 then
      return "zero"
    else
      return "pos"
    end
  end
end

print(classify(-4))
print(classify(0))
print(classify(9))
"""


SPECS = {
    'pupsik91011': (
        'pupsik',
        'Pupsik statically-typed compiled language (fnc name: type -> type, recursion, if/else, let, return, @printf) / CPython WASI',
        'https://github.com/razn-v/pupsik',
        [
            (_PUPSIK_CTRL_1, 'Hello, world!\n'),
            (_PUPSIK_CTRL_2, '144\n'),
            (_PUPSIK_CTRL_3, 'g=6 sq=39\n'),
            (_PUPSIK_CTRL_4, '5:10:7\n'),
        ],
        [
            'fnc helper: void -> int64 { return 1; }\n',
            'fnc main: void -> int64 { @printf("%d\\n", missing); return 0; }\n',
            'fnc main: void -> int64 { @printf("%d\\n", "not_int"); return 0; }\n',
        ],
    ),
    'oumua91011': (
        'oumua',
        'Oumua typed language (let/var, functions, interface/class, match Ok/Err/Some/None, for/while, ${...} interpolation, print) / CPython WASI',
        'https://github.com/sosmk/oumua',
        [
            (_OUMUA_CTRL_1, 'area: 10.0\narea: 15.0\n'),
            (_OUMUA_CTRL_2, 'fact(6)=720\n'),
            (_OUMUA_CTRL_3, 'num:p1\nerr:bad:xyz\n'),
            (_OUMUA_CTRL_4, 'fib=34\n'),
        ],
        [
            'let x = 1 + 2.0\nprint(x)\n',
            'let x = 10\nx = 20\nprint(x)\n',
            'print(missing_name)\n',
        ],
    ),
    'syla91011': (
        'syla',
        'SYLA multi-style deterministic language (Controlled English, Mathematical, Conventional, Hybrid; Let/Calculate/Yield/Output, Match Ok/Err) / CPython WASI',
        'https://github.com/MohandasKosanam/syla',
        [
            (_SYLA_CTRL_1, '96\n'),
            (_SYLA_CTRL_2, '68\n'),
            (_SYLA_CTRL_3, '71\n'),
            (_SYLA_CTRL_4, 'read: cfg=ok\n'),
        ],
        [
            'Please compute the sum of 2 and 3.\n',
            'Let x be "abc" * 2.\nYield x.\n',
            'Yield missing_var.\n',
        ],
    ),
    'ysen91011': (
        'ysen',
        'ysen (Yemi Scripting Engine) interpreted language (fun/ret, lambdas, var, for 1..N ranges, arrays, key-value objects, format print) / CPython WASI',
        'https://github.com/yemiez/ysen',
        [
            (_YSEN_CTRL_1, '10\nhello world\nvalue: 200\n33\n'),
            (_YSEN_CTRL_2, '10\n20\n30\n1\n2\n3\n'),
            (_YSEN_CTRL_3, '10\nHello!\n'),
            (_YSEN_CTRL_4, 'item2=contains a string n=42\n'),
        ],
        [
            'print(missing_var);\n',
            'fun bad(a, b) a + b\nprint(bad(1));\n',
            'print("{} {}", 1);\n',
        ],
    ),
    'sollang91011': (
        'Sol-Language',
        'Sol-Language Lua-inspired scripting language with C# reference operators (&/$, function...end, var, if...then, print) / CPython WASI',
        'https://github.com/DiaDeTedio/Sol-Language',
        [
            (_SOLLANG_CTRL_1, '97\nOk, it is right!!!\nOk, pointers is working.\n'),
            (_SOLLANG_CTRL_2, '720\n'),
            (_SOLLANG_CTRL_3, 'p=91,q=17\n'),
            (_SOLLANG_CTRL_4, 'neg\nzero\npos\n'),
        ],
        [
            'var x = 5\nprint($x)\n',
            'function f(a)\n  return a\n',
            'print(undefined_ident)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp91011a.py', k], tests, ref)
