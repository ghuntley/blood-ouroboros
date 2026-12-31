"""Wave 840 Lane 13 (a13): foi-lang, wat, jammy, pear-v2, GIRLIELANG, NitoScript."""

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


def _escape_double(s):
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


def _escape_single(s):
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


def _escape_jammy_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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
        + _escape_single(a)
        + tag
        + _escape_single(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_foi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'"{_escape_double(left)}{D}{_escape_double(right)}" #> log;\n'
    return _make_source(raw, prog, 'foi84013')


def emit_wat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Watt wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        "import 'std.io'\n"
        f"io.println('{_escape_single(left)}{D}{_escape_single(right)}')\n"
    )
    return _make_source(raw, prog, 'watt84013')


def emit_jammy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Jammy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'print "{_escape_jammy_double(left)}{D}{_escape_jammy_double(right)}";\n'
    return _make_source(raw, prog, 'jammy84013')


def emit_pear(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pear v2 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        "@start\n"
        f"print '{_escape_single(left)}{D}{_escape_single(right)}'\n"
        "@end\n"
    )
    return _make_source(raw, prog, 'pearv284013')


def emit_girlie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GIRLIELANG wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        "hey girlie <3\n"
        f'gasp "{_escape_double(left)}{D}{_escape_double(right)}"\n'
        "byee hg </3\n"
    )
    return _make_source(raw, prog, 'girlielang84013')


