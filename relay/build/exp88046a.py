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


def emit_boomslang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Boomslang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'boomslang88046')


def emit_corros(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Corros wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'speak("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'corros88046')


wrap = {
    'boomslang88046': emit_boomslang,
    'corros88046': emit_corros,
}


# --- Positive controls & negative checks ---

_BOOMSLANG_CTRL_1 = """\
# Primitives, arrays, numeric coercion, and compound updates
/# multi-line
comment #/
int a = 5
long b = 100L
float c = 2.5 + 2
char d = 'Z'
string s = "boom"
boolean ok = (10 > 5) and not false
a += 7
int[] arr = default int[4]
arr[0] = a
arr[3] = len(arr)
println(b + a)
println(c)
println(d)
println(s)
println(ok)
println(arr[0] * arr[3])
"""

_BOOMSLANG_CTRL_2 = """\
# Tab-indented control flow, loop step syntax, and forward/recursive functions
println(compute_gcd(48, 18))

int acc = 0
int i = 0
loop i += 1 while i < 10:
\tif i % 3 == 0:
\t\tacc += i
\telif i % 2 == 0:
\t\tacc += 1
\telse:
\t\tacc += 0
println(acc)

def compute_gcd(int x, int y) returns int:
\tloop while x != y:
\t\tif x > y:
\t\t\tx = x - y
\t\telse:
\t\t\ty = y - x
\treturn x
"""

_BOOMSLANG_CTRL_3 = """\
# Dataclass auto-constructors, static/required/optional fields, and default to_string
class MyClass:
\tstatic:
\t\tint count = 2

\trequired:
\t\tstring label

\toptional:
\t\tboolean active = true

\tdef get_label() returns string:
\t\treturn self.label

MyClass c1 = MyClass("alpha")
MyClass c2 = MyClass("beta", false)
println(c1)
println(c2.get_label())
println(c2.active)
println(c1.count)
"""

_BOOMSLANG_CTRL_4 = """\
# Generic classes and custom _== operator overloading with NULL handling
class LinkedList[T]:
\trequired:
\t\tT element

\toptional:
\t\tLinkedList next = NULL

\tdef _==(LinkedList other) returns boolean:
\t\tif self == NULL:
\t\t\treturn other == NULL
\t\telif other == NULL:
\t\t\treturn false
\t\telse:
\t\t\treturn (self.element == other.element) and (self.next == other.next)

class IntLinkedList = LinkedList(int)

IntLinkedList n1 = IntLinkedList(7)
IntLinkedList n2 = IntLinkedList(7)
IntLinkedList n3 = IntLinkedList(9)
IntLinkedList n4 = IntLinkedList(7, IntLinkedList(3))
println(n1 == n2)
println(n1 == n3)
println(n1 == n4)
"""

_CORROS_CTRL_1 = """\
// Recursion, ranges, when/else when/else, and onward/break
/* block comment */
craft fib(n) {
  when n < 2 { return n }
  return fib(n - 1) + fib(n - 2)
}
speak("fib(15) =", fib(15))

forge out = []
each i in 1..=8 {
  when i % 2 == 0 { onward }
  else when i > 6 { break }
  out.shove(i)
}
speak(out.weld("-"))
"""

_CORROS_CTRL_2 = """\
// Closures with mutable upvalues and expression assignment
craft make_counter(start) {
  forge n = start
  return craft() { n += 1; return n }
}
forge c = make_counter(10)
forge y = (z = 5)
speak(c(), c(), c(), y, z)
"""

_CORROS_CTRL_3 = """\
// Lists, maps, compound indexed assignments, and methods
forge xs = [3, 1, 2]
xs.shove(4); xs.order()
xs[0] += 9
xs.flip()
speak(xs.weld(","))

forge ages = { "alice": 30, "bob": 25 }
ages["bob"] += 5
speak(ages["alice"], ages.fetch("bob"), ages.fetch("carol", 99), ages.holds("alice"))
"""

_CORROS_CTRL_4 = """\
// Whilst loop, string methods, math builtins, and span/vouch
forge k = 1
forge p = 2
whilst k <= 3 {
  p **= 2
  k += 1
}
forge s = "  Corros Foundry  ".shave().quiet().reforge("foundry", "forge")
vouch(s.opens("corros") && s.closes("forge"), "bad str")
speak(s.loud(), p, root(81), abs(-7), least(4, 2, 9), greatest(4, 2, 9), span(1, 4).size())
"""


SPECS = {
    'boomslang88046': (
        'boomslang',
        'Boomslang statically-typed tab-indented imperative/OOP language (int/long/float/char/string/boolean/NULL, arrays, if/elif/else, loop..while, def..returns, static/required/optional classes, _==, generics, println) / CPython WASI',
        'https://github.com/dsteiner93/boomslang',
        [
            (_BOOMSLANG_CTRL_1, '112\n4.5\nZ\nboom\ntrue\n48\n'),
            (_BOOMSLANG_CTRL_2, '6\n21\n'),
            (_BOOMSLANG_CTRL_3, 'MyClass:\ncount:2\nlabel:alpha\nactive:true\nbeta\nfalse\n2\n'),
            (_BOOMSLANG_CTRL_4, 'true\nfalse\nfalse\n'),
        ],
        [
            'if true:\n    println("spaces rejected")\n',
            'string s = "foo"\ns = 10\n',
            'int x = NULL\n',
            'class Box[T]:\n\trequired:\n\t\tT v\nBox b = Box(1)\n',
        ],
    ),
    'corros88046': (
        'corros',
        'Corros self-hosting bytecode-compiled language (forge, craft closures, when/else, whilst, each..in/break/onward, lists/maps/ranges, compound/indexed assignment, speak & rich stdlib) / CPython WASI',
        'https://github.com/CocoCopi/corros',
        [
            (_CORROS_CTRL_1, 'fib(15) = 610\n1-3-5\n'),
            (_CORROS_CTRL_2, '11 12 13 5 5\n'),
            (_CORROS_CTRL_3, '4,3,2,10\n30 30 99 true\n'),
            (_CORROS_CTRL_4, 'CORROS FORGE 256 9 7 2 9 3\n'),
        ],
        [
            'flaw("explicit failure")\n',
            'craft broken(x) {\n  return x + 1\n',
            'each x in 42 { speak(x) }\n',
            'vouch(1 == 2, "assertion")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88046a.py', k], tests, ref)
