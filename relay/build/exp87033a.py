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


def emit_tauraro(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('tauraro print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'def main():\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'tauraro87033')


def emit_bhagwad(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('bhagwad manifest wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'arjuna {\n    manifest "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n}\n'
    return _make_source(raw, prog, 'bhagwad87033')


def emit_fruitsalad(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('fruitsalad display wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'blend main() {\n    display("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n}\n'
    return _make_source(raw, prog, 'fruitsalad87033')


wrap = {
    'tauraro87033': emit_tauraro,
    'bhagwad87033': emit_bhagwad,
    'fruitsalad87033': emit_fruitsalad,
}


# --- Positive controls & negative checks ---

_TAURARO_CTRL_1 = """\
# Typed functions, f-strings, and main()
def greet(name: str) -> str:
    return f"Hello, {name}!"

def main():
    print(greet("world"))
"""

_TAURARO_CTRL_2 = """\
# Class, extend block, pub methods, mut variable, and range loop
class Counter:
    pub total: i64

extend Counter:
    pub def init(n: i64) -> Counter:
        mut c = Counter()
        c.total = n
        return c

    pub def add(self, n: i64) -> void:
        self.total = self.total + n

    pub def show(self) -> void:
        print(f"total = {self.total}")

def main():
    mut c = Counter.init(0)
    for i in range(10):
        c.add(i)
    c.show()
"""

_TAURARO_CTRL_3 = """\
# Recursive factorial, conditionals, and while loop
def fact(n: i64) -> i64:
    if n <= 1:
        return 1
    return n * fact(n - 1)

def main():
    mut acc = 0
    mut k = 1
    while k <= 5:
        if k % 2 == 0:
            acc += k
        else:
            acc += 1
        k += 1
    print(f"fact={fact(5)} acc={acc}")
"""

_TAURARO_CTRL_4 = """\
# Casts with 'as', lists, and string escapes
def main():
    mut xs = [10, 20, 30]
    xs[1] = 25
    mut s: str = xs[1] as str
    print(f"val={s} len={len(xs)}")
"""


_BHAGWAD_CTRL_1 = """\
// Basic arjuna block, sankalpa constants, shloka function, and dharma/adharma
shloka checkDuality(sattva number) {
    dharma (number % 2 == 0) {
        manifest number + " even"
    } adharma {
        manifest number + " odd"
    }
}

arjuna {
    sankalpa SACRED_SEVEN = 7
    sankalpa DIVINE_NUMBER = 108
    checkDuality(SACRED_SEVEN)
    checkDuality(DIVINE_NUMBER)
}
"""

_BHAGWAD_CTRL_2 = """\
// Recursive Fibonacci shloka and karma from..to loop
shloka fibonacciMeditation(sattva n) -> sattva {
    dharma (n <= 1) {
        moksha n
    } adharma {
        moksha fibonacciMeditation(n - 1) + fibonacciMeditation(n - 2)
    }
}

arjuna {
    karma i from 0 to 5 {
        maya sattva fib = fibonacciMeditation(i)
        manifest "F(" + i + ") = " + fib
    }
}
"""

_BHAGWAD_CTRL_3 = """\
// karma while loop, cosmic array sorting, and array length
shloka bubbleSort(cosmic sattva[] arr) -> cosmic sattva[] {
    maya sattva n = arr.length
    karma i from 0 to (n - 1) {
        karma j from 0 to (n - i - 2) {
            dharma (arr[j] > arr[j + 1]) {
                maya sattva temp = arr[j]
                arr[j] = arr[j + 1]
                arr[j + 1] = temp
            }
        }
    }
    moksha arr
}

arjuna {
    cosmic sattva[] nums = [9, 3, 7, 1]
    maya sorted = bubbleSort(nums)
    maya sattva idx = 0
    maya rajas out = ""
    karma while (idx < sorted.length) {
        out = out + sorted[idx]
        dharma (idx + 1 < sorted.length) {
            out = out + ","
        }
        idx = idx + 1
    }
    manifest out
}
"""

_BHAGWAD_CTRL_4 = """\
// yuga module and meditation/disturbance error handling
yuga Mathematics {
    shloka divide(sattva a, sattva b) -> sattva {
        moksha a / b
    }
}

arjuna {
    meditation {
        sattva res = Mathematics.divide(108, 0)
        manifest res
    } disturbance (err) {
        manifest "caught:" + err
    }
    manifest Mathematics.divide(108, 4)
}
"""


_FRUITSALAD_CTRL_1 = """\
-- Pipeline composition with lambdas, filter, map, reduce
blend main() {
    preserve result = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        ~> filter(|x| { x % 2 == 0 })
        ~> map(|x| { x * x })
        ~> reduce(|a, b| { a + b }, 0)
    display(result)  -- 220
}
"""

_FRUITSALAD_CTRL_2 = """\
-- Medley enum, recursive BST insert/sum, and sort pattern matching
medley Tree {
    Node(value: Apple, left, right),
    Empty,
}

blend insert(tree, val) {
    sort tree {
        Tree.Empty => Tree.Node(val, Tree.Empty, Tree.Empty),
        Tree.Node(v, l, r) => {
            if val < v { Tree.Node(v, insert(l, val), r) }
            else { Tree.Node(v, l, insert(r, val)) }
        },
    }
}

blend sum_tree(tree) {
    sort tree {
        Tree.Empty => 0,
        Tree.Node(v, l, r) => v + sum_tree(l) + sum_tree(r),
    }
}

blend main() {
    fresh t = Tree.Empty
    each x in [5, 2, 8, 1, 3] {
        t = insert(t, x)
    }
    display(sum_tree(t))
}
"""

_FRUITSALAD_CTRL_3 = """\
-- FizzBuzz subset with each .. in 1..=10 and if/else if/else
blend main() {
    each i in 1..=6 {
        if i % 6 == 0 { display("FizzBuzz") }
        else if i % 2 == 0 { display("Fizz") }
        else if i % 3 == 0 { display("Buzz") }
        else { display(i) }
    }
}
"""

_FRUITSALAD_CTRL_4 = """\
-- Bowl struct, peel() type inspection, Ripe/pit/? propagation
bowl Point {
    x: Apple,
    y: Apple,
}

blend safe_div(a: Apple, b: Apple) {
    if b == 0 { pit } else { ripe(a / b) }
}

blend calc(a, b) {
    preserve q = safe_div(a, b)?
    ripe(q + 1)
}

blend main() {
    preserve p = Point(3, 4)
    display(peel(42) + ":" + peel(p) + ":" + (p.x + p.y))
    display(calc(20, 4))
    display(calc(20, 0))
}
"""


SPECS = {
    'tauraro87033': (
        'tauraro',
        'Tauraro statically-typed Python-syntax language (def main():, typed params/returns, class/extend/pub, mut, for..in range, if/elif/else, while, f-strings, print, # comments) / CPython WASI',
        'https://github.com/tauraro/tauraro',
        [
            (_TAURARO_CTRL_1, 'Hello, world!\n'),
            (_TAURARO_CTRL_2, 'total = 45\n'),
            (_TAURARO_CTRL_3, 'fact=120 acc=9\n'),
            (_TAURARO_CTRL_4, 'val=25 len=3\n'),
        ],
        [
            'print("no main")\n',
            'def main():\n    x: i64 = "bad"\n    print(x)\n',
            'def main():\n    print(undefined_var)\n',
            'def main():\n    print(10 / 0)\n',
        ],
    ),
    'bhagwad87033': (
        'bhagwad',
        'Bhagwad Gita themed imperative language (arjuna, shloka, moksha, dharma/adharma, karma, maya/sankalpa/cosmic, yuga, meditation/disturbance, manifest, // comments) / CPython WASI',
        'https://github.com/allthingssecurity/bhagwad',
        [
            (_BHAGWAD_CTRL_1, '7 odd\n108 even\n'),
            (_BHAGWAD_CTRL_2, 'F(0) = 0\nF(1) = 1\nF(2) = 1\nF(3) = 2\nF(4) = 3\nF(5) = 5\n'),
            (_BHAGWAD_CTRL_3, '1,3,7,9\n'),
            (_BHAGWAD_CTRL_4, 'caught:Division by zero\n27.0\n'),
        ],
        [
            'manifest "missing arjuna"\n',
            'arjuna {\n    sankalpa X = 7\n    X = 8\n}\n',
            'arjuna {\n    manifest unknown_var\n}\n',
            'arjuna {\n    manifest 10 / 0\n}\n',
        ],
    ),
    'fruitsalad87033': (
        'fruitsalad',
        'Fruit Salad expression-oriented language (blend, preserve/fresh, bowl, medley, sort, each, |x| lambdas, ~> pipelines, Apple/Banana/Cherry/Date/ripe/pit/rot, display/peel, -- comments) / CPython WASI',
        'https://github.com/jamesmiles/fruitsalad',
        [
            (_FRUITSALAD_CTRL_1, '220\n'),
            (_FRUITSALAD_CTRL_2, '19\n'),
            (_FRUITSALAD_CTRL_3, '1\nFizz\nBuzz\nFizz\n5\nFizzBuzz\n'),
            (_FRUITSALAD_CTRL_4, 'Apple:Point:7\nripe(6.0)\npit\n'),
        ],
        [
            'blend other() { display("no main") }\n',
            'blend main() {\n    preserve x = 10\n    x = 20\n}\n',
            'blend main() {\n    display(missing_ident)\n}\n',
            'blend main() {\n    display(10 / 0)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87033a.py', k], tests, ref)
