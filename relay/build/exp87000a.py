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


def _escape_objhtml_str(s):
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
        elif c in '<>{}':
            out.append('\\x%02x' % o)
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


def emit_k7(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '"' + _escape_c_double(left) + D + _escape_c_double(right) + '" print\n'
    return _make_source(raw, prog, 'k787000')


def emit_haard(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'import std.io\n\n'
        'def main : void\n'
        "    print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    )
    return _make_source(raw, prog, 'haard87000')


def emit_objhtml(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "<objective><print>{'"
        + _escape_objhtml_str(left)
        + D
        + _escape_objhtml_str(right)
        + "'}</print></objective>\n"
    )
    return _make_source(raw, prog, 'objhtml87000')


wrap = {
    'k787000': emit_k7,
    'haard87000': emit_haard,
    'objhtml87000': emit_objhtml,
}


# --- Positive controls & negative checks ---

_K7_CTRL_1 = """\
# Recursive fibonacci, conditionals, and arithmetic
func fib ( n int )
    if n 2 < then
        1 return
    end
    n 1 - fib n 2 - fib +
end

func add ( x int , y int )
    x y +
end

var result int in
@result 2 2 add :=

if result 5 = then
    "unreachable\\n" print
elif result 4 = then
    "sum=4\\n" print
else
    "other\\n" print
end

10 fib put
"""

_K7_CTRL_2 = """\
# Variables, reverse assign, stack ops, chars, and loops
var age u8 in
@age 36 :=
age put

var name char ptr in
"Luc" swap drop @name =:
3 name print
"\\n" print

'a' put

1 while dup 5 <= do
    if dup 3 = then
        1 + continue
    end
    dup put
    1 +
done drop

4 for
    if dup 1 = then
        break
    end
    dup put
    1 -
done drop
"""

_K7_CTRL_3 = """\
# Structs, user types, enums, alloc, and memory load/store
type my_age u8 end

enum
    BLACK
    BLUE
    GREEN
end

struct person
    field name char ptr end
    field age my_age end
end

var john person in
@john.name "John" swap drop :=
@john.age 99 :=
4 john.name print
" " print
john.age put
GREEN put

alloc buf char 8 * end
0 while dup 4 < do
    dup buf + lob 65 + >(8)
    1 +
done drop
4 buf print
"\\n" print

var x int in @x 100 :=
var p int ptr in @p @x :=
p m> put
p 50 >m
x put
"""

_K7_CTRL_4 = """\
# Macros, nested functions, bitwise, logic, and booleans
def N 3 end
N N * put

func outer ( a int )
    func inner ( b int )
        b 2 * 1 +
    end
    a inner 1 <<
end

5 outer put
17 5 mod put
if true false or true not false = and then
    "logic_ok\\n" print
end
"""

_HAARD_CTRL_1 = """\
# Functions, recursion, arithmetic, and conditionals
import std.io

def sum : int
    @a : int
    @b : int

    return a + b

def fact : int
    @n : int
    if n <= 1:
        return 1
    return n * fact(n - 1)

def main : int
    a = 2
    b = 5
    println('The sum is ' + sum(a, b))
    if fact(5) == 120:
        println('fact=120')
    elif fact(5) > 0:
        println('pos')
    else:
        println('bad')
    return 0
"""

_HAARD_CTRL_2 = """\
# Loops: while, C-style for, range .., range(), break/continue, print vs println
import std.io

def main : void
    i = 0
    acc = 0
    while i < 6:
        ++i
        if i == 3:
            continue
        acc = acc + i
    print('acc=' + acc + ' ')

    for j = 0; j < 4; ++j:
        print('' + j)
    println('')

    for k in 0 .. 4:
        if k == 3:
            break
        print('' + k + ',')
    println('')

    for m in range(2, 5):
        println(m)
"""

_HAARD_CTRL_3 = """\
# Structs, pointers, pointer arithmetic, templates, and new/delete
import std.io

struct Pixel:
    r : u8
    g : u8
    b : u8

def negative : void
    @pixel : Pixel*

    pixel->r = 255 - pixel->r
    pixel->g = 255 - pixel->g
    pixel->b = 255 - pixel->b

def swap<T> : void
    @p1 : T*
    @p2 : T*

    tmp = *p1
    *p1 = *p2
    *p2 = tmp

def main : int
    @args : String[]

    a = 2
    b = 9
    swap<int>(&a, &b)
    println('a=' + a + ' b=' + b)

    v = new int[4]
    for i in 0 .. 4:
        v[i] = i * 10
    *(v + 2) = *v + 77
    println('v2=' + v[2])
    delete v

    px = Pixel()
    px.r = 10
    px.g = 20
    px.b = 30
    negative(&px)
    println('rgb=' + px.r + ',' + px.g + ',' + px.b)
    return 0
"""

_HAARD_CTRL_4 = """\
# Classes, constructors, methods, and boolean operators
import std.io

class Player:
    life : int
    x    : int
    y    : int

    def init : void
        @life : int
        @x    : int
        @y    : int

        this.life = life
        this.x = x
        this.y = y

    def is_alive : bool
        return life > 0

    def move : void
        @dx : int
        @dy : int
        this.x = this.x + dx
        this.y = this.y + dy

def main : void
    p = Player(50, 3, 4)
    p.move(7, -2)
    if p.is_alive() and not (p.x < 10):
        println('player ' + p.x + ',' + p.y + ' alive=' + p.is_alive())
"""

_OBJHTML_CTRL_1 = """\
<objective>
<!-- Basic define, print, and string/numeric expressions -->
\t<define name=name>
\t\tNess
\t</define>
\t<define name=num>{6 * 7}</define>
\t<print>{'Hello ' + name + ' #' + num + '\\n'}</print>
</objective>
"""

_OBJHTML_CTRL_2 = """\
<objective>
\t<define name=toggle>
\t\ttrue
\t</define>
\t<define name=score>{85}</define>
\t<if toggle>
\t\t<if {score >= 90}>
\t\t\t<print>{'A\\n'}</print>
\t\t</if>
\t\t<else>
\t\t\t<print>{'B\\n'}</print>
\t\t</else>
\t</if>
\t<else>
\t\t<print>{'OFF\\n'}</print>
\t</else>
</objective>
"""

_OBJHTML_CTRL_3 = """\
<objective>
\t<function name=fact n>
\t\t<if {n <= 1}>
\t\t\t<return>{1}</return>
\t\t</if>
\t\t<define name=prev>{n - 1}</define>
\t\t<define name=sub><fact #prev></fact></define>
\t\t<return>{n * sub}</return>
\t</function>
\t<function name=mul a b>
\t\t<return>{a * b}</return>
\t</function>
\t<define name=k>{6}</define>
\t<print>{'fact='}</print>
\t<print><fact #k></fact></print>
\t<print>{' mul='}</print>
\t<print><mul #k #7></mul></print>
\t<print>{'\\n'}</print>
</objective>
"""

_OBJHTML_CTRL_4 = """\
<objective>
\t<function name=greet msg>
\t\t<print>{'[' + msg + ']\\n'}</print>
\t</function>
\t<define name=ok>{(3 < 5) && !(1 == 2)}</define>
\t<if ok>
\t\t<greet>ready</greet>
\t</if>
</objective>
"""


SPECS = {
    'k787000': (
        'k7',
        'k7 statically-typed concatenative stack-based language (func/var/struct/enum/type/alloc/def/if-elif-else/while/for/m>/>m/print/put, # comments) / CPython WASI',
        'https://github.com/dougy147/k7',
        [
            (_K7_CTRL_1, 'sum=4\n89\n'),
            (_K7_CTRL_2, '36\nLuc\n97\n1\n2\n4\n5\n4\n3\n2\n'),
            (_K7_CTRL_3, 'John 99\n2\nABCD\n100\n50\n'),
            (_K7_CTRL_4, '9\n22\n2\nlogic_ok\n'),
        ],
        [
            '"unterminated\n',
            'nonexistent_word put\n',
            'if 1 then "hi" print\n',
            '1 + put\n',
        ],
    ),
    'haard87000': (
        'haard-old',
        'Haard indentation-scoped C++-semantics systems language (import/def @param/struct/class/init/if-elif-else/while/for-in-range/pointers/new-delete/print-println) / CPython WASI',
        'https://github.com/hadley-siqueira/haard-old',
        [
            (_HAARD_CTRL_1, 'The sum is 7\nfact=120\n'),
            (_HAARD_CTRL_2, 'acc=18 0123\n0,1,2,\n2\n3\n4\n'),
            (_HAARD_CTRL_3, 'a=9 b=2\nv2=77\nrgb=245,235,225\n'),
            (_HAARD_CTRL_4, 'player 10,2 alive=true\n'),
        ],
        [
            'def helper : int\n    return 1\n',
            'def main : void\nprintln("bad")\n',
            'def main : void\n    println(missing_var)\n',
            "def main : void\n    println('oops)\n",
        ],
    ),
    'objhtml87000': (
        'objective-html-nodejs',
        'Objective HTML XML/HTML-tag-based imperative/functional language (<objective>/<print>/<define>/<if>/<else>/<function>/<return>/#args/{expr}/<!-- -->) / CPython WASI',
        'https://github.com/Objective-HTML/objective-html-nodejs',
        [
            (_OBJHTML_CTRL_1, 'Hello Ness #42\n'),
            (_OBJHTML_CTRL_2, 'B\n'),
            (_OBJHTML_CTRL_3, 'fact=720 mul=42\n'),
            (_OBJHTML_CTRL_4, '[ready]\n'),
        ],
        [
            '<print>no root</print>\n',
            '<objective><print>hi</define></objective>\n',
            '<objective><else><print>bad</print></else></objective>\n',
            '<objective><print>{unknown_var}</print></objective>\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87000a.py', k], tests, ref)
