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


def _escape_py_double(s):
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


def emit_iexxu(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '{\n'
        '    public class Main {\n'
        '        fn main(self) {\n'
        '            print("' + _escape_py_double(left) + D + _escape_py_double(right) + '", end="")\n'
        '        }\n'
        '    }\n'
        '}\n'
        'app = Main()\n'
        'app.main()\n'
    )
    return _make_source(raw, prog, 'iexxu83006')


wrap = {
    'iexxu83006': emit_iexxu,
}


_IEXXU_CTRL_1 = """\
import sys

{
    public class Accumulator {
        private factor = 3

        fn __init__(self, start) {
            # Initialize accumulator state
            self.total = start
        }

        fn add_scaled(self, x) {
            self.total += x * self.factor
        }

        fn report(self) {
            print("sum=" + str(self.total))
        }
    }
}

# Execution logic
acc = Accumulator(12)
acc.add_scaled(4)
acc.add_scaled(6)
acc.report()
sys.exit(0)
"""

_IEXXU_CTRL_2 = """\
{
    public class Classifier {
        fn label(self, n) {
            if (n < 0) {
                return "neg"
            } elif (n == 0) {
                return "zero"
            } else {
                return "pos"
            }
        }
    }
}

clf = Classifier()
nums = [-5, 0, 9]
out = []
for x in nums {
    out.append(clf.label(x))
}
print(",".join(out))
"""

_IEXXU_CTRL_3 = """\
fn fib(n) {
    if (n <= 1) {
        return n
    }
    return fib(n - 1) + fib(n - 2)
}

k = 1
vals = []
while (k <= 6) {
    vals.append(str(fib(k)))
    k += 1
}
print(" ".join(vals))
"""

_IEXXU_CTRL_4 = """\
import sys import stdout

{
    public class Box {
        fn __init__(self, items) {
            self.items = items
        }

        fn total(self) {
            s = 0
            for v in self.items {
                if (v % 2 == 0) {
                    s += v
                }
            }
            return s
        }
    }
}

b = Box([1, 2, 3, 4, 5, 6])
stdout.write("even=" + str(b.total()) + "\\n")
"""


SPECS = {
    'iexxu83006': (
        'iexxu',
        'Iexxu Java-like brace/class/fn language on Python object semantics ({ public class ... { fn ... } }, self, #, imports, print) / CPython WASI',
        'https://github.com/iexxu/iexxu',
        [
            (_IEXXU_CTRL_1, 'sum=42\n'),
            (_IEXXU_CTRL_2, 'neg,zero,pos\n'),
            (_IEXXU_CTRL_3, '1 1 2 3 5 8\n'),
            (_IEXXU_CTRL_4, 'even=12\n'),
        ],
        [
            '{\n    public class Vault {\n        private secret = 99\n    }\n}\nv = Vault()\nprint(v.secret)\n',
            '{\n    public class Broken {\n        fn f(self) {\n            print("unclosed")\n    }\n}\n',
            'x = 10 // 0\nprint(x)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83006a.py', k], tests, ref)
