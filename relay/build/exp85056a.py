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


def _escape_luna_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '{':
            out.append('\\{')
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


def emit_luna(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Luna-Language wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_luna_str(left) + D + _escape_luna_str(right) + '")\n'
    return _make_source(raw, prog, 'luna85056')


def emit_lalang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" .write\n'
    return _make_source(raw, prog, 'lalang85056')


wrap = {
    'luna85056': emit_luna,
    'lalang85056': emit_lalang,
}


# --- Positive controls & negative checks ---

_LUNA_CTRL_1 = """\
# Variables, string interpolation, and recursive functions
let name = "Luna"
let score = 42
let msg = "Player {name} scored {score} - next: {score + 1}"
print(msg)

func factorial(n) {
    if (n <= 1) { return 1 }
    return n * factorial(n - 1)
}

func greet(who) {
    return "Hello, {who}!"
}

print(factorial(6))
print(greet("Astra"))
"""

_LUNA_CTRL_2 = """\
# Lists, closures (map/filter/reduce), and maps
let numbers = [1, 2, 3, 4, 5]
let doubled = map(numbers, func(x) { return x * 2 })
let evens = filter(doubled, func(x) { return x % 4 == 0 })
let total = reduce(evens, func(acc, x) { return acc + x }, 0)

print(doubled)
print(evens)
print(total)

let player = {"name": "Astra", "hp": 100}
map_set(player, "hp", map_get(player, "hp") + 25)
print("hp=", map_get(player, "hp"), "keys=", map_keys(player))
"""

_LUNA_CTRL_3 = """\
# Data constructors, shape(), for loop, and switch
data Vec2 { x, y }
data Entity { name, hp, pos }

let hero = Entity("Astra", 100, Vec2(3, 4))
print(shape(hero), "pos=({hero["pos"]["x"]},{hero["pos"]["y"]})")

let out = ""
for (let i = 0; i < 4; i++) {
    switch (i) {
        case 0: { out = out + "A"; break }
        case 2: { out = out + "C"; break }
        default: { out = out + "X"; break }
    }
}
print(out)
"""

_LUNA_CTRL_4 = """\
# while, continue/break, unsafe memory ops, and defer
let k = 0
let sum = 0
while (k < 10) {
    k++
    if (k % 2 == 0) { continue }
    if (k > 7) { break }
    sum = sum + k
}

func run_mem() {
    defer(print("done"))
    unsafe {
        let buf = alloc(4)
        for (let i = 0; i < 4; i++) {
            store(ptr_offset(buf, i), i * i)
        }
        print("slot3=", load(ptr_offset(buf, 3)), "sum=", sum)
    }
}

run_mem()
"""

_LALANG_CTRL_1 = """\
# Basic RPN arithmetic, variables, functions, lists, and dicts
1 2 10 * + =x
x x + @print
{ 2 * } =@double
x @double @print
x x + @double @print

list .new 1 , 2 , 3 , =l
l @print
l .pop @print
l @print

dict .new "x" 1 @pair , "y" 2 @pair , =d
"y" d .get @print
"""

_LALANG_CTRL_2 = """\
# Strings, slices, iterators, ranges, maps, and zip
"hello!" @sorted @join @print
3 8 "Hello world!" .slice @list @join .writeline
{ 2 * } =@double
( ( 0 5 @range ) double @map ) @list @print
"Yes!" @enumerate @list @print
"Yes!" "No!" @zip { .unpair + } @map @list @join .writeline
"""

_LALANG_CTRL_3 = """\
# Classes and nested Tree builder
"Tree" @class =Tree

[
    =self
    self =.tag
    list .new self =.children
    self
] $__init__ Tree .set_getter

[
    =self
    self .tag .write "(" .write
    true =first
    {
        first { false =first } { ", " .write } @ifelse
        @print_inline
    } self .children @for
    ")" .write
] $__print__ Tree .set_getter

[ =self self .children .push self ] "," Tree .__getters__ .set

    "A" @Tree
        "1" @Tree
            "i" @Tree ,
            "ii" @Tree ,
        ,
        "2" @Tree ,
=tree

tree @print
"""

_LALANG_CTRL_4 = """\
# Custom setters, getters, conditionals, and arithmetic
"A" @class =A
@A =a
[
    =.message
    "Updated message." .writeline
] $message A .set_setter
[ .message .writeline ] $greet A .set_getter

"Hello!" a =.message
a .greet

17 5 % 2 == { "even-rem" .writeline } { "other" .writeline } @ifelse
"""


SPECS = {
    'luna85056': (
        'Luna-Language',
        'Luna JS-inspired interpreted language (let/func/data/if-else/while/for/switch/closures/maps/defer/string interpolation) / CPython WASI',
        'https://github.com/Bharathsencha/Luna-Language',
        [
            (_LUNA_CTRL_1, 'Player Luna scored 42 - next: 43\n720\nHello, Astra!\n'),
            (_LUNA_CTRL_2, '[2, 4, 6, 8, 10]\n[4, 8]\n12\nhp= 125 keys= ["name", "hp"]\n'),
            (_LUNA_CTRL_3, 'Entity pos=(3,4)\nAXCX\n'),
            (_LUNA_CTRL_4, 'slot3= 9 sum= 16\ndone\n'),
        ],
        [
            'print(undefined_var)\n',
            'print(10 / 0)\n',
            'print("unterminated\n',
        ],
    ),
    'lalang85056': (
        'lalang',
        'LALANG stack-based RPN language (=var/=@fn/=.attr/.attr/@call/comma builder/{..}/[..]/lists/dicts/iterators/classes) / CPython WASI',
        'https://github.com/bayersglassey/lalang',
        [
            (_LALANG_CTRL_1, '42\n42\n84\n[1, 2, 3]\n3\n[1, 2]\n2\n'),
            (_LALANG_CTRL_2, '"!ehllo"\nlo wo\n[0, 2, 4, 6, 8]\n[[0, "Y"], [1, "e"], [2, "s"], [3, "!"]]\nYNeos!\n'),
            (_LALANG_CTRL_3, 'A(1(i(), ii()), 2())\n'),
            (_LALANG_CTRL_4, 'Updated message.\nHello!\neven-rem\n'),
        ],
        [
            '1 +\n',
            'missing_name @print\n',
            '1 0 /\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85056a.py', k], tests, ref)
