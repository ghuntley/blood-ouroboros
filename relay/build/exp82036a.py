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


def emit_nicholas(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nicholas-script wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = 'println:"' + el + D + er + '"\n'
    return _make_source(raw, prog, 'nicholas82036')


def emit_vesta(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'func Main() {\n'
        '    prn("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '};\n'
    )
    return _make_source(raw, prog, 'vesta82036')


def emit_sliece(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SLIECE wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'func main<> => String\n\n'
        '$ main\n'
        '    -> "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    )
    return _make_source(raw, prog, 'sliece82036')


def emit_cobble(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cobble-Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import Console\n\n'
        'func run()\n{\n'
        '    Console.writeLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cobble82036')


def emit_kashub(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kashub wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'System.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'kashub82036')


def emit_monsoon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('monsoon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'monsoon82036')


wrap = {
    'nicholas82036': emit_nicholas,
    'vesta82036': emit_vesta,
    'sliece82036': emit_sliece,
    'cobble82036': emit_cobble,
    'kashub82036': emit_kashub,
    'monsoon82036': emit_monsoon,
}


# --- Positive controls & negative checks ---

_NS_CTRL_1 = """\
# Euler #1, running factorials, and word sort
println:1..1000[!_%3|!_%5]/+
println:1..6\\*
println:(split:"the fast golf language"," ").sortby:{-#_}
"""

_NS_CTRL_2 = """\
# Precedence, left-operand coercion, and recursion with memo
println: 1+2 * 3
println:"1"+1
println:1+"9 lives"
memo mfib n<2 = n
mfib n = mfib:n-1 + mfib:n-2
println:mfib:30
"""

_NS_CTRL_3 = """\
# Filters, buckets, maps, and ternary FizzBuzz
lo, eq, hi = [3,5,9,1,4][<4, =4, >4]
println:(lo, eq, hi)
cnt = [->] ?? 0
"mississippi"{cnt@_ += 1}
println:cnt.keys.sort{"{_}{cnt@_}"} .join:" "
1..6{println:!_%15?"FizzBuzz":!_%5?"Buzz":!_%3?"Fizz":_}
"""

_VESTA_CTRL_1 = """\
int func sum(int{} arr) {
  int total = 0;
  int i = 0;
  loop i < arr.len {
    total += arr[i];
    i++;
  }
  ret total;
}

func Main() {
  int{} nums = {4, 8, 15, 16, 23, 42};
  prnl(sum(nums));
};
"""

_VESTA_CTRL_2 = """\
int func fib(int n) {
  if n < 2 { ret n; }
  ret fib(n - 1) + fib(n - 2);
};

func Main() {
  int count = 10;
  res count = 8;
  prn("fib=");
  prnl(fib(count));
};
"""

_VESTA_CTRL_3 = """\
func Main() {
  int{} scores = {90, 85, 77};
  res scores[1] = 88;
  int grade = scores[1];
  bool ready = True;
  if grade >= 90 && ready {
    prnl("A");
  } elseif grade >= 80 && ready {
    prnl("B");
  } else {
    prnl("F");
  }
  prnl(2.5 + 1);
};
"""

_SLIECE_CTRL_1 = """\
func fact<Int32 n> => Int32
func main<> => Int32

$ fact
    n <= 1 -> 1
    -> n * fact (n - 1)

$ main
    -> fact 5
"""

_SLIECE_CTRL_2 = """\
define base = 100
func fib<Int32 n> => Int32
func main<> => Int32

$ fib
    n <= 1 -> n
    -> fib (n - 1) + fib (n - 2)

$ main
    -> base + fib 7
"""

_SLIECE_CTRL_3 = """\
func clamp<Int32 x, Int32 lo, Int32 hi> => Int32
func main<> => Int32

$ clamp
    x < lo -> lo
    x > hi -> hi
    -> x

$ main
    -> clamp 42 10 30
"""

_COBBLE_CTRL_1 = """\
// App.cbbl
import Console
import Users

module Users
{
    type User {
        name: str,
        age: int,
    }

    expose func getUser(str username) -> User
    {
        return User(username, 2);
    }
}

func run()
{
    var name = "HeathLoganCampbell"
    var u = Users.getUser("bob")
    Console.writeLine("Welcome " + name + " -> " + getRole(name) + " (" + u.name + ")")
}

func getRole(string username) -> string
{
    if username.equalsIgnoreCase("heathlogancampbell")
    {
        return "Admin";
    }
    else
    {
        return "Member"
    }
}
"""

_COBBLE_CTRL_2 = """\
import Console

func fact(int n) -> int
{
    if n <= 1
    {
        return 1;
    }
    else
    {
        return n * fact(n - 1);
    }
}

func run()
{
    var x = 6
    Console.writeLine(fact(x))
}
"""

_COBBLE_CTRL_3 = """\
import Console
import MathMod

module MathMod
{
    value Pair {
        a: int,
        b: int,
    }

    expose func sumPair(int x, int y) -> int
    {
        var p = Pair(x, y)
        return p.a + p.b
    }
}

func run()
{
    Console.writeLine(MathMod.sumPair(17, 25))
}
"""

_KASHUB_CTRL_1 = """\
let health = 8
let name = player.getName()

print "Hello, " + name + "!"
if (health < 10) {
    print "Low health!"
}
"""

_KASHUB_CTRL_2 = """\
crashguard(timeout=10000, minFps=25) {
    let ores = scanner.blocks("diamond_ore", 64)
    if (ores.count > 0) {
        System.print("Found " + ores.count + " at " + ores[0].x)
    }
}
"""

_KASHUB_CTRL_3 = """\
const limit = 5
fn fact(n) {
    if (n <= 1) {
        return 1
    }
    return n * fact(n - 1)
}
let i = 1
let total = 0
while (i <= limit) {
    if (i == 3) {
        i = i + 1
        continue
    }
    total = total + i
    i = i + 1
}
System.print(fact(limit) + ":" + total)
"""

_MONSOON_CTRL_1 = """\
# Guess check
secret = 7
guess = 9
if guess is more than secret
    print "Too high"
else
    print "Too low"
"""

_MONSOON_CTRL_2 = """\
count = 0
total = 0
repeat until count is 5
    count = count + 1
    total = total + count
print total
"""

_MONSOON_CTRL_3 = """\
T is tree, solid
@ is hero, picture knight
world
    TTTT
    T@.T
    TTTT
hero moves with arrow keys
answer = "Tell me more"
if answer is "Tell me more"
    say "The cave to the east is full of slimes."
"""


SPECS = {
    'nicholas82036': (
        'nicholas-script',
        'NS golf/array language (name:args, left-operand coercion, map/filter/fold/scan/sort blocks, memo, println) / CPython WASI',
        'https://github.com/exynoxx/nicholas-script',
        [
            (_NS_CTRL_1, '233168\n[1,2,6,24,120]\n["language","fast","golf","the"]\n'),
            (_NS_CTRL_2, '9\n11\n10\n832040\n'),
            (_NS_CTRL_3, '([3,1],[4],[5,9])\ni4 m1 p2 s4\n1\n2\nFizz\n4\nBuzz\n'),
        ],
        [
            'println:10/0\n',
            'println:undefined_symbol + 1\n',
        ],
    ),
    'vesta82036': (
        'Vesta-Lang',
        'Vesta compiled language (func Main, int/flt/str/bool/arrays, res reassignment, if/elseif/else, loop, prn/prnl) / CPython WASI',
        'https://github.com/Rasa8877/Vesta-Lang',
        [
            (_VESTA_CTRL_1, '108\n'),
            (_VESTA_CTRL_2, 'fib=21\n'),
            (_VESTA_CTRL_3, 'B\n3.5\n'),
        ],
        [
            'func Main() {\n    int x = 10;\n    x = 20;\n};\n',
            'int func helper() {\n    ret 1;\n}\n',
        ],
    ),
    'sliece82036': (
        'SLIECE',
        'SLIECE statically-typed functional bytecode language (func <params> => Type, $ name, define, cond -> val guards) / CPython WASI',
        'https://github.com/MartinB-E/SLIECE',
        [
            (_SLIECE_CTRL_1, '120\n'),
            (_SLIECE_CTRL_2, '113\n'),
            (_SLIECE_CTRL_3, '30\n'),
        ],
        [
            'func bad<Int32 x> => Int32\nfunc main<> => Int32\n$ bad\n    x > 0 -> 1\n$ main\n    -> bad 5\n',
            'func helper<> => Int32\n$ helper\n    -> 42\n',
        ],
    ),
    'cobble82036': (
        'Cobble-Lang',
        'Cobble modular typed scripting language (import, module, value/type, func/expose func, var, if/else, Console.writeLine) / CPython WASI',
        'https://github.com/HeathLoganCampbell/Cobble-Lang',
        [
            (_COBBLE_CTRL_1, 'Welcome HeathLoganCampbell -> Admin (bob)\n'),
            (_COBBLE_CTRL_2, '720\n'),
            (_COBBLE_CTRL_3, '42\n'),
        ],
        [
            'import Console\nfunc helper() {\n    Console.writeLine("no run")\n}\n',
            'import Console\nfunc run() {\n    Console.writeLine(missingVar)\n}\n',
        ],
    ),
    'kashub82036': (
        'kashub',
        'KHScript automation scripting language (let/const/fn/if/else/while/for/crashguard/System.print/print) / CPython WASI',
        'https://github.com/KasperStudios/kashub',
        [
            (_KASHUB_CTRL_1, 'Hello, Steve!\nLow health!\n'),
            (_KASHUB_CTRL_2, 'Found 1 at 10\n'),
            (_KASHUB_CTRL_3, '120:12\n'),
        ],
        [
            'const x = 5\nx = 6\n',
            'System.print("unclosed)\n',
        ],
    ),
    'monsoon82036': (
        'monsoon',
        'Monsoon imperative and game-scripting language (print/say/if/else/repeat until/is/is more than/world) / CPython WASI',
        'https://github.com/Sambit1110/monsoon',
        [
            (_MONSOON_CTRL_1, 'Too high\n'),
            (_MONSOON_CTRL_2, '15\n'),
            (_MONSOON_CTRL_3, 'The cave to the east is full of slimes.\n'),
        ],
        [
            'print missing_variable\n',
            'if 1 is 1\nprint "bad indent"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82036a.py', k], tests, ref)
