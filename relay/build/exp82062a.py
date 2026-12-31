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


def emit_skycoincx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('skycoin-cx wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'package main\n\n'
        'import "sys/string"\n\n'
        'func main() {\n'
        '    string.PrintLine("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'skycoincx82062')


def emit_henosis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Henosis wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = 'print("' + el + D + er + '")\n'
    return _make_source(raw, prog, 'henosis82062')


def emit_polaron(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Polaron wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'import System.IO.Console;\n'
        'program R;\n'
        'public bundle R{public namespace A{public class M{'
        'public static method main(string[] a)returns void{'
        'System.IO.Console.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");'
        '}}}}\n'
    )
    return _make_source(raw, prog, 'polaron82062')


def emit_groglang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('grog-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'groglang82062')


wrap = {
    'skycoincx82062': emit_skycoincx,
    'henosis82062': emit_henosis,
    'polaron82062': emit_polaron,
    'groglang82062': emit_groglang,
}


# --- Positive controls & negative checks ---

_CX_CTRL_1 = """\
package main

import "sys/string"
import "sys/gostrings"

const (
    StageZero = iota
    StageOne
    StageTwo
)

var counter i32 = 10

func bump(delta i32) (i32) {
    global counter
    counter = counter + delta
    return counter
}

func main() {
    global counter
    res := bump(StageTwo)
    msg := string.Concatenation("cx:", str(res))
    string.PrintLine(gostrings.ToUpper(msg))
}
"""

_CX_CTRL_2 = """\
package main

import . "sys/string"

func isEven(n i32) (bool) {
    return n % 2 == 0
}

func applyPred(fn func (i32) (bool), v i32) (bool) {
    return fn(v)
}

func main() {
    var fn func (i32) (bool) = isEven
    if applyPred(fn, 8) && !applyPred(fn, 7) {
        PrintLine("fn-ok")
    } else {
        PrintLine("fn-bad")
    }
}
"""

_CX_CTRL_3 = """\
package main

import "sys/string"
import "sys/gomath"

#if string.Equal(cx.OS, "wasi") && !cx.LibraryEnabled("net") {
const PlatformTag = "wasi"
} #else {
const PlatformTag = "other"
}

func main() {
    sum := 0
    for i := 1; i <= 5; i++ {
        sum += i
    }
    root := gomath.Floor(gomath.Sqrt(81.0))
    out := string.Concatenation(PlatformTag, ":", str(sum), ":", str(i32(root)))
    string.PrintLine(out)
}
"""

_HENOSIS_CTRL_1 = """\
let xs = [1, 2, 3, 4, 5, 6]
print(xs.iter().map(x => x * x).filter(x => x % 2 == 0).to(.list))
"""

_HENOSIS_CTRL_2 = """\
fn double(n: Int): Int {
    return n * 2
}

fn add(a: Int, b: Int): Int {
    return a + b
}

let val = 5 |> double |> add(3)
switch Integer.parse("42") {
    Ok(v) => print("parsed {v} pipe={val}")
    Err(e) => print("failed: {e}")
}
"""

_HENOSIS_CTRL_3 = """\
record Pair {
    k: String,
    v: Int
}

fn check(s: String): Result {
    let n = Integer.parse(s)?
    return Ok(n + 10)
}

let p = Pair { k: "ok", v: 7 }
switch check("bad") {
    Ok(x) => print("unexpected {x}")
    Err(e) => print("{p.k}:{p.v}:{e}")
}
"""

_POLARON_CTRL_1 = """\
import System.IO.Console;

program CounterDemo;

public bundle CounterDemo {
    public namespace App {
        public record Box {
            public int value = 0;

            public constructor(int v) {
                this.value = v;
            }

            public method add(int d) returns int
                requires d >= 0
            {
                this.value += d;
                return this.value;
            }
        }

        public class Main {
            public static method main(string[] args) returns void {
                Box b1 = new Box(10);
                int r = b1.add(5);
                Box b2 = move(b1);
                System.IO.Console.println(b2.value + r);
                delete b2;
            }
        }
    }
}
"""

_POLARON_CTRL_2 = """\
import System.IO.Console;

program MatchDemo;

public bundle MatchDemo {
    public namespace App {
        public class Main {
            public static method safeDiv(int a, int b) returns Result {
                if (b == 0) {
                    return Err("div0");
                }
                return Ok(a / b);
            }

            public static method main(string[] args) returns void {
                var r1 = Main.safeDiv(20, 4);
                var r2 = Main.safeDiv(1, 0);
                var s1 = match r1 {
                    Ok(v) => v * 3,
                    Err(e) => -1,
                };
                var s2 = match r2 {
                    Ok(v) => "ok",
                    Err(e) => e,
                };
                System.IO.Console.println(s1);
                System.IO.Console.println(s2);
            }
        }
    }
}
"""

_POLARON_CTRL_3 = """\
import System.IO.Console;

program LoopDemo;

public bundle LoopDemo {
    public namespace App {
        public class Main {
            public static method fact(int n) returns int
                requires n >= 0
                ensures result >= 1
            {
                int acc = 1;
                int i = 2;
                while (i <= n) {
                    acc = acc * i;
                    i += 1;
                }
                return acc;
            }

            public static method main(string[] args) returns void {
                System.IO.Console.println(Main.fact(6));
            }
        }
    }
}
"""

_GROG_CTRL_1 = """\
func f(x) <- x + 1
func g(x) <- f(x + 1)
var x <- f(1)
x
g(x + 1)
"""

_GROG_CTRL_2 = """\
const BASE = 2
var nums: Array <- [1, 3, 5]
var users: Map <- {
    "guybrush" <- "Guybrush Threepwood",
    "elaine" <- "Elaine Marley"
}
func apply(fn, v) <- fn(v)
var addSelf <- (n) <- n + n
apply(addSelf, BASE^3)
apply((n) <- n * n, nums[2])
users["guybrush"]
"""

_GROG_CTRL_3 = """\
/* multi-line
   comment */
var ok: Boolean <- !false & (true | false)
var empty_map: Map <- {<-}
var s: Set <- {1, 2, 2, 3}
ok
empty_map
s
"""


SPECS = {
    'skycoincx82062': (
        'skycoin-cx',
        'Skycoin CX statically-typed Go-like language (package/import/global/no-shadow/#if/iota/func values/sys/string) / CPython WASI',
        'https://github.com/skycoin/skycoin-cx',
        [
            (_CX_CTRL_1, 'CX:12\n'),
            (_CX_CTRL_2, 'fn-ok\n'),
            (_CX_CTRL_3, 'wasi:15:9\n'),
        ],
        [
            'package main\nimport "sys/string"\nfunc main() {\n    string.PrintLine("a" + "b")\n}\n',
            'package main\nimport "sys/string"\nvar g i32 = 1\nfunc main() {\n    string.PrintLine(str(g))\n}\n',
            'package main\nimport "sys/string"\nvar g i32 = 1\nfunc helper() {\n    global g\n    g := 2\n}\nfunc main() {\n    string.PrintLine("hi")\n}\n',
        ],
    ),
    'henosis82062': (
        'Henosis',
        'Henosis batteries-included language (let/record/iter-map-filter-to/|>/Result/switch/{expr} interpolation/print) / CPython WASI',
        'https://github.com/Dynesshely/Henosis',
        [
            (_HENOSIS_CTRL_1, '[4, 16, 36]\n'),
            (_HENOSIS_CTRL_2, 'parsed 42 pipe=13\n'),
            (_HENOSIS_CTRL_3, "ok:7:invalid integer 'bad'\n"),
        ],
        [
            'view Home { text("hi") }\n',
            'switch Integer.parse("42") {\n    Ok(v) => print(v)\n}\n',
            'let r = Ok(10)\nprint(r.unwrap())\n',
        ],
    ),
    'polaron82062': (
        'Polaron',
        'Polaron OOP-mandatory systems language (bundle/namespace/class/method/new/delete/move/Result/match/requires/ensures) / CPython WASI',
        'https://github.com/jvpts11/Polaron',
        [
            (_POLARON_CTRL_1, '30\n'),
            (_POLARON_CTRL_2, '15\ndiv0\n'),
            (_POLARON_CTRL_3, '720\n'),
        ],
        [
            'import System.IO.Console;\nprogram Bad;\nmethod freeFn() returns void {\n    System.IO.Console.println("no");\n}\n',
            (
                'import System.IO.Console;\nprogram BadMove;\npublic bundle BadMove { public namespace App {\n'
                'public record Box { public int x = 1; }\n'
                'public class Main { public static method main(string[] args) returns void {\n'
                'Box a = new Box(); Box b = move(a); System.IO.Console.println(a.x);\n'
                '} } } }\n'
            ),
            (
                'import System.IO.Console;\nprogram BadReq;\npublic bundle BadReq { public namespace App {\n'
                'public class Main {\n'
                'public static method f(int x) returns int requires x > 0 { return x; }\n'
                'public static method main(string[] args) returns void { System.IO.Console.println(Main.f(-1)); }\n'
                '} } }\n'
            ),
        ],
    ),
    'groglang82062': (
        'grog-lang',
        'Grog typed functional/imperative language (const/var/<-/Number/Text/Boolean/Array/Set/Map {<-}/func/lambdas/top-level print) / CPython WASI',
        'https://github.com/grog-stack/grog-lang',
        [
            (_GROG_CTRL_1, '2\n5\n'),
            (_GROG_CTRL_2, '16\n25\nGuybrush Threepwood\n'),
            (_GROG_CTRL_3, 'true\n{}\n{1, 2, 3}\n'),
        ],
        [
            'var size: Number <- "some text"\n',
            'const PI = 3.14\nPI <- 3\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82062a.py', k], tests, ref)
