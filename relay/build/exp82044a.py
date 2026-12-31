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


def emit_phorj(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Phorj wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{')
    er = _escape_c_double(right).replace('{', '\\{')
    prog = (
        'package Main;\n'
        'import Core.Output;\n'
        'import Core.Runtime.Entry;\n'
        'import Core.Runtime.EntryKind;\n\n'
        '#[Entry(kind: EntryKind.Cli)]\n'
        'function main(): void {\n'
        '    Output.printLine("' + el + D + er + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'phorj82044')


def emit_pome(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pome wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'strict pome;\n'
        'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'pome82044')


def emit_caria(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Caria wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'rune main() -> int {\n'
        '    say("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    ret 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'caria82044')


def emit_tantu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Tantu wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() -> Unit:\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'tantu82044')


def emit_springpl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Spring-PL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main(args) {\n'
        '    println "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        '}\n'
    )
    return _make_source(raw, prog, 'springpl82044')


def emit_keikaku(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Keikaku wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'declare("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'keikaku82044')


wrap = {
    'phorj82044': emit_phorj,
    'pome82044': emit_pome,
    'caria82044': emit_caria,
    'tantu82044': emit_tantu,
    'springpl82044': emit_springpl,
    'keikaku82044': emit_keikaku,
}


# --- Positive controls & negative checks ---

_PHORJ_CTRL_1 = """\
package Main;

import Core.Output;
import Core.Map;
import Core.String;
import Core.Runtime.Entry;
import Core.Runtime.EntryKind;

function findUser(Map<string, string> users, string name): string? {
    return users.get(name);
}

#[Entry(kind: EntryKind.Cli)]
function main(): void {
    var users = ["ann" => "Ann"];
    string? missing = findUser(users, "bob");
    string? found = findUser(users, "ann");
    Output.printLine(missing?.upperCase() ?? "no such user");
    Output.printLine(found?.upperCase() ?? "none");
}
"""

_PHORJ_CTRL_2 = """\
package Main;

import Core.Output;
import Core.Runtime.Entry;
import Core.Runtime.EntryKind;

enum Payment { Card(string last4), Transfer(string iban), Cash }

function label(Payment p): string {
    return match (p) {
        Card(last4) => "card ending {last4}",
        Transfer(iban) => "transfer from {iban}",
        Cash() => "cash"
    };
}

class Box<T> {
    constructor(private T value) {}
    function get(): T {
        return this.value;
    }
}

#[Entry(kind: EntryKind.Cli)]
function main(): void {
    var b = new Box(42);
    Output.printLine("{b.get()}");
    Output.printLine(label(Card("1234")));
    Output.printLine(label(Cash()));
}
"""

_PHORJ_CTRL_3 = """\
package Main;

import Core.Output;
import Core.Runtime.Entry;
import Core.Runtime.EntryKind;

function describe(int n): string { return "int:{n}"; }
function describe(string s): string { return "str:{s}"; }
function doubled(int x): int { return x * 2; }

function parseAge(string s): Result<int, string> {
    if (s == "bad") {
        return new Result.Failure("err");
    }
    return new Result.Success(20);
}

function nextYear(string s): Result<int, string> {
    var age = parseAge(s)?;
    return new Result.Success(age + 1);
}

#[Entry(kind: EntryKind.Cli)]
function main(): void {
    mutable int total = 0;
    for (int i in 1..=4) {
        total += i;
    }
    var r = nextYear("ok");
    Output.printLine("{describe(total)} {describe("hi")} {5.doubled().doubled()} {r.value()}");
}
"""

_POME_CTRL_1 = """\
strict pome;

var x = 10;
var message = "Hello";
var items = [1, 2, 3];
var person = { name: "Alice", age: 30 };

x += 5;
var status = x > 10 ? "High" : "Low";
print(message, person.name, status, items[2]);
"""

_POME_CTRL_2 = """\
strict pome;

var fruits = ["apple", "banana", "cherry"];
for (var f in fruits) {
    if (f == "banana") break;
    print(f);
}

var sum = 0;
for (var i = 0; i < 6; i = i + 1) {
    if (i % 2 == 0) continue;
    sum += i;
}
print(sum);
"""

_POME_CTRL_3 = """\
strict pome;

class Animal {
    fun init(name) { this.name = name; }
    fun greet() { print("Hello, I am", this.name); }
}

class Dog extends Animal {
    fun greet() {
        super.greet();
        print("Woof!");
    }
}

fun makeCounter(start) {
    var n = start;
    return fun () {
        n += 1;
        return n;
    };
}

var dog = Dog("Buddy");
dog.greet();
var c = makeCounter(10);
print(c(), c());
"""

_CARIA_CTRL_1 = """\
rune fib(n: int) -> int {
    if n <= 1 {
        ret n
    }
    ret fib(n - 1) + fib(n - 2)
}

rune main() -> int {
    x := 10
    y := 5
    say(x + y)
    say(fib(10))
    ret 0
}
"""

_CARIA_CTRL_2 = """\
summon std.math
summon std.string

rune add_ten(v: int) -> int {
    ret v + 10
}

rune main() -> int {
    items := [10, 20, 30]
    meta := {"port": 8080}
    code := 200
    status := when code {
        200 => "OK",
        404 => "Not Found",
        else => "Error"
    }
    say(concat(status, ":", items.len, ":", meta["port"]))
    say(clamp(150, 0, 100) |> add_ten)
    ret 0
}
"""

_CARIA_CTRL_3 = """\
rune check_user(uid: int) -> int {
    guard uid > 0 else {
        say("invalid")
        ret 1
    }
    unless uid == 99 {
        say("allowed")
    }
    ret 0
}

rune main() -> int {
    acc := 0
    for i in 0..10 step 2 {
        acc := acc + i
    }
    say(acc)
    check_user(0)
    check_user(7)
    ret 0
}
"""

_TANTU_CTRL_1 = """\
enum Shape:
    Circle(Float)
    Rect(Float, Float)

fn area(s: Shape) -> Float:
    match s:
        Circle(r) => 3.0 * r * r
        Rect(w, h) => w * h

fn main() -> Unit:
    print(area(Circle(2.0)))
    print(area(Rect(3.0, 4.0)))
"""

_TANTU_CTRL_2 = """\
fn map_list[T, U](xs: List[T], f: (T) -> U) -> List[U]:
    var out: List[U] = []
    for x in xs:
        out = push(out, f(x))
    out

struct Pair[A, B]:
    first: A
    second: B

fn safe_div(a: Int, b: Int) -> Result[Int, String]:
    if b == 0:
        Err("div0")
    else:
        Ok(a / b)

fn compute() -> Result[Int, String]:
    let v = safe_div(20, 4)?
    Ok(v + 1)

fn main() -> Unit:
    let doubled = map_list([1, 2, 3], (x) => x * 2)
    let p = Pair(doubled[2], compute())
    print(p.first)
    match p.second:
        Ok(v) => print(v)
        Err(e) => print(e)
"""

_TANTU_CTRL_3 = """\
fn worker(ch: chan[Int]) -> Unit:
    send(ch, 42)
    close(ch)

fn main() -> Unit:
    let ch = chan[Int]()
    spawn worker(ch)
    select:
        v = recv(ch) =>
            match v:
                Some(n) => print(n)
                None => print("closed")
        else =>
            print("empty")
"""

_SPRING_CTRL_1 = """\
[]
[/]

struct Person {
    prv prop mood;

    pub def setMood(self, v) {
        $v -> $self.mood;
    }

    pub def sayMood(self) {
        if $self.mood == "happy" {
            println "yay im happy!";
        }
        elif $self.mood == "sad" {
            println "im sad ;(";
        }
        else {
            println "unknown mood...";
        }
    }
}

-- create and greet
def main(args) {
    declare new Person -> $p;
    $p.setMood $p, string "happy";
    $p.sayMood $p;
    $p.setMood $p, string "sad";
    $p.sayMood $p;
}
"""

_SPRING_CTRL_2 = """\
def fact(n) {
    if $n <= 1 {
        return 1;
    }
    return $n * fact($n - 1);
}

def main(args) {
    declare [1, 2, 3, 4] -> $nums;
    declare 0 -> $sum;
    each $x in $nums {
        $sum + $x -> $sum;
    }
    println $sum;
    println fact(5);
}
"""

_SPRING_CTRL_3 = """\
def main(args) {
    declare 3 -> $i;
    declare 1 -> $acc;
    while $i > 0 {
        $acc * $i -> $acc;
        $i - 1 -> $i;
    }
    println "prod=" + string $acc;
}
"""

_KEIKAKU_CTRL_1 = """\
# Asynchronous Protocol
async protocol fetch_data(id):
    sleep(100)
    yield "data_" + text(id)

# Generator with Delegation
sequence aggregator():
    delegate fetch_data(1)
    delegate fetch_data(2)

cycle through aggregator() as item:
    declare("Received:", item)
"""

_KEIKAKU_CTRL_2 = """\
sequence counter(limit):
    i = 1
    cycle while i <= limit:
        foresee i % 2 == 0:
            yield text(i) + ":even"
        otherwise:
            yield text(i) + ":odd"
        i = i + 1

cycle through counter(4) as tag:
    declare(tag)
"""

_KEIKAKU_CTRL_3 = """\
protocol risky(x):
    foresee x < 0:
        disrupt "negative"
    return x * 10

attempt:
    val = await risky(-5)
    declare(val)
recover err:
    declare("caught:" + err)

declare(await risky(3))
"""


SPECS = {
    'phorj82044': (
        'phorj',
        'Phorj statically-typed PHP-approachable language (enums/match/generics/Result/optionals/Output.printLine) / CPython WASI',
        'https://github.com/tmessaoudi-official/phorj',
        [
            (_PHORJ_CTRL_1, 'no such user\nANN\n'),
            (_PHORJ_CTRL_2, '42\ncard ending 1234\ncash\n'),
            (_PHORJ_CTRL_3, 'int:10 str:hi 20 21\n'),
        ],
        [
            'package Main;\nimport Core.Output;\nfunction main(): void {\n    Output.printLine("missing entry");\n}\n',
            'package Main;\nimport Core.Output;\nimport Core.Runtime.Entry;\nimport Core.Runtime.EntryKind;\n#[Entry(kind: EntryKind.Cli)]\nfunction main(): void {\n    string? u = null;\n    Output.printLine(u.upperCase());\n}\n',
            'package Main;\nimport Core.Output;\nimport Core.Runtime.Entry;\nimport Core.Runtime.EntryKind;\nenum E { A, B }\n#[Entry(kind: EntryKind.Cli)]\nfunction main(): void {\n    var x = A();\n    var y = match (x) { A() => "a" };\n    Output.printLine(y);\n}\n',
        ],
    ),
    'pome82044': (
        'Pome',
        'Pome register-VM dynamic OOP language (strict pome/var/fun/class extends/super/for..in/ternary/print) / CPython WASI',
        'https://github.com/Pomilon/Pome',
        [
            (_POME_CTRL_1, 'Hello Alice High 3\n'),
            (_POME_CTRL_2, 'apple\n9\n'),
            (_POME_CTRL_3, 'Hello, I am Buddy\nWoof!\n11 12\n'),
        ],
        [
            'strict pome;\nx = 10;\nprint(x);\n',
            'print("unterminated);\n',
        ],
    ),
    'caria82044': (
        'Caria',
        'Caria AOT scripting language (rune main/summon/:=/say/when/guard/unless/|>/for..in..step/arrays/maps) / CPython WASI',
        'https://github.com/SabilMurti/Caria',
        [
            (_CARIA_CTRL_1, '15\n55\n'),
            (_CARIA_CTRL_2, 'OK:3:8080\n110\n'),
            (_CARIA_CTRL_3, '20\ninvalid\nallowed\n'),
        ],
        [
            'rune helper() -> int {\n    say("no main")\n    ret 0\n}\n',
            'rune main() -> int {\n    x = 5\n    say(x)\n    ret 0\n}\n',
        ],
    ),
    'tantu82044': (
        'tantu-lang',
        'Tantu indentation-based typed CSP language (enum/struct/fn/match/let/var/Option/Result/?/spawn/chan/select/print) / CPython WASI',
        'https://github.com/DRACULA1729/tantu-lang',
        [
            (_TANTU_CTRL_1, '12.0\n12.0\n'),
            (_TANTU_CTRL_2, '6\n6\n'),
            (_TANTU_CTRL_3, '42\n'),
        ],
        [
            'fn main() -> Unit:\n    let x = 1\n    x = 2\n    print(x)\n',
            'fn main() -> Unit:\n    var x = 1\n    let f = (y) => x + y\n    print(f(2))\n',
        ],
    ),
    'springpl82044': (
        'spring-pl',
        'Spring-PL OOP scripting language (struct/prv/pub/prop/def/declare/->/if-elif-else/each/println) / CPython WASI',
        'https://github.com/kamkow1/spring-pl',
        [
            (_SPRING_CTRL_1, 'yay im happy!\nim sad ;(\n'),
            (_SPRING_CTRL_2, '10\n120\n'),
            (_SPRING_CTRL_3, 'prod=6\n'),
        ],
        [
            'struct S { prv prop x; }\ndef main(args) {\n    declare new S -> $s;\n    println $s.x;\n}\n',
            'def helper() {\n    println "no main";\n}\n',
        ],
    ),
    'keikaku82044': (
        'keikaku-programming-language',
        'Keikaku generator/async language (async protocol/sequence/yield/delegate/cycle through/foresee/attempt-recover/declare) / CPython WASI',
        'https://github.com/regaan/keikaku-programming-language',
        [
            (_KEIKAKU_CTRL_1, 'Received: data_1\nReceived: data_2\n'),
            (_KEIKAKU_CTRL_2, '1:odd\n2:even\n3:odd\n4:even\n'),
            (_KEIKAKU_CTRL_3, 'caught:negative\n30\n'),
        ],
        [
            'disrupt "uncaught"\n',
            'declare("unclosed)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82044a.py', k], tests, ref)
