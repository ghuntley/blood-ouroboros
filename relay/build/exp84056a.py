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


def emit_acbasic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ALL CAPS BASIC wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'sub main()\n'
        '    print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
        'end\n'
    )
    return _make_source(raw, prog, 'acbasic84056')


def emit_revlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = ';("' + _escape_c_double(left) + D + _escape_c_double(right) + '")print\n'
    return _make_source(raw, prog, 'revlang84056')


def emit_pscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import std.io;\n'
        'std.io.print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    )
    return _make_source(raw, prog, 'pscript84056')


def emit_chomik(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Chomik wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '<print "' + _escape_c_double(left) + D + _escape_c_double(right) + '">;\n'
    return _make_source(raw, prog, 'chomik84056')


def emit_tlp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'use "std.tlp"\n'
        '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" puts\n'
    )
    return _make_source(raw, prog, 'tlp84056')


def emit_jest(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'jest84056')


wrap = {
    'acbasic84056': emit_acbasic,
    'revlang84056': emit_revlang,
    'pscript84056': emit_pscript,
    'chomik84056': emit_chomik,
    'tlp84056': emit_tlp,
    'jest84056': emit_jest,
}


# --- Positive controls & negative checks ---

_ACBASIC_CTRL_1 = """\
sub repeat(s as string, n) as string
    let result = ""
    for i = 1 to n
        let result = result & s
    end
    return result
end

sub main()
    let s = "Ha"
    print repeat(s, 3)
end
"""

_ACBASIC_CTRL_2 = """\
declare sub sum_even(limit as integer) as integer

sub main()
    dim total as integer
    let total = sum_even(10)
    if total = 12 and not (total <> 12)
        print "ok:", total
    else
        print "bad"
    end
end

sub sum_even(limit as integer) as integer
    let i = 0 : let acc = 0
    while i < limit
        let i = i + 1
        if i % 2 <> 0
            continue
        end
        if i > 6
            break
        end
        let acc = acc + i
    end
    return acc
end
"""

_ACBASIC_CTRL_3 = """\
sub fib(n as integer) as integer
    if n <= 1
        return n
    end
    return fib(n - 1) + fib(n - 2)
end

sub check(b as boolean) as string
    if b or false
        return "yes"
    else
        return "no"
    end
end

sub main()
    print fib(7), "-", check(fib(6) = 8)
end
"""

_REVLANG_CTRL_1 = """\
\\\\ Recursive Fibonacci function from README
{
  ;return number
  {
    ;(self, number 1 -)self (self, number 2 -)self + = number
  } number 1 > if
} (self, number) fib

;((fib, 7)fib)println
"""

_REVLANG_CTRL_2 = """\
\\\\ Greet every name using 2-indexed array and while loop
{
  ;return null
  ;2 = i
  ;(array)getLength 2 + = stop
  {
    ;(i)toString ": " + array i [] + = line
    ;(line)println
    ;i ++
  } i stop < while
} (array) greetNames

;(["Ada", "Bob"])greetNames
"""

_REVLANG_CTRL_3 = """\
\\\\ Boolean truthiness (0=true, 1=false), conversions, compound assign, if/else
;true 0 == = b0
;false 1 == = b1
;((b0)toString ":" + (b1)toString +)println
;("42")toNumber = x
;8 += x
;((x)toString ":" + (x)getType +)println
{
  ;("zero:")print
} 0 if
{
  ;("one")println
} 1 if else {
  ;("else")println
}
"""

_PSCRIPT_CTRL_1 = """\
import std.io;

struct Point {
    x: int = 0;
    y: int = 10;
};

let v = 1;
let v = "shadow";
let p = Point { 42 };
let u = 6u;
let f = float { 5 };
std.io.println(v, ":", p->x, ",", p->y, ",", u, ",", f);
"""

