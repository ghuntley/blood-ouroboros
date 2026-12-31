D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s, extra_escape=''):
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
        elif c in extra_escape:
            out.append('\\' + c)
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


def emit_eiwa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('eiwa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left, '$') + D + _escape_c_double(right, '$') + '")\n'
    return _make_source(raw, prog, 'eiwa88051')


def emit_excession(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('excession wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left, '{}') + D + _escape_c_double(right, '{}') + '"\n'
    return _make_source(raw, prog, 'excession88051')


def emit_spicy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SPICY wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'spicy88051')


wrap = {
    'eiwa88051': emit_eiwa,
    'excession88051': emit_excession,
    'spicy88051': emit_spicy,
}


# --- Positive controls & negative checks ---

_EIWA_CTRL_1 = """\
// Composition over inheritance: contract + skill + type + implement
contract Notifier {
    fun send(msg: String)
}

skill EmailAlert : Notifier {
    fun alert(title: String) {
        send("[ALERT] $title")
    }
}

type User(val email: String) : Notifier + EmailAlert {
    implement fun send(msg: String) {
        println("Sending to $email: $msg")
    }
}

val user = User("alice@eiwa.dev")
user.alert("Deploy succeeded!")
"""

_EIWA_CTRL_2 = """\
// OOP methods vs decoupled receiver extensions + string interpolation
type Member(val name: String, val role: String) {
    fun isModerator(): Bool = role == "admin" || role == "mod"
    fun greet(): String = "Welcome, $name"
}

type Customer(val name: String, val role: String)

fun Customer.isModerator(): Bool = this.role == "admin" || this.role == "mod"
fun Customer.greet(): String = "Welcome, ${this.name}"

val member = Member("Alice", "admin")
val customer = Customer("Bob", "user")

println("${member.greet()} (${member.isModerator()})")
println("${customer.greet()} (${customer.isModerator()})")
"""

_EIWA_CTRL_3 = """\
// Operator overloading, lists, maps ('of'), recursion, and test block
import { assert } from "std.core"

type Box(val v: Int) {
    operator fun plus(other: Box): Box {
        return Box(this.v + other.v)
    }
}

fun fib(n: Int): Int {
    if (n <= 1) {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

val airports = ["GRU" of "Sao Paulo", "NRT" of "Tokyo"]
val b = Box(19) + Box(23)
val nums = [1, 2, 3, 4]
var sum = 0
for (x in nums) {
    sum += x
}
test "box math" {
    assert(b.v == 42)
    assert(fib(7) == 13)
}
println("b=${b.v} fib7=${fib(7)} sum=$sum nrt=${airports["NRT"]}")
"""

_EIWA_CTRL_4 = """\
// Stackless task coroutines (.await()) and null safety (?. / ?: / !!)
fun fetchScore(k: Int): Int {
    return k * 10 + 2
}

val taskA = task { fetchScore(2) }
val taskB = task { fetchScore(3) }
val total = taskA.await() + taskB.await()

val nick: String? = null
val display = nick ?: "guest"
val present: String? = "eiwa"
println("score=$total user=$display upper=${present?.uppercase()}!")
"""

_EXCESSION_CTRL_1 = """\
# Trading rule: exact decimal money, percentages, units, and trailing if
fn buy(qty: Qty[shares], symbol: Str, price: Money[USD])
    let fee = 1% of (price * 3)
    let total = price * 3 + fee
    print "BUY {qty} of {symbol} at {price} (fee {fee}, total {total})"

let closes = [$118.50, $121.00, $120.50]
let price = $100.00
let avg = average(closes)

buy(3 shares, "SPY", price) if price < avg
buy(5 shares, "QQQ", $999.00) if price > avg
"""

_EXCESSION_CTRL_2 = """\
# Division operators (/, div, mod), inclusive/exclusive ranges, var mutation
var sum_inc = 0
for i in 1..5
    sum_inc += i

var sum_exc = 0
for j in 1..<5
    sum_exc += j

let a = 7 / 2
let b = 7 div 2
let c = 7 mod 2
print "inc={sum_inc} exc={sum_exc} div={a}/{b}/{c}"
"""

_EXCESSION_CTRL_3 = """\
# Records, value-copy list semantics, python math module, recursion
use python "math"

record Point
    x: Float
    y: Float

fn fact(n)
    if n <= 1
        return 1
    return n * fact(n - 1)

let p = Point(x: 3.0, y: 4.0)
let dist = math.sqrt(p.x * p.x + p.y * p.y)
let orig = [10, 20, 30]
var copy_list = orig
copy_list[0] = 99
print "p={p} dist={dist} orig={orig} copy={copy_list} fact6={fact(6)}"
"""

_EXCESSION_CTRL_4 = """\
# Exact decimal addition, percentage of money, and strict Bool conditions
let sum = $0.10 + $0.20
let pct = 5% of $200.00
let items = []
if items.is_empty() and sum == $0.30
    print "exact={sum} pct={pct} days={200 days}"
else
    print "unexpected"
"""

_SPICY_CTRL_1 = """\
// Overview test: functions with implicit return, let, if/elseif/else, for range
fun add(x, y) {
  x + y
}

let a = 3
let b = 4
print add(a, b)

if true {
  print "This is true"
} elseif false {
  print "This won't run"
} else {
  print "Fallback"
}

for i in 0..2 {
  print i
}
"""

_SPICY_CTRL_2 = """\
/* Recursive Fibonacci and while countdown loop */
fun fib(n) {
  if n <= 1 {
    n
  } else {
    fib(n - 1) + fib(n - 2)
  }
}

let k = 3
while k > 0 {
  print k
  k = k - 1
}
print fib(8)
"""

_SPICY_CTRL_3 = """\
// do-while loop, modulo, and boolean operators
let n = 0
do {
  n = n + 1
  print n
} while n < 1

let ok = (17 % 5 == 2) && (!false || false)
if ok {
  print "mod-bool-ok"
} else {
  print "fail"
}
"""

_SPICY_CTRL_4 = """\
// String concatenation, escapes, and nested function calls
fun tag(s) {
  "[" + s + "]"
}

fun pair(a, b) {
  tag(a) + "\\t" + tag(b)
}

print pair("alpha", "\\"beta\\"")
"""


SPECS = {
    'eiwa88051': (
        'eiwa',
        'Kotlin-inspired statically-typed systems language (contract/skill/type/implement composition, receiver extensions, operator fun, task/await, null safety, maps with of, string interpolation, println) / CPython WASI',
        'https://github.com/eiwa-lang/eiwa',
        [
            (_EIWA_CTRL_1, 'Sending to alice@eiwa.dev: [ALERT] Deploy succeeded!\n'),
            (_EIWA_CTRL_2, 'Welcome, Alice (true)\nWelcome, Bob (false)\n'),
            (_EIWA_CTRL_3, 'b=42 fib7=13 sum=10 nrt=Tokyo\n'),
            (_EIWA_CTRL_4, 'score=54 user=guest upper=EIWA!\n'),
        ],
        [
            'println("unterminated\n',
            'val x = 1\nx = 2\n',
            'contract C { fun ping() }\ntype Bad() : C { }\n',
            'import { assert } from "std.core"\nassert(false)\n',
        ],
    ),
    'excession88051': (
        'excession',
        'Python-like statically-checked language with exact decimal money ($0.10), percentages (5% of $200), checked units (shares/days), div/mod, inclusive/exclusive ranges, value-copy records/lists, and trailing if / CPython WASI',
        'https://github.com/muratagenc/excession',
        [
            (_EXCESSION_CTRL_1, 'BUY 3 shares of SPY at $100.00 (fee $3.00, total $303.00)\n'),
            (_EXCESSION_CTRL_2, 'inc=15 exc=10 div=3.5/3/1\n'),
            (_EXCESSION_CTRL_3, 'p=Point(x: 3.0, y: 4.0) dist=5.0 orig=[10, 20, 30] copy=[99, 20, 30] fact6=720\n'),
            (_EXCESSION_CTRL_4, 'exact=$0.30 pct=$10.00 days=200 days\n'),
        ],
        [
            'let cash = $500.00\nlet pos = 3 shares\nprint cash + pos\n',
            'let x = 1\nmesage = 2\n',
            'if 1\n    print "no"\n',
            'print "unterminated\n',
        ],
    ),
    'spicy88051': (
        'SPICY_4115_PLT',
        'SPICY imperative language (let vars, fun with implicit/explicit return & recursion, if/elseif/else, for..in range, while, do..while, Int/Bool/String, print) / CPython WASI',
        'https://github.com/SuYirouCrystal/SPICY_4115_PLT',
        [
            (_SPICY_CTRL_1, '7\nThis is true\n0\n1\n2\n'),
            (_SPICY_CTRL_2, '3\n2\n1\n21\n'),
            (_SPICY_CTRL_3, '1\nmod-bool-ok\n'),
            (_SPICY_CTRL_4, '[alpha]\t["beta"]\n'),
        ],
        [
            'print "unterminated\n',
            'let x = 3 + true\n',
            'if 42 { print "bad" }\n',
            'fun f() { print "missing brace"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88051a.py', k], tests, ref)
