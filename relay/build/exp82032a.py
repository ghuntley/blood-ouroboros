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


_MCA_ESC = {
    '\\': '\\\\',
    "'": "\\'",
    '\n': '\\n',
    '\r': '\\r',
    '\t': '\\t',
    '\0': '\\0',
    '\b': '\\b',
    '\f': '\\f',
    '\v': '\\v',
    '\a': '\\a',
}


def _escape_mca_single(s):
    out = []
    for c in s:
        if c in _MCA_ESC:
            out.append(_MCA_ESC[c])
        elif ord(c) < 32 or ord(c) == 127:
            raise ValueError(f'Unsupported control char {ord(c):#x} for MCA')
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


def emit_mca(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_mca_single(left) + D + _escape_mca_single(right) + "')\n"
    return _make_source(raw, prog, 'mca82032')


def emit_cloudscribe(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CloudScribe wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'task Main {\n  print("' + el + D + er + '");\n}\n'
    return _make_source(raw, prog, 'cloudscribe82032')


def emit_mendra(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Mendra wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = 'say "' + el + D + er + '"\n'
    return _make_source(raw, prog, 'mendra82032')


def emit_initial(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Initial_language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        "DEBUTPROGRAMME: 'RELAY'\n"
        "    fonction PRINCIPAL fait\n"
        '        ecrire: "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        "    ff\n"
        "FINPROGRAMME\n"
    )
    return _make_source(raw, prog, 'initial82032')


def emit_venus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Venus wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'venus82032')


def emit_zafira(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Zafira- wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'zafira82032')


def emit_plainspeak(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PlainSpeak wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Say "' + _escape_c_double(left) + D + _escape_c_double(right) + '".\n'
    return _make_source(raw, prog, 'plainspeak82032')


def emit_cryo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cryo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cryo82032')


wrap = {
    'mca82032': emit_mca,
    'cloudscribe82032': emit_cloudscribe,
    'mendra82032': emit_mendra,
    'initial82032': emit_initial,
    'venus82032': emit_venus,
    'zafira82032': emit_zafira,
    'plainspeak82032': emit_plainspeak,
    'cryo82032': emit_cryo,
}


# --- Positive controls & negative checks ---

_MCA_CTRL_1 = """\
const string = import('string')
make_counter = \\() -> {
    n = 0
    \\() -> (n += 1)
}
c1 = make_counter()
c2 = make_counter()
box = \\(text, left = '[', right = ']') -> string.format(left, text, right)
println(c1(), ':', c1(), ':', c2(), ' ', box(right: '>', text: 'mca', left: '<'))
"""

_MCA_CTRL_2 = """\
const math = import('math')
grade = \\(s) -> if s >= 90 'A' elif s >= 80 'B' else 'C'
acc = 0
for i : [1, 6] { acc += i }
res = while true {
    if acc > 10 { break acc * 2 }
}
println(grade(85), ':', res, ':', 2 in [1, 2, 3], ':', math.mod(-1, 6))
"""

_MCA_CTRL_3 = """\
f = \\() -> {
    x = 1
    defer println('bye:', x)
    x = 2
    println('hi')
}
f()
words = ['pear', 'fig', 'banana']
println(sort(words, key: len, reverse: true))
"""

_CLOUDSCRIBE_CTRL_1 = """\
const LIMIT = 80;

function overLimit(used: int): boolean {
  return used > LIMIT;
}

task diskCheck {
  let usage = [42, 91, 67];
  for used in usage {
    if overLimit(used) {
      print("${used}% is over the limit");
    }
  }
}
"""

_CLOUDSCRIBE_CTRL_2 = """\
function fact(n: int): int {
  if n <= 1 {
    return 1;
  }
  return n * fact(n - 1);
}

task mathRun {
  let a: int? = toInt("5");
  let b = a ?? 0;
  let c = toInt("bad") ?? 3;
  print("${fact(b)}:${c}");
}
"""

_CLOUDSCRIBE_CTRL_3 = """\
task loopTest {
  let xs = [10, 20, 30, 40];
  let i = 0;
  let sum = 0;
  while i < 4 {
    if xs[i] == 30 {
      break;
    }
    sum = sum + xs[i];
    i = i + 1;
  }
  print("${sum}");
  return;
  print("unreachable");
}
"""

_MENDRA_CTRL_1 = """\
fun greet(name: Text) -> Text
  give "Hello, {name}!"

say greet("world")
"""

_MENDRA_CTRL_2 = """\
type Policy
  ends: Int

type Claim
  patient: Text
  amount: Int
  treated: Int
  policy: Policy

decide cover(claim: Claim) -> approve | reject
  reject when claim.treated > claim.policy.ends because "after"
  approve otherwise because "inside"
    say "pay:{claim.amount}:{claim.patient}"
  repair
    when reject becomes approve
      say "repair:{claim.amount}:{claim.patient}"

p := Policy(10)
c := Claim("Ada", 50, 12, p)
say cover(c)
correct p.ends to 15 because "renewed"
"""

_MENDRA_CTRL_3 = """\
nums := [1, 2, 3, 4]
doubled := nums.map(x => x * 2)
total := 0
loop n in doubled
  if n > 4
    total := total + n
say "sum={total}"
"""

_INITIAL_CTRL_1 = """\
#mode console
#identation non

DEBUTPROGRAMME: 'DEMO'
    fonction PRINCIPAL fait
        ecrire: 'Welcome to Initial Language!';
    ff
FINPROGRAMME
"""

_INITIAL_CTRL_2 = """\
DEBUTPROGRAMME: 'LOOP'
    fonction PRINCIPAL fait
        var chaine nom eg 'Ada'
        si nom dif '' alors
            ecrire: "Hello " + nom;
        fsi
        boucler 3 fois
            ecrire: "C:" + IC_index;
        fboucle
    ff
FINPROGRAMME
"""

_INITIAL_CTRL_3 = """\
DEBUTPROGRAMME: 'CALC'
    fonction DOUBLE(entier x) fait
        retourner x * 2
    ff
    fonction PRINCIPAL fait
        var entier a eg 7
        var entier b eg DOUBLE(a)
        si b > 10 alors
            ecrire: "big:" + b;
        sinon
            ecrire: "small:" + b;
        fsi
    ff
FINPROGRAMME
"""

_VENUS_CTRL_1 = """\
let print_numbers = |start, end| {
    let i = start;
    while i < end + 1 {
        print i;
        yield;
        i = i + 1;
    }
};
spawn print_numbers(1, 3);
print_numbers(11, 13);
"""

_VENUS_CTRL_2 = """\
let sender = |ch| {
    ch <- 42;
    ch <- 99;
};
let ch = Channel(0);
spawn sender(ch);
print <-ch;
print <-ch;
"""

_VENUS_CTRL_3 = """\
fun fib(n) {
    if n < 2 {
        return n;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}
let pt = { x: 10, y: fib(7) };
print pt.x + pt.y;
"""

_ZAFIRA_CTRL_1 = """\
struct User {
    id: String,
    username: String,
    score: Int
}
impl User {
    fn introduce(self) {
        return "User: " + self.username + " (" + String(self.score) + ")"
    }
    fn add_score(self, points: Int) {
        self.score = self.score + points
        return self.score
    }
}
let user = User("u1", "jasper", 100)
user.add_score(50)
print(user.introduce())
print(2 ** 10)
"""

_ZAFIRA_CTRL_2 = """\
seal fn calc(amount: Float, rate: Float) -> Float
    where amount > 0.0 and rate >= 0.0
{
    return amount * rate
}
let score = 85
let grade = match score {
    90..101 => "A+",
    80..90 => "A",
    70..80 => "B",
    _ => "F"
}
print(grade + ":" + String(calc(100.0, 0.25)))
"""

_ZAFIRA_CTRL_3 = """\
async fn fetch(id: Int) {
    return "S#" + String(id)
}
let t1 = fetch(101)
print(await t1)
try {
    throw "boom"
} catch (err) {
    print("caught:" + err)
} finally {
    print("done")
}
"""

_PLAINSPEAK_CTRL_1 = """\
Set primes to List with 2 followed by 3 followed by 5 done. (Grow the list before reading it.) Append 7 to primes. For each prime in primes: Say prime. End for. Say (2 plus 3) times 4.
"""

_PLAINSPEAK_CTRL_2 = """\
Set total to 0. Set nums to List with 4 followed by 9 followed by 2 done. For each n in nums: Set total to total plus n. End for. If total is greater than 10: Say "big". Otherwise: Say "small". End if. Say total.
"""

_PLAINSPEAK_CTRL_3 = """\
Set a to 10. Set b to 3. Set r to (a minus b) times 2. If r equals 14: Say "ok". End if. Say r.
"""

_CRYO_CTRL_1 = """\
fn main() {
    greet("Cryo");
    loop (3) {
        println(pick(true));
    }
    println(pick(false));
}
fn greet(var name) {
    println("Hello ", name, "!");
}
fn pick(var cond) {
    if (cond) {
        return "yes";
    } else {
        return 42;
    }
}
"""

_CRYO_CTRL_2 = """\
fn main() {
    var x = 10;
    {
        var x = 99;
        println("inner:", x);
    }
    var count = 0;
    while (count < 3) {
        println("c:", count);
        count += 1;
    }
    println("outer:", x);
}
"""

_CRYO_CTRL_3 = """\
fn fact(var n) {
    if (n <= 1) {
        return 1;
    } else if (n == 2) {
        return 2;
    } else {
        return n * fact(n - 1);
    }
}
fn main() {
    println(fact(6));
}
"""


SPECS = {
    'mca82032': (
        'MCA',
        'MCA expression-oriented scripting language (const/if-elif-else/while/for/defer/closures/arrays/maps/in/print) / CPython WASI',
        'https://github.com/marcos-venicius/MCA',
        [
            (_MCA_CTRL_1, '1:2:1 <mca>\n'),
            (_MCA_CTRL_2, 'B:30:true:5\n'),
            (_MCA_CTRL_3, "hi\nbye:1\n['banana', 'pear', 'fig']\n"),
        ],
        [
            'const X = 10\nX = 20\n',
            "println('invalid\\z')\n",
        ],
    ),
    'cloudscribe82032': (
        'cloudscribe',
        'CloudScribe statically-typed IT automation language (const/let/function/task/if-else/while/for/optionals/??/${...}/print) / CPython WASI',
        'https://github.com/patrickking67/cloudscribe',
        [
            (_CLOUDSCRIBE_CTRL_1, '91% is over the limit\n'),
            (_CLOUDSCRIBE_CTRL_2, '120:3\n'),
            (_CLOUDSCRIBE_CTRL_3, '30\n'),
        ],
        [
            'function f(x: int): int { return x + 1; }\ntask T { print("${f(\\"42\\")}"); }\n',
            'const X = 1;\ntask T { X = 2; }\n',
        ],
    ),
    'mendra82032': (
        'mendra',
        'Mendra repairable-decision language (fun/give/type/decide/repair/correct/loop/map/{...} interpolation/say) / CPython WASI',
        'https://github.com/TheAakashSingh/mendra',
        [
            (_MENDRA_CTRL_1, 'Hello, world!\n'),
            (_MENDRA_CTRL_2, 'reject\nrepair:50:Ada\n'),
            (_MENDRA_CTRL_3, 'sum=14\n'),
        ],
        [
            'decide f(x: Int) -> approve | reject\n  approve otherwise because "ok"\n',
            'fun bad(x: Int) -> Int\n  give "not_int"\nsay bad(1)\n',
        ],
    ),
    'initial82032': (
        'Initial_language',
        'Initial_language French beginner language (DEBUTPROGRAMME/FINPROGRAMME/fonction/PRINCIPAL/var/si/boucler/ecrire) / CPython WASI',
        'https://github.com/hacp0012/Initial_language',
        [
            (_INITIAL_CTRL_1, 'Welcome to Initial Language!\n'),
            (_INITIAL_CTRL_2, 'Hello Ada\nC:1\nC:2\nC:3\n'),
            (_INITIAL_CTRL_3, 'big:14\n'),
        ],
        [
            "DEBUTPROGRAMME: 'BAD'\n    fonction OTHER fait\n        ecrire: 'x';\n    ff\nFINPROGRAMME\n",
            "DEBUTPROGRAMME: 'BAD2'\n    fonction PRINCIPAL fait\n        si 1 eg 1 alors\n            ecrire: 'unclosed';\n    ff\nFINPROGRAMME\n",
        ],
    ),
    'venus82032': (
        'venus',
        'Venus concurrent language (let/fun/lambdas/objects/if-else/while/spawn/yield/Channel/<-/print) / CPython WASI',
        'https://github.com/mehmet-yuksel/venus',
        [
            (_VENUS_CTRL_1, '11\n1\n12\n2\n13\n3\n'),
            (_VENUS_CTRL_2, '42\n99\n'),
            (_VENUS_CTRL_3, '23\n'),
        ],
        [
            'let ch = Channel(0);\nprint <-ch;\n',
            'print undefined_name;\n',
        ],
    ),
    'zafira82032': (
        'Zafira-',
        'Zafira- dual-mode language (let/const/fn/seal fn/where/struct/impl/match/async-await/try-catch-finally/print) / CPython WASI',
        'https://github.com/jaskarov/Zafira-',
        [
            (_ZAFIRA_CTRL_1, 'User: jasper (150)\n1024\n'),
            (_ZAFIRA_CTRL_2, 'A:25.0\n'),
            (_ZAFIRA_CTRL_3, 'S#101\ncaught:boom\ndone\n'),
        ],
        [
            'seal fn pos(x: Int) -> Int where x > 0 { return x }\nprint(pos(-5))\n',
            'const M = 5\nM = 6\n',
        ],
    ),
    'plainspeak82032': (
        'plainspeak',
        'PlainSpeak prose-syntax systems esolang (Set/List-with-followed-by-done/Append/For-each/If-Otherwise-End/Say) / CPython WASI',
        'https://github.com/ewanc26/plainspeak',
        [
            (_PLAINSPEAK_CTRL_1, '2\n3\n5\n7\n20\n'),
            (_PLAINSPEAK_CTRL_2, 'big\n15\n'),
            (_PLAINSPEAK_CTRL_3, 'ok\n14\n'),
        ],
        [
            'For each x in List with 1 done: Say x.\n',
            'Say unknown_var.\n',
        ],
    ),
    'cryo82032': (
        'cryo',
        'Cryo dynamic C/Rust-like interpreted language (fn main/hoisted functions/var block scope/if-else-if/loop(N)/while/println) / CPython WASI',
        'https://github.com/rafin-dev/cryo',
        [
            (_CRYO_CTRL_1, 'Hello Cryo!\nyes\nyes\nyes\n42\n'),
            (_CRYO_CTRL_2, 'inner:99\nc:0\nc:1\nc:2\nouter:10\n'),
            (_CRYO_CTRL_3, '720\n'),
        ],
        [
            'fn helper() { println("no main"); }\n',
            'fn main() { { var inner = 1; } println(inner); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82032a.py', k], tests, ref)
