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


def emit_lclang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lclang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'lclang84040')


def emit_scioh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('sci-oh wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'dicce "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'scioh84040')


def emit_neotronian(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Neotronian wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'neotronian84040')


def emit_meaningful(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Meaningful wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'meaningful84040')


def emit_protocolyt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Protocolyt wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'const io := @import("io");\n'
        'const stdout := io.writer().unwrap();\n'
        'fn main() @void {\n'
        '  stdout.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'protocolyt84040')


wrap = {
    'lclang84040': emit_lclang,
    'scioh84040': emit_scioh,
    'neotronian84040': emit_neotronian,
    'meaningful84040': emit_meaningful,
    'protocolyt84040': emit_protocolyt,
}


_LCLANG_CTRL_1 = """\
// Hello World + while loops (coloned and return-cond forms)
println("Hello, World!")
i = 0
while i < 4: {
    println(i++)
}
j = 10
while {
    println(j++)
    return j < 13
}
"""

_LCLANG_CTRL_2 = """\
// Arrays, append, destructuring, string concat
array = [1]
array[] = 5
array[] = 9
[a, b, c] = array
println("sum=" + (a + b + c))
if a < b {
    println("ordered")
} else {
    println("unordered")
}
"""

_LCLANG_CTRL_3 = """\
// Maps and lambdas
map = :Map()
map.put("ads", "Zation")
map.put("lang", "lclang")
println(map.get("ads") + ":" + map.get("lang"))
fn = (x, y) -> {
    return x * y + 2
}
println(fn(6, 7))
"""


_SCIOH_CTRL_1 = """\
# Binding, conditionals, recursion and juxtaposition
mitte nome "San Benedetto"
dicce "Oh, " piu nome

mitte eta 20
dicce se eta piu de 17 po
    "adulto"
altrimenti
    "minore"
firmete

quinde fattoriale(n)
    tornete a se n meno uguale 1 po
        1
    altrimenti
        n pe fattoriale (n meno 1)
    firmete
firmete

dicce fattoriale 5
"""

_SCIOH_CTRL_2 = """\
# Lists, lambdas, dove bindings, stdlib
mitte xs [2, 3, 4]
mitte ys 1 mitta prime xs
dicce prime ys
dicce uldeme ys
dicce vute []
dicce quante ys

quinde somma_doppia(a, b)
    tornete a doppio(a) piu doppio(b)
    dove doppio vale mbe(x) x pe 2 firmete
firmete

dicce somma_doppia(3, 5)
"""

_SCIOH_CTRL_3 = """\
# Pattern matching and Result error handling
quinde dividi(a, b)
    tornete a se b uguale 0 po
        guaje("divisione per zero")
    altrimenti
        vabbone(a scumpunne b)
    firmete
firmete

mitte r dividi 10 0
simele r
    cusci vabbone(x) po dicce x
    cusci guaje(msg) po dicce "Errore: " piu msg
firmete

mitte s prove radice quadrata meno 4
simele s
    cusci vabbone(x) po dicce x
    cusci guaje(msg) po dicce "OK"
firmete

simele [10, 20, 30]
    cusci [] po dicce "vuota"
    cusci [h | t] po dicce "head=" piu h piu ",len=" piu (quante t)
firmete
"""


_NEOTRONIAN_CTRL_1 = """\
fn foo(x)
    if x < 0
        return 0
    end
    var z = x + 1
    let z = z + 1
    var m = map()
    m.set("key2", "hi")
    println("unknown={} key2={}", m.get("unknown"), m.get("key2"))
    globals.set("x", x)
    var v = vec()
    v.push(1)
    v.push(format("Hi {}", z))
    for idx = 0 to len(v) - 1
        println("v[{}] = {} ({})", idx, v[idx], type(v[idx]))
        if v[idx] == 1
            break
        end
    end
    return z
end

println("res={} glob={}", foo(5), globals.get("x"))
"""

_NEOTRONIAN_CTRL_2 = """\
class Point
    var classVariable = "Geo"

    fn __init__(self, x, y)
        self.x = x
        self.y = y
    end

    fn __str__(self)
        var s = format("Point({},{})", self.x, self.y)
        return s
    end
end

var p = Point.new(3, 4)
println("{} {}", string(p), p.classVariable)
"""

_NEOTRONIAN_CTRL_3 = """\
module mathx
    fn sum_all(first, ...)
        var acc = first
        for i = 0 to len(args) - 1
            let acc = acc + args[i]
        end
        return acc
    end
end

var total = mathx.sum_all(10, 20, 30)
if total == 50
    println("fifty")
elif total == 60
    println("sixty")
else
    println("other")
end
"""


_MEANINGFUL_CTRL_1 = """\
:: Functions with type annotations, conditions and default parameters
set greet(name@string:not_empty, greeting@string:not_empty = "Hello")
    print greeting + ", " + name + "!"
end

greet("Brwolf")
greet("Brwolf", "Hey")
"""

_MEANINGFUL_CTRL_2 = """\
:: Pointers and mutation
set x = 10
set y = ^x
set z = ^x
print y^
y^ = 25
print x
print z^
unset x
"""

_MEANINGFUL_CTRL_3 = """\
:: Dicts, lambdas, loops, ternary and casting
set myDict = {
    "greet": do(name)
        print "Hi, " + name
    end
}
myDict.greet("Ada")

set acc = 0
forEach n in [2, 4, 6]
    acc = acc + n
end
print acc
print ("42"@int + 8) > 40 ? "yes" : "no"
"""


_PROTOCOLYT_CTRL_1 = """\
const vec := @import("vector");
const asciz := @import("asciz");
const io := @import("io");
const types := @import("types");
const stdout := io.writer().unwrap();

fn main(args: vec[asciz]) @void {
  stdout.println("Hello, world!");
  stdout.debug(args);
  stdout.println(types.from(args).unwrap());
}
"""

_PROTOCOLYT_CTRL_2 = """\
const asciz := @import("asciz").ASCIz;
const io := @import("io");
const option := @import("uncertain").Option;

fn main() @void {
  const stdout := io.writer().unwrap();
  const opt: option[asciz] = option.init::[asciz]();
  stdout.debug(opt);
  const val: asciz = asciz.init().from("Ready!").unwrap();
  opt.Some(val);
  stdout.debug(opt);
  stdout.println(opt.unwrap());
}
"""

_PROTOCOLYT_CTRL_3 = """\
const io := @import("io");
const vec := @import("vector");
const stdout := io.writer().unwrap();

fn fact(n: i64) @i64 {
  if (n <= 1) {
    return 1;
  }
  return n * fact(n - 1);
}

fn main() @void {
  const nums := vec.init::[i64]();
  var i := 1;
  while (i <= 4) {
    nums.push(fact(i));
    i = i + 1;
  }
  stdout.println(nums.len());
  stdout.println(nums.get(3));
}
"""


SPECS = {
    'lclang84040': (
        'lclang',
        'Little Cat Language dynamic scripting language (while cond: / while { return }, arrays []= append, destructuring, :Map, -> lambdas, println) / CPython WASI',
        'https://github.com/levkopo/lclang',
        [
            (_LCLANG_CTRL_1, 'Hello, World!\n0\n1\n2\n3\n10\n11\n12\n'),
            (_LCLANG_CTRL_2, 'sum=15\nordered\n'),
            (_LCLANG_CTRL_3, 'Zation:lclang\n44\n'),
        ],
        [
            'println(missing_var)\n',
            'println("unterminated)\n',
        ],
    ),
    'scioh84040': (
        'sci-oh-language',
        'sci-oh San Benedettese purely functional language (mitte, se/po/altrimenti/firmete, quinde/tornete a, mbe lambdas, juxtaposition, simele/cusci, vabbone/guaje/prove, dicce) / CPython WASI',
        'https://github.com/FiloSpaTeam/sci-oh-language',
        [
            (_SCIOH_CTRL_1, 'Oh, San Benedetto\nadulto\n120\n'),
            (_SCIOH_CTRL_2, '1\n[2, 3, 4]\nsci\n4\n16\n'),
            (_SCIOH_CTRL_3, 'Errore: divisione per zero\nOK\nhead=10,len=2\n'),
        ],
        [
            'mitte x 1\nmitte x 2\n',
            'se 1 uguale 1 po dicce 1 firmete\n',
        ],
    ),
    'neotronian84040': (
        'Neotronian',
        'Neotronian line-based scripting language (fn/end, var/let, if/elif/else, for/to/step, loop/break, module, class/__init__/__str__, vec/map/globals, print/println/format) / CPython WASI',
        'https://github.com/Neotron-Compute/Neotronian',
        [
            (_NEOTRONIAN_CTRL_1, 'unknown=nil key2=hi\nv[0] = 1 (Integer)\nres=7 glob=5\n'),
            (_NEOTRONIAN_CTRL_2, 'Point(3,4) Geo\n'),
            (_NEOTRONIAN_CTRL_3, 'sixty\n'),
        ],
        [
            'let missing = 1\n',
            'if true\nprintln("unclosed")\n',
        ],
    ),
    'meaningful84040': (
        'Meaningful-Language',
        'Meaningful interpreted language (set/unset, ^/deref pointers with invalidation, @type:cond annotations & casts, do lambdas, dicts/lists, forEach/while/repeat, print, :: comments) / CPython WASI',
        'https://github.com/Banaolf/Meaningful-Language',
        [
            (_MEANINGFUL_CTRL_1, 'Hello, Brwolf!\nHey, Brwolf!\n'),
            (_MEANINGFUL_CTRL_2, '10\n25\n25\n'),
            (_MEANINGFUL_CTRL_3, 'Hi, Ada\n12\nyes\n'),
        ],
        [
            'set x = 10\nset y = ^x\nunset x\nprint y^\n',
            'set safe(a@int:positive)\n    return a\nend\nsafe(-3)\n',
        ],
    ),
    'protocolyt84040': (
        'protocolyt',
        'Protocolyt typed systems language (const/var :=, @import io/vector/asciz/types/uncertain.Option, fn/@void, while/if/else, stdout.println/debug) / CPython WASI',
        'https://github.com/lucasFelixSilveira/protocolyt',
        [
            (_PROTOCOLYT_CTRL_1, 'Hello, world!\nvec[asciz]\nvec[asciz]\n'),
            (_PROTOCOLYT_CTRL_2, 'option[asciz]::None\noption[asciz]::Some\nReady!\n'),
            (_PROTOCOLYT_CTRL_3, '4\n24\n'),
        ],
        [
            'const x := 1;\nfn helper() @void { }\n',
            'const io := @import("io");\nconst opt := @import("uncertain").Option.init::[asciz]();\nfn main() @void { io.writer().unwrap().println(opt.unwrap()); }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84040a.py', k], tests, ref)
