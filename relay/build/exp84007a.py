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


def _escape_double(s, escape_dollar=False):
    if (
        '\\' not in s
        and '"' not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and (not escape_dollar or '$' not in s)
        and all(32 <= ord(c) < 127 for c in s)
    ):
        return s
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
        elif escape_dollar and c == '$':
            out.append('\\$')
        elif o < 32 or o >= 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_single(s):
    if (
        '\\' not in s
        and "'" not in s
        and '\n' not in s
        and '\r' not in s
        and '\t' not in s
        and all(32 <= ord(c) < 127 for c in s)
    ):
        return s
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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
        elif o < 32 or o >= 127:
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


def emit_dotk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Dot-K wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_double(left) + D + _escape_double(right) + '");\n'
    return _make_source(raw, prog, 'dotk84007')


def emit_oxa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Oxa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_double(left) + D + _escape_double(right) + '";\n'
    return _make_source(raw, prog, 'oxa84007')


def emit_gyat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GyatScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'sup sigma\nong("' + _escape_double(left) + D + _escape_double(right) + '");\nduh sigma\n'
    return _make_source(raw, prog, 'gyat84007')


def emit_chewa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Chewa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "gawo main {\n    nena '" + _escape_single(left) + D + _escape_single(right) + "';\n}\n"
    return _make_source(raw, prog, 'chewa84007')


