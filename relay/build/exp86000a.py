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


def emit_lidlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('lid-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'function main(): i32 {\n'
        '    puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lidlang86000')


def emit_maximum(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'maximum86000')


wrap = {
    'lidlang86000': emit_lidlang,
    'maximum86000': emit_maximum,
}


# --- Positive controls & negative checks ---

_LID_CTRL_1 = """\
extern function puts(:&u8): i32
const Greeting = "Hello LID"

function main(): i32 {
    puts(Greeting)
    let x: i32 #mutable = 10 {
        x = (x + 32)
        if 0 {
            puts("unreachable")
        } else if (x == 42) {
            puts("x=42")
        } else {
            puts("other")
        }
    }
    0
}
"""

_LID_CTRL_2 = """\
const BaseVal = 1.5
const NamedLambda = function(): f32 {
    (BaseVal + 2.5)
}

function Apply(fn: function(value: i32): void): void {
    fn(128)
}

function main(): i32 {
    let offset = 7 {
        let adder = function(k: i32): i32 { (k + offset) } {
            if (adder(5) == 12 && NamedLambda() == 4.0) {
                Apply(function(v: i32): void {
                    if (v == 128) {
                        puts("closure+callback ok")
                    } else {
                        puts("callback fail")
                    }
                })
            }
        }
    }
    0
}
"""

_LID_CTRL_3 = """\
function main(): i32 {
    let loopResult = for (x: i16 = 0; (x < 4); (x + 1)) {
        puts("iter")
        x
    } {
        if (loopResult == 3) {
            puts("loop=3")
        } else {
            puts("loop!=3")
        }
    }
    0
}
"""

_LID_CTRL_4 = """\
struct Vector3i {
    x: i32 = 0
    y: i32 = 0
    z: i32 = 0
}

struct NestedStruct {
    offset: Vector3i
    scale: Vector3i
}

function main(): i32 {
    let box = NestedStruct(Vector3i(1, 2, 3), Vector3i(4, 5, 6)) {
        if ((box.offset.x + box.scale.z) == 7) {
            puts("init=7")
        }
        box.offset.x = 10
        box.scale.z = 15
        if ((box.offset.x + box.scale.z) == 25) {
            puts("mut=25")
        }
    }
    0
}
"""

_MAX_CTRL_1 = """\
~ Basic variables, arithmetic built-ins, and println ~
max a(10)
max b(4)
max res(addition(multiplication(a b) raise(2 3)))
println("res=" res " diff=" subtraction(res 6) " div=" division(res 8))
"""

_MAX_CTRL_2 = """\
~ Recursive functions and conditionals ~
maximus fact(n) {
    if (lessEqual(n 1)) {
        1
    } else {
        multiplication(n fact(maximus subtraction(n 1)))
    }
}

max f6(fact(maximus 6))
if (equals(f6 720)) {
    println("fact(6)=720")
} else if (greater(f6 0)) {
    println("positive")
} else {
    println("bad")
}
"""

_MAX_CTRL_3 = """\
~ While loop and immediate mystery lambda ~
max i(1)
max sum(0)
while (lessEqual(i 5)) {
    sum = addition(sum i)
    i = increment(i)
}
max m((mystery (x y) { addition(multiplication(x x) y) } (maximus 4 11)))
println("sum=" sum " mystery=" m)
"""

_MAX_CTRL_4 = """\
~ Classes, objects, and arrays ~
class Counter {
    max val(0)
    maximus Counter(start) {
        val = start
    }
    maximus bump(step) {
        val = addition(val step)
    }
}

object c(Counter 10)
c.bump(maximus 5)
array xs(2 4)
appendArray(xs 6)
prependArray(xs 1)
removeArray(xs 2)
setArray(xs 1 9)
print("c=" c.val " len=" sizeArray(xs) " arr=")
displayArray(xs)
"""


SPECS = {
    'lidlang86000': (
        'lid-lang',
        'LID (Lisp In Disguise) statically-typed C-like functional language (const/extern/function/struct/let #mutable/if-else/for/lambdas/puts) / CPython WASI',
        'https://github.com/bazhenovc/lid-lang',
        [
            (_LID_CTRL_1, 'Hello LID\nx=42\n'),
            (_LID_CTRL_2, 'closure+callback ok\n'),
            (_LID_CTRL_3, 'iter\niter\niter\niter\nloop=3\n'),
            (_LID_CTRL_4, 'init=7\nmut=25\n'),
        ],
        [
            'function helper(): i32 { 1 }\n',
            'function main(): i32 { let x = 1 { x = 2 } 0 }\n',
            'function main(): i32 { puts(unknown_ident) 0 }\n',
        ],
    ),
    'maximum86000': (
        'Maximum',
        'Maximum prefix-built-in imperative/OOP/functional language (~ comments/max/maximus/mystery/class/object/array/if-else/while/addition..println) / CPython WASI',
        'https://github.com/mdlivingston/Maximum',
        [
            (_MAX_CTRL_1, 'res=48 diff=42 div=6\n'),
            (_MAX_CTRL_2, 'fact(6)=720\n'),
            (_MAX_CTRL_3, 'sum=15 mystery=27\n'),
            (_MAX_CTRL_4, 'c=15 len=3 arr=[1, 9, 6]\n'),
        ],
        [
            'max x(10)\nprintln(y)\n',
            'unknownVar = 5\n',
            '~ unterminated comment\nprintln("bad")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86000a.py', k], tests, ref)
