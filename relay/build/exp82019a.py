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


def emit_kiro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Kiro wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import io\n'
        'io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    )
    return _make_source(raw, prog, 'kiro82019')


def emit_klarsatz(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Klarsatz wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'Zeige "' + _escape_c_double(left) + D + _escape_c_double(right) + '".\n'
    return _make_source(raw, prog, 'klarsatz82019')


def emit_at(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'public int at() -> 0 {\n'
        '  "' + _escape_c_double(left) + D + _escape_c_double(right) + '"!\n'
        '}\n'
    )
    return _make_source(raw, prog, 'at82019')


def emit_complex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Complex wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'trace("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'complex82019')


def emit_ezl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('EZL wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'ezl82019')


def emit_snsx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SNSX wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'entry\n'
        '    show "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    )
    return _make_source(raw, prog, 'snsx82019')


def emit_ecpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ECPP wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = (
        'main() {\n'
        '    print("' + el + D + er + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ecpp82019')


wrap = {
    'kiro82019': emit_kiro,
    'klarsatz82019': emit_klarsatz,
    'at82019': emit_at,
    'complex82019': emit_complex,
    'ezl82019': emit_ezl,
    'snsx82019': emit_snsx,
    'ecpp82019': emit_ecpp,
}


# --- Positive controls & negative checks ---

_KIRO_CTRL_1 = """\
import io

struct Pilot {
    name: str
    energy: num
}

pure fn boost(value: num) -> num {
    return value + 5
}

fn report(out: pipe str, name: str) {
    give out name + " is ready"
}

var pilot = Pilot { name: "Astra", energy: boost(95) }
var messages = pipe str

io.print(pilot.energy)
run report(messages, pilot.name)
io.print(take messages)
"""

_KIRO_CTRL_2 = """\
import io

pure fn square(value: num) -> num {
    return value * value
}

pure fn apply(value: num, operation: fn(num) -> num) -> num {
    return operation(value)
}

result = apply(9, ref square)
io.print(result)

loop n in 0..10 per 2 on (n > 3) {
    io.print(n)
}

var values = list num { 2, 4, 8 }
values push 16
scores = map str num { "Mira" 11, "Noa" 9 }
io.print(values[3])
io.print(scores["Mira"])
"""

_KIRO_CTRL_3 = """\
import io

error NotFound = "item was not found"

fn lookup(found: bool) -> str! {
    on (found) {
        return "value"
    }
    return NotFound
}

res1 = lookup(false)
on (res1) {
    io.print(res1)
} error NotFound {
    io.print("missing")
} error {
    io.print("other")
}

res2 = lookup(true)
on (res2) {
    io.print(res2)
} error {
    io.print("err")
}

temperature = 22
on (temperature > 30) {
    io.print("hot")
} off {
    io.print("comfortable")
}
"""

_KLARSATZ_CTRL_1 = """\
Merke 7 als Zahl.
Erhoehe Zahl um 3.
Wenn Zahl groesser als 5 ist:
    Zeige "gross".
Sonst:
    Zeige "klein".
Ende.
Wiederhole 2 Mal:
    Zeige "ok".
Ende.
"""

_KLARSATZ_CTRL_2 = """\
Definiere Aufgabe Fakultaet von n:
    Wenn n kleiner als 2 ist:
        Gib 1 zurueck.
    Ende.
    Gib n mal (Fakultaet von (n minus 1)) zurueck.
Ende.

Zeige "5! = " und (Fakultaet von 5).
"""

_KLARSATZ_CTRL_3 = """\
Ein Hund hat einen Namen und ein Alter.
Erschaffe einen Hund mit Name "Rocco" und Alter 5 als Rocco.
Erhoehe das Alter von Rocco um 1.
Zeige Namen von Rocco und " ist " und Alter von Rocco.
Fuer jedes Tier in ["Hund", "Katze"]:
    Zeige Tier.
Ende.
"""

_AT_CTRL_1 = """\
public int at() -> 0 {
  [int i = 1; i <= 15; i = i + 1] {
    [i % 15 == 0] ? "FizzBuzz"!!
    [i % 3 == 0] ? "Fizz"!!
    [i % 5 == 0] ? "Buzz"!!
    : i!!
  }
}
"""

_AT_CTRL_2 = """\
public int fact(int n) -> 1 {
  [n > 1] # @ = n * @(n - 1);
}

public int at() -> 0 {
  "fact(5)="!!
  int f = fact(5);
  f!!
  int total = 0;
  int x = 100;
  void add(int x) { total = total + x; @.x = @.x - x; };
  add(1); add(2); add(3);
  "total = "! total! ", x = "! x!!
  "a" 'b' 10!
}
"""

_AT_CTRL_3 = """\
void swap(<int> a, <int> b) {
  int t = a[0];
  a[0] = b[0];
  b[0] = t;
}

void classify(int n)
<< {
  int k = 1;
}
[n < 0] { "negative"!! }
(n % 2 == 1) { "odd"!! }
{ "always"!! }
>> {
  "done"!!
}

public int at() -> 0 {
  classify(7);
  <int> p;
  p = #2;
  p[0] = 20;
  p[1] = 10;
  swap(p, p[1]?);
  p[0]! " "! p[1]! " "! 0x1F!!
}
"""

_COMPLEX_CTRL_1 = """\
let int a = 0;
zone {
  if (a <= 10) {
    a++;
    mergeskip;
  }
}
trace(a)
"""

_COMPLEX_CTRL_2 = """\
let int playerHP = 100;
const int playerDMG = 10;
let int enemyHP = 50;
const int enemyDMG = 10;
let int round = 0;
trace.template(`Round ${round}!`)
zone {
  round++
  if (round % 2 == 1) {
    enemyHP -= playerDMG;
  } else {
    playerHP -= enemyDMG;
  }
  merge;
  if (playerHP <= 0) trace("Player Lost...")
  else if (enemyHP <= 0) trace("Enemy perished!")
  else {
    skip;
  }
}
"""

_COMPLEX_CTRL_3 = """\
let int x = 5;
zone {
  x = 99;
}
trace(x);
zone {
  x += 3;
  merge;
  x += 100;
}
trace(x);
"""

_EZL_CTRL_1 = """\
PRINT "calc"
PRINT 2 + 3 * 4
PRINT (2 + 3) * 4
PRINT 100 - 37
"""

_EZL_CTRL_2 = """\
IF 6 * 7 == 42 THEN
    PRINT "yes"
    IF 10 / 2 == 5.0 THEN
        PRINT "half"
    ENDIF
ENDIF
IF 1 == 2 THEN
    PRINT "no"
ENDIF
"""

_EZL_CTRL_3 = """\
PRINT -5 + 12
PRINT 15 / 2
IF 9 != 8 THEN
    PRINT 9 * 8
ENDIF
"""

_SNSX_CTRL_1 = """\
bring <module/std.io> as io

flow greet
    takes name: String
    gives String
    "Hello, " + name

entry
    show greet("SNSX")
    hold i = 0
    during i < 3:
        show i
        set i = i + 1
    gate i > 10:
        show "large"
    otherwise:
        show "small"
"""

_SNSX_CTRL_2 = """\
agent Counter:
    memory value: Int = 0

    flow inc
        takes step: Int
        gives Int
        set value = value + step
        value

    flow get
        gives Int
        value

flow fmt_label
    takes s: String
    gives String
    "[" + s + "]"

entry
    hold c = Counter()
    show c.inc(5)
    show c.inc(3)
    hold v = c.get()
    pick v
        case 0
            show "zero"
        case 8
            show "eight"
        else
            show "many"
    "ok" |> fmt_label |> show
"""

_SNSX_CTRL_3 = """\
flow check_pos
    takes n: Int
    gives String
    guard n > 0, "must be positive"
    send "ok"

entry
    hold msg = check_pos(4)
    unless msg == "":
        show msg
    hold nums = [1, 2, 3]
    show blend(nums, "-")
    show contains("aeris-snsx", "snsx")
"""

_ECPP_CTRL_1 = """\
func greet() {
    var name = "World"
    print("Hello, ${name}!")
}

main() {
    greet()
}
"""

_ECPP_CTRL_2 = """\
main() {
    var x = 10
    var y = 20
    print("Basic arithmetic:")
    print(x + y)
    print(y - x)
    print(x * y)
    print(y / x)
    print(y % x)
    var z = 5
    print(x * y + z)
    print(x * (y + z))
}
"""

_ECPP_CTRL_3 = """\
func inner() {
    var x = 99
    print("inner=${x}")
}

main() {
    var x = 7
    inner()
    print("outer=${x}")
    var name = "ECPP"
    var version = "0.2.0"
    print("Welcome to ${name} v${version}!")
}
"""


SPECS = {
    'kiro82019': (
        'kiro-lang',
        'Kiro typed scripting/compiled language (struct, pure fn, var/immutable, on/off, loop..per..on, list/map, error/!, pipe/run/give/take, io.print) / CPython WASI',
        'https://github.com/ata-sesli/kiro-lang',
        [
            (_KIRO_CTRL_1, '100\nAstra is ready\n'),
            (_KIRO_CTRL_2, '81\n4\n6\n8\n16\n11\n'),
            (_KIRO_CTRL_3, 'missing\nvalue\ncomfortable\n'),
        ],
        [
            'import io\nx = 1\nx = 2\nio.print(x)\n',
            'import io\npure fn bad() {\n    io.print("nope")\n}\nbad()\n',
            'import io\nfn rec(n: num) {\n    io.print(n)\n    rec(n - 1)\n}\nrec(2)\n',
        ],
    ),
    'klarsatz82019': (
        'klarsatz',
        'Klarsatz German-keyword educational language (Merke..als, Erhoehe..um, Wenn..Sonst..Ende, Wiederhole..Mal, Definiere Aufgabe..Gib, Ein..hat/Erschaffe, Zeige) / CPython WASI',
        'https://github.com/wolfiru/klarsatz',
        [
            (_KLARSATZ_CTRL_1, 'gross\nok\nok\n'),
            (_KLARSATZ_CTRL_2, '5! = 120\n'),
            (_KLARSATZ_CTRL_3, 'Rocco ist 6\nHund\nKatze\n'),
        ],
        [
            'Wenn 1 gleich 1 ist:\n    Zeige "unclosed".\n',
            'Zeige Unbekannt.\n',
        ],
    ),
    'at82019': (
        'At-Compiler',
        'At symbol-oriented imperative language (public int at(), @ return/recursion/@.x, !/!!, # alloc/if, ? addr/ladder, [init;cond;step] loops, << [] () >> sections) / CPython WASI',
        'https://github.com/alex-quiterio/At-Compiler',
        [
            (_AT_CTRL_1, '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n'),
            (_AT_CTRL_2, 'fact(5)=\n120\ntotal = 6, x = 94\nab\n'),
            (_AT_CTRL_3, 'odd\nalways\ndone\n10 20 31\n'),
        ],
        [
            'public int helper() -> 0 { "no entry"!! }\n',
            'public int at() -> 0 { const int c = 5; c = 6; }\n',
        ],
    ),
    'complex82019': (
        'Complex',
        'Complex event-loop zone language (let/const int, zone { ... }, merge, skip, mergeskip, if/else, trace, trace.template) / CPython WASI',
        'https://github.com/Nemozikr/Complex',
        [
            (_COMPLEX_CTRL_1, '11\n'),
            (_COMPLEX_CTRL_2, 'Round 1!\nRound 2!\nRound 3!\nRound 4!\nRound 5!\nRound 6!\nRound 7!\nRound 8!\nRound 9!\nEnemy perished!\n'),
            (_COMPLEX_CTRL_3, '5\n8\n'),
        ],
        [
            'const int c = 1;\nc = 2;\n',
            'merge;\n',
        ],
    ),
    'ezl82019': (
        'ezl',
        'EZL beginner imperative language (PRINT, IF..THEN..ENDIF, arithmetic + - * /, == != < > <= >= comparisons) / CPython WASI',
        'https://github.com/jdszekeres/ezl',
        [
            (_EZL_CTRL_1, 'calc\n14\n20\n63\n'),
            (_EZL_CTRL_2, 'yes\nhalf\n'),
            (_EZL_CTRL_3, '7\n7.5\n72\n'),
        ],
        [
            'IF 1 == 1 THEN\n    PRINT "oops"\n',
            'PRINT missing_var\n',
        ],
    ),
    'snsx82019': (
        'SNSX-Programming-Language-Stage-I',
        'SNSX intent-driven language (entry, flow/takes/gives/send, agent/memory, hold/set, gate/otherwise, unless, guard, during, pick/case, |>, show) / CPython WASI',
        'https://github.com/sahusatya2008/SNSX-Programming-Language-Stage-I',
        [
            (_SNSX_CTRL_1, 'Hello, SNSX\n0\n1\n2\nsmall\n'),
            (_SNSX_CTRL_2, '5\n8\neight\n[ok]\n'),
            (_SNSX_CTRL_3, 'ok\n1-2-3\ntrue\n'),
        ],
        [
            'entry\n    guard 1 == 2, "bad"\n',
            'flow helper\n    takes x: Int\n    x + 1\n',
        ],
    ),
    'ecpp82019': (
        'ecpp',
        'ECPP minimalistic language (func/main, var declarations, lexical scoping, arithmetic + - * / %, ${var} interpolation, print) / CPython WASI',
        'https://github.com/d0mkaaa/ecpp',
        [
            (_ECPP_CTRL_1, 'Hello, World!\n'),
            (_ECPP_CTRL_2, 'Basic arithmetic:\n30\n10\n200\n2\n0\n205\n250\n'),
            (_ECPP_CTRL_3, 'inner=99\nouter=7\nWelcome to ECPP v0.2.0!\n'),
        ],
        [
            'func helper() {\n    print("no main")\n}\n',
            'main() {\n    print(undefined_var)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82019a.py', k], tests, ref)