_PSCRIPT_CTRL_2 = """\
import std.io;

fn accumulate(out_sum: int&, n: int) -> void {
    n = n + 1;
    for (let i = 1; i < n; ++i) {
        out_sum = out_sum + i;
    }
}

let total = 0;
let limit = 5;
accumulate(total, limit);
if (total == 15 && limit == 5) {
    std.io.println("sum=", total, ",limit=", limit);
} else {
    std.io.println("bad");
}
"""

_PSCRIPT_CTRL_3 = """\
import std.io;

fn fmt_print(fmt: str, args...) -> void {
    std.io.println(fmt.format(args...));
}

let xs = [10];
xs.append(20);
xs.append(30);
let i = 0;
let acc = 0;
while (i < xs.size()) {
    let cur = xs[i];
    ++i;
    if (cur == 20) {
        continue;
    }
    acc = acc + cur;
}
fmt_print("n={},acc={}", xs.size(), acc);
"""

_CHOMIK_CTRL_1 = """\
type person = { Alice, Bob };
type place  = { home, office };
type event  = { (P:person) at (L:place) };
expand(2);

variable (E:event) happened : boolean;
let (E:event) happened = value boolean false;
let Bob at office happened = value boolean true;
<print (E:event) "=" <(E:event) happened>>;
"""

_CHOMIK_CTRL_2 = """\
let handle false = value code { <print "false-branch">; };
let handle true  = value code { <print "true-branch">; };

variable flag : boolean;
let flag = value boolean true;
<handle <flag>>;

variable x : integer;
let x = value integer 7;
<add "integer" <x> 5>;
let x = <the add result "integer">;
<print "sum" <x>>;
"""

_CHOMIK_CTRL_3 = """\
let greet (NAME:string) = value code
{
    let message = value string [(NAME:string)];
    <print "Hello" <message>>;
};

<greet "Chomik">;
<print (X:list {alpha, beta}) (N:1..2)>;
"""

_TLP_CTRL_1 = """\
use "std.tlp"

"nums:" puts
0 while dup 4 < do
    dup putu
    1 +
end drop
"""

_TLP_CTRL_2 = """\
use "std.tlp"

struct Pair
    int
    int
end

1 2 3
2 group
swap
putu
split
putu
putu

10 20 cast(Pair)
dup Pair.0 putu
Pair.1 putu

if 5 3 > do
    "gt\\n" puts
else
    "le\\n" puts
end
"""

_TLP_CTRL_3 = """\
use "std.tlp"

const LIMIT 5 end

fn sum_to int -> int do
    0 swap
    while dup 0 > do
        dup push
        +
        pop 1 -
    end drop
end

with T
fn show_as_int T do
    cast(int) putu
end

LIMIT sum_to putu
true with bool do show_as_int
"""

_JEST_CTRL_1 = """\
let myList = range(0, 100, 10);
let incremented = map(inc, myList);
defn square(x) {
    x * x;
};
let squared = map(square, incremented);
println(squared);
let halfRange = (squared.first() + squared.last()) / 2;
println(halfRange);
"""

_JEST_CTRL_2 = """\
let scores = [90, 85, 95, 92];
println("Scores:", scores);
let ages = {"Jane": 14, "Bob": 16};
let grades = {"Jane": ["A", "C"], "Bob": ["B", "D"]};
for (a, b : ages, grades) {
    println(a, b);
};
"""

_JEST_CTRL_3 = """\
defn fib(n) {
    if (n <= 1) {
        n;
    } else {
        fib(n - 1) + fib(n - 2);
    };
};
let xs = [fib(5), fib(6), fib(7)];
println(xs[0], xs[2], xs.count());
"""