def emit_nito(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NitoScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'show "{_escape_double(left)}{D}{_escape_double(right)}"\n'
    return _make_source(raw, prog, 'nitoscript84013')


labels = {
    'foi84013': [
        'foi-lang',
        'Foi functional language (def/defn/preconditions/:over/^/pattern-matching ?^(op){}/partial |n|/+> <+/#> pipeline/records <...>/~map/~fold/log) / QuickJS',
    ],
    'watt84013': [
        'wat',
        'Watt (kilwatt/wat) VoltVM FP+OOP scripting language (import std.io/std.convert, type/unit/new, fun closures, :=, maps, lists, 0..n, io.println) / QuickJS',
    ],
    'jammy84013': [
        'jammy',
        'Jammy left-to-right-precedence language (let/=>/:=>/@/>>/if-else/match/while/for-in-range/try-else/prototype-from-super/groups <<...>>/${} strings/print) / QuickJS',
    ],
    'pearv284013': [
        'pear-v2',
        'Pear v2.0.0 imperative language (@start/@end, var <type> =, set var, if-else-endif, while-endwhile, function -> endfunction, call ->(), print) / QuickJS',
    ],
    'girlielang84013': [
        'GIRLIELANG',
        'GIRLIELANG Gen-Z indentation esolang (hey girlie <3/byee hg </3, ykw?, gasp, istg/elif/else, girl! i in a to b:, while, OMG/ate, slayed/nope/naur/whatever) / QuickJS',
    ],
    'nitoscript84013': [
        'NitoScript',
        'NitoScript deterministic state-chain language (Nito propagation, let/block/give/|>/if-elif-else/while/show/fail/use, chain-state SHA-256 root/verify/replay) / QuickJS',
    ],
}

wrap = {
    'foi84013': emit_foi,
    'watt84013': emit_wat,
    'jammy84013': emit_jammy,
    'pearv284013': emit_pear,
    'girlielang84013': emit_girlie,
    'nitoscript84013': emit_nito,
}

bad = {
    'foi84013': [
        'def x: "unterminated;',
        '1 / 0 #> log;',
        'def y: 1; defn f(a) { y := a; ^y }; f(5);',
        'unknown_var #> log;',
    ],
    'watt84013': [
        "io.println('missing std.io import')",
        "import 'std.io'\nio.println('unterminated)",
        "import 'std.io'\nx := 1 / 0\nio.println(x)",
        "import 'std.io'\nio.println(missing_var)",
    ],
    'jammy84013': [
        'print "unterminated;',
        'let x = 1 / 0; print x;',
        'error "boom!";',
        'let t = { a: 1; } +',
    ],
    'pearv284013': [
        "print 'missing @start'",
        "@start\nif 1 == 1\nprint 'unclosed'\n@end\n",
        "@start\nvar int x = 10 / 0\nprint x\n@end\n",
        "@start\nprint var['missing']\n@end\n",
    ],
    'girlielang84013': [
        'gasp "unterminated',
        'istg slayed\n    gasp "missing colon"\n',
        'gasp unknown_bestie\n',
        'ykw? x = 1 / 0\ngasp x\n',
    ],
    'nitoscript84013': [
        'show "unterminated',
        'fail "aborted"',
        'show missing_var',
        'use math.sqrt\nchain C:\n    state:\n        x = 0\n    block run(v):\n        x = sqrt(v)\nlet c = new C()\nc.run(4)\n',
    ],
}

# --- Positive controls ---

_FOI_CTRL_1 = """\
defn greetings(who) {
    def msg: `"Hello, `who`!";
    ^upper(msg)
};
greetings("my friend") #> log;
"""

_FOI_CTRL_2 = """\
defn arithmetic(op) ^?(op){
    ["add"]: (+);
    ["subtract"]: (-);
    ["multiply"]: (*);
    ["divide"]: (/);
    : Left@ "Invalid"
};
def adder: arithmetic("add");
def subtractor: arithmetic("subtract");
def tripler: (*)|3|;
def add3: adder|3|;
def sub5: subtractor|,5|;
def compute: tripler +> add3 +> sub5;
def r1: 3 #> tripler #> adder(3, #) #> sub5;
def r2: compute(3);
def r3: (<+)(sub5, add3, tripler)(3);
`"r1=`r1`,r2=`r2`,r3=`r3`" #> log;
"""

_FOI_CTRL_3 = """\
defn factorial(n, total: 1)
    ![n ?> 1]: total
    ^factorial(n - 1, n * total);
def count: 0;
defn bump(x) :over(count) {
    count := count + x;
    ^count
};
def items: < 10, 20, 30 >;
def doubled: items ~map defn(v) ^v * 2;
def sum: (~fold)(doubled, 0, (+));
def f6: factorial(6);
def b: bump(7);
`"fact=`f6`,sum=`sum`,bump=`b`" #> log;
"""

_WAT_CTRL_1 = """\
import 'std.io'
import 'std.convert'

type Pie(weight) {
    fun cook() {
        io.println('Pie cooked! Weight: ' + convert.to_string(weight))
    }
}
unit Bakery {
    fun bake(pies) {
        io.println('Cooking:')
        for i in 0..pies.size() {
            pies.get(i).cook()
        }
        io.println('Done')
    }
}
pies := [new Pie(3.6), new Pie(4.2)]
Bakery.bake(pies)
"""

_WAT_CTRL_2 = """\
import 'std.io'
import 'std.convert'

fun fib(n) {
    cache := {}
    fun fib_inner(k) {
        if k <= 1 {
            return k
        }
        if cache.has_key(k) {
            return cache.get(k)
        }
        result := fib_inner(k - 1) + fib_inner(k - 2)
        cache.set(k, result)
        return result
    }
    return fib_inner(n)
}
io.println(convert.to_string(fib(15)))
"""

_WAT_CTRL_3 = """\
import 'std.io'
import 'std.convert'

total := 0
i := 1
while i <= 10 {
    if i % 3 == 0 {
        i = i + 1
        continue
    }
    if i == 8 {
        break
    }
    total = total + i
    i = i + 1
}
io.println(convert.to_string(total))
"""

_JAMMY_CTRL_1 = """\
-- Left-to-right precedence and closures
let x = 5 + 6 * 2;
let add = (a, b) => a + b;
let sum = numbers... => {
  let s = 0;
  for i, v in %numbers, s = s + v;
  => s;
};
print "${x}:${add(3, 4)}:${sum(10, 20, 30)}";
"""

_JAMMY_CTRL_2 = """\
--[ Nested multiline
  --[ comment test ]
]
prototype A {
  name: () => "A";
};
prototype B from A {
  name: () => super! .. "B";
};
let a, b, c = 1, 2, 3;
let g = << a, b, c >>;
let ok = g > 0 && (<< 1, 2, 3 >> == g);
let res = try missing_fn! else "fallback";
print "${B!:name!}:${ok}:${res}";
"""

_JAMMY_CTRL_3 = """\
let t = tbl for i in range_inc 5, i * i;
let acc = 0;
for v in *t, {
  if v == 16, continue;
  acc = acc + v;
};
let label = match {
  acc == 39 => "matched",
  else "other"
};
print "${label}:${acc}";
"""

_PEAR_CTRL_1 = """\
@start
var int n = 6
var int total = 1
while var['n'] > 0
    set var['total'] = var['total'] * var['n']
    set var['n'] = var['n'] - 1
endwhile
print 'Factorial is ' + str(var['total'])
@end
"""

_PEAR_CTRL_2 = """\
@start
var float n1 = 12.5
var float n2 = 27.5
var float n3 = 19.0
if var['n1'] > var['n2']
    if var['n1'] > var['n3']
        print 'max is ' + str(var['n1'])
    else
        print 'max is ' + str(var['n3'])
    endif
else
    if var['n2'] > var['n3']
        print 'max is ' + str(var['n2'])
    else
        print 'max is ' + str(var['n3'])
    endif
endif
@end
"""

_PEAR_CTRL_3 = """\
@start
function sum (int param1 , int param2) ->
    print 'total is : ' + str( var('param1') + var('param2') )
endfunction
var int a = 17
var int b = 25
call sum ->( var('a') , var('b') )
print 'Done'
@end
"""

_GIRLIE_CTRL_1 = """\
hey girlie <3
OMG calculate_grade(score):
    istg score >= 90:
        ate "A"
    elif score >= 80:
        ate "B"
    else:
        ate "F"

gasp calculate_grade(95) + ":" + calculate_grade(82) + ":" + calculate_grade(50)
byee hg </3
"""

_GIRLIE_CTRL_2 = """\
hey girlie <3
ykw? total = 0
girl! i in 1 to 10:
    istg i == 5:
        go girlie
    istg i == 8:
        stawp
    ykw? total = total + i
gasp "total=" + total
byee hg </3
"""

_GIRLIE_CTRL_3 = """\
ykw? is_student = slayed
ykw? has_job = nope
istg is_student and naur has_job:
    gasp "student"
elif is_student whatever has_job:
    gasp "either"
else:
    gasp "neither"
"""

_NITO_CTRL_1 = """\
chain Wallet:
    state:
        balance = 0
    block deposit(amount):
        balance = balance + amount
    block withdraw(amount):
        if balance >= amount:
            balance = balance - amount
        else:
            fail "Insufficient funds"

let w = new Wallet()
w.deposit(100)
w.withdraw(30)
show w.balance
show w.verify()
show w.replay() == w.root
"""

_NITO_CTRL_2 = """\
show Nito
show Nito + 5
show Nito or "default"
block square(n):
    give n * n
show 3 |> square |> square
"""

_NITO_CTRL_3 = """\
use math.sqrt
let i = 1
let acc = 0
while i <= 5:
    acc = acc + i * i
    i = i + 1
show acc
show sqrt(144)
"""


def register(reg):
    reg(
        'foi84013',
        'qjs',
        ['--std', '--script', '/tools/exp84013a_foi.js'],
        [
            (_FOI_CTRL_1, 'HELLO, MY FRIEND!'),
            (_FOI_CTRL_2, 'r1=7,r2=7,r3=7'),
            (_FOI_CTRL_3, 'fact=720,sum=120,bump=7'),
        ],
        'https://github.com/getify/foi-lang',
    )
    reg(
        'watt84013',
        'qjs',
        ['--std', '--script', '/tools/exp84013a_wat.js'],
        [
            (_WAT_CTRL_1, 'Cooking:\nPie cooked! Weight: 3.6\nPie cooked! Weight: 4.2\nDone\n'),
            (_WAT_CTRL_2, '610\n'),
            (_WAT_CTRL_3, '19\n'),
        ],
        'https://github.com/kilwatt/wat',
    )
    reg(
        'jammy84013',
        'qjs',
        ['--std', '--script', '/tools/exp84013a_jammy.js'],
        [
            (_JAMMY_CTRL_1, '22:7:60\n'),
            (_JAMMY_CTRL_2, 'AB:true:fallback\n'),
            (_JAMMY_CTRL_3, 'matched:39\n'),
        ],
        'https://github.com/markpwns1/jammy',
    )
    reg(
        'pearv284013',
        'qjs',
        ['--std', '--script', '/tools/exp84013a_pear.js'],
        [
            (_PEAR_CTRL_1, 'Factorial is 720\n'),
            (_PEAR_CTRL_2, 'max is 27.5\n'),
            (_PEAR_CTRL_3, 'total is : 42\nDone\n'),
        ],
        'https://github.com/NaveenDanj/pear-v2',
    )
    reg(
        'girlielang84013',
        'qjs',
        ['--std', '--script', '/tools/exp84013a_girlie.js'],
        [
            (_GIRLIE_CTRL_1, 'A:B:F\n'),
            (_GIRLIE_CTRL_2, 'total=23\n'),
            (_GIRLIE_CTRL_3, 'student\n'),
        ],
        'https://github.com/noxindeed/GIRLIELANG',
    )
    reg(
        'nitoscript84013',
        'qjs',
        ['--std', '--script', '/tools/exp84013a_nito.js'],
        [
            (_NITO_CTRL_1, '70\ntrue\ntrue\n'),
            (_NITO_CTRL_2, 'Nito\nNito\ndefault\n81\n'),
            (_NITO_CTRL_3, '55\n12\n'),
        ],
        'https://github.com/ArisRhiannon/NitoScript',
    )