def emit_aplos(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Aplos wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Writeln("' + _escape_double(left) + D + _escape_double(right) + '")\n'
    return _make_source(raw, prog, 'aplos84007')


def emit_pace(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pace wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n    println("'
        + _escape_double(left, escape_dollar=True)
        + D
        + _escape_double(right, escape_dollar=True)
        + '")\n}\n'
    )
    return _make_source(raw, prog, 'pace84007')


def emit_sblrs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SBL-rs wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'main {\n    "' + _escape_double(left) + D + _escape_double(right) + '" println\n}\n'
    return _make_source(raw, prog, 'sblrs84007')


wrap = {
    'dotk84007': emit_dotk,
    'oxa84007': emit_oxa,
    'gyat84007': emit_gyat,
    'chewa84007': emit_chewa,
    'aplos84007': emit_aplos,
    'pace84007': emit_pace,
    'sblrs84007': emit_sblrs,
}


# --- Positive controls ---

_DOTK_FACT = """\
~ Recursive factorial + string coercion ~
def fact(x){
    if(x < 2){
        return 1;
    }else{
        return x * fact(x - 1);
    }
}
print("5! == " + fact(5));
"""

_DOTK_LOOPS_ARRAYS = """\
var x = 3;
var k = while(x > 0){
    if(x == 1){
        return x;
    }
    x = x - 1;
};
var m = for (i : range(10)){
    if ((i % 3) == 2){
        return i;
    }
};
var grid = [2][2]{0};
grid[1][0] = 7;
print(k, m, str(grid), str(list("Hi")));
"""

_DOTK_CASTS = """\
print(int("12"), bool({1, 2}), bool({}), "a" < "z" && 1 == 1);
var arr = {10, 20, 30, 40};
print(arr[-1], str(arr[1:3]));
"""

_OXA_FIB = """\
fun fib(x) {
  if x == 1 or x == 0 {
    return x;
  }
  return fib(x - 1) + fib(x - 2);
}
print fib(8);
"""

_OXA_CLASSES = """\
class Triple {
  fun init(self, a, b, c) {
    self.a = a;
    self.b = b;
    self.c = c;
    return self;
  }

  fun sum(self) {
    return self.a + self.b + self.c;
  }
}

var max = 0;
var objects = list(Triple(1, 2, 3), Triple(4, 5, 6), Triple(7, 8, 9));
objects.add(Triple(10, 20, 30));

for obj in objects {
  if max < obj.sum() {
    max = obj.sum();
  }
}

print max;
"""

_OXA_WHILE = """\
var acc = 1;
var n = 1;
while n <= 5 {
  acc = acc * n;
  n = n + 1;
}
print "5!=" + acc;
"""

_GYAT_FIZZ = """\
ts ignored = "outside block";
sup sigma
    ts i = 1;
    gng (i <= 6) {
        icl (i % 6 == 0) {
            ong("six");
        } else icl (i % 2 == 0) {
            ong("even");
        } else {
            ong(i);
        }
        ts i = i + 1;
    }
duh sigma
ts also_ignored = 999;
"""

_GYAT_LIST = """\
sup sigma
    ts numbers = gyatlist(10, 20, 30, 40, 50);
    ts s = numbers[1] + numbers[3];
    ong("sum=" + s);
duh sigma
"""

_GYAT_LOOP_SUM = """\
sup sigma
    ts total = 0;
    ts k = 1;
    gng (k <= 10) {
        ts total = total + k;
        ts k = k + 1;
    }
    ong(total);
duh sigma
"""

_CHEWA_OOP = """\
gawo zamoyo {
    gulu Nyama {
        ndondomeko yenda() {
            nena 'Nyama ikuyenda';
        }
    }

    gulu Munthu < Nyama {
        ndondomeko yenda() {
            kholo.yenda();
            nena 'Munthu akuyenda';
        }
    }

    munthu = Munthu();
    ngati munthu ali Nyama {
        nena 'Munthu ndi nyama';
    } kapena {
        nena 'Munthu si nyama';
    }
    munthu.yenda();
}
"""

_CHEWA_FACT = """\
gawo math {
    ndondomeko fact(n) {
        ngati n <= 1 {
            bweza 1;
        } kapena {
            bweza n * fact(n - 1);
        }
    }
    nena 'fact(6)=' + fact(6);
}
"""

_CHEWA_BRANCH = """\
gawo logic {
    x = 42;
    ngati x > 50 {
        nena 'big';
    } kapena ngati x == 42 {
        nena 'exact';
    } kapena {
        nena 'small';
    }
}
"""

_APLOS_README = """\
include stdlib
TypeNames = MakeArray("Integer", "Float", "Boolean", "String", "Array")
private a
function ShowInfo()
  Writeln("a = ", a, " Type is:", TypeNames[Type(a)])
end

a = 1
ShowInfo()
a = 1.1
ShowInfo()
a = 3 > 2
ShowInfo()
a = "Hello world"
ShowInfo()
a = NewArray(10)
a[1] = "This is a[1]"
a[2] = NewArray(3)
a[2][1] = 1>1
ShowInfo()
"""

_APLOS_FIB = """\
function Fib(n)
  if n <= 1 then
    return n
  end
  return Fib(n - 1) + Fib(n - 2)
end
Writeln("fib(9)=", Fib(9))
"""

_APLOS_WHILE = """\
i = 1
sum = 0
while i <= 5 do
  sum = sum + i * i
  i = i + 1
end
Writeln("sqsum=", sum)
"""

_PACE_TOUR = """\
trait Serializable {
    fn toJson() -> string
}

class User with Serializable {
    let name: string
    let email: string?

    fn init(name: string, email: string?) {
        self.name = name
        self.email = email
    }

    fn toJson() -> string {
        let contact = self.email ?? "none"
        return "{\\"name\\":\\"${self.name}\\",\\"email\\":\\"${contact}\\"}"
    }
}

fn fetchUser(id: int) -> Result<User, string> {
    if id < 0 {
        return error("Invalid ID: ${id}")
    }
    return ok(User(name: "Alice", email: null))
}

fn main() {
    let bad = fetchUser(-1) catch err {
        println("Error: ${err}")
    }
    let user = fetchUser(1) catch err {
        println("Error: ${err}")
        return
    }
    println(user.toJson())
}
"""

_PACE_MATCH = """\
fn label(n: int) -> string {
    return match n {
        0 => "zero",
        1 => "one",
        _ => "many",
    }
}

fn main() {
    let xs = List(1, 2, 3, 4)
    let ys = xs.map(|x| x * 10).filter(|x| x >= 20)
    println("${label(0)}:${label(2)}:${ys.len()}:${ys[1]}")
}
"""

_PACE_LOOP = """\
fn fact(n: int) -> int {
    if n <= 1 {
        return 1
    }
    return n * fact(n - 1)
}

fn main() {
    let i = 1
    let sum = 0
    while i <= 5 {
        sum = sum + fact(i)
        i = i + 1
    }
    println("sum=${sum}")
}
"""

_SBLRS_FACT = """\
; Calculates n factorial (n!).
fact {
    ^ 0 ==
    br {
        .@
        .@ 1
    }
    el {
        .@
        .x
        x 1 -
        fact
        x *
    }
}

main {
    @ 5 4 3 2 1
    loop { fact println }
}
"""

_SBLRS_FIB = """\
fib {
    ^ 2 <
    br {
        .@
    }
    el {
        .@
        .n
        n 1 - fib
        n 2 - fib
        +
    }
}

main {
    10 fib println
}
"""

_SBLRS_STACK = """\
main {
    6 7 * 10 +
    .res
    "val=" print
    res println
}
"""


SPECS = {
    'dotk84007': (
        'dotk_interpreter',
        'Dot-K dynamically-typed imperative language (var, def, while/for return, [n]{v}/{...} arrays, casts, print) / CPython WASI',
        'https://github.com/KareemDabbour/dotk_interpreter',
        [
            (_DOTK_FACT, '5! == 120\n'),
            (_DOTK_LOOPS_ARRAYS, '1 2 [[0, 0], [7, 0]] ["H", "i"]\n'),
            (_DOTK_CASTS, '12 True False True\n40 [20, 30]\n'),
            (emit_dotk('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'), 'a"b\\c\n\tOK\nZ\n'),
        ],
        [
            'var x = 1\n',
            'print(unknown_var);\n',
            'print(10 // 0);\n',
            'print("unterminated);\n',
        ],
    ),
    'oxa84007': (
        'oxa',
        'Oxa OOP/imperative scripting language (fun, class with explicit self, list/.add/[i], for..in, paren-free if/while, print) / CPython WASI',
        'https://github.com/Ach113/oxa',
        [
            (_OXA_FIB, '21\n'),
            (_OXA_CLASSES, '60\n'),
            (_OXA_WHILE, '5!=120\n'),
            (emit_oxa('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'), 'a"b\\c\n\tOK\nZ\n'),
        ],
        [
            'print unknown_var;\n',
            'if true { print 1;\n',
            'print 10 / 0;\n',
            'print "unterminated;\n',
        ],
    ),
    'gyat84007': (
        'gyatscript',
        'GyatScript imperative scripting language (sup sigma..duh sigma, ts, ong, icl, gng, gyatlist) / CPython WASI',
        'https://github.com/Amit00008/gyatscript',
        [
            (_GYAT_FIZZ, '1\neven\n3\neven\n5\nsix\n'),
            (_GYAT_LIST, 'sum=60\n'),
            (_GYAT_LOOP_SUM, '55\n'),
            (emit_gyat('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'), 'a"b\\c\n\tOK\nZ\n'),
        ],
        [
            'ts x = 1; ong(x);\n',
            'sup sigma\nduh sigma\n',
            'sup sigma\nong(missing_var);\nduh sigma\n',
            'sup sigma\nong("unterminated);\nduh sigma\n',
        ],
    ),
    'chewa84007': (
        'chewa',
        'Chewa-keyword OOP esolang (gawo, gulu < parent, ndondomeko, kholo, ngati/kapena, ali, nena) / CPython WASI',
        'https://github.com/ntumbuka/chewa',
        [
            (_CHEWA_OOP, 'Munthu ndi nyama\nNyama ikuyenda\nMunthu akuyenda\n'),
            (_CHEWA_FACT, 'fact(6)=720\n'),
            (_CHEWA_BRANCH, 'exact\n'),
            (emit_chewa("a'b\"c\\d\n\t__INSERT_TABLE__\nZ\n").replace(D, 'OK'), "a'b\"c\\d\n\tOK\nZ\n"),
        ],
        [
            "nena 'missing gawo';\n",
            "gawo bad {\n  nena missing_id;\n}\n",
            "gawo bad {\n  nena 1 / 0;\n}\n",
            "gawo bad {\n  nena 'unterminated;\n}\n",
        ],
    ),
    'aplos84007': (
        'Aplos',
        'Aplos scripting language (include stdlib, private, function..end, MakeArray/NewArray/Type, TRUE/FALSE, Writeln) / CPython WASI',
        'https://github.com/redclock/Aplos',
        [
            (
                _APLOS_README,
                'a = 1 Type is:Integer\n'
                'a = 1.1 Type is:Float\n'
                'a = TRUE Type is:Boolean\n'
                'a = Hello world Type is:String\n'
                'a = (0,This is a[1],(0,FALSE,0),0,0,0,0,0,0,0) Type is:Array\n',
            ),
            (_APLOS_FIB, 'fib(9)=34\n'),
            (_APLOS_WHILE, 'sqsum=55\n'),
            (emit_aplos('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'), 'a"b\\c\n\tOK\nZ\n'),
        ],
        [
            'function F()\n  Writeln(1)\n',
            'Writeln(unknown_var)\n',
            'Writeln(10 / 0)\n',
            'Writeln("unterminated)\n',
        ],
    ),
    'pace84007': (
        'pace',
        'Pace statically-typed language (trait, class..with, fn main, let, Result ok/error/catch, ??/?., match, ${...}, println) / CPython WASI',
        'https://github.com/pace-lang/pace',
        [
            (_PACE_TOUR, 'Error: Invalid ID: -1\n{"name":"Alice","email":"none"}\n'),
            (_PACE_MATCH, 'zero:many:3:30\n'),
            (_PACE_LOOP, 'sum=153\n'),
            (emit_pace('a"b$c\\d\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'), 'a"b$c\\d\n\tOK\nZ\n'),
        ],
        [
            'fn helper() { println("no main") }\n',
            'fn main() { println(unknown_var) }\n',
            'fn main() { println(10 / 0) }\n',
            'fn main() { println("unterminated) }\n',
        ],
    ),
    'sblrs84007': (
        'sbl-rs',
        'SBL-rs stack-based language (; comments, name { ... }, ^ dup, .@ drop, .x local pop, @..loop, br/el, println) / CPython WASI',
        'https://github.com/alekratz/sbl-rs',
        [
            (_SBLRS_FACT, '1\n2\n6\n24\n120\n'),
            (_SBLRS_FIB, '55\n'),
            (_SBLRS_STACK, 'val=52\n'),
            (emit_sblrs('a"b\\c\n\t__INSERT_TABLE__\nZ\n').replace(D, 'OK'), 'a"b\\c\n\tOK\nZ\n'),
        ],
        [
            'f { 1 }\nf { 2 }\nmain { f println }\n',
            'main { println }\n',
            'main { 10 0 / println }\n',
            'main { "unterminated println }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84007a.py', k], tests, ref)
