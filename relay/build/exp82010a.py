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


def emit_fascon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fascon wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'fn main() {\n'
        '    println!("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'fascon82010')


def emit_catallaxy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Catallaxy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('#{', '\\#{')
    er = _escape_c_double(right).replace('#{', '\\#{')
    prog = 'puts("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'catallaxy82010')


def emit_determa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Determa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'determa82010')


def _lux_push_str(s):
    out = ['0']
    buf = []

    def flush():
        if buf:
            out.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in reversed(s):
        o = ord(ch)
        if ch == '\n':
            flush()
            out.append('a')
        elif ch == '\r':
            flush()
            out.append('d')
        elif ch == '\t':
            flush()
            out.append('9')
        elif ch == '"':
            flush()
            out.append('\'"')
        elif ch == ' ':
            flush()
            out.append("' ")
        elif 33 <= o <= 126:
            buf.append(ch)
        else:
            flush()
            q, r = divmod(o, 15)
            out.append(f'f{q:x}*{r:x}+')
    flush()
    return ''.join(out)


def emit_luxfunge(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    row0 = _lux_push_str(left) + '>:#,_$0v'
    c = len(row0) - 1
    row1 = 'v' + ' ' * (c - 1) + '<'
    row2 = ">:5g:'~-!#v_v"
    checks = ":1+5g'L-#^_:2+5g'X-#^_"
    row4 = '          >\\ ' + checks + '$$' + _lux_push_str(right) + '>:#,_$@'
    r3 = [' '] * len(row4)
    r3[0] = '^'
    r3[8] = '+'
    r3[9] = '1'
    r3[11] = ','
    r3[12] = '<'
    r3[13] = '\\'
    for i, ch in enumerate(row4):
        if ch == '^':
            r3[i] = '<'
    row3 = ''.join(r3).rstrip()
    row5 = D + '~LX'
    prog = '\n'.join([row0, row1, row2, row3, row4, row5]) + '\n'
    return _make_source(raw, prog, 'luxfunge82010')


def emit_hemc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('HEMC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'prt.c[{"' + _escape_c_double(left) + D + _escape_c_double(right) + '"}]\n'
    return _make_source(raw, prog, 'hemc82010')


def emit_chadnet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'main\n  "' + _escape_c_double(left) + D + _escape_c_double(right) + '" ~ Print(world, Ghost)\n'
    return _make_source(raw, prog, 'chadnet82010')


def emit_jolt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Jolt wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'function main(): void {\n'
        '    console.log("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'jolt82010')


wrap = {
    'fascon82010': emit_fascon,
    'catallaxy82010': emit_catallaxy,
    'determa82010': emit_determa,
    'luxfunge82010': emit_luxfunge,
    'hemc82010': emit_hemc,
    'chadnet82010': emit_chadnet,
    'jolt82010': emit_jolt,
}


# --- Positive controls ---

_FASCON_CTRL_1 = """\
fn main() {
    let t1 = create_process(10);
    let t2 = create_process(25);
    pcb_table[t1].state = 3;
    pcb_table[t2].state = 4;
    let mut sum = 0;
    for id in @pcb_table {
        sum += pcb_table[id].pid + pcb_table[id].state;
    }
    println!("{}", sum);
}

fn create_process(pid: u32) -> Id<pcb_table> {
    return pcb_table.alloc(Pcb { pid: pid, state: 0 }).unwrap();
}

struct Pcb {
    pid: u32,
    state: u8
}

arena pcb_table: Pcb[64];
"""

_FASCON_CTRL_2 = """\
struct Job {
    step: u8,
    acc: u32
}

seq drive_job(j: &mut Job) -> bool {
    0 => {
        j.acc = 10;
        next(1);
    }
    1 => {
        j.acc += 32;
        next(2);
    }
    2 => {
        println!("acc={}", j.acc);
        done();
    }
}

fn main() {
    let mut j = Job { step: 0, acc: 0 };
    while !drive_job(&mut j) {
    }
    println!("finished");
}
"""

_FASCON_CTRL_3 = """\
struct Node {
    val: own i32,
    tag: i32
}

arena nodes: Node[16];

fn main() {
    let n1 = nodes.alloc(Node { val: own_alloc(i32), tag: 7 }).unwrap();
    *nodes[n1].val = 35;
    let sum = *nodes[n1].val + nodes[n1].tag;
    nodes.free(n1);
    if let Some(x) = nodes.get(n1) {
        println!("live:{}", x.tag);
    } else {
        println!("freed:{}", sum);
    }
}
"""

_CAT_CTRL_1 = """\
interface Named { fn name(self) -> String }

class User {
  full_name: String
  email: String?
  fn name(self) -> String { self.full_name }
}

pub fn greet(x: Named) -> String { "Hello, #{x.name()}" }

fn shout(x) { x.name().upcase() }

users = [User.new("Ada", nil), User.new("Grace", "grace@navy.mil")]
puts(users.map { |u| greet(u) })
puts(users.map { |u| u.email ?? "none" })
puts(shout(users[0]))
"""

_CAT_CTRL_2 = """\
squares = (1..10).to_list().select { |n| n % 2 == 0 }.par_map { |n| n * n }
puts(squares.sum())
"""

_CAT_CTRL_3 = """\
fn fact(n) {
  if n <= 1 { 1 } else { n * fact(n - 1) }
}

fn check(n) {
  if n < 0 { return Err("neg") }
  Ok(fact(n))
}

fn pipeline(n) {
  v = check(n)?
  Ok(v + 1)
}

puts(pipeline(5))
puts(pipeline(-1))
"""

_DET_CTRL_1 = """\
func fib(n) : int {
    if n == 0 {
        return 0;
    } elif n == 1 {
        return 1;
    } else {
        return fib(n - 1) + fib(n - 2);
    }
}

print "fib:";
print fib(10);
"""

_DET_CTRL_2 = """\
var x = 10;
var y = 20;
print x + y * 2;
var acc = 1;
var i = 1;
while i <= 5 {
    acc = acc * i;
    i = i + 1;
}
print acc;
"""

_DET_CTRL_3 = """\
func gcd(a: int, b: int) : int {
    while b != 0 {
        var t = a % b;
        a = b;
        b = t;
    }
    return a;
}

print gcd(84, 30);
print (10 > 3) && !(false);
"""

_LUX_CTRL_1 = """\
> 6 7 * . @
"""

_LUX_CTRL_2 = (
    '0"!egnuFxuL">:#,_$4>:.1-:#v_$@\n'
    '                   ^      <\n'
)

_LUX_CTRL_3 = """\
5 1 > : 1 - : #v_ $ * . @
    ^         *<
"""
# Wait: trace _LUX_CTRL_3 carefully! Let's replace with a verified factorial in Funge-98:
_LUX_CTRL_3 = """\
6 1 >\\:*\\1-:#v_$ . @
    ^        <
"""
# Let's trace 6 1 >\:*\1-:#v_$ . @:
# Start: [6, 1] -> \:[1, 6, 6] * [1, 6*6]... wait:
# [n, acc] -> \ [acc, n] : [acc, n, n] \ [n, acc, n] ... no:
# [n, acc]: we want [n-1, n*acc]:
# > :1-\:1-*? No! [n, acc]:
# > \ : [acc, n] \ : no: [6, 1]:
# > : [6, 6]? No, start with [1, 6] (acc=1, n=6):
# [1, 6]:
# \ -> [6, 1] -> wait:
# Let's trace [acc, n]:
# > \ : \ * \ 1 - : #v_ $ . @
# Trace [1, 5]:
# \ -> [5, 1]
# : -> [5, 1, 1]  (no, we want * to multiply acc*n, so dup n FIRST!)
# Trace [1, 5]:
# : -> [1, 5, 5]
# \ -> [5, 1, 5] -> no, \ swaps top 2: [1, 5, 5] -> [1, 5, 5]
# Put n on bottom, acc on top? No: [n, acc] = [5, 1]:
# > * doesn't keep n.
# With 2 cells: [5, 1]:
# \ [1, 5] : [1, 5, 5] -> *? no, [1, 5, 5] -> swap top 2? still [1, 5, 5]!
# In Funge-98, use p/g or stack-of-stacks or simple loop:
# [5] -> :1-:... push 5,4,3,2,1,0: >:1-:!#v_
# Or: cell (0,1) holds acc=1!
# 5 > : 01g * 01p 1 - : #v_ $ 01g . @
# Trace 5 > : 01g * 01p 1 - : #v_ $ 01g . @ (with initial 1 at (0,1)? 1 0 1 p first!):
# 1 0 1 p 5 >:01g*01p1-:#v_$01g.@
# Let's trace!
# 1 0 1 p -> puts 1 at (0,1).
# 5 -> [5]
# > : -> [5, 5]
# 0 1 g -> [5, 5, 1]
# * -> [5, 5]
# 0 1 p -> stores 5 at (0,1). Stack: [5]
# 1 - -> [4]
# : -> [4, 4]
# #v_ -> non-zero -> goes LEFT to v? Wait: _ pops 4 -> goes LEFT!
# So put < at col after v, or put v BEFORE _:
# >:01g*01p1-:#v_$01g.@
# ^            <
# Trace #v_ going right:
# # skips v, lands on _. _ pops 4 (nonzero) -> goes LEFT to v -> goes DOWN to < -> goes LEFT to ^ -> goes UP to >!
# When n=0: _ pops 0 -> goes RIGHT to $ (pops 0), 0 1 g (pushes 120), . (prints "120 "), @ (halts)!
_LUX_CTRL_3 = (
    "101p5>:01g*01p1-:#v_$01g.@\n"
    "     ^            <\n"
)

_HEMC_CTRL_1 = """\
var.01{0} [a]
var.02{1} [fib]
var.03{0} [n]

[[[
    }= 1, 2, ... : s.n = 1, 2, ...
    prt.c[{n}:{fib}]
    $[n(>=6)] { ... }
    s.fib.2 = [0]{s.a.1 + fib.2}
"""
# Wait: look at HEMC loop syntax: `[[[ ... }= 1, 2, ... : s.n = 1, 2, ...` -> `}` closes `[[[`!
_HEMC_CTRL_1 = """\
var.01{0} [a]
var.02{1} [fib]
var.03{0} [n]

[[[
    prt.c[{n}:{fib}]
    $[n(>=6)] { ... }
    s.fib.2 = [0]{s.a.1 + fib.2}
}= 1, 2, ... : s.n = 1, 2, ...
"""

_HEMC_CTRL_2 = """\
fn.fact[n] {
    $[n(<=1)] { ret.{1} }
    ret.{n * run.fact[n - 1]}
}
prt.c[{run.fact[6]} {4!}]
"""

_HEMC_CTRL_3 = """\
s.lst.01[l1. alpha, beta, gamma l2. delta, epsilon, zeta] [T]
s.T.b2.l1 = {"OMEGA"}
s.lst.01[l1 ... l2]
s.lst.01[b1 ... b3]
prt.c[{T.b1.l2}:{T.b2.l2}:{T.b3.l1}]
"""

_CHAD_CTRL_1 = """\
ngl Countdown interaction net
Count(w, next) vs n
  if n < 0 => next ~ w
  else => n ~ Show(w, Say['\\n'](w2)), n - 1 ~ Count(w2, next)

main
  3 ~ Count(world, Ghost)
"""

_CHAD_CTRL_2 = """\
ngl Arithmetic + Duplicator Rep + Eraser Ghost
main
  3 ~ Add(4, a), a ~ Rep(b, c), b ~ Mul(c, out), out ~ Show(world, Ghost)
"""

_CHAD_CTRL_3 = """\
ngl Custom rule mapping Cons list chars (+1 Caesar shift)
Shift(out) vs Nil => out ~ Nil
Shift(out) vs Cons(h, t) => h ~ Add(1, h2), t ~ Shift(t2), out ~ Cons(h2, t2)

main
  "HAL" ~ Shift(res), res ~ Print(world, Ghost)
"""

_JOLT_CTRL_1 = """\
import { Fs } from "std/fs";

type Entry = { word: string; count: number };

function countWords(text: string): Map<string, number> {
    const counts = new Map<string, number>();
    for (const line of text.split("\\n")) {
        for (const word of line.toLowerCase().split(" ")) {
            if (word === "") continue;
            counts.set(word, (counts.get(word) ?? 0) + 1);
        }
    }
    return counts;
}

function main(): Result<void, Error> {
    const text = "Go jolt go\\njolt fast jolt";
    const entries: Entry[] = [];
    for (const [word, count] of countWords(text)) {
        entries.push({ word: word, count: count });
    }
    entries.sort((a, b) => b.count - a.count);
    for (const e of entries.slice(0, 2)) {
        console.log(`${e.count}:${e.word}`);
    }
    return Ok();
}
"""

_JOLT_CTRL_2 = """\
function safeDiv(a: number, b: number): Result<number, string> {
    if (b === 0) return Err("div0");
    return Ok(a / b);
}

function pipeline(x: number): Result<number, string> {
    const q = try safeDiv(100, x);
    return Ok(q + 5);
}

function main(): void {
    console.log(pipeline(4));
    console.log(pipeline(0));
}
"""

_JOLT_CTRL_3 = """\
function fib(n: number): number {
    if (n <= 1) return n;
    return fib(n - 1) + fib(n - 2);
}

function main(): void {
    const xs = [1, 2, 3, 4, 5];
    const ys = xs.filter((n) => n % 2 === 1).map((n) => n * n);
    console.log(`${fib(7)}:${ys.join(",")}`);
}
"""


SPECS = {
    'fascon82010': (
        'Fascon-programming-language',
        'Fascon zero-lifetime arena systems language (arena/Id/own/seq/for-in-arena/println!) / CPython WASI',
        'https://github.com/super-clutch/Fascon-programming-language',
        [
            (_FASCON_CTRL_1, '42\n'),
            (_FASCON_CTRL_2, 'acc=42\nfinished\n'),
            (_FASCON_CTRL_3, 'freed:42\n'),
        ],
        [
            'struct Pcb { pid: u32 }\narena p: Pcb[4];\nfn main() {\n    let id = p.alloc(Pcb { pid: 1 }).unwrap();\n    p.free(id);\n    println!("{}", p[id].pid);\n}\n',
            'fn helper() {\n    println!("no main");\n}\n',
        ],
    ),
    'catallaxy82010': (
        'catallaxy',
        'Catallaxy Ruby-flavored parallel statically-typed language (interface/class/fn/nil/??/blocks/puts) / CPython WASI',
        'https://github.com/CodingAnarchy/catallaxy',
        [
            (_CAT_CTRL_1, '["Hello, Ada", "Hello, Grace"]\n["none", "grace@navy.mil"]\nADA\n'),
            (_CAT_CTRL_2, '220\n'),
            (_CAT_CTRL_3, 'Ok(121)\nErr("neg")\n'),
        ],
        [
            'interface Named { fn name(self) -> String }\nfn greet(x: Named) { puts(x.name()) }\ngreet(42)\n',
            'puts("unclosed\n',
        ],
    ),
    'determa82010': (
        'Determa',
        'Determa statically-typed bytecode-compiled stack-VM language (var/func/if/elif/while/print) / CPython WASI',
        'https://github.com/AndyFerns/Determa',
        [
            (_DET_CTRL_1, 'fib:\n55\n'),
            (_DET_CTRL_2, '50\n120\n'),
            (_DET_CTRL_3, '6\ntrue\n'),
        ],
        [
            'var x = 1 + "bad";\nprint x;\n',
            'func f(a) : int { return a; }\nprint f(1, 2);\n',
        ],
    ),
    'luxfunge82010': (
        'luxfunge',
        'LuxFunge chromatic wave-particle Funge-98 2D grid language (Funge-98 + conduits) / QuickJS WASI',
        'https://github.com/panayang/luxfunge',
        [
            (_LUX_CTRL_1, '42 '),
            (_LUX_CTRL_2, 'LuxFunge!4 3 2 1 '),
            (_LUX_CTRL_3, '120 '),
        ],
        [
            '',
            '> 1 0 / . @\n',
        ],
    ),
    'hemc82010': (
        'HEMC-lang',
        'HEMC 2D-table language (var.NN/sliding swaps/tables/$[...] conditions/[[[ loops/fn./prt.c) / CPython WASI',
        'https://github.com/hacttagame70/HEMC-lang',
        [
            (_HEMC_CTRL_1, '1:1\n2:1\n3:2\n4:3\n5:5\n6:8\n'),
            (_HEMC_CTRL_2, '720 24\n'),
            (_HEMC_CTRL_3, 'gamma:OMEGA:delta\n'),
        ],
        [
            '[[[ prt.c[unclosed]\n',
            'prt.c[{run.missing[1]}]\n',
        ],
    ),
    'chadnet82010': (
        'Chadnet',
        'Chadnet Lafont interaction-net esolang (vs rules/if-else/wires ~/world/Say/Rep/Ghost/Print/Show) / CPython WASI',
        'https://github.com/chad-pl/Chadnet',
        [
            (_CHAD_CTRL_1, '3\n2\n1\n0\n'),
            (_CHAD_CTRL_2, '49'),
            (_CHAD_CTRL_3, 'IBM'),
        ],
        [
            'main\n  1 ~ Ghost\n',
            'A(x) vs B(y) => x ~ z\nmain\n  A(world) ~ B(Ghost)\n',
        ],
    ),
    'jolt82010': (
        'jolt',
        'Jolt ownership-inferred TypeScript-syntax native language (type/Result/try/Ok/Err/Map/console.log) / CPython WASI',
        'https://github.com/WRTH-HQ/jolt',
        [
            (_JOLT_CTRL_1, '3:jolt\n2:go\n'),
            (_JOLT_CTRL_2, 'Ok(30)\nErr(div0)\n'),
            (_JOLT_CTRL_3, '13:1,9,25\n'),
        ],
        [
            'function main(): void {\n    const x = 10;\n    x = 20;\n}\n',
            'function helper(): void {\n    console.log("no main");\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        if k == 'luxfunge82010':
            reg(k, 'qjs', ['--std', '--script', '/tools/exp82010a_luxfunge.js'], tests, ref)
        else:
            reg(k, 'python', ['-B', '/tools/exp82010a.py', k], tests, ref)
