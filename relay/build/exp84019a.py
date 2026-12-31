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


def emit_bubblelan(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('BubbleLan wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'bubblelan84019')


def emit_ccolon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        fn_name = 'println'
    else:
        left, right = raw.split(D)
        fn_name = 'print'
    prog = (
        'import console\n\n'
        'function main() {\n'
        f'    console.{fn_name}("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ccolon84019')


def emit_qcq(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('quotecodequote wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'output "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'qcq84019')


def emit_xylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('xylangCore wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'ndelok "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'xylang84019')


wrap = {
    'bubblelan84019': emit_bubblelan,
    'ccolon84019': emit_ccolon,
    'qcq84019': emit_qcq,
    'xylang84019': emit_xylang,
}


# --- Positive controls & negative checks ---

_BUBBLE_CTRL_1 = """\
# Variables, arithmetic precedence, and string concatenation
x = 10 + 5
y = 20 / 4
z = 2 + 3 * 4
name = "Alice"
message = "Hi " + name
say x
say y
say z
say message
"""

_BUBBLE_CTRL_2 = """\
# Lists, indexing, and conditionals
l = [10, 20, 30, 40]
say l[0]
say l[2]
l[1] = 99
say l[1]
age = 18
if age == 18 then say "Adult" else say "Minor"
if l[0] > 50 then say "Big" else say "Small"
"""

_BUBBLE_CTRL_3 = """\
# For-in and for-from-to loops
names = ["Alice", "Bob"]
for n in names: say n
for i from 1 to 5: say i
"""

_BUBBLE_CTRL_4 = """\
# Squares and mixed-type list
mixed = [1, "hello", 42]
say mixed[1]
for i from 0 to 4: say i * i
"""

_CCOLON_CTRL_1 = """\
import console

class Dog {
    var public string name = ""
    public function init(string name) {
        self.name = name
    }
    public function speak() string {
        return self.name + " barks!"
    }
}

function main() {
    var Dog d = Dog("Rex")
    console.println(d.speak())
}
"""

_CCOLON_CTRL_2 = """\
import console

function greet(string name, string prefix = "Hello") {
    console.println(prefix + ", " + name + "!")
}

function add(int a, int b) int {
    return a + b
}

function main() {
    greet("World")
    greet("CColon", "Hi")
    console.println(add(19, 23).tostring())
}
"""

_CCOLON_CTRL_3 = """\
import console

function main() {
    var sint big = 99999999999999999999 * 3
    var array a = fixed([10, 20, 30])
    var dict d = {"k": 7}
    console.println(big.tostring())
    console.println((a[1] + d["k"]).tostring())
    try {
        throw Error("something went wrong")
    } catch (Error e) {
        console.println("caught: " + e.message)
    }
}
"""

_CCOLON_CTRL_4 = """\
import console

function main() {
    var list items = [1, 2]
    items.append(3)
    for i in range(5) {
        if (i == 1) {
            continue
        }
        if (i == 4) {
            break
        }
        console.println(i.tostring())
    }
    var int sum = 0
    for item in items {
        sum = sum + item
    }
    console.println(sum.tostring())
}
"""

_QCQ_CTRL_1 = """\
# Recursive factorial using call: and out:
function factorial in: x
    if x == 0 or x == 1
        out: x
    end
    else
        out: x * call: factorial x - 1
    end
end

output call: factorial 5
"""

_QCQ_CTRL_2 = """\
# Two Sum using list, map, undefined, loop-from-to, and break
function twoSum in: nums, target
    if length(nums) == 2
        out: [0, 1]
    end
    ans is list
    hashtable is map
    loop i from 0 to length(nums) by 1
        complement is target - nums[i]
        find is hashtable[complement]
        if find != undefined
            ans is list[find, i]
            break
        end
        hashtable[nums[i]] is i
    end
    out: ans
end

res is call: twoSum [2, 7, 11, 15], 9
output res[0]
output res[1]
"""

_QCQ_CTRL_3 = """\
# Chained if / else if / else blocks and arithmetic operators
x is 1
if x == 0
    output "False"
end
else if x == 1
    output "True"
end
else
    output "Maybe?"
end
output 2 ^ 5
output 17 % 5
"""

_QCQ_CTRL_4 = """\
# loop until and multi-parameter function
i is 0
loop until i != 3
    output 5 * i
    i is i + 1
end
function average in: x, y
    sum is x + y
    out: sum / 2
end
output call: average 10, 20
"""

_XYLANG_CTRL_1 = """\
# Recursive Fibonacci with guna, nek, and ndelok
guna fibonacci_number [ n ]
    nek n < 2
        return n
    uwes
    return fibonacci_number [ n - 1 ] + fibonacci_number [ n - 2 ]
uwes

ndelok fibonacci_number [ 7 ]
"""

_XYLANG_CTRL_2 = """\
# Class instantiation, property access, and method invocation
class Lamp [ type, is_on ]
    guna turn_on []
        is_on = true
    uwes
    guna turn_off []
        is_on = false
    uwes
    guna set_is_on [ is_on ]
        this :: is_on = is_on
    uwes
uwes

lamp_instance = new Lamp [ "Halogen", false ]
lamp_instance :: type = "Led"
lamp_instance :: turn_on []
ndelok lamp_instance :: type
ndelok lamp_instance :: is_on
lamp_instance :: set_is_on [ false ]
ndelok lamp_instance :: is_on
"""

_XYLANG_CTRL_3 = """\
# Arrays, indexing, << append, floats, and floor division
items = { 1, 2 }
items << 3
items{1} = 123
ndelok items{0}
ndelok items{1}
ndelok items{2}
ndelok 7 // 2
ndelok 2. + .5
"""

_XYLANG_CTRL_4 = """\
# Loops (range+step, foreach, while) and nek/nekngene/nekora
sum = 0
ngulang i ing 1..7 karo 2
    nek i == 3
        skip
    uwes
    sum = sum + i
uwes
ndelok sum

vals = { "a", "b" }
ngulang v ing vals
    ndelok v
uwes

k = 0
ngulang k < 3
    nek k == 2
        stop
    nekngene k == 1
        ndelok "one"
    nekora
        ndelok "zero"
    uwes
    k = k + 1
uwes
"""


SPECS = {
    'bubblelan84019': (
        'BubbleLan',
        'BubbleLan dynamically-typed scripting language (lists/indexing, arithmetic, if-then-else, for-in/for-from-to, say) / CPython WASI',
        'https://github.com/magic-bubblez/BubbleLan',
        [
            (_BUBBLE_CTRL_1, '15\n5\n14\nHi Alice\n'),
            (_BUBBLE_CTRL_2, '10\n30\n99\nAdult\nSmall\n'),
            (_BUBBLE_CTRL_3, 'Alice\nBob\n1\n2\n3\n4\n5\n'),
            (_BUBBLE_CTRL_4, 'hello\n0\n1\n4\n9\n16\n'),
        ],
        [
            'say missing_var\n',
            'x = 10 / 0\nsay x\n',
            'l = [1, 2]\nsay l[5]\n',
        ],
    ),
    'ccolon84019': (
        'CColon',
        'CColon statically-typed OOP language (import console, var int/sint/array/dict, classes/private/init, try/catch/throw, range/for/while) / CPython WASI',
        'https://github.com/TRC-Loop/CColon',
        [
            (_CCOLON_CTRL_1, 'Rex barks!\n'),
            (_CCOLON_CTRL_2, 'Hello, World!\nHi, CColon!\n42\n'),
            (_CCOLON_CTRL_3, '299999999999999999997\n27\ncaught: something went wrong\n'),
            (_CCOLON_CTRL_4, '0\n2\n3\n6\n'),
        ],
        [
            'import console\nclass S { var private int x = 7 }\nfunction main() {\n    var S s = S()\n    console.println(s.x.tostring())\n}\n',
            'import console\nfunction main() {\n    var int x = "bad"\n    console.println(x.tostring())\n}\n',
            'function main() {\n    console.println("no import")\n}\n',
        ],
    ),
    'qcq84019': (
        'quotecodequote',
        'quotecodequote pseudocode language (x is val, list/map/undefined, if/else if/else..end, loop from..to by/until..end, function..in:/out:/call:, output) / CPython WASI',
        'https://github.com/Kmarinsh/quotecodequote',
        [
            (_QCQ_CTRL_1, '120\n'),
            (_QCQ_CTRL_2, '0\n1\n'),
            (_QCQ_CTRL_3, 'True\n32\n2\n'),
            (_QCQ_CTRL_4, '0\n5\n10\n15\n'),
        ],
        [
            'output missing_var\n',
            'output 10 / 0\n',
            'else\n    output 1\nend\n',
        ],
    ),
    'xylang84019': (
        'xylangCore',
        'xylangCore Javanese-keyword OOP/imperative language ({/} arrays, <<, nek/nekngene/nekora/uwes, ngulang..ing..karo, guna, class/new/::, ndelok) / CPython WASI',
        'https://github.com/xyzuan/xylangCore',
        [
            (_XYLANG_CTRL_1, '13\n'),
            (_XYLANG_CTRL_2, 'Led\ntrue\nfalse\n'),
            (_XYLANG_CTRL_3, '1\n123\n3\n3\n2.5\n'),
            (_XYLANG_CTRL_4, '13\na\nb\nzero\none\n'),
        ],
        [
            'ndelok missing_var\n',
            'a = {1, 2}\nndelok a{9}\n',
            'guna f [ x ]\n    return x\nuwes\nndelok f [ 1, 2 ]\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84019a.py', k], tests, ref)
