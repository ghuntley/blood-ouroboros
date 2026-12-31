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


def _escape_vader_str(s):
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


def _escape_mopl_str(s):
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


def emit_vader(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('vaderlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'module "main"\n'
        'import "std/console"\n'
        'main :: fn() -> i32 {\n'
        '    println("' + _escape_vader_str(left) + D + _escape_vader_str(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'vader85011')


def emit_mopl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'PRINT "' + _escape_mopl_str(left) + D + _escape_mopl_str(right) + '"\nHALT\n'
    return _make_source(raw, prog, 'mopl85011')


wrap = {
    'vader85011': emit_vader,
    'mopl85011': emit_mopl,
}


# --- Positive controls & negative checks ---

_VADER_CTRL_1 = """\
module "main"

import "std/console"
import "std/math"

Shape :: Circle | Rect

Circle :: struct { radius: f64 }
Rect   :: struct { w: f64, h: f64 }

area :: fn(s: Shape) -> f64 = match s {
    is Circle -> PI * s.radius * s.radius
    is Rect   -> s.w * s.h
}

main :: fn() -> i32 {
    shapes: Shape[*]: [
        Circle { .radius = 2.0 },
        Rect { .w = 3.0, .h = 4.0 },
    ]
    defer println("done.")

    total := 0.0
    for s in shapes {
        total += s.area()
    }
    println("total area of ${shapes.len()} shapes: ${total}")
    return 0
}
"""

_VADER_CTRL_2 = """\
module "main"
import "std/console"

// Nullable union narrowing, constants, and LIFO defer
find_positive :: fn(xs: i32[*], target: i32) -> i32 | null {
    for x in xs {
        if x == target {
            return x
        }
    }
    return null
}

describe :: fn(v: i32 | null) -> string = match v {
    is i32 -> "found=${v}"
    is null -> "missing"
}

main :: fn() -> i32 {
    LIMIT :: 5
    defer println("third")
    defer println("second")
    nums := [2, 4, 5, 8]
    a := find_positive(nums, LIMIT)
    b := find_positive(nums, 99)
    println("${describe(a)}|${describe(b)}")
    println("first")
    return 0
}
"""

_VADER_CTRL_3 = """\
module "main"
import "std/console"

// Recursion, while loop, UFCS, and mutable struct fields
Counter :: struct { val: i32 }

bump :: fn(c: Counter, step: i32) -> i32 {
    c.val += step
    return c.val
}

fib :: fn(n: i32) -> i32 {
    if n <= 1 {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

main :: fn() -> i32 {
    c := Counter { .val = 10 }
    i := 0
    while i < 3 {
        c.bump(i + 1)
        i += 1
    }
    println("c=${c.val},fib7=${fib(7)}")
    return 0
}
"""

_VADER_CTRL_4 = """\
module "main"
import "std/console"

main :: fn() -> i32 {
    items := [10, 20, 30]
    items.push(40)
    acc := 0
    for n in items {
        if n == 20 {
            continue
        }
        acc += n
    }
    println("len=${items.len()},acc=${acc}")
    return 0
}
"""

_MOPL_CTRL_1 = """\
; README variable and arithmetic flag example
PUSH 42
STORE 16        ; Store 42 in user variable 16
PUSH 10
PUSH 5
ADD             ; 10 + 5 = 15
STORE_TOP 17    ; Store 15 in variable 17 without popping
LOAD 16         ; Load 42 back onto stack
MUL             ; 42 * 15 = 630
PRINT TOP       ; prints 630
LOAD 1          ; Load arithmetic result flag (1 = positive)
PRINT TOP       ; prints 1
HALT
"""

_MOPL_CTRL_2 = """\
; Countdown loop using JUMP, JUMP.EQ.0, and string escapes
PUSH 4
STORE 16
LOOP:
LOAD 16
JUMP.EQ.0 DONE
LOAD 16
PRINT TOP
LOAD 16
PUSH 1
SUB
STORE 16
JUMP LOOP
DONE:
PRINT "done\\t!\\n"
HALT
"""

_MOPL_CTRL_3 = """\
; Arithmetic ops (DIV, MOD, negative result flag) and POP
PUSH 25
PUSH 7
MOD
PRINT TOP
PUSH 3
PUSH 9
SUB
STORE 20
LOAD 1
PRINT TOP
LOAD 20
PRINT TOP
PUSH 99
POP
HALT
"""

_MOPL_CTRL_4 = """\
; Floating point arithmetic and formatted output
PUSH 7.5
PUSH 2.5
DIV
PRINT TOP
PUSH 1.25
PUSH 2.5
ADD
PRINT TOP
HALT
"""


SPECS = {
    'vader85011': (
        'vaderlang',
        'Vader statically-typed self-hosted language (module/import, struct, sum types T | U, exhaustive match, fn, :=/::, defer, UFCS, ${expr}) / CPython WASI',
        'https://github.com/yakanet/vaderlang',
        [
            (_VADER_CTRL_1, 'total area of 2 shapes: 24.566370614359172\ndone.\n'),
            (_VADER_CTRL_2, 'found=5|missing\nfirst\nsecond\nthird\n'),
            (_VADER_CTRL_3, 'c=16,fib7=13\n'),
            (_VADER_CTRL_4, 'len=4,acc=80\n'),
        ],
        [
            'module "main"\nimport "std/console"\nShape :: Circle | Rect\nCircle :: struct { radius: f64 }\nRect :: struct { w: f64, h: f64 }\narea :: fn(s: Shape) -> f64 = match s {\n    is Circle -> s.radius\n}\nmain :: fn() -> i32 { return 0 }\n',
            'module "main"\nimport "std/console"\nmain :: fn() -> i32 {\n    C :: 10\n    C = 20\n    return 0\n}\n',
            'module "main"\nmain :: fn() -> i32 {\n    println("missing import")\n    return 0\n}\n',
        ],
    ),
    'mopl85011': (
        'mop-lang',
        'MOPL stack-based abstract machine language (PUSH/POP/ADD/SUB/MUL/DIV/MOD, STORE/STORE_TOP/LOAD 64-slot table, PRINT, JUMP/JUMP.EQ.0, HALT) / CPython WASI',
        'https://github.com/D-Heger/mop-lang',
        [
            (_MOPL_CTRL_1, '630\n1\n'),
            (_MOPL_CTRL_2, '4\n3\n2\n1\ndone\t!\n'),
            (_MOPL_CTRL_3, '4\n-1\n-6\n'),
            (_MOPL_CTRL_4, '3\n3.75\n'),
        ],
        [
            'PUSH 10\nPUSH 0\nDIV\nHALT\n',
            'PUSH 1\nSTORE 0\nHALT\n',
            'JUMP MISSING_LABEL\nHALT\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85011a.py', k], tests, ref)
