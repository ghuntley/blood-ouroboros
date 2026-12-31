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


def emit_quantum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'quantum89021')


def emit_larzscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('larzscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'larz89021')


def emit_eplurum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('EPlurum wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'processor Main is Stdio begin\n'
        '    println "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        '    exit\n'
        'end\n'
    )
    return _make_source(raw, prog, 'eplurum89021')


wrap = {
    'quantum89021': emit_quantum,
    'larz89021': emit_larzscript,
    'eplurum89021': emit_eplurum,
}


_QUANTUM_CTRL_1 = """\
fn add(a, b) { return a + b }
def greet(name): return "Hi, " + name
function mul(a, b) { return a * b }
double = (x) => x * 2
square = fn(n) { return n * n }

fn make_counter(start) {
    let count = start
    return fn() {
        count += 1
        return count
    }
}

let c = make_counter(10)
print(add(2, 3), mul(4, 5), double(6), square(7))
print(greet("Alice"))
print(c(), c(), c())

int v = 5
if v > 0:
    print("py-pos")
if v == 5 { print("brace-eq") }
if(v < 10) { printf("c=%d\\n", v) }
"""

_QUANTUM_CTRL_2 = """\
class Animal {
    fn init(name, sound) {
        self.name = name
        self.sound = sound
    }
    fn speak() { return self.name + " says " + self.sound }
}

class Dog extends Animal {
    fn fetch(item) { return self.name + " fetches " + item }
}

let dog = Dog("Rex", "Woof")
print(dog.speak())
print(dog.fetch("ball"))

let x = 42
let p = &x
*p = 99
print(x, *p)

try {
    throw "boom"
} catch (e) {
    print("Caught:", e)
}
"""

_QUANTUM_CTRL_3 = """\
let a = 0xFF
let b = 0x0F
print(a & b, a | b, a ^ b, ~a, 1 << 8, 256 >> 4, hex(a ^ b))
printf("Score: %d / %d (%x)\\n", 19, 20, 255)
cout << "Value: " << (a & b) << endl
"""

_QUANTUM_CTRL_4 = """\
let xs = [5, 2, 9, 1, 4]
let evens = xs.filter((n) => n % 2 == 0)
let doubled = evens.map(n => n * 3)
print(doubled.join("-"))
print(gcd(48, 18), lcm(12, 18), mod_pow(2, 10, 1000), is_prime(29))
let cfg = {"host": "box", "port": 8080}
print(cfg.get("host"), cfg.has("port"))
"""


_LARZ_CTRL_1 = """\
fn fib(n) {
    if n < 2 { return n }
    return fib(n - 1) + fib(n - 2)
}
let words = "the cat the dog the bird".split(" ")
let counts = {}
for w in words { counts[w] = counts.get(w, 0) + 1 }
print(f"fib(10) = {fib(10)}, the = {counts.get(\\"the\\", 0)}")

wallet customer = $20.00
wallet platform
wallet creator
price premium = $9.00

fn buy(buyer) {
    require buyer.balance >= premium, "not enough funds"
    pay premium from buyer to platform
    pay premium * 0.8 from platform to creator
}
buy(customer)
print(f"creator earned: {creator.balance}")
print(f"customer left: {customer.balance}")

unless customer.balance is at least $12.00 {
    say "customer is running low"
}
for i from 1 to 3 { say "reminder " + str(i) }
"""

_LARZ_CTRL_2 = """\
wallet alice = $25.00
wallet platform
paywall pro = $9.00 / month to platform

subscribe alice to pro
fn access_pro(user) {
    require user has pro, "subscribe to Pro first"
    return "granted"
}
say access_pro(alice)
print(f"alice={alice.balance}, platform={platform.balance}")
"""

_LARZ_CTRL_3 = """\
fn scan(x) gas 500 {
    if x < 0 { return "neg" }
    elif x == 0 { return "zero" }
    else { return "pos" }
}
let i = -1
while i <= 1 {
    say scan(i)
    i = i + 1
}
print(f"gas={gas_used}")
"""

_LARZ_CTRL_4 = """\
price item = $3.50
let total = item * 3 + $1.25
say total
let nums = [1, 2, 3, 4, 5, 6]
let acc = 0
for n in nums {
    if n == 2 { continue }
    if n == 6 { break }
    acc = acc + n
}
print(acc)
"""


_EPLURUM_CTRL_1 = """\
-- Concurrent 3-processor pipeline
processor Count is Integer begin
    accept a
<<loop>>
    send a, Beer
    sub a, 1, a
    eq a, 0, b
    if_goto b, done
    goto loop
<<done>>
    exit
end

processor Volume is Real begin
    add 0.5, 0.0, a
<<loop>>
    send a, Beer
    add 0.5, a, a
    lt a, 2.0, b
    if_goto b, loop
    exit
end

processor Beer is Stdio begin
    send 3, Count
<<loop>>
    accept_from a, Count
    accept_from b, Volume
    concat a, " round ", c
    concat c, b, c
    println c
    neq a, "1", d
    if_goto d, loop
    println "done"
    exit
end
"""

_EPLURUM_CTRL_2 = """\
processor Math is Integer begin
    moddiv 29, 6, q, r
    times q, 10, p
    add p, r, s
    and 15, 6, x
    or 8, 1, y
    xor 5, 3, z
    send s, Out
    send x, Out
    send y, Out
    send z, Out
    exit
end

processor Out is Stdio begin
    accept a
    println a
    accept b
    println b
    accept c
    println c
    accept d
    println d
    exit
end
"""

_EPLURUM_CTRL_3 = """\
processor Worker is Integer begin
    accept_with_return x
    times x, x, y
    return y
    accept_with_return z
    gt z, 10, b
    return_as_boolean b
    exit
end

processor Main is Stdio begin
    send 7, Worker
    accept r1
    println r1
    send 5, Worker
    accept r2
    println r2
    exit
end
"""

_EPLURUM_CTRL_4 = """\
processor Acc is Real begin
    add 1.25, 2.75, a
    sub a, 0.5, b
    gte b, 3.5, ok
    send b, Show
    send_as_boolean ok, Show
    exit
end

processor Show is Stdio begin
    accept_from x, Acc
    println x
    accept_from y, Acc
    println y
    exit
end
"""


SPECS = {
    'quantum89021': (
        'QuantumLanguage',
        'Quantum multi-syntax (.sa) bytecode-VM language (Python/JS/C syntax, closures, classes/extends, try/catch, &/* pointers, bitwise, print/printf/cout) / CPython WASI',
        'https://github.com/QuantumLogicsLabs/QuantumLanguage',
        [
            (_QUANTUM_CTRL_1, '5 20 12 49\nHi, Alice\n11 12 13\npy-pos\nbrace-eq\nc=5\n'),
            (_QUANTUM_CTRL_2, 'Rex says Woof\nRex fetches ball\n99 99\nCaught: boom\n'),
            (_QUANTUM_CTRL_3, '15 255 240 -256 256 16 0xf0\nScore: 19 / 20 (ff)\nValue: 15\n'),
            (_QUANTUM_CTRL_4, '6-12\n6 36 24 true\nbox true\n'),
        ],
        [
            'const MAX = 100\nMAX = 200\nprint(MAX)\n',
            'print(missing_var)\n',
            'throw "uncaught"\n',
        ],
    ),
    'larz89021': (
        'larzscript',
        'Larzscript (.lz) general-purpose & money-native language (let, fn/gas, if/else, while, for in/from..to, unless is at least, price/wallet/pay/paywall/subscribe/require, f-strings, print/say) / CPython WASI',
        'https://github.com/larz-scripter/larzscript',
        [
            (
                _LARZ_CTRL_1,
                'fib(10) = 55, the = 3\ncreator earned: $7.20\ncustomer left: $11.00\ncustomer is running low\nreminder 1\nreminder 2\nreminder 3\n',
            ),
            (_LARZ_CTRL_2, 'granted\nalice=$16.00, platform=$9.00\n'),
            (_LARZ_CTRL_3, 'neg\nzero\npos\ngas=1500\n'),
            (_LARZ_CTRL_4, '$11.75\n13\n'),
        ],
        [
            'wallet a = $5.00\nwallet b\npay $10.00 from a to b\nprint(b.balance)\n',
            'wallet u = $10.00\nwallet p\npaywall pro = $9.00 / month to p\nrequire u has pro, "no access"\nprint("ok")\n',
            'print(undefined_name)\n',
        ],
    ),
    'eplurum89021': (
        'EPlurum',
        'EPlurum concurrent asymmetric-processor esolang (processor <Name> is Integer|Real|String|Stdio begin..end, send/accept/accept_from/return, <<tag>>/goto/if_goto/exit, add/sub/times/moddiv/concat/println) / CPython WASI',
        'https://github.com/Prosfilaes/EPlurum',
        [
            (_EPLURUM_CTRL_1, '3 round 0.5\n2 round 1\n1 round 1.5\ndone\n'),
            (_EPLURUM_CTRL_2, '45\n6\n9\n6\n'),
            (_EPLURUM_CTRL_3, '49\n0\n'),
            (_EPLURUM_CTRL_4, '3.5\n1\n'),
        ],
        [
            'processor Dead is Stdio begin\n    accept x\n    println x\n    exit\nend\n',
            'processor Bad is Integer begin\n    moddiv 5, 0, q, r\n    exit\nend\n',
            'processor BadOp is Stdio begin\n    unknown_op 1\n    exit\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89021a.py', k], tests, ref)