SPECS = {
    'acbasic84056': (
        'all-caps-basic',
        'ALL CAPS BASIC statically-typed Basic-like language (sub/declare/dim/let/for/while/if/break/continue/return/print/&) / CPython WASI',
        'https://github.com/dbohdan/all-caps-basic',
        [
            (_ACBASIC_CTRL_1, 'HaHaHa\n'),
            (_ACBASIC_CTRL_2, 'ok:12\n'),
            (_ACBASIC_CTRL_3, '13-yes\n'),
        ],
        [
            'sub helper()\n    print 1\nend\n',
            'sub main()\n    let x = 1\n    let x = "hi"\nend\n',
            'declare sub f(a as string) as integer\nsub f(a as integer) as integer\n    return a\nend\nsub main()\n    print f(1)\nend\n',
        ],
    ),
    'revlang84056': (
        'reverse-language',
        'Reverse Language esoteric reverse-syntax RPN language (; stmts, true=0/false=1, 2-indexed arrays, fn, if/while, print/println) / CPython WASI',
        'https://github.com/nic-obert/reverse-language',
        [
            (_REVLANG_CTRL_1, '13\n'),
            (_REVLANG_CTRL_2, '2: Ada\n3: Bob\n'),
            (_REVLANG_CTRL_3, 'true:true\n50:NUMBER\nzero:else\n'),
        ],
        [
            ';[10, 20] = a\n;(a 1 [])println\n',
            ';3 = v\n{ ;return v } () f\n;(()f)println\n',
            '42 = x\n',
        ],
    ),
    'pscript84056': (
        'pscript',
        'Pscript statically-typed/inferred scripting language (import std.io, let shadowing, struct ->, casts, & ref, variadics ..., std.io.print) / CPython WASI',
        'https://github.com/NotAPenguin0/pscript',
        [
            (_PSCRIPT_CTRL_1, 'shadow:42,10,6,5.0\n'),
            (_PSCRIPT_CTRL_2, 'sum=15,limit=5\n'),
            (_PSCRIPT_CTRL_3, 'n=3,acc=40\n'),
        ],
        [
            'std.io.print("hi");\n',
            'let x = 1;\nx = "bad";\n',
            'fn f() -> int { let x = 1; }\nf();\n',
        ],
    ),
    'chomik84056': (
        'chomik',
        'Chomik name/evaluation-separated language (type/expand, variable/let, <...> eval, placeholders, code blocks, <add>, <print>) / CPython WASI',
        'https://github.com/pawelbiernacki/chomik',
        [
            (
                _CHOMIK_CTRL_1,
                'Alice at home = false\nAlice at office = false\nBob at home = false\nBob at office = true\n',
            ),
            (_CHOMIK_CTRL_2, 'true-branch\nsum 12\n'),
            (_CHOMIK_CTRL_3, 'Hello Chomik\nalpha 1\nalpha 2\nbeta 1\nbeta 2\n'),
        ],
        [
            '<print <missing_var>>;\n',
            'let x = value integer "not_int";\n',
            'let flag = value boolean maybe;\n',
        ],
    ),
    'tlp84056': (
        'tlp',
        'Tulip statically-typed Porth-like stack language (use std.tlp, int/bool/ptr/Str, group/struct/cast, generics with, putu/puts) / CPython WASI',
        'https://github.com/rtulip/tlp',
        [
            (_TLP_CTRL_1, 'nums:0\n1\n2\n3\n'),
            (_TLP_CTRL_2, '1\n3\n2\n10\n20\ngt\n'),
            (_TLP_CTRL_3, '15\n1\n'),
        ],
        [
            'use "std.tlp"\n1 true + putu\n',
            'use "std.tlp"\nif true do 1 end putu\n',
            'use "std.tlp"\n0 while dup 3 < do dup 1 + end\n',
        ],
    ),
    'jest84056': (
        'Jest',
        'Jest dynamic functional language (let, defn, range, map, inc, .first()/.last(), for, vectors/maps, print/println) / CPython WASI',
        'https://github.com/ghl3/Jest',
        [
            (_JEST_CTRL_1, '(1 121 441 961 1681 2601 3721 5041 6561 8281)\n4141\n'),
            (_JEST_CTRL_2, 'Scores: [90 85 95 92]\n[Jane 14] [Jane [A C]]\n[Bob 16] [Bob [B D]]\n'),
            (_JEST_CTRL_3, '5 13 3\n'),
        ],
        [
            'println(missing_var);\n',
            'println([].first());\n',
            'for (a, b : [1, 2]) { println(a); };\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84056a.py', k], tests, ref)
