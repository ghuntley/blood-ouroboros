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


def _escape_dq(s):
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
        elif c == '\0':
            out.append('\\0')
        elif o < 32 or o == 127:
            raise ValueError(f'Unsupported ASCII control char {o:#x}')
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


def emit_minj(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MinJ wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_dq(left) + D + _escape_dq(right) + '"\n'
    return _make_source(raw, prog, 'minj93007')


def emit_rasfix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'Console.Print("' + _escape_dq(left) + D + _escape_dq(right) + '")\n'
    return _make_source(raw, prog, 'rasfix93007')


wrap = {
    'minj93007': emit_minj,
    'rasfix93007': emit_rasfix,
}


_MINJ_CTRL_1 = """\
// Classes, methods, recursion, and for..to..step loops
class Counter:
    var count = 0
    method inc(delta):
        count = count + delta
    end
    method get():
        return count
    end
end

func factorial(n):
    if n <= 1 then:
        return 1
    end
    return n * factorial(n - 1)
end

func factLoop(n):
    var r = 1
    for i = 1 to n do:
        r = r * i
    end
    return r
end

var c = new Counter()
c.inc(3)
c.inc(4)
print c.get()
print factorial(5)
print factLoop(6)
"""

_MINJ_CTRL_2 = """\
/* Lists, foreach, dynamic var, static int, val, and boolean operators */
var any = 10
any = "now a String!"
print any

val PI = 3.14
int total = 0
var nums = [2, 4, 6, 8]
foreach n in nums do:
    total = total + n
end
print total
print PI

var a = true and false
var b = true xor false
var c = a || b
var d = !a && not false
print a
print b
print c
print d
"""

_MINJ_CTRL_3 = """\
// While loop, if/elseif/else, step, empty string/char printing
var sum = 0
while sum < 8 do:
    if sum % 3 == 0 then:
        print "fizz"
    elseif sum % 3 == 1 then:
        print sum
    else:
        print "other"
    end
    sum = sum + 1
end

for int k = 2 to 10 step 3 do:
    print k
end

String emptyS = ""
char nul = '\\0'
print emptyS
print nul
"""

_MINJ_CTRL_4 = """\
// Multi-declaration, unary negation, floats, and escaped strings
var x, y = 7
print x + y
x = -3
print x * 4 + 1
float fl = 2.5f
print fl
print "A\\tB\\"C\\"\\\\D"
"""


_RASFIX_CTRL_1 = """\
^^ Variables, annotations, conditionals, loops, and strict equality
release counter: Required[int] = 4
while counter > 0
    Console.Print(counter :: ",")
    release counter: Required[int] = counter - 1 ^^ ignored redeclare
    counter = counter - 1
Console.PrintLine("done")

release val_a: Required[int] = 10
so val_a >= 10
    Console.PrintLine("big")
so val_a <= 5
    Console.PrintLine("smol")
else
    Console.PrintLine("mid")

Console.PrintLine(5 == "5")
Console.PrintLine(true and not false)
for i = 1, 10, 3
    Console.Print(i :: " ")
Console.PrintLine("")
"""

_RASFIX_CTRL_2 = """\
^^ 1-indexed lists, slicing, string methods, dicts, and for..in
release items: Required[list] = ["alpha", "beta", "gamma", "delta"]
Console.PrintLine(items[1])
Console.PrintLine("-".join(items[2:]))
Console.PrintLine("|".join(items[:2]))

release s: Required[string] = "  Hello, World  "
Console.PrintLine(s.trim().upper().replace("WORLD", "RASFIX"))
Console.PrintLine("rasfix".substr(2, 3) :: ":" :: "rasfix".index_of("fix") :: ":" :: "rasfix".index_of("zz"))

release user: Required[dict] = {"name": "ras", "level": 5}
user.insert("level", 6)
user.remove("name")
Console.PrintLine(user["level"])
Console.PrintLine(user.get("missing"))
Console.PrintLine("level" in user)
for k in user
    Console.PrintLine(k :: "=" :: user[k])
"""

_RASFIX_CTRL_3 = """\
^^ Classes, inheritance, _private, __str__, yield, try/catch/finally
class Animal
    fn init(self, name: Required[string])
        self.name = name
    fn _tag(self)
        return "[" :: self.name :: "]"
    fn speak(self)
        Console.PrintLine(self._tag() :: " speaks")
    fn __str__(self)
        return "Animal(" :: self.name :: ")"

class Dog -> Animal
    fn speak(self)
        Console.PrintLine(self.name :: " says woof")

release d: Required[any] = Dog("Rex")
d.speak()
Console.PrintLine(d)

fn squares(n: Required[int])
    for i = 1, n
        yield i * i

Console.PrintLine(squares(4))

try
    throw "boom"
catch err
    Console.PrintLine("caught:" :: err)
finally
    Console.PrintLine("always")
"""

_RASFIX_CTRL_4 = """\
^^ Accessing borrow lifetime, unchanging constant, and match Result
release score: Required[int] = 42
release ref: Accessing[int] = &score
Console.PrintLine("borrowed=" :: ref)

unchanging limit: Required[int] = 99
Console.PrintLine("limit=" :: limit)

fn ok_fn()
    return 7

fn bad_fn()
    throw "failed_op"

match Result<Success, Fail()>
    Method[ok_fn()]
    case Success => Console.PrintLine("ok_branch")
    case Fail(err) => Console.PrintLine("unexpected:" :: err)

match Result<Success, Fail()>
    Method[bad_fn()]
    case Success => Nothing()
    case Fail(err) => {
        Console.PrintLine("handled:" :: err)
    }
"""


SPECS = {
    'minj93007': (
        'MinJ',
        'MinJ statically+dynamically typed JVM language (var/val/int/float/double/boolean/char/String, if/elseif/else/end, while/for/foreach, func/class/method/new, [lists], &&/and/||/or/^/xor/!, print) / CPython WASI',
        'https://github.com/Conava/MinJ',
        [
            (_MINJ_CTRL_1, '7\n120\n720\n'),
            (_MINJ_CTRL_2, 'now a String!\n20\n3.14\nfalse\ntrue\ntrue\ntrue\n'),
            (
                _MINJ_CTRL_3,
                'fizz\n1\nother\nfizz\n4\nother\nfizz\n7\n2\n5\n8\n""\n\'\\0\'\n',
            ),
            (_MINJ_CTRL_4, '14\n-11\n2.5\nA\tB"C"\\D\n'),
        ],
        [
            'val PI = 3.14\nPI = 3.0\n',
            'int n = 5\nn = "oops"\n',
            'print missing_var\n',
            'print "bad\\q"\n',
        ],
    ),
    'rasfix93007': (
        'rasfix',
        'rasfix 1-indexed indentation-based language (release/Required/Optional/Accessing/unchanging, ^^ comments, :: concat, so/else, while/for, fn/yield, class -> inheritance, try/catch/finally, Console.Print/PrintLine) / CPython WASI',
        'https://github.com/coucoubobby/rasfix',
        [
            (_RASFIX_CTRL_1, '4,3,2,1,done\nbig\nfalse\ntrue\n1 4 7 10 \n'),
            (
                _RASFIX_CTRL_2,
                'alpha\nbeta-gamma-delta\nalpha|beta\nHELLO, RASFIX\nasf:4:0\n6\nNone\ntrue\nlevel=6\n',
            ),
            (
                _RASFIX_CTRL_3,
                'Rex says woof\nAnimal(Rex)\n[1, 4, 9, 16]\ncaught:boom\nalways\n',
            ),
            (
                _RASFIX_CTRL_4,
                'borrowed=42\nlimit=99\nok_branch\nhandled:failed_op\n',
            ),
        ],
        [
            'unchanging x: Required[int] = 5\nx = 6\n',
            'release x: Required[int] = 5\nrelease r: Accessing[int] = &x\nx = 9\nConsole.PrintLine(r)\n',
            'class Secret\n    fn _hidden(self)\n        return 1\nrelease s: Required[any] = Secret()\ns._hidden()\n',
            'release xs: Required[list] = [10, 20]\nConsole.PrintLine(xs[0])\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {
    'minj93007': ['/tools/exp93007a.py', '/tools/lang_minj.py'],
    'rasfix93007': ['/tools/exp93007a.py', '/tools/lang_rasfix.py'],
}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp93007a.py', k], tests, ref)
